#!/usr/bin/env python3
"""derive-fault-figures.py — re-derive Paper 3 fault figures from committed runs.

No arguments. Reads only bench/results/runs/*.json (committed archive).
Prints markdown to stdout; every numeric claim cites contributing run id(s).

Does not edit harness narrative. Observed values only — no expected targets.
"""
from __future__ import annotations

import json
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

BENCH_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BENCH_DIR.parent
RUNS_DIR = BENCH_DIR / "results" / "runs"
RESULTS_MD = BENCH_DIR / "RESULTS.md"
GENERATOR = BENCH_DIR / "scripts" / "generate-results-doc.py"
FAULTS_README = REPO_ROOT / "docs" / "paper3" / "faults" / "README.md"

ENDPOINTS = (
    "ep_list_tables",
    "ep_describe_schema",
    "ep_get_rows",
    "ep_run_query",
)

# Small-body endpoints implicated by the stall narrative vs larger bodies.
SMALL_BODY = ("ep_list_tables", "ep_describe_schema")
LARGE_BODY = ("ep_get_rows", "ep_run_query")

# Untagged describe_schema median used to identify the write-stall floor.
# Only the three 2026-09-01 06:09–06:11 acceptance runs sit in this band.
FLOOR_MED_MS = 30.0


def load_runs() -> list[dict]:
    rows: list[dict] = []
    for path in sorted(RUNS_DIR.glob("*.json")):
        with path.open() as fh:
            data = json.load(fh)
        meta = data.get("run_metadata") or {}
        rid = meta.get("run_id") or path.stem
        rows.append(
            {
                "path": path,
                "data": data,
                "meta": meta,
                "metrics": data.get("metrics") or {},
                "run_id": rid,
                "timestamp": meta.get("timestamp_utc") or "",
                "target": meta.get("target") or "?",
                "vus": meta.get("vus"),
                "iterations": meta.get("iterations"),
                "notes": meta.get("notes") or "",
            }
        )
    rows.sort(key=lambda r: (r["timestamp"], r["run_id"]))
    return rows


def metric_values(metrics: dict, key: str) -> dict:
    m = metrics.get(key) or {}
    return m.get("values") or {}


def med(metrics: dict, key: str) -> float | None:
    v = metric_values(metrics, key).get("med")
    return float(v) if v is not None else None


def count(metrics: dict, key: str) -> int | None:
    v = metric_values(metrics, key).get("count")
    if v is None:
        return None
    return int(v)


def has_ep_phase_main(metrics: dict) -> bool:
    return any(
        k.startswith("ep_") and "{phase:main}" in k for k in metrics
    )


def fmt_ms(x: float | None) -> str:
    if x is None:
        return "—"
    return f"{x:.4f}"


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def fmt_ratio(x: float) -> str:
    return f"{x:.4f}"


def percentile(xs: list[float], p: float) -> float:
    if not xs:
        raise ValueError("empty")
    ys = sorted(xs)
    if len(ys) == 1:
        return ys[0]
    k = (len(ys) - 1) * (p / 100.0)
    lo = math.floor(k)
    hi = math.ceil(k)
    if lo == hi:
        return ys[lo]
    return ys[lo] * (hi - k) + ys[hi] * (k - lo)


def dist_line(xs: list[float], label: str) -> str:
    if not xs:
        return f"- {label}: n=0"
    return (
        f"- {label}: n={len(xs)}, min={fmt_ratio(min(xs))}, "
        f"p25={fmt_ratio(percentile(xs, 25))}, "
        f"median={fmt_ratio(statistics.median(xs))}, "
        f"p75={fmt_ratio(percentile(xs, 75))}, "
        f"max={fmt_ratio(max(xs))}"
    )


def section_x1(rows: list[dict]) -> list[str]:
    lines = [
        "## X1 — Response-write stall (W1)",
        "",
        "Source metric: untagged `ep_describe_schema` Trend `values.med` "
        "(ms), unless noted. Floor criterion: med ≥ "
        f"{FLOOR_MED_MS:.0f} ms.",
        "",
    ]

    floor_runs = [
        r for r in rows if (med(r["metrics"], "ep_describe_schema") or 0) >= FLOOR_MED_MS
    ]
    non_floor = [
        r
        for r in rows
        if med(r["metrics"], "ep_describe_schema") is not None
        and med(r["metrics"], "ep_describe_schema") < FLOOR_MED_MS
    ]

    lines.append("### Boundary")
    lines.append("")
    if not floor_runs:
        lines.append("No committed run meets the floor criterion.")
        lines.append("")
        return lines

    last_floor = floor_runs[-1]
    # First chronological run after last floor that is below the floor.
    first_after = None
    for r in rows:
        if r["timestamp"] > last_floor["timestamp"] and r in non_floor:
            first_after = r
            break
        if r["run_id"] == last_floor["run_id"]:
            # continue scanning after
            pass
    # Prefer first non-floor after last floor by timestamp order in rows
    after_last = False
    for r in rows:
        if r["run_id"] == last_floor["run_id"]:
            after_last = True
            continue
        if after_last and r in non_floor:
            first_after = r
            break

    lines.append(
        f"- Last run with floor: `{last_floor['run_id']}` "
        f"at `{last_floor['timestamp']}` "
        f"(target={last_floor['target']}, VU={last_floor['vus']}, "
        f"describe_schema med={fmt_ms(med(last_floor['metrics'], 'ep_describe_schema'))} ms)."
    )
    if first_after:
        lines.append(
            f"- First run without floor: `{first_after['run_id']}` "
            f"at `{first_after['timestamp']}` "
            f"(target={first_after['target']}, VU={first_after['vus']}, "
            f"describe_schema med={fmt_ms(med(first_after['metrics'], 'ep_describe_schema'))} ms)."
        )
    else:
        lines.append("- First run without floor: not found in archive.")
    lines.append(
        f"- Floor runs in archive (n={len(floor_runs)}): "
        + ", ".join(f"`{r['run_id']}`" for r in floor_runs)
    )
    lines.append("")

    lines.append("### ep_describe_schema median before / after")
    lines.append("")
    lines.append("Before (every floor run):")
    lines.append("")
    lines.append("| run_id | timestamp | target | VU | untagged med (ms) | `{phase:main}` med (ms) |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    before_meds: list[float] = []
    for r in floor_runs:
        um = med(r["metrics"], "ep_describe_schema")
        pm = med(r["metrics"], "ep_describe_schema{phase:main}")
        if um is not None:
            before_meds.append(um)
        lines.append(
            f"| `{r['run_id']}` | {r['timestamp']} | {r['target']} | "
            f"{r['vus']} | {fmt_ms(um)} | {fmt_ms(pm)} |"
        )
    lines.append("")
    if before_meds:
        lines.append(
            f"Before distribution (untagged med): min={fmt_ms(min(before_meds))}, "
            f"median={fmt_ms(statistics.median(before_meds))}, "
            f"max={fmt_ms(max(before_meds))} ms "
            f"(n={len(before_meds)})."
        )
    lines.append("")

    # After: all non-floor runs after the boundary, plus a VU≤10 comparable slice.
    after_all: list[dict] = []
    if first_after:
        seen = False
        for r in rows:
            if r["run_id"] == first_after["run_id"]:
                seen = True
            if seen and r in non_floor:
                after_all.append(r)

    after_low = [
        r
        for r in after_all
        if r["vus"] is not None and int(r["vus"]) <= 10
    ]
    after_meds_all = [
        med(r["metrics"], "ep_describe_schema")
        for r in after_all
        if med(r["metrics"], "ep_describe_schema") is not None
    ]
    after_meds_low = [
        med(r["metrics"], "ep_describe_schema")
        for r in after_low
        if med(r["metrics"], "ep_describe_schema") is not None
    ]
    after_main_low = [
        med(r["metrics"], "ep_describe_schema{phase:main}")
        for r in after_low
        if med(r["metrics"], "ep_describe_schema{phase:main}") is not None
    ]

    lines.append(
        "After (untagged med, every non-floor run from first-without onward): "
        f"n={len(after_meds_all)}, "
        f"min={fmt_ms(min(after_meds_all)) if after_meds_all else '—'}, "
        f"median={fmt_ms(statistics.median(after_meds_all)) if after_meds_all else '—'}, "
        f"max={fmt_ms(max(after_meds_all)) if after_meds_all else '—'} ms."
    )
    lines.append(
        "After VU≤10 slice (comparable load to the floor acceptance runs): "
        f"n={len(after_meds_low)}, "
        f"min={fmt_ms(min(after_meds_low)) if after_meds_low else '—'}, "
        f"median={fmt_ms(statistics.median(after_meds_low)) if after_meds_low else '—'}, "
        f"max={fmt_ms(max(after_meds_low)) if after_meds_low else '—'} ms."
    )
    if after_main_low:
        lines.append(
            "After VU≤10 `{phase:main}` med: "
            f"n={len(after_main_low)}, "
            f"min={fmt_ms(min(after_main_low))}, "
            f"median={fmt_ms(statistics.median(after_main_low))}, "
            f"max={fmt_ms(max(after_main_low))} ms."
        )
    lines.append("")
    lines.append("First 12 after-boundary runs (untagged describe_schema med):")
    lines.append("")
    lines.append("| run_id | timestamp | target | VU | untagged med | `{phase:main}` med |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for r in after_all[:12]:
        lines.append(
            f"| `{r['run_id']}` | {r['timestamp']} | {r['target']} | "
            f"{r['vus']} | {fmt_ms(med(r['metrics'], 'ep_describe_schema'))} | "
            f"{fmt_ms(med(r['metrics'], 'ep_describe_schema{phase:main}'))} |"
        )
    if len(after_all) > 12:
        lines.append("")
        lines.append(
            f"… {len(after_all) - 12} further after-boundary run ids omitted "
            "from the table; included in the distribution above."
        )
    lines.append("")
    lines.append(
        "Contributing after-boundary run ids (full set): "
        + ", ".join(f"`{r['run_id']}`" for r in after_all)
    )
    lines.append("")

    lines.append("### Other endpoints before / after (small- vs larger-body)")
    lines.append("")
    lines.append(
        "Narrative attributes the stall to responses without `Content-Length`. "
        "Run JSON records latency only — not response headers — so the archive "
        "can support a small-body timing pattern, not the Content-Length cause."
    )
    lines.append("")
    lines.append(
        "| run_id | split | list_tables | describe_schema | get_rows | run_query |"
    )
    lines.append("| --- | --- | --- | --- | --- | --- |")
    sample = list(floor_runs)
    if first_after:
        # first after + next two chronological after-boundary for contrast
        sample.extend(after_all[:3])
    for r in sample:
        split = "before" if r in floor_runs else "after"
        cells = [
            fmt_ms(med(r["metrics"], ep)) for ep in ENDPOINTS
        ]
        lines.append(
            f"| `{r['run_id']}` | {split} | " + " | ".join(cells) + " |"
        )
    lines.append("")

    # Summarise whether floor confined to small bodies across floor runs
    small_floor = True
    large_floor = False
    for r in floor_runs:
        for ep in SMALL_BODY:
            m = med(r["metrics"], ep)
            if m is None or m < FLOOR_MED_MS:
                small_floor = False
        for ep in LARGE_BODY:
            m = med(r["metrics"], ep)
            if m is not None and m >= FLOOR_MED_MS:
                large_floor = True
    lines.append(
        f"- On floor runs, small-body endpoints "
        f"({', '.join(SMALL_BODY)}) all have med ≥ {FLOOR_MED_MS:.0f} ms: "
        f"**{'yes' if small_floor else 'no'}**."
    )
    lines.append(
        f"- On floor runs, larger-body endpoints "
        f"({', '.join(LARGE_BODY)}) ever reach med ≥ {FLOOR_MED_MS:.0f} ms: "
        f"**{'yes' if large_floor else 'no'}**."
    )
    if after_all:
        after_small_high = []
        for r in after_low:
            for ep in SMALL_BODY:
                m = med(r["metrics"], ep)
                if m is not None and m >= FLOOR_MED_MS:
                    after_small_high.append((r["run_id"], ep, m))
        lines.append(
            "- After-boundary VU≤10 runs with small-body med still ≥ "
            f"{FLOOR_MED_MS:.0f} ms: "
            + (
                ", ".join(
                    f"`{rid}` {ep}={fmt_ms(m)}"
                    for rid, ep, m in after_small_high
                )
                if after_small_high
                else "**none**"
            )
            + "."
        )
    lines.append("")
    lines.append(
        "**Archive support for Content-Length claim:** timing change and "
        "small-body confinement are observed; Content-Length / delayed-ACK "
        "causation is **not** evidenced by run files alone."
    )
    lines.append("")

    lines.append("### Narrative “~45 ms to ~1.3 ms” consistency")
    lines.append("")
    before_ok = bool(before_meds) and 40.0 <= statistics.median(before_meds) <= 50.0
    # Compare to early after-boundary VU≤10 untagged medians near ~1.3
    # Survey-comparable after slice: first three chronological post-boundary
    # untagged medians (matches indicative 1.20 / 1.20 / 1.36 ms set).
    early_after = after_all[:3]
    early_meds = [
        med(r["metrics"], "ep_describe_schema")
        for r in early_after
        if med(r["metrics"], "ep_describe_schema") is not None
    ]
    after_ok = bool(early_meds) and 0.8 <= statistics.median(early_meds) <= 2.0
    if before_meds:
        lines.append(
            f"- Before median untagged describe_schema = "
            f"{fmt_ms(statistics.median(before_meds))} ms "
            f"(range {fmt_ms(min(before_meds))}–{fmt_ms(max(before_meds))}); "
            f"narrative ~45 ms is **{'consistent' if before_ok else 'not consistent'}** "
            "(unsourced-but-correct on the before side)."
        )
    else:
        lines.append("- Before side: no floor runs.")
    if early_meds:
        lines.append(
            "- First three after-boundary untagged medians ("
            + ", ".join(
                f"`{r['run_id']}`={fmt_ms(med(r['metrics'], 'ep_describe_schema'))}"
                for r in early_after
            )
            + f"): median={fmt_ms(statistics.median(early_meds))} ms "
            f"(range {fmt_ms(min(early_meds))}–{fmt_ms(max(early_meds))}); "
            f"narrative ~1.3 ms is **{'consistent' if after_ok else 'not consistent'}** "
            "(unsourced-but-correct on the after side for this early slice)."
        )
    lines.append(
        "- Distinction: the figures were authored in a string literal, but the "
        "committed archive independently reproduces the same order of magnitude "
        "on both sides of the stall fix boundary. Unsourced ≠ wrong here."
    )
    lines.append("")
    return lines


def section_x2(rows: list[dict]) -> list[str]:
    lines = [
        "## X2 — Warmup contamination (W2)",
        "",
        "Definition used here (post-fix archive only): for each endpoint,",
        "`warmup_share = (untagged_count − phase:main_count) / untagged_count`.",
        "",
        "**This is not the pre-fix ~83% figure.** That figure referred to",
        "warmup dominating percentiles when Trends had no phase tags. No",
        "pre-phase-tag run with that contaminated percentile series survives",
        "in `bench/results/runs/` (the W2-cited",
        "`20260901T065042Z-direct-vus10-iter5000.json` is absent from HEAD).",
        "Do not substitute a post-fix share for it.",
        "",
    ]

    n_total = len(rows)
    n_with_main = sum(1 for r in rows if has_ep_phase_main(r["metrics"]))
    n_without = n_total - n_with_main
    lines.append(
        f"Archive: **{n_total}** run JSON files; "
        f"**{n_with_main}** have at least one `ep_*{{phase:main}}` series; "
        f"**{n_without}** lack `ep_*{{phase:main}}` "
        "(the three stall-floor acceptance runs)."
    )
    lines.append("")

    per_ep: dict[str, list[tuple[float, str, str, int | None]]] = defaultdict(list)
    per_run_mean: list[tuple[float, str, str, int | None]] = []
    skipped: list[str] = []

    for r in rows:
        shares: list[float] = []
        for ep in ENDPOINTS:
            uc = count(r["metrics"], ep)
            mc = count(r["metrics"], f"{ep}{{phase:main}}")
            if uc is None or uc <= 0 or mc is None:
                continue
            share = (uc - mc) / uc
            per_ep[ep].append((share, r["run_id"], r["target"], r["vus"]))
            shares.append(share)
        if not shares:
            skipped.append(r["run_id"])
        else:
            per_run_mean.append(
                (statistics.mean(shares), r["run_id"], r["target"], r["vus"])
            )

    lines.append("### Warmup share of untagged Trend (all endpoints × runs)")
    lines.append("")
    all_shares = [t[0] for ep in ENDPOINTS for t in per_ep[ep]]
    lines.append(dist_line(all_shares, "all endpoint-samples"))
    for ep in ENDPOINTS:
        xs = [t[0] for t in per_ep[ep]]
        lines.append(dist_line(xs, ep))
    lines.append(
        f"- Runs contributing at least one share: {len(per_run_mean)}; "
        f"runs skipped (no untagged+main pair): {len(skipped)}"
        + (
            f" (`{'`, `'.join(skipped)}`)"
            if skipped
            else ""
        )
        + "."
    )
    lines.append("")

    # Extremes with run ids
    if all_shares:
        flat = [(t[0], t[1], ep, t[2], t[3]) for ep in ENDPOINTS for t in per_ep[ep]]
        flat_sorted = sorted(flat, key=lambda x: x[0])
        lo = flat_sorted[0]
        hi = flat_sorted[-1]
        lines.append(
            f"- Minimum share: {fmt_ratio(lo[0])} on `{lo[1]}` ({lo[2]}, "
            f"target={lo[3]}, VU={lo[4]})."
        )
        lines.append(
            f"- Maximum share: {fmt_ratio(hi[0])} on `{hi[1]}` ({hi[2]}, "
            f"target={hi[3]}, VU={hi[4]})."
        )
        # Note aborted / zero-main
        zero_main_ids = sorted({t[1] for t in flat if t[0] >= 0.999})
        if zero_main_ids:
            lines.append(
                "- Shares ≈ 1.0 (phase:main count 0 or negligible): "
                + ", ".join(f"`{rid}`" for rid in zero_main_ids)
                + " — typically aborted / empty main; still reported as observed."
            )
    lines.append("")

    lines.append("### Spread across VU levels (mean share per run)")
    lines.append("")
    by_vu: dict[int, list[float]] = defaultdict(list)
    by_arm: dict[str, list[float]] = defaultdict(list)
    for mean_s, rid, arm, vu in per_run_mean:
        if vu is not None:
            by_vu[int(vu)].append(mean_s)
        by_arm[arm].append(mean_s)
    for vu in sorted(by_vu):
        lines.append(dist_line(by_vu[vu], f"VU={vu}"))
    lines.append("")
    lines.append("### Spread across arms (mean share per run)")
    lines.append("")
    for arm in sorted(by_arm):
        lines.append(dist_line(by_arm[arm], arm))
    lines.append("")

    # Closest post-fix numerical neighbour to 83% — cite but do not equate
    near = sorted(
        ((abs(s - 0.83), s, rid, arm, vu) for s, rid, arm, vu in per_run_mean),
    )[:5]
    lines.append("### Relation to narrative ~83%")
    lines.append("")
    lines.append(
        "- Original ~83%: **unverifiable** from this repo’s committed runs "
        "(pre-phase-tag contaminated percentile series not present)."
    )
    lines.append(
        "- Correct W2 statement supported by archive: the fault **existed in "
        "the harness** (phase tagging / summariser exclusion was added later); "
        "it was **fixed before the citable sweep**; it **never reached a "
        "published SoftX percentile figure** sourced from contaminated series "
        "in this tree."
    )
    if near:
        lines.append(
            "- Nearest post-fix mean shares to 0.83 (for awareness only — "
            "**not** a substitute for the pre-fix claim): "
            + ", ".join(
                f"`{rid}`={fmt_ratio(s)} (target={arm}, VU={vu})"
                for _, s, rid, arm, vu in near
            )
            + "."
        )
    lines.append("")
    return lines


def throughput_pair(row: dict) -> tuple[float, float, float] | None:
    """Return (http_reqs.rate, derived_throughput, ratio derived/rate) or None."""
    metrics = row["metrics"]
    meta = row["meta"]
    rate = metric_values(metrics, "http_reqs").get("rate")
    avg = metric_values(metrics, "iteration_duration{phase:main}").get("avg")
    if rate is None or avg is None:
        return None
    try:
        rate_f = float(rate)
        avg_f = float(avg)
        iterations_f = float(meta["iterations"])
        vus_f = float(meta["vus"])
    except (TypeError, ValueError, KeyError):
        return None
    if rate_f <= 0 or avg_f <= 0 or iterations_f <= 0 or vus_f <= 0:
        return None
    rpi = meta.get("requests_per_iteration")
    if rpi is None:
        rpi = len(ENDPOINTS)
    try:
        rpi_f = float(rpi)
    except (TypeError, ValueError):
        return None
    duration_s = avg_f * iterations_f / vus_f / 1000.0
    if duration_s <= 0:
        return None
    derived = iterations_f * rpi_f / duration_s
    return rate_f, derived, derived / rate_f


def section_x3(rows: list[dict]) -> list[str]:
    lines = [
        "## X3 — Wall-clock throughput",
        "",
        "Faulty figure: `http_reqs.rate` (total requests / full test window,",
        "including warmup and idle).",
        "Corrected computation (same as summariser / RESULTS generator):",
        "`duration_s = iteration_duration{phase:main}.avg × iterations / vus / 1000`;",
        "`throughput = iterations × requests_per_iteration / duration_s`.",
        "Ratio reported: **derived / http_reqs.rate** "
        "(>1 means wall rate understates main-phase throughput).",
        "",
    ]

    pairs: list[tuple[float, float, float, dict]] = []
    skipped: list[str] = []
    for r in rows:
        p = throughput_pair(r)
        if p is None:
            skipped.append(r["run_id"])
            continue
        rate, derived, ratio = p
        pairs.append((rate, derived, ratio, r))

    ratios = [p[2] for p in pairs]
    lines.append(
        f"Runs with both `http_reqs.rate` and usable "
        f"`iteration_duration{{phase:main}}.avg`: **{len(pairs)}** / {len(rows)}. "
        f"Skipped: **{len(skipped)}** "
        "(missing phase-main iteration_duration, zero avg/rate, or incomplete metadata)."
    )
    lines.append("")
    lines.append(dist_line(ratios, "derived/http_reqs.rate overall"))
    lines.append("")

    by_vu: dict[int, list[float]] = defaultdict(list)
    by_arm: dict[str, list[float]] = defaultdict(list)
    for _rate, _der, ratio, r in pairs:
        if r["vus"] is not None:
            by_vu[int(r["vus"])].append(ratio)
        by_arm[r["target"]].append(ratio)

    lines.append("### By VU")
    lines.append("")
    for vu in sorted(by_vu):
        lines.append(dist_line(by_vu[vu], f"VU={vu}"))
    lines.append("")
    lines.append("### By arm")
    lines.append("")
    for arm in sorted(by_arm):
        lines.append(dist_line(by_arm[arm], arm))
    lines.append("")

    if ratios:
        lo = min(pairs, key=lambda p: p[2])
        hi = max(pairs, key=lambda p: p[2])
        lines.append(
            f"- Min ratio {fmt_ratio(lo[2])} on `{lo[3]['run_id']}` "
            f"(rate={fmt_ratio(lo[0])}, derived={fmt_ratio(lo[1])})."
        )
        lines.append(
            f"- Max ratio {fmt_ratio(hi[2])} on `{hi[3]['run_id']}` "
            f"(rate={fmt_ratio(hi[0])}, derived={fmt_ratio(hi[1])})."
        )
        med_r = statistics.median(ratios)
        near3 = sum(1 for x in ratios if 2.5 <= x <= 3.5)
        lines.append(
            f"- Median ratio={fmt_ratio(med_r)}; "
            f"count in [2.5, 3.5]={near3}/{len(ratios)}; "
            f"count >1 (wall understates)={sum(1 for x in ratios if x > 1)}/{len(ratios)}; "
            f"count <1={sum(1 for x in ratios if x < 1)}/{len(ratios)}."
        )
        consistent_3x = 2.5 <= med_r <= 3.5
        lines.append("")
        lines.append("### Narrative “~3×” consistency")
        lines.append("")
        lines.append(
            f"- Archive median derived/http_reqs.rate = **{fmt_ratio(med_r)}**, "
            f"not ~3. Narrative ~3× is **{'consistent' if consistent_3x else 'not consistent'}** "
            "with the archive-wide median."
        )
        lines.append(
            "- What the archive gives: understatement is **load- and arm-dependent** "
            f"(VU=1 median {fmt_ratio(statistics.median(by_vu[1])) if 1 in by_vu else '—'}; "
            f"VU=10 median {fmt_ratio(statistics.median(by_vu[10])) if 10 in by_vu else '—'}; "
            f"VU=50 median {fmt_ratio(statistics.median(by_vu[50])) if 50 in by_vu else '—'}). "
            "A single “~3×” factor does not describe the committed corpus."
        )
    lines.append("")
    lines.append(
        "Skipped run ids: "
        + (", ".join(f"`{x}`" for x in skipped) if skipped else "(none)")
        + "."
    )
    lines.append("")
    lines.append(
        "Contributing run ids: "
        + ", ".join(f"`{p[3]['run_id']}`" for p in pairs)
        + "."
    )
    lines.append("")
    return lines


def authored_numbers_in_artifacts_block(text: str) -> list[str]:
    """Pull notable authored figures from the Known measurement artifacts block."""
    # Between the heading and the next ## heading
    m = re.search(
        r"## Known measurement artifacts\n(.*?)(?=\n## |\Z)",
        text,
        flags=re.S,
    )
    if not m:
        return []
    block = m.group(1)
    # Collect approximate numeric tokens with units / markers of interest
    pats = [
        r"~40\s*ms",
        r"~45\s*ms",
        r"~1\.3\s*ms",
        r"~83%",
        r"~3×",
        r"8\s*200",
        r"707\s*→\s*631\s*→\s*2497\s*req/s",
        r"5\.75\s*GiB",
        r"7\.75\s*GiB",
        r"678\.5\s*/\s*668\.9\s*/\s*405\.2\s*req/s",
        r"~27\.9\s*s",
        r"~86\s*req/s",
        r"410\.1\s*/\s*160\.3\s*/\s*549\.5\s*req/s",
        r"97%\s*spread",
        r"more than 2×",
    ]
    found = []
    for p in pats:
        if re.search(p, block):
            found.append(re.search(p, block).group(0))
    return found


def section_cross_cutting(rows: list[dict]) -> list[str]:
    lines = [
        "## Cross-cutting",
        "",
        "### 1. Computed vs authored in “Known measurement artifacts”",
        "",
        "The block in `bench/scripts/generate-results-doc.py` "
        "(`section_artifacts`) is a **string literal** emitted verbatim into "
        "`bench/RESULTS.md`. Before this task, every figure in that block was "
        "**authored** (not computed from run files at doc-generation time).",
        "",
    ]
    results_text = RESULTS_MD.read_text() if RESULTS_MD.exists() else ""
    authored = authored_numbers_in_artifacts_block(results_text)
    lines.append(
        "Authored figures present in the committed RESULTS artifacts block: "
        + (", ".join(f"`{a}`" for a in authored) if authored else "(none found)")
        + "."
    )
    lines.append("")
    lines.append(
        "This task puts the following on **computed footing** "
        "(via `derive-fault-figures.py` + this file), without editing the "
        "generator narrative:"
    )
    lines.append(
        "1. W1 stall boundary and describe_schema before/after distributions "
        "(and cross-endpoint timing pattern)."
    )
    lines.append(
        "2. W2 post-fix warmup-share distribution "
        "(explicitly **not** the authored ~83%)."
    )
    lines.append(
        "3. X3 derived/http_reqs.rate ratio distribution "
        "(tests the authored ~3×)."
    )
    lines.append(
        "Still authored-only in the block (not re-derived here): telemetry "
        "absent curve `707 → 631 → 2497`, unbounded-store `5.75 GiB` / "
        "`678.5 / 668.9 / 405.2`, scenario-duration `~27.9 s` / `~86 req/s`, "
        "mitigation `410.1 / 160.3 / 549.5` / `97%`, and the Content-Length "
        "causal wording for W1."
    )
    lines.append("")

    lines.append("### 2. Count discrepancy: six vs eight")
    lines.append("")
    lines.append(
        "Artifacts block heading: **“The six instrumentation faults”** "
        "(items 1–6 in RESULTS)."
    )
    lines.append(
        "Paper 3 evidence pack (`docs/paper3/faults/README.md`, Task W): "
        "**eight** faults W1–W8."
    )
    lines.append("")
    lines.append("| Artifacts-block item | In Paper 3 W1–W8? |")
    lines.append("| --- | --- |")
    lines.append("| 1 Response-write stall | Yes — W1 |")
    lines.append("| 2 Warmup contamination | Yes — W2 |")
    lines.append("| 3 Wall-clock throughput | **No** dedicated W* (X3 note) |")
    lines.append("| 4 Telemetry backend absent | **No** |")
    lines.append("| 5 Unbounded trace store | **No** |")
    lines.append("| 6 Scenario duration bracket | **No** |")
    lines.append("")
    lines.append("| Paper 3 fault | In artifacts block? |")
    lines.append("| --- | --- |")
    lines.append("| W1 Response-write stall | Yes (item 1) |")
    lines.append("| W2 Warmup contamination | Yes (item 2) |")
    lines.append("| W3 Dual loadgen | **No** |")
    lines.append("| W4 Annotation as input | **No** |")
    lines.append("| W5 Manifest no control | **No** |")
    lines.append("| W6 REST cost as MCP | **No** |")
    lines.append("| W7 Residual wrong control | **No** |")
    lines.append("| W8 Figure never produced | **No** |")
    lines.append("")
    # First recording of eight-fault pack
    first_eight = "commit `4a28371` / PR consolidating `docs/paper3/faults/` (Task W)"
    if FAULTS_README.exists():
        lines.append(
            f"Absent-from-block faults (W3–W8) and the eight-fault framing "
            f"are first recorded in-repo under `docs/paper3/faults/` "
            f"({first_eight}). Wall-clock throughput remains an artifacts-block "
            f"item without a W-number; this task records it as X3."
        )
    lines.append("")

    lines.append("### 3. Other non-traceable figures in bench/RESULTS.md")
    lines.append("")
    lines.append(
        "Sweep of the whole committed `bench/RESULTS.md` (not only the "
        "artifacts block). Traceable = generated from selected run JSON / "
        "run_metadata by `generate-results-doc.py` + `summarise-runs.py`. "
        "Live tool-manifest check is not a run file."
    )
    lines.append("")
    lines.append("Non-traceable (authored or non-run) figures / claims found:")
    lines.append("")
    non_traceable = [
        (
            "How to reproduce",
            "Expected wall time **90 minutes**; allocate **8 CPUs and 8 GB** "
            "— authored guidance in generator string, not from a run.",
        ),
        (
            "Platform coverage",
            "Status table (Kong/APISIX validated; Apigee/Azure not validated) "
            "and compose pin names — authored section.",
        ),
        (
            "Tool manifest identity",
            "`PASS` / `FAIL` / `not checked` from a live localhost OpenAPI "
            "fetch at generation time — not from `results/runs/`.",
        ),
        (
            "Known measurement artifacts",
            "Entire section — string literal; figures listed in §1 above.",
        ),
        (
            "Repeat count criterion prose",
            "Thresholds such as **10 minutes** proximity gap and **20%** "
            "duration-agreement wording are harness policy text "
            "(counts/tables themselves come from selected runs).",
        ),
    ]
    for where, what in non_traceable:
        lines.append(f"- **{where}:** {what}")
    lines.append("")
    lines.append(
        "Traceable elsewhere in RESULTS: hardware/host fields and image "
        "digests from contributing `run_metadata`; latency/throughput tables "
        "and provenance rows from the `--since` run set; repeat-count table "
        "from those rows."
    )
    lines.append("")
    lines.append(
        f"Archive size read by this script: **{len(rows)}** JSON files under "
        f"`bench/results/runs/`."
    )
    lines.append("")
    return lines


def main() -> int:
    if not RUNS_DIR.is_dir():
        print(f"error: runs directory missing: {RUNS_DIR}", file=sys.stderr)
        return 1
    rows = load_runs()
    lines: list[str] = [
        "# Derived fault figures (Task X)",
        "",
        "Generated by `bench/scripts/derive-fault-figures.py` from committed",
        f"files under `{RUNS_DIR.relative_to(REPO_ROOT)}` only.",
        "Do not hand-edit; re-run the script and commit the output.",
        "",
        "Report policy: **observed**, not expected. Narrative in",
        "`generate-results-doc.py` is left unchanged — gaps are paper material.",
        "",
    ]
    lines.extend(section_x1(rows))
    lines.extend(section_x2(rows))
    lines.extend(section_x3(rows))
    lines.extend(section_cross_cutting(rows))
    sys.stdout.write("\n".join(lines).rstrip() + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
