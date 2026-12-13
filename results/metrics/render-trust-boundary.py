#!/usr/bin/env python3
"""Build trust-boundary-latency.csv from the paired direct / direct-trust runs.

Reads bench/results/trust-boundary/*.json only. Does not read
bench/results/runs/ and does not rewrite the v1.4.0 sweep.

The noise floor is the published direct VU=1 repeat spread (max − min) on
branch t7-latency-full, file results/metrics/latency-full.csv. A median
delta is below that floor when its absolute value is smaller than the spread
for the same operation and percentile. The delta is not replaced with zero.
"""
from __future__ import annotations

import csv
import io
import json
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "bench" / "results" / "trust-boundary"
OUT_DIR = Path(__file__).resolve().parent
CSV_PATH = OUT_DIR / "trust-boundary-latency.csv"
MD_PATH = OUT_DIR / "trust-boundary-latency.md"

OPS = (
    ("list_tables", "ep_list_tables{phase:main}"),
    ("describe_schema", "ep_describe_schema{phase:main}"),
    ("get_rows", "ep_get_rows{phase:main}"),
    ("run_query", "ep_run_query{phase:main}"),
)
PCT_KEYS = (("p50", "med"), ("p95", "p(95)"), ("p99", "p(99)"))
FIELDS = [
    "arm",
    "operation",
    "vus",
    "iterations",
    "repeats",
    "engine",
    "gateway",
    "gateway_version",
    "gateway_image",
    "protocol",
    "loadgen",
    "path",
    "deployment",
    "co_located",
    "cpu_model",
    "cpu_cores",
    "memory_gb",
    "docker_vm_cpus",
    "docker_vm_memory_gb",
    "os",
    "container_runtime",
    "git_commit",
    "suspect_repeats",
    "run_ids",
    "p50_median_ms",
    "p50_min_ms",
    "p50_max_ms",
    "p95_median_ms",
    "p95_min_ms",
    "p95_max_ms",
    "p99_median_ms",
    "p99_min_ms",
    "p99_max_ms",
    "sample_count_per_repeat",
    "sample_count_total",
    "sample_count_min",
    "sample_count_max",
]

BASELINE_ARM = "direct"
TRUST_ARM = "direct-trust"


def median(values: list[float]) -> float:
    return statistics.median(values)


def load_runs() -> list[dict]:
    if not RUNS.is_dir():
        raise SystemExit(f"no runs directory at {RUNS}")
    rows = []
    for path in sorted(RUNS.glob("*.json")):
        data = json.loads(path.read_text())
        status = data.get("status") or (data.get("run_metadata") or {}).get("status") or ""
        if status == "aborted":
            print(f"skip aborted {path.name}", file=sys.stderr)
            continue
        meta = data.get("run_metadata") or {}
        if "ep_list_tables{phase:main}" not in (data.get("metrics") or {}):
            print(f"skip {path.name}: missing phase:main metrics", file=sys.stderr)
            continue
        rows.append({"path": path, "data": data, "meta": meta, "status": status or "complete"})
    return rows


def load_noise_floor() -> dict[str, dict[str, float]]:
    """Published direct VU=1 max−min, per operation and percentile."""
    proc = subprocess.run(
        ["git", "show", "t7-latency-full:results/metrics/latency-full.csv"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise SystemExit(
            "could not read t7-latency-full:results/metrics/latency-full.csv "
            "to derive the noise floor"
        )
    floor: dict[str, dict[str, float]] = {}
    for row in csv.DictReader(io.StringIO(proc.stdout)):
        if row["arm"] != "direct" or row["vus"] != "1" or row["iterations"] != "20000":
            continue
        op = row["operation"]
        floor[op] = {"run_ids": row["run_ids"]}
        for pct in ("p50", "p95", "p99"):
            lo = float(row[f"{pct}_min_ms"])
            hi = float(row[f"{pct}_max_ms"])
            floor[op][f"{pct}_min"] = lo
            floor[op][f"{pct}_max"] = hi
            floor[op][pct] = hi - lo
    missing = [op for op, _ in OPS if op not in floor]
    if missing:
        raise SystemExit(f"published direct VU=1 floor missing operations: {missing}")
    return floor


def build_rows(runs: list[dict]) -> list[dict]:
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
        loadgen = meta0.get("loadgen") or "k6"
        engine = (meta0.get("bridge_config") or {}).get("db_type") or "not recorded"
        host = meta0.get("host") or {}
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
                "gateway_version": "none" if gateway == "none" else gateway,
                "gateway_image": "",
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
                rec[f"{label}_median_ms"] = median(vals)
                rec[f"{label}_min_ms"] = min(vals)
                rec[f"{label}_max_ms"] = max(vals)
            counts = [int(s["count"]) for s in series]
            rec["sample_count_per_repeat"] = counts[0] if len(set(counts)) == 1 else ""
            rec["sample_count_total"] = sum(counts)
            rec["sample_count_min"] = min(counts)
            rec["sample_count_max"] = max(counts)
            out.append(rec)
    return out


def write_csv(rows: list[dict]) -> None:
    with CSV_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in FIELDS})


def series_for(runs: list[dict], target: str, metric: str, pct_key: str) -> list[float]:
    vals = []
    for run in runs:
        if run["meta"].get("target") != target:
            continue
        values = ((run["data"].get("metrics") or {}).get(metric) or {}).get("values") or {}
        if pct_key not in values:
            continue
        vals.append(float(values[pct_key]))
    return vals


def trust_flags(runs: list[dict]) -> dict[str, set[str]]:
    flags: dict[str, set[str]] = {}
    for run in runs:
        target = str(run["meta"].get("target") or "")
        flag = str((run["meta"].get("bridge_config") or {}).get("gateway_trust") or "")
        flags.setdefault(target, set()).add(flag)
    return flags


def fmt(n: float) -> str:
    return f"{n:.6f}"


def write_markdown(runs: list[dict], floor: dict[str, dict[str, float]], problems: list[str]) -> None:
    lines = [
        "# Gateway trust-boundary latency",
        "",
        "Paired measurement on this branch. Not part of the v1.4.0 sweep",
        "(`--since 20260904T1240`). The unauthenticated `direct` arm leaves",
        "`BRIDGE_SHARED_SECRET` unset. The `direct-trust` arm sets that secret",
        "and sends `X-Gateway-Trust` on every request. Same four operations,",
        "VU=1, 20000 iterations, 3 repeats. Raw runs are under",
        "`bench/results/trust-boundary/`.",
        "",
        "Delta is the trust-secret median minus the unauthenticated direct",
        "median, in milliseconds. The range is the envelope of the repeat",
        "values: lowest trust repeat minus highest direct repeat, through",
        "highest trust repeat minus lowest direct repeat.",
        "",
        "The noise floor is the published direct VU=1 repeat spread (max − min)",
        "from `t7-latency-full:results/metrics/latency-full.csv`. A median delta",
        "is below that floor when its absolute value is smaller than the spread",
        "for the same operation and percentile.",
        "",
    ]
    if problems:
        lines.append("Configuration problems:")
        for p in problems:
            lines.append(f"- {p}")
        lines.append("")

    lines.append("| operation | percentile | direct median [min–max] | direct-trust median [min–max] | delta median | delta range | noise floor | vs floor |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for op, metric in OPS:
        floor_ids = floor[op]["run_ids"]
        for label, key in PCT_KEYS:
            direct_vals = series_for(runs, BASELINE_ARM, metric, key)
            trust_vals = series_for(runs, TRUST_ARM, metric, key)
            if not direct_vals or not trust_vals:
                lines.append(f"| {op} | {label} | missing | missing |  |  |  |  |")
                continue
            d_med, d_lo, d_hi = median(direct_vals), min(direct_vals), max(direct_vals)
            t_med, t_lo, t_hi = median(trust_vals), min(trust_vals), max(trust_vals)
            delta = t_med - d_med
            env_lo = t_lo - d_hi
            env_hi = t_hi - d_lo
            spread = floor[op][label]
            relation = "below" if abs(delta) < spread else "above"
            if abs(delta) == spread:
                relation = "equal to"
            lines.append(
                f"| {op} | {label} | {fmt(d_med)} [{fmt(d_lo)}–{fmt(d_hi)}] "
                f"| {fmt(t_med)} [{fmt(t_lo)}–{fmt(t_hi)}] | {fmt(delta)} "
                f"| {fmt(env_lo)} to {fmt(env_hi)} | {fmt(spread)} | {relation} |"
            )
        lines.append(f"| {op} | floor run ids | {floor_ids} | | | | | |")
    lines.append("")
    lines.append(
        "The v1.4.0 sweep was not re-run. Files under `bench/results/runs/` "
        "whose run ids start at or after `20260904T1240` were not modified."
    )
    lines.append("")
    MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    runs = load_runs()
    if not runs:
        raise SystemExit(f"no usable runs in {RUNS}")
    floor = load_noise_floor()
    rows = build_rows(runs)
    if not rows:
        raise SystemExit("no metric rows")
    write_csv(rows)

    problems = []
    flags = trust_flags(runs)
    direct_flags = flags.get(BASELINE_ARM, set())
    trust_flags_set = flags.get(TRUST_ARM, set())
    if direct_flags != {"open"}:
        problems.append(f"direct gateway_trust={sorted(direct_flags) or ['missing']}, expected open")
    if trust_flags_set != {"required"}:
        problems.append(
            f"direct-trust gateway_trust={sorted(trust_flags_set) or ['missing']}, expected required"
        )
    for arm in (BASELINE_ARM, TRUST_ARM):
        n = sum(1 for r in runs if r["meta"].get("target") == arm)
        if n != 3:
            problems.append(f"{arm} has {n} usable repeats, expected 3")

    write_markdown(runs, floor, problems)
    print(f"wrote {CSV_PATH}")
    print(f"wrote {MD_PATH}")
    if problems:
        for p in problems:
            print(f"PROBLEM: {p}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
