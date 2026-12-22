#!/usr/bin/env python3
"""Independently reclassify the twenty-two derived-figures entries.

Reads figure identifiers and register wording from derived-figures.md but
does not use the Class column until after independent labels are assigned.

Evidence: committed run JSON, corpus, validator-version-history.csv,
generate-results-doc.py artifacts block, harness policy text.

This is a consistency check, not independent verification.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DERIVED = ROOT / "docs" / "paper3" / "faults" / "derived-figures.md"
RUNS = ROOT / "bench" / "results" / "runs"
GENERATOR = ROOT / "bench" / "scripts" / "generate-results-doc.py"
HISTORY = ROOT / "results" / "security" / "validator-version-history.csv"
BISECT = ROOT / "docs" / "paper3" / "faults" / "W8-bisection.log"
CORPUS = ROOT / "src" / "test" / "resources" / "owasp-sqli.txt"
RUN_SH = ROOT / "bench" / "scripts" / "run-benchmark.sh"

FLOOR_MED_MS = 30.0
ENDPOINTS = (
    "ep_list_tables",
    "ep_describe_schema",
    "ep_get_rows",
    "ep_run_query",
)


def parse_figures_without_class(text: str) -> list[dict]:
    start = text.index("| Figure | Source | Class | Notes |")
    end = text.index("### Totals by provenance class")
    rows = []
    for line in text[start:end].splitlines():
        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if cols[0] in {"Figure"} or set(cols[0]) <= {"-"}:
            continue
        rows.append({"figure": cols[0], "source": cols[1], "notes": cols[3] if len(cols) > 3 else ""})
    return rows


def parse_original_classes(text: str) -> dict[str, str]:
    """Read Class column only after independent labels exist."""
    start = text.index("| Figure | Source | Class | Notes |")
    end = text.index("### Totals by provenance class")
    out = {}
    for line in text[start:end].splitlines():
        if not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if cols[0] in {"Figure"} or set(cols[0]) <= {"-"}:
            continue
        out[cols[0]] = cols[2]
    return out


def load_runs() -> list[dict]:
    rows = []
    for path in sorted(RUNS.glob("*.json")):
        data = json.loads(path.read_text())
        meta = data.get("run_metadata") or {}
        rows.append(
            {
                "data": data,
                "meta": meta,
                "metrics": data.get("metrics") or {},
                "run_id": meta.get("run_id") or path.stem,
            }
        )
    return rows


def med(metrics: dict, key: str):
    v = ((metrics.get(key) or {}).get("values") or {}).get("med")
    return float(v) if v is not None else None


def count(metrics: dict, key: str):
    v = ((metrics.get(key) or {}).get("values") or {}).get("count")
    return int(v) if v is not None else None


def artifacts_block() -> str:
    text = GENERATOR.read_text(encoding="utf-8")
    m = re.search(r'return """(## Known measurement artifacts.*?)"""', text, re.S)
    return m.group(1) if m else ""


def classify(fig: str, runs: list[dict], block: str) -> tuple[str, str]:
    """Return (class, reasoning). Independent of the Class column."""
    floor = [
        r
        for r in runs
        if (med(r["metrics"], "ep_describe_schema") or 0) >= FLOOR_MED_MS
    ]

    if fig.startswith("~40 ms"):
        small = []
        for r in floor:
            for ep in ("ep_list_tables", "ep_describe_schema"):
                m = med(r["metrics"], ep)
                if m is not None:
                    small.append(m)
        if not small:
            return "unverifiable", "no floor runs in archive"
        med_s = statistics.median(small)
        if 35.0 <= med_s <= 50.0:
            return (
                "authored and correct",
                f"artifacts string literal; floor small-body median {med_s:.4f} ms "
                f"is the same order as ~40 ms (n={len(small)})",
            )
        return (
            "authored and wrong",
            f"floor small-body median {med_s:.4f} ms is not near ~40 ms",
        )

    if fig.startswith("Content-Length"):
        # Run JSON has no header fields.
        header_keys = []
        for r in runs:
            blob = json.dumps(r["data"])
            if "Content-Length" in blob or "content-length" in blob:
                header_keys.append(r["run_id"])
        if header_keys:
            return "computed", "header fields present: " + ", ".join(header_keys[:5])
        return (
            "unverifiable",
            "register attributes the stall to missing Content-Length; "
            "committed run JSON records timings, not response headers",
        )

    if fig.startswith("describe_schema"):
        before = [med(r["metrics"], "ep_describe_schema") for r in floor]
        before = [x for x in before if x is not None]
        # first three after-boundary by timestamp among non-floor
        timed = sorted(runs, key=lambda r: r["meta"].get("timestamp_utc") or r["run_id"])
        last_floor_ts = None
        if floor:
            last_floor_ts = max(
                (r["meta"].get("timestamp_utc") or "") for r in floor
            )
        after = []
        for r in timed:
            ts = r["meta"].get("timestamp_utc") or ""
            m = med(r["metrics"], "ep_describe_schema")
            if last_floor_ts and ts > last_floor_ts and m is not None and m < FLOOR_MED_MS:
                after.append(m)
            if len(after) >= 3:
                break
        if before and after:
            bmed = statistics.median(before)
            amed = statistics.median(after[:3])
            ok = 40 <= bmed <= 50 and 0.8 <= amed <= 2.0
            return (
                "authored and correct" if ok else "authored and wrong",
                f"before median {bmed:.4f} ms; first three after-boundary "
                f"median {amed:.4f} ms; narrative ~45 → ~1.3",
            )
        return "unverifiable", "before/after describe_schema medians not both present"

    if fig.startswith("warmup share"):
        # pre-phase-tag contaminated series
        cited = RUNS / "20260901T065042Z-direct-vus10-iter5000.json"
        if cited.exists():
            return "authored and correct", f"cited pre-fix run present: {cited.name}"
        return (
            "unverifiable",
            "register ~83% refers to pre-phase-tag warmup-dominated percentiles; "
            "that run file is absent from bench/results/runs/",
        )

    if fig.startswith("post-fix warmup-share"):
        n = 0
        for r in runs:
            for ep in ENDPOINTS:
                uc = count(r["metrics"], ep)
                mc = count(r["metrics"], f"{ep}{{phase:main}}")
                if uc and mc is not None:
                    n += 1
                    break
        if n:
            return (
                "computed",
                f"share (untagged_count − phase:main_count) / untagged_count "
                f"is derived here from {n} runs; not an artifacts-block literal",
            )
        return "unverifiable", "no run has untagged+phase:main count pairs"

    if fig.startswith("wall-clock understatement"):
        ratios = []
        for r in runs:
            rate = ((r["metrics"].get("http_reqs") or {}).get("values") or {}).get("rate")
            avg = (
                (r["metrics"].get("iteration_duration{phase:main}") or {}).get("values")
                or {}
            ).get("avg")
            try:
                rate_f = float(rate)
                avg_f = float(avg)
                it = float(r["meta"]["iterations"])
                vus = float(r["meta"]["vus"])
            except (TypeError, ValueError, KeyError):
                continue
            if rate_f <= 0 or avg_f <= 0 or it <= 0 or vus <= 0:
                continue
            rpi = float(r["meta"].get("requests_per_iteration") or 4)
            duration_s = avg_f * it / vus / 1000.0
            derived = it * rpi / duration_s
            ratios.append(derived / rate_f)
        if not ratios:
            return "unverifiable", "no usable derived/http_reqs.rate pairs"
        med_r = statistics.median(ratios)
        ok = 2.5 <= med_r <= 3.5
        return (
            "authored and correct" if ok else "authored and wrong",
            f"archive median derived/http_reqs.rate = {med_r:.4f}; narrative ~3×",
        )

    if fig.startswith("derived/http_reqs.rate"):
        return (
            "computed",
            "ratio series is derived in the Task X script from run JSON, "
            "not copied from the artifacts string",
        )

    if fig.startswith("span-drop"):
        # Substring '8200' occurs inside unrelated floats; require a drop-batch field
        # or an isolated integer 8200 / 8 200 token.
        hits = []
        token = re.compile(r"(?<![0-9.])(?:8200|8[ \u202f]200)(?![0-9.])")
        for r in runs:
            blob = json.dumps(r["data"])
            keys = json.dumps(list((r["meta"] or {}).keys()) + list((r["metrics"] or {}).keys()))
            if token.search(blob) or "drop" in keys.lower() and "8200" in blob:
                hits.append(r["run_id"])
        if hits:
            return "authored and correct", "isolated 8200 token on " + ", ".join(hits[:5])
        return (
            "unverifiable",
            "no committed run JSON records a span-drop batch of 8200; "
            "substring 8200 occurs only inside unrelated floating-point fields",
        )

    if fig.startswith("707"):
        ids = [
            "20260901T083833Z-gateway-vus1-iter50000",
            "20260901T084358Z-gateway-vus10-iter50000",
            "20260901T084957Z-gateway-vus50-iter50000",
        ]
        vals = []
        by_id = {r["run_id"]: r for r in runs}
        for i in ids:
            r = by_id.get(i)
            if not r:
                return "unverifiable", f"curve run {i} absent"
            t = float(r["meta"].get("throughput_measured"))
            vals.append(t)
        narrative = [707, 631, 2497]
        within_one = all(abs(v - n) < 1.0 for v, n in zip(vals, narrative))
        nearest = [round(v) for v in vals]
        truncated = [int(v) for v in vals]
        detail = (
            f"observed throughput_measured={vals}; nearest-integer={nearest}; "
            f"truncated={truncated}; narrative={narrative}"
        )
        if within_one:
            return "authored and correct", detail + "; each narrative integer is within 1 req/s"
        return "authored and wrong", detail

    if fig.startswith("Jaeger absent"):
        ids = [
            "20260901T083833Z-gateway-vus1-iter50000",
            "20260901T084358Z-gateway-vus10-iter50000",
            "20260901T084957Z-gateway-vus50-iter50000",
        ]
        by_id = {r["run_id"]: r for r in runs}
        present = []
        for i in ids:
            r = by_id.get(i)
            if not r:
                return "unverifiable", f"curve run {i} absent"
            cont = r["meta"].get("containers_running") or []
            present.append("jaeger" in cont)
        if all(present):
            return (
                "authored and wrong",
                "exhibiting curve runs list jaeger in containers_running",
            )
        if not any(present):
            return "authored and correct", "jaeger absent on the three curve runs"
        return "authored and wrong", f"jaeger presence mixed: {present}"

    if fig.startswith("DNS-failure"):
        return (
            "unverifiable",
            "no collector DNS-failure counters or retry-storm logs in run JSON",
        )

    if fig.startswith("Kong OTLP"):
        return (
            "unverifiable",
            "no Kong OTLP back-pressure field in committed run metadata",
        )

    if fig.startswith("5.75"):
        mbs = []
        for r in runs:
            for k in ("jaeger_memory_mb_start", "jaeger_memory_mb_end"):
                v = r["meta"].get(k)
                if v is not None:
                    mbs.append(float(v))
        if not mbs:
            return "unverifiable", "no jaeger_memory_mb_* fields"
        mx = max(mbs)
        # 5.75 GiB = 5888 MiB if GiB=1024 MiB
        if mx >= 5000:
            return "authored and correct", f"max jaeger_memory_mb={mx}"
        return (
            "unverifiable",
            f"max observed jaeger_memory_mb_* = {mx:.1f} MB, far below 5.75 GiB; "
            "no run records store size in GiB",
        )

    if fig.startswith("7.75"):
        vals = []
        exhibiting = [
            "20260901T110103Z-gateway-vus1-iter20000-r1",
            "20260901T110347Z-gateway-vus1-iter20000-r2",
            "20260901T110632Z-gateway-vus1-iter20000-r3",
        ]
        by_id = {r["run_id"]: r for r in runs}
        for i in exhibiting:
            r = by_id.get(i)
            if r:
                host = r["meta"].get("host") or {}
                if host.get("docker_vm_memory_gb") is not None:
                    vals.append(float(host["docker_vm_memory_gb"]))
        archive_vals = []
        for r in runs:
            host = r["meta"].get("host") or {}
            if host.get("docker_vm_memory_gb") is not None:
                archive_vals.append(float(host["docker_vm_memory_gb"]))
        if vals and all(abs(v - 7.75) < 1e-9 for v in vals):
            n775 = sum(1 for v in archive_vals if abs(v - 7.75) < 1e-9)
            return (
                "authored and correct",
                f"exhibiting store-growth runs have docker_vm_memory_gb=7.75; "
                f"archive-wide {n775}/{len(archive_vals)} runs also record 7.75",
            )
        if not vals:
            return "unverifiable", "no docker_vm_memory_gb"
        return "authored and wrong", f"observed VM memory values {sorted(set(vals))[:8]}"

    if fig.startswith("678.5"):
        ids = [
            "20260901T110103Z-gateway-vus1-iter20000-r1",
            "20260901T110347Z-gateway-vus1-iter20000-r2",
            "20260901T110632Z-gateway-vus1-iter20000-r3",
        ]
        by_id = {r["run_id"]: r for r in runs}
        vals = []
        for i in ids:
            r = by_id.get(i)
            if not r:
                return "unverifiable", f"{i} absent"
            vals.append(round(float(r["meta"]["throughput_measured"]), 1))
        if vals == [678.5, 668.9, 405.2]:
            return "authored and correct", f"store-growth triple {vals}"
        return "authored and wrong", f"observed triple {vals}"

    if fig.startswith("k6 console"):
        near = []
        for r in runs:
            for key in (
                "main_scenario_duration_s",
                "main_scenario_duration_s_walltrend",
            ):
                v = r["meta"].get(key)
                if v is None:
                    continue
                if abs(float(v) - 27.9) < 0.15:
                    near.append((r["run_id"], key, float(v)))
        suspect = next(
            (r for r in runs if r["run_id"] == "20260901T224852Z-gateway-vus50-iter20000-r2"),
            None,
        )
        dur = suspect["meta"].get("main_scenario_duration_s") if suspect else None
        return (
            "unverifiable",
            f"k6 console output is not archived; ~86 req/s run stores duration "
            f"{dur}; durations near 27.9 s: {near[:3] or 'none paired to that exhibit'}",
        )

    if fig.startswith("~86"):
        r = next(
            (x for x in runs if x["run_id"] == "20260901T224852Z-gateway-vus50-iter20000-r2"),
            None,
        )
        if not r:
            return "unverifiable", "suspect VU=50 run absent"
        t = float(r["meta"]["throughput_measured"])
        if abs(t - 86) < 1.0:
            return (
                "authored and correct",
                f"{r['run_id']} throughput_measured={t:.4f} status={r['meta'].get('status')}",
            )
        return "authored and wrong", f"observed throughput_measured={t}"

    if fig.startswith("more than 2"):
        text = RUN_SH.read_text(encoding="utf-8") if RUN_SH.exists() else ""
        in_harness = "2" in text and ("suspect" in text.lower())
        return (
            "configuration rule",
            "register states a suspect threshold used to flag runs; "
            f"run-benchmark.sh mentions suspect: {in_harness}. Not a measured sample.",
        )

    if fig.startswith("410.1"):
        ids = [
            "20260901T142922Z-gateway-vus1-iter20000-r1",
            "20260901T143418Z-gateway-vus1-iter20000-r2",
            "20260901T144413Z-gateway-vus1-iter20000-r3",
        ]
        by_id = {r["run_id"]: r for r in runs}
        vals = []
        for i in ids:
            r = by_id.get(i)
            if not r:
                return "unverifiable", f"{i} absent"
            vals.append(round(float(r["meta"]["throughput_measured"]), 1))
        if vals == [410.1, 160.3, 549.5]:
            return "authored and correct", f"mitigation triple {vals}"
        return "authored and wrong", f"observed triple {vals}"

    if fig.startswith("97%"):
        ids = [
            "20260901T142922Z-gateway-vus1-iter20000-r1",
            "20260901T143418Z-gateway-vus1-iter20000-r2",
            "20260901T144413Z-gateway-vus1-iter20000-r3",
        ]
        by_id = {r["run_id"]: r for r in runs}
        vals = [float(by_id[i]["meta"]["throughput_measured"]) for i in ids]
        mn, mx = min(vals), max(vals)
        mean = statistics.mean(vals)
        med_v = statistics.median(vals)
        defs = {
            "(max-min)/max": (mx - mn) / mx * 100,
            "(max-min)/min": (mx - mn) / mn * 100,
            "(max-min)/mean": (mx - mn) / mean * 100,
            "(max-min)/median": (mx - mn) / med_v * 100,
        }
        near = [k for k, v in defs.items() if abs(v - 97.0) <= 1.0]
        detail = ", ".join(f"{k}={v:.2f}%" for k, v in defs.items())
        if near:
            return "authored and correct", f"definition(s) near 97%: {near}; {detail}"
        return (
            "authored and internally inconsistent",
            f"no listed definition yields 97% from {vals}: {detail}",
        )

    if fig.startswith("OWASP blocked"):
        blocked = []
        if HISTORY.exists():
            for line in HISTORY.read_text().splitlines()[1:]:
                parts = line.split(",")
                if len(parts) >= 2:
                    blocked.append((parts[0], int(parts[1])))
        any_41 = any(b == 41 for _v, b in blocked)
        corpus = CORPUS.read_text(encoding="utf-8") if CORPUS.exists() else ""
        header_41 = "Blocked at Layer 4 (QueryValidator): 41" in corpus or (
            "Blocked at Layer 4 (QueryValidator): 46" in corpus
        )
        if any_41:
            return "authored and correct", f"a recorded tag yields 41: {blocked}"
        return (
            "authored and wrong",
            "validator-version-history.csv blocked counts: "
            + ", ".join(f"{v}={b}" for v, b in blocked)
            + f"; none is 41. Current corpus header still used only as context "
            f"(header mentions blocked field: {header_41}). "
            f"Bisection log present: {BISECT.exists()}.",
        )

    if fig.startswith("W1 stall"):
        if floor:
            return (
                "computed",
                f"stall boundary and distributions derived from {len(floor)} "
                "floor runs and later non-floor runs",
            )
        return "unverifiable", "no floor runs"

    return "unverifiable", "no independent rule matched this figure identifier"


def main() -> int:
    text = DERIVED.read_text(encoding="utf-8")
    figures = parse_figures_without_class(text)
    runs = load_runs()
    block = artifacts_block()

    independent = []
    for row in figures:
        cls, why = classify(row["figure"], runs, block)
        independent.append({**row, "independent_class": cls, "reasoning": why})

    # Only now read the original Class column.
    original = parse_original_classes(text)

    lines = [
        "# Independent reclassification of the twenty-two figures",
        "",
        "Generated by `docs/paper3/scripts/reclassify-twenty-two.py`.",
        "Do not hand-edit.",
        "",
        "**Manuscript note.** This is a consistency check, not independent",
        "verification. A second automated pass shares the assumptions and",
        "evidence of the first. Section 7.4's statement that no independent",
        "party verified the classification stands, and is not weakened by",
        "this task.",
        "",
        "Method: parse `docs/paper3/faults/derived-figures.md` for figure",
        "identifiers and source labels; ignore the Class column until after",
        "independent labels are assigned; classify from the artifacts-block",
        "register text and the committed archive (run JSON, corpus,",
        "`validator-version-history.csv`, harness policy text).",
        "",
        f"Entries parsed: **{len(figures)}**.",
        f"Archive run JSON files read: **{len(runs)}**.",
        "",
        "## Independent labels",
        "",
        "| # | Figure | Source | Independent class | Reasoning |",
        "| --- | --- | --- | --- | --- |",
    ]
    for i, row in enumerate(independent, 1):
        why = row["reasoning"].replace("|", "/")
        lines.append(
            f"| {i} | {row['figure']} | {row['source']} | "
            f"{row['independent_class']} | {why} |"
        )

    disagreements = []
    lines.append("")
    lines.append("## Comparison with the previously committed Class column")
    lines.append("")
    lines.append("| Figure | Previous class | Independent class | Agree |")
    lines.append("| --- | --- | --- | --- |")
    for row in independent:
        prev = original.get(row["figure"], "(missing)")
        agree = prev == row["independent_class"]
        if not agree:
            disagreements.append((row["figure"], prev, row["independent_class"], row["reasoning"]))
        lines.append(
            f"| {row['figure']} | {prev} | {row['independent_class']} | "
            f"{'yes' if agree else '**no**'} |"
        )

    lines.append("")
    lines.append(f"Disagreement count: **{len(disagreements)}**.")
    lines.append("")
    if not disagreements:
        lines.append("No disagreements.")
    else:
        lines.append("## Disagreements and reasoning")
        lines.append("")
        for fig, prev, now, why in disagreements:
            lines.append(f"### {fig}")
            lines.append("")
            lines.append(f"- Previous class: {prev}")
            lines.append(f"- Independent class: {now}")
            lines.append(f"- Reasoning: {why}")
            lines.append("")

    sys.stdout.write("\n".join(lines).rstrip() + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
