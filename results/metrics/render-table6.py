#!/usr/bin/env python3
"""Build latency-full.csv and a manuscript Table 6 from the archived sweep.

Reads bench/results/runs/*.json whose run_id starts with the citable prefix
(default 20260904T1240, the v1.4.0 sweep). Does not start containers and does
not modify the harness.

One CSV row per arm, concurrency (VU), and operation. Percentiles are the
median across repeats; min and max are the repeat range of that percentile.
p50 is the k6 `med` of ep_*{phase:main}.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "bench" / "results" / "runs"
OUT_DIR = Path(__file__).resolve().parent

OPS = (
    ("list_tables", "ep_list_tables{phase:main}"),
    ("describe_schema", "ep_describe_schema{phase:main}"),
    ("get_rows", "ep_get_rows{phase:main}"),
    ("run_query", "ep_run_query{phase:main}"),
)

# Manuscript Table 6 is the p50 decomposition. p95 and p99 are emitted too.
PCT_KEYS = (("p50", "med"), ("p95", "p(95)"), ("p99", "p(99)"))


def run_id_on_or_after(run_id: str, since: str) -> bool:
    """Same rule as bench/scripts/summarise-runs.py run_id_matches_since."""
    ts = run_id.split("-", 1)[0]
    if ts.startswith(since):
        return True
    return ts >= since


def load_runs(prefix: str) -> list[dict]:
    rows = []
    for path in sorted(RUNS.glob("*.json")):
        if not run_id_on_or_after(path.name, prefix):
            continue
        data = json.loads(path.read_text())
        status = (data.get("status") or data.get("run_metadata", {}).get("status") or "")
        if status == "aborted":
            continue
        meta = data.get("run_metadata") or {}
        if "ep_list_tables{phase:main}" not in (data.get("metrics") or {}):
            continue
        rows.append({"path": path, "data": data, "meta": meta, "status": status or "complete"})
    return rows


def git_show(commit: str, path: str) -> str:
    try:
        proc = subprocess.run(
            ["git", "show", f"{commit}:{path}"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return ""
    return proc.stdout if proc.returncode == 0 else ""


def pin_from_compose(text: str, image_prefix: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("image:") and image_prefix in stripped:
            return stripped.split("image:", 1)[1].strip()
    return ""


def fastmcp_pin(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("fastmcp=="):
            return line.split("==", 1)[1].strip()
    return ""


def median(values: list[float]) -> float:
    return statistics.median(values)


def agg(values: list[float]) -> tuple[float, float, float]:
    return median(values), min(values), max(values)


def fmt(n: float) -> str:
    return f"{n:.2f}"


def fmt_range(med: float, lo: float, hi: float) -> str:
    return f"{fmt(med)} [{fmt(lo)}–{fmt(hi)}]"


def build_rows(runs: list[dict]) -> tuple[list[dict], dict]:
    commits = {r["meta"].get("git_commit", "") for r in runs}
    commit = next(iter(commits)) if len(commits) == 1 else ""
    compose = git_show(commit, "bench/docker-compose.bench.yml") if commit else ""
    req = git_show(commit, "bench/mcp-server/requirements.txt") if commit else ""
    pins = {
        "kong": pin_from_compose(compose, "kong:"),
        "apisix": pin_from_compose(compose, "apache/apisix:"),
        "mysql": pin_from_compose(compose, "mysql:"),
        "fastmcp": fastmcp_pin(req),
        "git_commit": commit,
        "compose_resolved": bool(compose),
    }

    grouped: dict[tuple, list[dict]] = {}
    for run in runs:
        meta = run["meta"]
        key = (meta["target"], int(meta["vus"]), int(meta["iterations"]))
        grouped.setdefault(key, []).append(run)

    out = []
    for (target, vus, iterations), group in sorted(grouped.items()):
        meta0 = group[0]["meta"]
        gateway = meta0.get("gateway") or "none"
        protocol = meta0.get("protocol") or "rest"
        loadgen = meta0.get("loadgen") or ("python" if str(target).startswith("mcp") or target == "rest-python" else "k6")
        engine = (meta0.get("bridge_config") or {}).get("db_type") or "not recorded"
        host = meta0.get("host") or {}
        images = meta0.get("images") or {}
        if gateway == "kong":
            gateway_image = images.get("kong", "")
            gateway_version = pins["kong"] or "tag not in run_metadata"
        elif gateway == "apisix":
            gateway_image = images.get("apisix", "")
            gateway_version = pins["apisix"] or "tag not in run_metadata"
        else:
            gateway_image = ""
            gateway_version = "none"
        path_label = "mcp-fastmcp" if protocol == "mcp" else f"rest-{loadgen}"
        for op, metric in OPS:
            series = []
            for run in group:
                values = ((run["data"].get("metrics") or {}).get(metric) or {}).get("values") or {}
                if "med" not in values:
                    continue
                series.append(values)
            if not series:
                continue
            rec = {
                "arm": target,
                "operation": op,
                "vus": vus,
                "iterations": iterations,
                "repeats": len(series),
                "engine": engine,
                "gateway": gateway,
                "gateway_version": gateway_version,
                "gateway_image": gateway_image,
                "protocol": protocol,
                "loadgen": loadgen,
                "path": path_label,
                "deployment": "sidecar",
                "co_located": "true",
                "cpu_model": host.get("cpu_model", ""),
                "cpu_cores": host.get("cpu_cores", ""),
                "memory_gb": host.get("memory_gb", ""),
                "docker_vm_cpus": host.get("docker_vm_cpus", ""),
                "docker_vm_memory_gb": host.get("docker_vm_memory_gb", ""),
                "os": host.get("os", ""),
                "container_runtime": "docker",
                "git_commit": meta0.get("git_commit", ""),
                "suspect_repeats": sum(1 for r in group if r["status"] == "suspect"),
                "run_ids": " ".join(r["meta"]["run_id"] for r in group),
            }
            for label, key in PCT_KEYS:
                vals = [float(s[key]) for s in series]
                med, lo, hi = agg(vals)
                rec[f"{label}_median_ms"] = med
                rec[f"{label}_min_ms"] = lo
                rec[f"{label}_max_ms"] = hi
            counts = [int(s["count"]) for s in series]
            rec["sample_count_per_repeat"] = counts[0] if len(set(counts)) == 1 else ""
            rec["sample_count_total"] = sum(counts)
            rec["sample_count_min"] = min(counts)
            rec["sample_count_max"] = max(counts)
            out.append(rec)
    return out, pins


def write_csv(rows: list[dict], path: Path) -> None:
    fields = list(rows[0].keys()) if rows else []
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow(row)


def lookup(rows: list[dict], arm: str, op: str, vus: int, field: str) -> float | None:
    for row in rows:
        if row["arm"] == arm and row["operation"] == op and int(row["vus"]) == vus:
            return float(row[field])
    return None


def cell(rows: list[dict], arm: str, op: str, vus: int, pct: str) -> str:
    med = lookup(rows, arm, op, vus, f"{pct}_median_ms")
    lo = lookup(rows, arm, op, vus, f"{pct}_min_ms")
    hi = lookup(rows, arm, op, vus, f"{pct}_max_ms")
    if med is None:
        return "—"
    return fmt_range(med, lo, hi)


def delta(rows: list[dict], a: str, b: str, op: str, vus: int, pct: str) -> str:
    left = lookup(rows, a, op, vus, f"{pct}_median_ms")
    right = lookup(rows, b, op, vus, f"{pct}_median_ms")
    if left is None or right is None:
        return "—"
    return fmt(right - left)


def _proxy_deltas(rows: list[dict], passthrough: str, vus: int | None) -> list[tuple[float, str, int]]:
    deltas = []
    for row in rows:
        if row["arm"] != passthrough:
            continue
        if vus is not None and int(row["vus"]) != vus:
            continue
        direct = lookup(rows, "direct", row["operation"], int(row["vus"]), "p50_median_ms")
        if direct is None:
            continue
        deltas.append((float(row["p50_median_ms"]) - direct, row["operation"], int(row["vus"])))
    return deltas


def _span(gw: str, scope: str, deltas: list[tuple[float, str, int]]) -> str:
    if not deltas:
        return f"{gw} {scope}: no rows"
    lo = min(deltas, key=lambda t: t[0])
    hi = max(deltas, key=lambda t: t[0])
    return (
        f"{gw} {scope}: {fmt(lo[0])} ms ({lo[1]} VU={lo[2]}) "
        f"to {fmt(hi[0])} ms ({hi[1]} VU={hi[2]})"
    )


def proxy_ranges(rows: list[dict]) -> list[str]:
    """Per-gateway min/max of p50 Δ proxy (passthrough − direct)."""
    lines = []
    for gw, passthrough in (("kong", "kong-passthrough"), ("apisix", "apisix-passthrough")):
        lines.append(_span(gw, "p50 Δ proxy at VU=1", _proxy_deltas(rows, passthrough, 1)))
        lines.append(_span(gw, "p50 Δ proxy across all recorded VU", _proxy_deltas(rows, passthrough, None)))
    return lines


def render_markdown(rows: list[dict], pins: dict) -> str:
    vus_levels = sorted({int(r["vus"]) for r in rows})
    ops = [op for op, _ in OPS]
    host = rows[0]
    lines = [
        "# Table 6 source",
        "",
        "Regenerated from `results/metrics/latency-full.csv`. Do not retype.",
        "",
        "## Host (once)",
        "",
        f"- CPU: {host['cpu_model']} ({host['cpu_cores']} cores)",
        f"- Memory: {host['memory_gb']} GB",
        f"- Container runtime: Docker, VM {host['docker_vm_cpus']} vCPU / {host['docker_vm_memory_gb']} GB",
        f"- OS: {host['os']}",
        "- Co-location: load generator, gateway, bridge, database, and identity provider share this host.",
        f"- Engine for every row: {host['engine']} (this sweep did not measure PostgreSQL or MariaDB latency).",
        f"- Deployment: sidecar. Gateway pins from the sweep commit `{pins.get('git_commit','')}`: "
        f"Kong `{pins.get('kong') or 'not resolved'}`, APISIX `{pins.get('apisix') or 'not resolved'}`.",
        f"- FastMCP pin from that commit's requirements.txt: `{pins.get('fastmcp') or 'not in run metadata'}`.",
        "- REST rows use k6 except `rest-python` (httpx). MCP rows use FastMCP.",
        "",
        "## Proxy hop (p50 passthrough − direct)",
        "",
    ]
    lines.extend(f"- {line}" for line in proxy_ranges(rows))
    lines.append("")
    lines.append(
        "A single 0.15–0.18 ms proxy hop does not fit both gateways. "
        "At VU=1 the Kong span is about that interval; the APISIX span is wider "
        "(describe_schema is the high end). Across VU levels both spans are larger. "
        "Cite the per-gateway lines above, not one combined interval."
    )
    lines.append("")

    for vus in vus_levels:
        for pct, _key in PCT_KEYS:
            lines.append(f"### VU={vus} {pct} (ms)")
            lines.append("")
            lines.append("| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |")
            lines.append("|---|---|---|---|---|---|---|---|")
            for op in ops:
                if lookup(rows, "direct", op, vus, f"{pct}_median_ms") is None:
                    continue
                lines.append(
                    "| {op} | {d} | {kp} | {kg} | {kdx} | {ap} | {ag} | {adx} |".format(
                        op=op,
                        d=cell(rows, "direct", op, vus, pct),
                        kp=cell(rows, "kong-passthrough", op, vus, pct),
                        kg=cell(rows, "kong-governed", op, vus, pct),
                        kdx=delta(rows, "direct", "kong-passthrough", op, vus, pct),
                        ap=cell(rows, "apisix-passthrough", op, vus, pct),
                        ag=cell(rows, "apisix-governed", op, vus, pct),
                        adx=delta(rows, "direct", "apisix-passthrough", op, vus, pct),
                    )
                )
            lines.append("")
        if any(r["arm"] == "mcp-direct" and int(r["vus"]) == vus for r in rows):
            lines.append(f"### VU={vus} protocol decomposition p50 (ms)")
            lines.append("")
            lines.append("| operation | direct (k6) | rest-python | mcp-direct | Δ loadgen | Δ protocol |")
            lines.append("|---|---|---|---|---|---|")
            for op in ops:
                lines.append(
                    "| {op} | {d} | {rp} | {md} | {lg} | {pr} |".format(
                        op=op,
                        d=cell(rows, "direct", op, vus, "p50"),
                        rp=cell(rows, "rest-python", op, vus, "p50"),
                        md=cell(rows, "mcp-direct", op, vus, "p50"),
                        lg=delta(rows, "direct", "rest-python", op, vus, "p50"),
                        pr=delta(rows, "rest-python", "mcp-direct", op, vus, "p50"),
                    )
                )
            lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="20260904T1240")
    args = ap.parse_args()
    runs = load_runs(args.since)
    if not runs:
        raise SystemExit(f"no runs with prefix {args.since}")
    rows, pins = build_rows(runs)
    csv_path = OUT_DIR / "latency-full.csv"
    md_path = OUT_DIR / "table6.md"
    write_csv(rows, csv_path)
    md_path.write_text(render_markdown(rows, pins))
    print(f"runs={len(runs)} rows={len(rows)}")
    print(f"wrote {csv_path}")
    print(f"wrote {md_path}")
    for line in proxy_ranges(rows):
        print(line)


if __name__ == "__main__":
    main()
