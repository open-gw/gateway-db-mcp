# MCP conformance comparison

FastMCP 2.14.7 ingests the generated OpenAPI specification and exposes the operations as MCP tools. No vendor MCP proxy is exercised. Kong's MCP proxy requires its commercial AI Gateway tier and is not used. APISIX has no OpenAPI-to-MCP translation. The gateway only proxies the MCP stream to that FastMCP server.

FastMCP performed the OpenAPI-to-MCP translation. Kong Gateway OSS and Apache APISIX only proxied the MCP streamable HTTP endpoint FastMCP serves. No Kong AI Gateway MCP proxy was configured. APISIX did not translate the OpenAPI document.

- Run timestamp: `2026-12-13T07:48:30Z`
- MCP client: `fastmcp.Client` / `StreamableHttpTransport`
- Client version: `2.14.7`
- FastMCP version: `2.14.7`
- MCP SDK version: `1.30.0`
- httpx version: `0.28.1`
- Kong version: `3.9.3` (`kong version`; image `kong:3.9`)
- APISIX version: `3.13.0` (`apisix version`; image `apache/apisix:3.13.0-debian`)

Artifacts: `results/conformance/kong/` and `results/conformance/apisix/`. Each directory has `manifest.json` (client version, FastMCP version, gateway version, run timestamp), `tools-list.json`, `tools-call/`, `denials/`, and `spans/`.

## Per-observable verdict

| Observable | Verdict |
|---|---|
| Tool names | agreed |
| Input schemas | agreed |
| Success response shape | agreed |
| Denial shape: unauthenticated | not agreed |
| Denial shape: rate-limited | not agreed |
| Denial shape: query-validator | agreed |
| Span attributes, successful get_orders_rows | not agreed |
| Span attributes, unauthenticated denial | not agreed |
| Span attributes, query-validator denial | not agreed |

## Tool names

Kong (8): list_tables, run_query, get_customers_rows, describe_customers_schema, get_orders_rows, describe_orders_schema, get_products_rows, describe_products_schema

APISIX (8): list_tables, run_query, get_customers_rows, describe_customers_schema, get_orders_rows, describe_orders_schema, get_products_rows, describe_products_schema

Verdict: **agreed**.

## Input schemas

Input schemas matched for every tool name, compared as canonical JSON.

## Success response shape

For every tool, both paths returned a successful tool result. The JSON object inside that result has the same keys and value types on both paths (row values were not required to match). `list_tables` is `{tables, count, database}`. `describe_*_schema` is `{table, columns, primaryKeys}`. `get_*_rows` is `{table, limit, offset, rows, count}`. `run_query` is `{columns, rows, count, truncated}`.

## Denial shapes

These are the errors the MCP client received, including the HTTP body when the gateway rejected the call before FastMCP, and the tool result when FastMCP returned one. The published `/mcp` ceiling stays at 1,000,000/min. The rate-limit sample is the `/conformance-rl` probe (same plugin, ceiling 1, upstream URI rewritten to `/mcp`).

### unauthenticated

Verdict: **not agreed**.

- Kong: HTTP 401: {"message":"Unauthorized"} | HTTPStatusError: Client error '401 Unauthorized' for url 'http://kong:8000/mcp' For more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/401
- APISIX: HTTP 401: {"message":"Missing JWT token in request"}  | HTTPStatusError: Client error '401 Unauthorized' for url 'http://apisix:9080/mcp' For more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/401

### rate-limited

Verdict: **not agreed**.

The first request on `/conformance-rl` was allowed. Later requests in the same MCP session were rejected, and that rejection is what the client received.

- Kong: HTTP 429, JSON body `{"message":"API rate limit exceeded"}`. The MCP client raised `httpx.HTTPStatusError` for 429 on `http://kong:8000/conformance-rl`.
- APISIX: HTTP 503, HTML body titled "503 Service Temporarily Unavailable" from openresty, including "Powered by APISIX". The MCP client raised `httpx.HTTPStatusError` for 503 on `http://apisix:9080/conformance-rl`. This route uses `rejected_code: 503`, the same code as the published `/db` route. The observed body is that HTML page.

### query-validator

Verdict: **agreed**.

Both clients received an MCP tool error (`is_error: true`), not a gateway HTTP error. The text was the same on both paths:

`Error calling tool 'run_query': HTTP error 403: Forbidden - {'error': {'code': 'FORBIDDEN', 'message': 'DDL and admin statements are not permitted (DROP, ALTER, CREATE, etc.)'}}`

The gateway HTTP status for that session was 200/202. FastMCP turned the bridge 403 into a tool error on a successful MCP response.

## Span attributes

Spans are the Jaeger traces for that call. Comparison ignores trace ids, span ids, and timestamps, and compares service name, span name, attribute keys, and the remaining attribute values. A difference in `service.name` (`kong-bench` versus `apisix-bench`) is a real difference in the audit record.

### Span attributes, successful get_orders_rows

Verdict: **not agreed**.
- span count 48 vs 6
- tag keys only on kong: dns.record.domain, dns.record.ip, dns.record.port, http.client_ip, http.flavor, http.host, http.url, kong.request.id, net.peer.ip, net.peer.name, net.peer.port, otel.scope.version, try_count
- tag keys only on apisix: apisix.route_id, apisix.route_name, http.target, http.user_agent, net.host.name
- service names ['kong-bench'] vs ['apisix-bench']
- span names ['kong', 'kong.access.plugin.jwt', 'kong.access.plugin.opentelemetry', 'kong.access.plugin.rate-limiting', 'kong.balancer', 'kong.dns', 'kong.header_filter.plugin.opentelemetry', 'kong.router'] vs ['DELETE /mcp', 'GET /mcp', 'POST /mcp']

### Span attributes, unauthenticated denial

Verdict: **not agreed**.

Kong did not adopt the client trace id (Jaeger lookup of that id returned 404). The following window contained 30 `kong-bench` traces; one of them is the denial (`http.status_code=401`, 4 spans, route `/mcp`, method POST). The other 29 are earlier 200/202 calls and are not this denial. APISIX adopted the client trace id. That trace is one span, operation `POST /mcp`, route `mcp-governed`, and `http.status_code` is empty.

- Kong 401 trace: service `kong-bench`, span names `kong`, `kong.access.plugin.jwt`, `kong.header_filter.plugin.opentelemetry`, `kong.router`. Root status 401. Attributes include `http.url`, `http.host`, `kong.request.id`. No balancer, rate-limiting, or dns spans: the jwt plugin rejected the call first.
- APISIX trace: service `apisix-bench`, span name `POST /mcp`. Attributes include `http.target`, `apisix.route_name`, `http.user_agent`, `net.host.name`. Status attribute is present and blank.

### Span attributes, query-validator denial

Verdict: **not agreed**.

Both traces record the MCP session as HTTP 200 and 202. Neither span set records the bridge 403. The validator denial is visible to the MCP client and invisible as an error status in the gateway audit record. The attribute sets still differ.

- span count 40 vs 5
- tag keys only on kong: dns.record.domain, dns.record.ip, dns.record.port, http.client_ip, http.flavor, http.host, http.url, kong.request.id, net.peer.ip, net.peer.name, net.peer.port, otel.scope.version, try_count
- tag keys only on apisix: apisix.route_id, apisix.route_name, http.target, http.user_agent, net.host.name
- service names ['kong-bench'] vs ['apisix-bench']
- span names ['kong', 'kong.access.plugin.jwt', 'kong.access.plugin.opentelemetry', 'kong.access.plugin.rate-limiting', 'kong.balancer', 'kong.dns', 'kong.header_filter.plugin.opentelemetry', 'kong.router'] vs ['DELETE /mcp', 'GET /mcp', 'POST /mcp']

The denied-call sample used for the §1.1 judgement is **Span attributes, unauthenticated denial** (verdict: not agreed).

## Claims

### §1.1

§1.1 claims an identical OpenTelemetry audit record on any gateway. The evidence does not support that claim. The captured span attributes differ across the two paths.

### §4.1

§4.1 claims substitutability: an identical tool surface and identical audit behaviour. The evidence supports an identical tool manifest (tool names and input schemas). It does not support identical audit behaviour.

The supported claim narrows to an identical manifest, with differing error and telemetry behaviour.

## Incomplete

None. Each required capture wrote an artifact.
