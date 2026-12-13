#!/usr/bin/env python3
"""Capture MCP conformance through Kong and APISIX in front of FastMCP.

FastMCP ingests the bridge OpenAPI document and exposes the operations as MCP
tools. Neither gateway translates OpenAPI to MCP. This script records the
client-visible tools/list, tools/call, denial, and Jaeger span evidence.

It does not modify bench/results/runs and it does not change QueryValidator.
"""
from __future__ import annotations

import argparse
import asyncio
import contextvars
import inspect
import json
import os
import re
import secrets
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Awaitable, Callable

import httpx
from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport

CAPTION = (
    "FastMCP 2.14.7 ingests the generated OpenAPI specification and exposes "
    "the operations as MCP tools. No vendor MCP proxy is exercised. Kong's "
    "MCP proxy requires its commercial AI Gateway tier and is not used. "
    "APISIX has no OpenAPI-to-MCP translation. The gateway only proxies the "
    "MCP stream to that FastMCP server."
)

PINNED_FASTMCP = "2.14.7"
VALID_SQL = "SELECT id, status, total FROM orders WHERE status = ?"
VALID_PARAMS = ["completed"]
REJECTED_SQL = "DROP TABLE orders"

JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]+")
BEARER_RE = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-+/=]+")
SENSITIVE_KEY = re.compile(
    r"(?i)^(authorization|cookie|set-cookie|token|secret|password|api-key)$"
)
SKIP_SPAN_VALUE = re.compile(
    r"(?i)(trace.?id|span.?id|parent|request.?id|uuid|guid|start.?time|end.?time|duration)"
)

_SINK: contextvars.ContextVar[list | None] = contextvars.ContextVar(
    "mcp_http_sink", default=None
)
_PATCHED = False
_TRANSPORT_PARAMS: set[str] | None = None


def eprint(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def redact_str(value: str) -> str:
    value = JWT_RE.sub("[REDACTED_JWT]", value)
    value = BEARER_RE.sub(r"\1[REDACTED]", value)
    return value.replace("mcp-agent-secret", "[REDACTED]")


def redact_tree(value: Any) -> Any:
    if isinstance(value, str):
        return redact_str(value)
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if isinstance(key, str) and SENSITIVE_KEY.search(key):
                out[key] = "[REDACTED]"
            else:
                out[key] = redact_tree(item)
        return out
    if isinstance(value, list):
        return [redact_tree(item) for item in value]
    if isinstance(value, tuple):
        return [redact_tree(item) for item in value]
    return value


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(redact_tree(obj), indent=2, default=str) + "\n",
        encoding="utf-8",
    )


def artifact(gateway: str, **fields: Any) -> dict[str, Any]:
    body: dict[str, Any] = {"_caption": CAPTION, "gateway": gateway}
    body.update(fields)
    return body


def dump_model(obj: Any) -> Any:
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json", by_alias=True)
    if isinstance(obj, dict):
        return {str(k): dump_model(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [dump_model(v) for v in obj]
    return str(obj)


def tool_name(tool: Any) -> str:
    if isinstance(tool, dict):
        return str(tool.get("name") or "")
    return str(getattr(tool, "name", "") or "")


def tool_schema(tool: Any) -> dict:
    raw = None
    if isinstance(tool, dict):
        raw = tool.get("inputSchema", tool.get("input_schema"))
    else:
        raw = getattr(tool, "inputSchema", None)
        if raw is None:
            raw = getattr(tool, "input_schema", None)
    dumped = dump_model(raw)
    return dumped if isinstance(dumped, dict) else {}


def as_tool_list(tools: Any) -> list:
    if isinstance(tools, list):
        return tools
    inner = getattr(tools, "tools", None)
    if inner is not None:
        return list(inner)
    return list(tools)


def success_arguments(name: str, schema: dict) -> dict:
    props = schema.get("properties") or {}
    if name == "run_query" or "sql" in props:
        args: dict[str, Any] = {"sql": VALID_SQL}
        if "params" in props or "params" in (schema.get("required") or []):
            args["params"] = list(VALID_PARAMS)
        return args
    args = {}
    if "limit" in props:
        args["limit"] = 3
    for key in schema.get("required") or []:
        if key in args:
            continue
        spec = props.get(key) or {}
        typ = spec.get("type")
        if typ == "integer":
            args[key] = 1
        elif typ == "number":
            args[key] = 1
        elif typ == "boolean":
            args[key] = False
        elif typ == "array":
            args[key] = []
        elif typ == "object":
            args[key] = {}
        else:
            args[key] = "id"
    return args


def package_version(dist: str) -> str | None:
    try:
        import importlib.metadata as md

        return md.version(dist)
    except Exception as exc:
        return f"unavailable: {type(exc).__name__}: {exc}"


def install_http_patch() -> None:
    global _PATCHED
    if _PATCHED:
        return
    original = httpx.AsyncClient.__init__

    def patched(self, *args, **kwargs):
        hooks = dict(kwargs.get("event_hooks") or {})
        response_hooks = list(hooks.get("response") or [])
        response_hooks.append(on_response)
        hooks["response"] = response_hooks
        kwargs["event_hooks"] = hooks
        original(self, *args, **kwargs)

    httpx.AsyncClient.__init__ = patched
    _PATCHED = True


async def on_response(response: httpx.Response) -> None:
    sink = _SINK.get()
    if sink is None:
        return
    await record_response(sink, response)


async def record_response(sink: list, response: httpx.Response) -> None:
    ctype = response.headers.get("content-type", "")
    entry: dict[str, Any] = {
        "method": response.request.method,
        "url": str(response.request.url),
        "status": response.status_code,
        "response_headers": dict(response.headers),
        "authorization_sent": any(
            k.lower() == "authorization" for k in response.request.headers
        ),
    }
    if "text/event-stream" in ctype and response.status_code < 400:
        entry["body"] = None
        entry["body_omitted"] = (
            "event-stream left unread so the MCP client can consume it"
        )
    else:
        try:
            data = await response.aread()
        except Exception as exc:
            entry["body"] = None
            entry["body_error"] = f"{type(exc).__name__}: {exc}"
        else:
            entry["body"] = data[:65536].decode("utf-8", errors="replace")
            entry["body_truncated"] = len(data) > 65536
    sink.append(entry)


def transport_params() -> set[str]:
    global _TRANSPORT_PARAMS
    if _TRANSPORT_PARAMS is None:
        _TRANSPORT_PARAMS = set(
            inspect.signature(StreamableHttpTransport.__init__).parameters
        )
    return _TRANSPORT_PARAMS


def build_transport(url: str, headers: dict[str, str] | None):
    params = transport_params()
    kwargs: dict[str, Any] = {}
    if "headers" in params and headers:
        kwargs["headers"] = headers
    if "sse_read_timeout" in params:
        kwargs["sse_read_timeout"] = 20
    factory_name = next(
        (
            name
            for name in ("httpx_client_factory", "http_client_factory")
            if name in params
        ),
        None,
    )
    if factory_name:
        def factory(**kw):
            hooks = dict(kw.pop("event_hooks", None) or {})
            response_hooks = list(hooks.get("response") or [])
            response_hooks.append(on_response)
            hooks["response"] = response_hooks
            kw["event_hooks"] = hooks
            kw.setdefault("timeout", httpx.Timeout(20.0, read=20.0))
            return httpx.AsyncClient(**kw)

        kwargs[factory_name] = factory
    else:
        install_http_patch()
    return StreamableHttpTransport(url, **kwargs)


def dump_exception(exc: BaseException) -> dict:
    chain = []
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen and len(chain) < 8:
        seen.add(id(cur))
        item: dict[str, Any] = {
            "type": type(cur).__name__,
            "module": type(cur).__module__,
            "message": str(cur),
        }
        for attr in ("code", "status_code", "error"):
            if hasattr(cur, attr):
                item[attr] = dump_model(getattr(cur, attr))
        response = getattr(cur, "response", None)
        if response is not None and hasattr(response, "status_code"):
            body = None
            if getattr(response, "_content", None) is not None:
                try:
                    body = response.text[:65536]
                except Exception:
                    body = None
            item["response"] = {
                "status": response.status_code,
                "headers": dict(response.headers),
                "body": body,
            }
        chain.append(item)
        nxt = cur.__cause__ or cur.__context__
        cur = nxt if isinstance(nxt, BaseException) else None
    return {"chain": chain}


def result_is_error(result: Any) -> bool:
    for attr in ("is_error", "isError"):
        if getattr(result, attr, False):
            return True
    dumped = dump_model(result)
    if isinstance(dumped, dict) and (dumped.get("isError") or dumped.get("is_error")):
        return True
    return False


async def invoke_tool(client: Client, name: str, args: dict) -> Any:
    sig = inspect.signature(client.call_tool)
    kwargs: dict[str, Any] = {}
    if "raise_on_error" in sig.parameters:
        kwargs["raise_on_error"] = False
    if "arguments" in sig.parameters:
        kwargs["arguments"] = args
        return await client.call_tool(name, **kwargs)
    return await client.call_tool(name, args)


async def open_session(url: str, headers: dict[str, str] | None, sink: list, fn):
    token = _SINK.set(sink)
    try:
        transport = build_transport(url, headers)
        async with Client(transport) as client:
            return await fn(client)
    finally:
        _SINK.reset(token)


def auth_headers(token: str | None, trace_id: str | None = None) -> dict[str, str]:
    headers: dict[str, str] = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if trace_id:
        span_id = secrets.token_hex(8)
        headers["traceparent"] = f"00-{trace_id}-{span_id}-01"
        headers["X-Request-Id"] = trace_id
    return headers


def fetch_token(keycloak_url: str) -> str:
    data = urllib.parse.urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": "mcp-agent",
            "client_secret": "mcp-agent-secret",
        }
    ).encode()
    req = urllib.request.Request(
        f"{keycloak_url.rstrip('/')}/realms/mcp/protocol/openid-connect/token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode())
    token = body.get("access_token")
    if not token:
        raise RuntimeError("Keycloak token response missing access_token")
    return token


def http_json(url: str, timeout: float = 20) -> tuple[int, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(raw) if raw else None
            except json.JSONDecodeError:
                return resp.status, raw[:4000]
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed: Any = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            parsed = raw[:4000]
        return exc.code, parsed
    except Exception as exc:
        return 0, f"{type(exc).__name__}: {exc}"


def jaeger_services(jaeger_url: str) -> Any:
    status, body = http_json(f"{jaeger_url.rstrip('/')}/api/services")
    return {"http_status": status, "body": body}


def service_names(listing: Any) -> list[str]:
    body = listing.get("body") if isinstance(listing, dict) else None
    if isinstance(body, dict) and isinstance(body.get("data"), list):
        return [str(item) for item in body["data"]]
    return []


def traces_for_id(jaeger_url: str, trace_id: str) -> tuple[int, Any]:
    return http_json(f"{jaeger_url.rstrip('/')}/api/traces/{trace_id}")


def traces_in_window(
    jaeger_url: str, service: str, start_us: int, end_us: int
) -> tuple[int, Any]:
    query = urllib.parse.urlencode(
        {
            "service": service,
            "start": str(start_us),
            "end": str(end_us),
            "limit": "30",
        }
    )
    return http_json(f"{jaeger_url.rstrip('/')}/api/traces?{query}")


def extract_traces(payload: Any) -> list[dict]:
    if isinstance(payload, dict):
        data = payload.get("data")
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
    return []


def relevant_services(names: list[str], gateway: str) -> list[str]:
    needle = "kong" if gateway == "kong" else "apisix"
    matched = [name for name in names if needle in name.lower()]
    return matched or names


async def collect_spans(
    jaeger_url: str,
    gateway: str,
    trace_id: str,
    started: datetime,
) -> dict[str, Any]:
    # Collector batch timeout is 1s; APISIX batch_timeout is 1s.
    await asyncio.sleep(3)
    listing = jaeger_services(jaeger_url)
    status, by_id = traces_for_id(jaeger_url, trace_id)
    traces = extract_traces(by_id)
    window_queries = []
    if not traces:
        await asyncio.sleep(2)
        status, by_id = traces_for_id(jaeger_url, trace_id)
        traces = extract_traces(by_id)
    if not traces:
        end_us = int(datetime.now(timezone.utc).timestamp() * 1_000_000)
        start_us = int(started.timestamp() * 1_000_000) - 1_000_000
        for service in relevant_services(service_names(listing), gateway):
            wstatus, body = traces_in_window(jaeger_url, service, start_us, end_us)
            found = extract_traces(body)
            window_queries.append(
                {
                    "service": service,
                    "http_status": wstatus,
                    "trace_count": len(found),
                }
            )
            traces.extend(found)
    selection = None
    if status == 404 and traces:
        denied = [trace for trace in traces if trace_has_status(trace, deny_2xx=True)]
        if denied and len(denied) < len(traces):
            selection = (
                f"Client trace id was not in Jaeger (lookup {status}). "
                f"The time window returned {len(traces)} traces. "
                f"Kept {len(denied)} whose http.status_code was not 200 or 202. "
                "The others are earlier calls still in the window, not this denial."
            )
            traces = denied
    return {
        "trace_id_sent": trace_id,
        "lookup_status": status,
        "jaeger_services": listing,
        "window_queries": window_queries,
        "selection": selection,
        "trace_count": len(traces),
        "traces": traces,
    }


def trace_has_status(trace: dict, deny_2xx: bool) -> bool:
    for span in trace.get("spans") or []:
        for tag in span.get("tags") or []:
            if not isinstance(tag, dict) or tag.get("key") != "http.status_code":
                continue
            value = tag.get("value")
            if deny_2xx and str(value) not in {"200", "202", ""}:
                return True
    return False


def shape_of(value: Any) -> Any:
    if isinstance(value, str):
        stripped = value.strip()
        if stripped[:1] in "{[":
            try:
                return shape_of(json.loads(stripped))
            except Exception:
                return {"type": "string"}
        return {"type": "string"}
    if isinstance(value, dict):
        return {
            "type": "object",
            "keys": {key: shape_of(item) for key, item in sorted(value.items())},
        }
    if isinstance(value, list):
        if not value:
            return {"type": "array", "items": None}
        return {"type": "array", "items": shape_of(value[0])}
    if value is None:
        return {"type": "null"}
    return {"type": type(value).__name__}


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, default=str)


def canonicalize_body(body: str | None) -> Any:
    if body is None:
        return None
    text = body.strip()
    if not text:
        return ""
    try:
        return json.loads(text)
    except Exception:
        return text


def exchange_is_rate_limit(exchange: dict) -> bool:
    status = exchange.get("status")
    blob = json.dumps(
        {
            "body": exchange.get("body"),
            "headers": exchange.get("response_headers"),
        },
        default=str,
    ).lower()
    if status == 429:
        return True
    if "rate limit" in blob or "limit-count" in blob or "api rate limit" in blob:
        return True
    if status == 503 and "limit" in blob:
        return True
    return False


def denial_fingerprint(record: dict) -> dict:
    exchanges = record.get("http_exchanges") or []
    return {
        "statuses": [item.get("status") for item in exchanges],
        "bodies": [canonicalize_body(item.get("body")) for item in exchanges],
        "exception_types": [
            item.get("type")
            for item in (record.get("exception") or {}).get("chain") or []
        ],
        "tool_is_error": record.get("tool_is_error"),
        "tool_shape": record.get("tool_shape"),
    }


def preview_body(record: dict, limit: int = 700) -> str:
    parts = []
    tool_result = record.get("tool_result")
    if isinstance(tool_result, str) and tool_result.strip():
        parts.append(tool_result)
    elif tool_result not in (None, "", {}):
        parts.append(json.dumps(tool_result, default=str))
    for item in record.get("http_exchanges") or []:
        body = item.get("body")
        if body:
            parts.append(f"HTTP {item.get('status')}: {body}")
    if record.get("exception"):
        chain = record["exception"].get("chain") or []
        if chain:
            parts.append(f"{chain[0].get('type')}: {chain[0].get('message')}")
    text = " | ".join(parts) if parts else "(no body captured)"
    text = redact_str(text).replace("\n", " ")
    return text[:limit]


def span_views(payload: dict | None) -> list[dict]:
    views = []
    for trace in (payload or {}).get("traces") or []:
        processes = trace.get("processes") or {}
        for span in trace.get("spans") or []:
            proc = processes.get(span.get("processID")) or span.get("process") or {}
            tags = {}
            for tag in span.get("tags") or []:
                if isinstance(tag, dict) and "key" in tag:
                    tags[str(tag["key"])] = tag.get("value")
            proc_tags = {}
            for tag in proc.get("tags") or []:
                if isinstance(tag, dict) and "key" in tag:
                    proc_tags[str(tag["key"])] = tag.get("value")
            views.append(
                {
                    "service": proc.get("serviceName"),
                    "operation": span.get("operationName"),
                    "tags": tags,
                    "process_tags": proc_tags,
                }
            )
    views.sort(key=lambda item: canonical(item))
    return views


def comparable_span(view: dict) -> dict:
    def keep(tags: dict) -> dict:
        return {
            key: value
            for key, value in sorted(tags.items())
            if not SKIP_SPAN_VALUE.search(key)
        }

    return {
        "service": view.get("service"),
        "operation": view.get("operation"),
        "tag_keys": sorted((view.get("tags") or {}).keys()),
        "tags": keep(view.get("tags") or {}),
        "process_tag_keys": sorted((view.get("process_tags") or {}).keys()),
        "process_tags": keep(view.get("process_tags") or {}),
    }


def diff_spans(left: list[dict], right: list[dict]) -> dict:
    left_c = [comparable_span(item) for item in left]
    right_c = [comparable_span(item) for item in right]
    if canonical(left_c) == canonical(right_c):
        return {"equal": True, "notes": []}
    notes = []
    if len(left_c) != len(right_c):
        notes.append(f"span count {len(left_c)} vs {len(right_c)}")
    left_keys = sorted({key for item in left_c for key in item["tag_keys"]})
    right_keys = sorted({key for item in right_c for key in item["tag_keys"]})
    only_left = sorted(set(left_keys) - set(right_keys))
    only_right = sorted(set(right_keys) - set(left_keys))
    if only_left:
        notes.append("tag keys only on kong: " + ", ".join(only_left[:30]))
    if only_right:
        notes.append("tag keys only on apisix: " + ", ".join(only_right[:30]))
    left_services = sorted({str(item.get("service")) for item in left_c})
    right_services = sorted({str(item.get("service")) for item in right_c})
    if left_services != right_services:
        notes.append(f"service names {left_services} vs {right_services}")
    left_ops = sorted({str(item.get("operation")) for item in left_c})
    right_ops = sorted({str(item.get("operation")) for item in right_c})
    if left_ops != right_ops:
        notes.append(f"span names {left_ops} vs {right_ops}")
    return {
        "equal": False,
        "notes": notes,
        "kong": left_c,
        "apisix": right_c,
    }


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("._")
    return cleaned or "tool"


async def run_call(url: str, headers: dict[str, str] | None, fn, timeout: float = 30):
    sink: list = []

    async def wrapped(client):
        return await fn(client)

    try:
        result = await asyncio.wait_for(
            open_session(url, headers, sink, wrapped),
            timeout=timeout,
        )
        return {"ok": True, "result": result, "http_exchanges": list(sink), "exception": None}
    except Exception as exc:
        return {
            "ok": False,
            "result": None,
            "http_exchanges": list(sink),
            "exception": dump_exception(exc),
        }


def parse_host_versions(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    sections: dict[str, list[str]] = {}
    current = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("=== ") and line.endswith(" ==="):
            current = line[4:-4].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return {key: "\n".join(value).strip() for key, value in sections.items()}


def tidy_version(command: str) -> str:
    lines = [line.strip() for line in command.splitlines() if line.strip()]
    for line in reversed(lines):
        if re.fullmatch(r"\d+\.\d+\.\d+", line):
            return line
    return command


def observed_version(command_output: str, image_line: str) -> dict[str, Any]:
    command = (command_output or "").strip()
    image = (image_line or "").strip()
    failed = (not command) or command.lower().startswith(
        ("error", "oci", "cannot", "permission")
    ) or "not found" in command.lower() or "No such" in command
    if command and not failed:
        return {
            "gateway_version": tidy_version(command),
            "gateway_version_source": "version command inside the running container",
            "gateway_version_command_output": command,
            "gateway_image": image or None,
        }
    if image:
        return {
            "gateway_version": image,
            "gateway_version_source": "container image reference; version command failed or was empty",
            "gateway_version_command_output": command or None,
            "gateway_image": image,
        }
    return {
        "gateway_version": None,
        "gateway_version_source": "unavailable",
        "gateway_version_command_output": command or None,
        "gateway_image": None,
    }


async def run_gateway(
    gateway: str,
    mcp_url: str,
    rate_url: str,
    out_dir: Path,
    keycloak_url: str,
    jaeger_url: str,
    version_info: dict[str, Any],
    run_timestamp: str,
    client_meta: dict[str, Any],
) -> dict[str, Any]:
    incomplete: list[dict[str, str]] = []
    gdir = out_dir / gateway
    summary: dict[str, Any] = {
        "gateway": gateway,
        "tool_names": [],
        "schemas": {},
        "success": {},
        "denials": {},
        "spans": {},
        "incomplete": incomplete,
        "version": version_info,
    }
    eprint(f"[{gateway}] start {mcp_url}")
    token = None
    try:
        token = fetch_token(keycloak_url)
    except Exception as exc:
        incomplete.append(
            {
                "step": "keycloak token",
                "reason": f"{type(exc).__name__}: {exc}",
            }
        )
        eprint(f"[{gateway}] token failed: {exc}")

    tools: list = []
    if token:
        listed = await run_call(
            mcp_url,
            auth_headers(token),
            lambda client: client.list_tools(),
        )
        if listed["ok"]:
            tools = as_tool_list(listed["result"])
        else:
            incomplete.append(
                {
                    "step": "tools/list",
                    "reason": json.dumps(listed["exception"], default=str)[:1500],
                }
            )
        names = [tool_name(tool) for tool in tools]
        dumped_tools = [dump_model(tool) for tool in tools]
        write_json(
            gdir / "tools-list.json",
            artifact(
                gateway,
                mcp_url=mcp_url,
                tool_count=len(dumped_tools),
                tools=dumped_tools,
                http_exchanges=listed["http_exchanges"],
                exception=listed["exception"],
            ),
        )
        summary["tool_names"] = names
        summary["schemas"] = {tool_name(tool): tool_schema(tool) for tool in tools}
        eprint(f"[{gateway}] tools/list -> {names}")

        for tool in tools:
            name = tool_name(tool)
            schema = tool_schema(tool)
            args = success_arguments(name, schema)
            called = await run_call(
                mcp_url,
                auth_headers(token),
                lambda client, n=name, a=args: invoke_tool(client, n, a),
            )
            dumped = dump_model(called["result"]) if called["result"] is not None else None
            is_error = result_is_error(called["result"]) if called["result"] is not None else True
            ok = called["ok"] and not is_error
            if not ok:
                incomplete.append(
                    {
                        "step": f"tools/call {name}",
                        "reason": "call did not return a successful tool result",
                    }
                )
            write_json(
                gdir / "tools-call" / f"{safe_name(name)}.json",
                artifact(
                    gateway,
                    tool=name,
                    arguments=args,
                    ok=ok,
                    tool_is_error=is_error if called["result"] is not None else None,
                    result=dumped,
                    http_exchanges=called["http_exchanges"],
                    exception=called["exception"],
                ),
            )
            summary["success"][name] = {
                "ok": ok,
                "shape": shape_of(dumped) if dumped is not None else None,
                "exception_types": [
                    item.get("type")
                    for item in (called["exception"] or {}).get("chain") or []
                ],
            }
            eprint(f"[{gateway}] tools/call {name} ok={ok}")
    else:
        write_json(
            gdir / "tools-list.json",
            artifact(
                gateway,
                mcp_url=mcp_url,
                tools=None,
                note="tools/list was not issued because the Keycloak token was not obtained",
            ),
        )

    # Unauthenticated denial on the governed /mcp route.
    started = datetime.now(timezone.utc)
    trace_id = secrets.token_hex(16)
    unauth = await run_call(
        mcp_url,
        auth_headers(None, trace_id),
        lambda client: client.list_tools(),
        timeout=20,
    )
    spans_unauth = await collect_spans(jaeger_url, gateway, trace_id, started)
    unauth_record = {
        "kind": "unauthenticated",
        "mcp_url": mcp_url,
        "http_exchanges": unauth["http_exchanges"],
        "exception": unauth["exception"],
        "tool_is_error": None,
        "tool_result": dump_model(unauth["result"]) if unauth["result"] is not None else None,
        "tool_shape": shape_of(dump_model(unauth["result"]))
        if unauth["result"] is not None
        else None,
    }
    write_json(gdir / "denials" / "unauthenticated.json", artifact(gateway, **unauth_record))
    write_json(
        gdir / "spans" / "unauthenticated.json",
        artifact(gateway, call="unauthenticated tools/list", **spans_unauth),
    )
    summary["denials"]["unauthenticated"] = unauth_record
    summary["spans"]["unauthenticated"] = spans_unauth
    eprint(
        f"[{gateway}] unauthenticated statuses="
        f"{[item.get('status') for item in unauth['http_exchanges']]} "
        f"spans={spans_unauth['trace_count']}"
    )

    # Query validator rejection: DDL never reaches the database.
    if token:
        started = datetime.now(timezone.utc)
        trace_id = secrets.token_hex(16)
        rejected_args = {"sql": REJECTED_SQL, "params": []}

        async def reject(client):
            return await invoke_tool(client, "run_query", rejected_args)

        rejected = await run_call(
            mcp_url,
            auth_headers(token, trace_id),
            reject,
            timeout=30,
        )
        spans_rejected = await collect_spans(jaeger_url, gateway, trace_id, started)
        dumped = dump_model(rejected["result"]) if rejected["result"] is not None else None
        rejected_record = {
            "kind": "query-validator",
            "mcp_url": mcp_url,
            "tool": "run_query",
            "arguments": rejected_args,
            "http_exchanges": rejected["http_exchanges"],
            "exception": rejected["exception"],
            "tool_is_error": result_is_error(rejected["result"])
            if rejected["result"] is not None
            else None,
            "tool_result": dumped,
            "tool_shape": shape_of(dumped) if dumped is not None else None,
        }
        write_json(
            gdir / "denials" / "query-validator.json",
            artifact(gateway, **rejected_record),
        )
        write_json(
            gdir / "spans" / "query-validator.json",
            artifact(gateway, call="run_query DROP TABLE orders", **spans_rejected),
        )
        summary["denials"]["query-validator"] = rejected_record
        summary["spans"]["query-validator"] = spans_rejected
        eprint(
            f"[{gateway}] validator statuses="
            f"{[item.get('status') for item in rejected['http_exchanges']]} "
            f"spans={spans_rejected['trace_count']}"
        )
    else:
        incomplete.append(
            {
                "step": "query-validator denial",
                "reason": "skipped because the Keycloak token was not obtained",
            }
        )

    # Traced successful call, isolated from the bulk tools/call session.
    if token:
        started = datetime.now(timezone.utc)
        trace_id = secrets.token_hex(16)

        async def one_success(client):
            return await invoke_tool(client, "get_orders_rows", {"limit": 3})

        succeeded = await run_call(
            mcp_url,
            auth_headers(token, trace_id),
            one_success,
            timeout=30,
        )
        spans_ok = await collect_spans(jaeger_url, gateway, trace_id, started)
        dumped = dump_model(succeeded["result"]) if succeeded["result"] is not None else None
        write_json(
            gdir / "spans" / "success.json",
            artifact(
                gateway,
                call="tools/call get_orders_rows",
                arguments={"limit": 3},
                client_ok=succeeded["ok"]
                and not (result_is_error(succeeded["result"]) if succeeded["result"] is not None else True),
                result=dumped,
                http_exchanges=succeeded["http_exchanges"],
                exception=succeeded["exception"],
                **spans_ok,
            ),
        )
        summary["spans"]["success"] = spans_ok
        if spans_ok["trace_count"] == 0:
            incomplete.append(
                {
                    "step": "spans for successful get_orders_rows",
                    "reason": "Jaeger returned no trace for the id sent in traceparent/X-Request-Id and none in the time window",
                }
            )
        eprint(f"[{gateway}] success spans={spans_ok['trace_count']}")
    else:
        incomplete.append(
            {
                "step": "spans for successful call",
                "reason": "skipped because the Keycloak token was not obtained",
            }
        )

    rate_record = await capture_rate_limit(gateway, rate_url, token, incomplete)
    write_json(gdir / "denials" / "rate-limited.json", artifact(gateway, **rate_record))
    summary["denials"]["rate-limited"] = rate_record

    manifest = artifact(
        gateway,
        client="fastmcp.Client / StreamableHttpTransport",
        client_version=client_meta.get("client_version"),
        fastmcp_version=client_meta.get("fastmcp_version"),
        mcp_sdk_version=client_meta.get("mcp_sdk_version"),
        httpx_version=client_meta.get("httpx_version"),
        fastmcp_pin=PINNED_FASTMCP,
        transport_parameters=sorted(transport_params()),
        **version_info,
        run_timestamp=run_timestamp,
        captured_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        mcp_url=mcp_url,
        rate_limit_url=rate_url,
        rate_limit_note=(
            "The published /mcp and /db routes remain at 1000000 per minute. "
            "The rate-limit denial was requested on /conformance-rl, which uses "
            "the same rate-limit plugin with the ceiling set to 1 and rewrites "
            "the upstream URI to /mcp. This does not change the measurement path."
        ),
        translation=(
            "FastMCP translated OpenAPI to MCP. This gateway proxied the stream. "
            "It did not translate the specification."
        ),
        incomplete=incomplete,
    )
    write_json(gdir / "manifest.json", manifest)
    summary["incomplete"] = incomplete
    return summary


async def capture_rate_limit(
    gateway: str,
    rate_url: str,
    token: str | None,
    incomplete: list[dict[str, str]],
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "kind": "rate-limited",
        "mcp_url": rate_url,
        "observed": False,
        "attempts": [],
        "http_exchanges": [],
        "exception": None,
        "tool_is_error": None,
        "tool_result": None,
        "tool_shape": None,
        "note": (
            "Probe route /conformance-rl uses the gateway rate-limit plugin with "
            "a ceiling of 1. The published /mcp route was not lowered."
        ),
    }
    if not token:
        incomplete.append(
            {
                "step": "rate-limited call",
                "reason": "skipped because the Keycloak token was not obtained",
            }
        )
        record["reason"] = "no token"
        return record

    for attempt in range(1, 17):
        called = await run_call(
            rate_url,
            auth_headers(token),
            lambda client: client.list_tools(),
            timeout=20,
        )
        statuses = [item.get("status") for item in called["http_exchanges"]]
        hit = [item for item in called["http_exchanges"] if exchange_is_rate_limit(item)]
        record["attempts"].append(
            {
                "attempt": attempt,
                "statuses": statuses,
                "exception_type": (
                    (called["exception"] or {}).get("chain") or [{}]
                )[0].get("type"),
            }
        )
        eprint(f"[{gateway}] rate-limit attempt {attempt} statuses={statuses}")
        if hit:
            record["observed"] = True
            record["http_exchanges"] = called["http_exchanges"]
            record["exception"] = called["exception"]
            record["tool_result"] = (
                dump_model(called["result"]) if called["result"] is not None else None
            )
            record["limiting_exchange"] = hit[0]
            return record
    record["reason"] = (
        "MCP client did not receive a rate-limit response in 16 attempts. "
        "Kong's local rate-limit counter is per worker; APISIX limit-count uses "
        "a shared counter. No denial body was invented."
    )
    incomplete.append({"step": "rate-limited call", "reason": record["reason"]})
    return record


def verdict_pair(left_ok: bool, equal: bool, observed: bool) -> str:
    if not observed:
        return "not observed"
    return "agreed" if left_ok and equal else "not agreed"


def render_comparison(
    path: Path,
    kong: dict | None,
    apisix: dict | None,
    run_timestamp: str,
    client_meta: dict[str, Any],
    fatal: str | None,
) -> None:
    kong = kong or {"incomplete": [{"step": "kong", "reason": "not run"}], "denials": {}, "spans": {}, "success": {}, "schemas": {}, "tool_names": []}
    apisix = apisix or {"incomplete": [{"step": "apisix", "reason": "not run"}], "denials": {}, "spans": {}, "success": {}, "schemas": {}, "tool_names": []}

    def names(side: dict) -> list[str]:
        return list(side.get("tool_names") or [])

    kong_names = names(kong)
    apisix_names = names(apisix)
    names_observed = bool(kong_names) and bool(apisix_names)
    names_equal = names_observed and set(kong_names) == set(apisix_names)

    schema_notes = []
    schemas_equal = names_equal
    if names_equal:
        for name in sorted(set(kong_names)):
            if canonical(kong["schemas"].get(name)) != canonical(apisix["schemas"].get(name)):
                schemas_equal = False
                schema_notes.append(name)
    elif names_observed:
        schemas_equal = False
        schema_notes.append("tool name sets differ, so schemas were not treated as the same manifest")
    schemas_observed = names_observed

    success_notes = []
    success_observed = bool(kong.get("success")) and bool(apisix.get("success"))
    success_equal = success_observed
    if success_observed:
        keys = sorted(set(kong["success"]) | set(apisix["success"]))
        for name in keys:
            left = kong["success"].get(name)
            right = apisix["success"].get(name)
            if not left or not right or not left.get("ok") or not right.get("ok"):
                success_equal = False
                success_notes.append(
                    f"{name}: kong ok={None if not left else left.get('ok')} "
                    f"apisix ok={None if not right else right.get('ok')}"
                )
                continue
            if canonical(left.get("shape")) != canonical(right.get("shape")):
                success_equal = False
                success_notes.append(f"{name}: response shape differs")
    success_verdict = verdict_pair(True, success_equal, success_observed)

    denial_rows = []
    for kind in ("unauthenticated", "rate-limited", "query-validator"):
        left = (kong.get("denials") or {}).get(kind)
        right = (apisix.get("denials") or {}).get(kind)
        observed = bool(left) and bool(right)
        if kind == "rate-limited":
            observed = observed and bool(left.get("observed")) and bool(right.get("observed"))
        equal = False
        if observed:
            equal = canonical(denial_fingerprint(left)) == canonical(denial_fingerprint(right))
        denial_rows.append(
            {
                "kind": kind,
                "verdict": verdict_pair(True, equal, observed),
                "kong": preview_body(left) if left else "(missing)",
                "apisix": preview_body(right) if right else "(missing)",
            }
        )

    def span_payload(side: dict, key: str) -> dict | None:
        return (side.get("spans") or {}).get(key)

    span_rows = []
    for key, label in (
        ("success", "Span attributes, successful get_orders_rows"),
        ("unauthenticated", "Span attributes, unauthenticated denial"),
        ("query-validator", "Span attributes, query-validator denial"),
    ):
        left = span_payload(kong, key)
        right = span_payload(apisix, key)
        left_views = span_views(left)
        right_views = span_views(right)
        observed = left is not None and right is not None and (left_views or right_views)
        both_empty = left is not None and right is not None and not left_views and not right_views
        if both_empty:
            verdict = "not observed"
            notes = ["Jaeger returned no spans for this call on either gateway"]
        elif not left_views or not right_views:
            verdict = "not agreed" if (left_views or right_views) else "not observed"
            notes = [
                f"span count kong={len(left_views)} apisix={len(right_views)}"
            ]
            if verdict == "not agreed":
                diff = diff_spans(left_views, right_views)
                notes.extend(diff.get("notes") or [])
        else:
            diff = diff_spans(left_views, right_views)
            verdict = "agreed" if diff["equal"] else "not agreed"
            notes = diff.get("notes") or []
        span_rows.append(
            {
                "label": label,
                "key": key,
                "verdict": verdict,
                "notes": notes,
                "observed": observed and not both_empty,
            }
        )

    def line_for(label: str, verdict: str) -> str:
        return f"| {label} | {verdict} |"

    manifest_agreed = names_equal and schemas_equal and names_observed and schemas_observed
    denial_disagreement = any(row["verdict"] == "not agreed" for row in denial_rows)
    span_disagreement = any(row["verdict"] == "not agreed" for row in span_rows)
    required_span_keys = {"success", "unauthenticated"}
    required_spans = [row for row in span_rows if row["key"] in required_span_keys]
    # A denied-call sample that actually produced spans is the one the claim uses
    # when the unauthenticated call produced none.
    denied_for_claim = next(
        (row for row in span_rows if row["key"] == "unauthenticated" and row["observed"]),
        None,
    )
    if denied_for_claim is None:
        denied_for_claim = next(
            (row for row in span_rows if row["key"] == "query-validator" and row["observed"]),
            None,
        )
    if denied_for_claim is None:
        denied_for_claim = next(row for row in span_rows if row["key"] == "unauthenticated")

    success_span = next(row for row in span_rows if row["key"] == "success")
    section_11_supported = (
        success_span["verdict"] == "agreed" and denied_for_claim["verdict"] == "agreed"
    )
    errors_and_telemetry_differ = denial_disagreement or span_disagreement
    tool_surface_supported = manifest_agreed
    audit_supported = (
        all(row["verdict"] == "agreed" for row in denial_rows)
        and success_span["verdict"] == "agreed"
        and denied_for_claim["verdict"] == "agreed"
    )

    if fatal:
        claim_11 = (
            "§1.1 is not supported by this run. The capture did not finish, so "
            "there is no observed audit record to compare."
        )
        claim_41 = (
            "§4.1 is not supported by this run. The tool surface and the audit "
            "behaviour were not both observed."
        )
        narrow = ""
    elif manifest_agreed and errors_and_telemetry_differ:
        claim_11 = (
            "§1.1 claims an identical OpenTelemetry audit record on any gateway. "
            "The evidence does not support that claim. The span attributes captured "
            "for the two paths are not the same."
            if span_disagreement or success_span["verdict"] != "agreed" or denied_for_claim["verdict"] != "agreed"
            else "§1.1 claims an identical OpenTelemetry audit record on any gateway. "
            "The spans that were captured matched. See the span rows for any call "
            "whose spans were not observed."
        )
        if not section_11_supported:
            claim_11 = (
                "§1.1 claims an identical OpenTelemetry audit record on any gateway. "
                "The evidence does not support that claim."
            )
            if span_disagreement or denied_for_claim["verdict"] == "not agreed" or success_span["verdict"] == "not agreed":
                claim_11 += " The captured span attributes differ across the two paths."
            else:
                claim_11 += " At least one required span capture was not observed, so the claim is not shown."
        claim_41 = (
            "§4.1 claims substitutability: an identical tool surface and identical "
            "audit behaviour. The evidence supports an identical tool manifest "
            "(tool names and input schemas). It does not support identical audit "
            "behaviour."
        )
        if denial_disagreement and span_disagreement:
            narrow = (
                "The supported claim narrows to an identical manifest, with differing "
                "error and telemetry behaviour."
            )
        elif denial_disagreement:
            narrow = (
                "The supported claim narrows to an identical manifest, with differing "
                "error behaviour."
            )
        elif span_disagreement:
            narrow = (
                "The supported claim narrows to an identical manifest, with differing "
                "telemetry behaviour."
            )
        else:
            narrow = ""
    elif manifest_agreed and section_11_supported and audit_supported:
        claim_11 = (
            "§1.1 claims an identical OpenTelemetry audit record on any gateway. "
            "The captured success and denial spans agreed, including the attribute "
            "sets compared here."
        )
        claim_41 = (
            "§4.1 claims substitutability: an identical tool surface and identical "
            "audit behaviour. The evidence supports both for the observables in "
            "this run."
        )
        narrow = ""
    else:
        claim_11 = (
            "§1.1 claims an identical OpenTelemetry audit record on any gateway. "
            "The evidence does not support that claim."
        )
        if tool_surface_supported:
            claim_41 = (
                "§4.1 claims substitutability: an identical tool surface and "
                "identical audit behaviour. Tool names and input schemas agreed. "
                "Identical audit behaviour is not supported."
            )
        else:
            claim_41 = (
                "§4.1 claims substitutability: an identical tool surface and "
                "identical audit behaviour. The evidence does not support an "
                "identical tool surface, and it does not support identical audit "
                "behaviour."
            )
        narrow = ""
        if manifest_agreed and (denial_disagreement or span_disagreement):
            narrow = (
                "The supported claim narrows to an identical manifest, with differing "
                "error and telemetry behaviour."
            )

    kong_ver = (kong.get("version") or {}).get("gateway_version")
    apisix_ver = (apisix.get("version") or {}).get("gateway_version")
    lines = [
        "# MCP conformance comparison",
        "",
        CAPTION,
        "",
        "FastMCP performed the OpenAPI-to-MCP translation. Kong Gateway OSS and "
        "Apache APISIX only proxied the MCP streamable HTTP endpoint FastMCP serves. "
        "No Kong AI Gateway MCP proxy was configured. APISIX did not translate the "
        "OpenAPI document.",
        "",
        f"- Run timestamp: `{run_timestamp}`",
        f"- MCP client: `fastmcp.Client` / `StreamableHttpTransport`",
        f"- Client version: `{client_meta.get('client_version')}`",
        f"- FastMCP version: `{client_meta.get('fastmcp_version')}`",
        f"- MCP SDK version: `{client_meta.get('mcp_sdk_version')}`",
        f"- httpx version: `{client_meta.get('httpx_version')}`",
        f"- Kong version: `{kong_ver}`",
        f"- APISIX version: `{apisix_ver}`",
        "",
        "Artifacts: `results/conformance/kong/` and `results/conformance/apisix/`. "
        "Each directory has `manifest.json` (client version, FastMCP version, "
        "gateway version, run timestamp), `tools-list.json`, `tools-call/`, "
        "`denials/`, and `spans/`.",
        "",
        "## Per-observable verdict",
        "",
        "| Observable | Verdict |",
        "|---|---|",
        line_for("Tool names", "agreed" if names_equal else ("not observed" if not names_observed else "not agreed")),
        line_for("Input schemas", "agreed" if schemas_equal else ("not observed" if not schemas_observed else "not agreed")),
        line_for("Success response shape", success_verdict),
    ]
    for row in denial_rows:
        lines.append(line_for(f"Denial shape: {row['kind']}", row["verdict"]))
    for row in span_rows:
        lines.append(line_for(row["label"], row["verdict"]))
    lines += [
        "",
        "## Tool names",
        "",
        f"Kong ({len(kong_names)}): {', '.join(kong_names) or '(none)'}",
        "",
        f"APISIX ({len(apisix_names)}): {', '.join(apisix_names) or '(none)'}",
        "",
        "Verdict: **"
        + ("agreed" if names_equal else ("not observed" if not names_observed else "not agreed"))
        + "**.",
        "",
        "## Input schemas",
        "",
    ]
    if schema_notes:
        lines.append("Differences: " + "; ".join(schema_notes) + ".")
    elif schemas_equal:
        lines.append("Input schemas matched for every tool name, compared as canonical JSON.")
    else:
        lines.append("Input schemas were not compared because the tool lists were not both captured.")
    lines += ["", "## Success response shape", ""]
    if success_notes:
        lines.extend(f"- {note}" for note in success_notes)
    elif success_equal:
        lines.append(
            "For every tool, both paths returned a successful tool result whose "
            "JSON shape (keys and value types, not row values) matched."
        )
    else:
        lines.append("A success shape was not captured on both paths.")
    lines += ["", "## Denial shapes", ""]
    lines.append(
        "These are the errors the MCP client received, including the HTTP body "
        "when the gateway rejected the call before FastMCP, and the tool result "
        "when FastMCP returned one. The published `/mcp` ceiling stays at "
        "1,000,000/min. The rate-limit sample is the `/conformance-rl` probe "
        "(same plugin, ceiling 1, upstream URI rewritten to `/mcp`)."
    )
    lines.append("")
    for row in denial_rows:
        lines += [
            f"### {row['kind']}",
            "",
            f"Verdict: **{row['verdict']}**.",
            "",
            f"- Kong: {row['kong']}",
            f"- APISIX: {row['apisix']}",
            "",
        ]
    lines += ["## Span attributes", ""]
    lines.append(
        "Spans are the Jaeger traces for that call. Comparison ignores trace ids, "
        "span ids, and timestamps, and compares service name, span name, attribute "
        "keys, and the remaining attribute values. A difference in `service.name` "
        "(`kong-bench` versus `apisix-bench`) is a real difference in the audit record."
    )
    lines.append("")
    for row in span_rows:
        lines.append(f"### {row['label']}")
        lines.append("")
        lines.append(f"Verdict: **{row['verdict']}**.")
        if row["notes"]:
            for note in row["notes"]:
                lines.append(f"- {note}")
        else:
            lines.append("- No attribute differences in the compared set.")
        lines.append("")
    lines += [
        f"The denied-call sample used for the §1.1 judgement is **{denied_for_claim['label']}** "
        f"(verdict: {denied_for_claim['verdict']}).",
        "",
        "## Claims",
        "",
        "### §1.1",
        "",
        claim_11,
        "",
        "### §4.1",
        "",
        claim_41,
        "",
    ]
    if narrow:
        lines += [narrow, ""]
    lines += ["## Incomplete", ""]
    incompletes = []
    if fatal:
        incompletes.append(f"run: {fatal}")
    for side, label in ((kong, "kong"), (apisix, "apisix")):
        for item in side.get("incomplete") or []:
            incompletes.append(f"{label} / {item.get('step')}: {item.get('reason')}")
    if not incompletes:
        lines.append("None. Each required capture wrote an artifact.")
    else:
        for item in incompletes:
            lines.append(f"- {item}")
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


async def amain() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=os.environ.get("OUT_DIR", "/results/conformance"))
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    run_timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    versions = parse_host_versions(out / "host-versions.txt")
    client_meta = {
        "client_version": package_version("fastmcp"),
        "fastmcp_version": package_version("fastmcp"),
        "mcp_sdk_version": package_version("mcp"),
        "httpx_version": package_version("httpx"),
    }
    eprint(
        "client fastmcp="
        f"{client_meta['fastmcp_version']} mcp={client_meta['mcp_sdk_version']} "
        f"transport_params={sorted(transport_params())}"
    )
    if client_meta["fastmcp_version"] != PINNED_FASTMCP:
        eprint(
            f"WARNING: observed fastmcp {client_meta['fastmcp_version']}, "
            f"pin is {PINNED_FASTMCP}"
        )
    keycloak = os.environ.get("KEYCLOAK_URL", "http://keycloak:8080")
    jaeger = os.environ.get("JAEGER_URL", "http://jaeger:16686")
    fatal = None
    kong = apisix = None
    try:
        kong = await run_gateway(
            "kong",
            os.environ.get("KONG_MCP_URL", "http://kong:8000/mcp"),
            os.environ.get("KONG_RL_URL", "http://kong:8000/conformance-rl"),
            out,
            keycloak,
            jaeger,
            observed_version(versions.get("kong version", ""), versions.get("kong image", "")),
            run_timestamp,
            client_meta,
        )
        apisix = await run_gateway(
            "apisix",
            os.environ.get("APISIX_MCP_URL", "http://apisix:9080/mcp"),
            os.environ.get("APISIX_RL_URL", "http://apisix:9080/conformance-rl"),
            out,
            keycloak,
            jaeger,
            observed_version(
                versions.get("apisix version", ""), versions.get("apisix image", "")
            ),
            run_timestamp,
            client_meta,
        )
    except Exception as exc:
        fatal = f"{type(exc).__name__}: {exc}"
        eprint(fatal)
        traceback.print_exc()
    render_comparison(out / "comparison.md", kong, apisix, run_timestamp, client_meta, fatal)
    eprint(f"wrote {out / 'comparison.md'}")
    return 0


def main() -> None:
    raise SystemExit(asyncio.run(amain()))


if __name__ == "__main__":
    main()
