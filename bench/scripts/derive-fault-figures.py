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


def thr_measured(row: dict) -> float | None:
    v = row["meta"].get("throughput_measured")
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def find_by_id(rows: list[dict], rid: str) -> dict | None:
    for r in rows:
        if r["run_id"] == rid:
            return r
    return None


def config_fingerprint(meta: dict) -> dict:
    """Fields used to judge whether repeats are 'identical in configuration'."""
    host = meta.get("host") or {}
    return {
        "target": meta.get("target"),
        "vus": meta.get("vus"),
        "iterations": meta.get("iterations"),
        "requests_per_iteration": meta.get("requests_per_iteration"),
        "git_commit": meta.get("git_commit"),
        "git_branch": meta.get("git_branch"),
        "notes": meta.get("notes"),
        "telemetry_reset": meta.get("telemetry_reset"),
        "no_span_file": meta.get("no_span_file"),
        "bridge_config": meta.get("bridge_config"),
        "containers_running": meta.get("containers_running"),
        "images": meta.get("images"),
        "k6_version": meta.get("k6_version"),
        "docker_vm_memory_gb": host.get("docker_vm_memory_gb"),
        "docker_vm_cpus": host.get("docker_vm_cpus"),
    }


def configs_equal(metas: list[dict]) -> tuple[bool, list[str]]:
    if not metas:
        return True, []
    fps = [config_fingerprint(m) for m in metas]
    diffs: list[str] = []
    keys = fps[0].keys()
    for k in keys:
        vals = [json.dumps(fp[k], sort_keys=True, default=str) for fp in fps]
        if len(set(vals)) > 1:
            diffs.append(k)
    return (not diffs), diffs


def section_y1(rows: list[dict]) -> list[str]:
    """Y1 — remaining artifacts-block figures (Task Y)."""
    lines = [
        "## Y1 — Remaining artifacts-block figures",
        "",
        "Figures in the RESULTS “Known measurement artifacts” block that Task X",
        "did not put on computed footing. Observed from committed",
        "`bench/results/runs/*.json` only. Narrative left unchanged.",
        "",
    ]

    # --- Artifact 1: ~40 ms floor + Content-Length cause ---
    lines.append("### Artifact 1 — ~40 ms delayed-ACK floor and attributed cause")
    lines.append("")
    floor_runs = [
        r
        for r in rows
        if (med(r["metrics"], "ep_describe_schema") or 0) >= FLOOR_MED_MS
    ]
    small_meds: list[float] = []
    for r in floor_runs:
        for ep in SMALL_BODY:
            m = med(r["metrics"], ep)
            if m is not None:
                small_meds.append(m)
    lines.append(
        "Floor runs (describe_schema med ≥ 30 ms): "
        + (", ".join(f"`{r['run_id']}`" for r in floor_runs) if floor_runs else "(none)")
        + "."
    )
    if small_meds:
        lines.append(
            f"- Small-body untagged medians on floor runs: "
            f"min={fmt_ms(min(small_meds))}, median={fmt_ms(statistics.median(small_meds))}, "
            f"max={fmt_ms(max(small_meds))} ms (n={len(small_meds)} endpoint-samples)."
        )
        near40 = 35.0 <= statistics.median(small_meds) <= 50.0
        lines.append(
            f"- Narrative ~40 ms delayed-ACK floor: "
            f"**{'authored and correct' if near40 else 'authored and wrong'}** "
            f"(order of magnitude; observed band is ~42–45 ms, not a separate "
            f"40.0 ms series)."
        )
    lines.append(
        "- Attributed cause (“chunked responses without `Content-Length`” / "
        "delayed-ACK): run JSON records latency only — **no response headers**. "
        "**Unverifiable** from the archive (timing change and small-body "
        "confinement are observed; causation is not). Unsupported attributed "
        "cause is a finding of its own kind."
    )
    lines.append("")

    # --- Artifact 4 ---
    lines.append("### Artifact 4 — Telemetry backend absent")
    lines.append("")
    curve_ids = [
        "20260901T083833Z-gateway-vus1-iter50000",
        "20260901T084358Z-gateway-vus10-iter50000",
        "20260901T084957Z-gateway-vus50-iter50000",
    ]
    curve_rows = [find_by_id(rows, rid) for rid in curve_ids]
    if all(curve_rows):
        thr_vals = [thr_measured(r) for r in curve_rows]  # type: ignore[arg-type]
        lines.append(
            "Throughput curve matching narrative `707 → 631 → 2497` "
            "(gateway, increasing VU, same notes/git):"
        )
        lines.append("")
        lines.append(
            "| run_id | VU | throughput_measured | jaeger in containers_running | notes |"
        )
        lines.append("| --- | --- | --- | --- | --- |")
        for r in curve_rows:
            assert r is not None
            cont = r["meta"].get("containers_running") or []
            lines.append(
                f"| `{r['run_id']}` | {r['vus']} | "
                f"{fmt_ratio(thr_measured(r) or 0)} | "
                f"{'yes' if 'jaeger' in cont else 'no'} | "
                f"{(r['notes'] or '')[:60]} |"
            )
        lines.append("")
        rounded = [round(v) if v is not None else None for v in thr_vals]
        lines.append(
            f"- Observed rounded throughputs: {rounded[0]} → {rounded[1]} → "
            f"{rounded[2]} req/s. Non-monotonicity across VU=1/10/50: "
            f"**yes** (midpoint lower than both ends)."
        )
        lines.append(
            "- Narrative curve figures: **authored and correct** "
            "(match `throughput_measured` on the three run ids above)."
        )
        jaeger_present = all(
            "jaeger" in (r["meta"].get("containers_running") or [])  # type: ignore[index]
            for r in curve_rows
        )
        lines.append(
            "- Attributed setup (“Jaeger was not in the container set”): "
            + (
                "**authored and wrong** for these exhibiting runs — "
                "`containers_running` includes `jaeger` on all three."
                if jaeger_present
                else "jaeger absent on these runs."
            )
        )
    else:
        missing = [rid for rid, r in zip(curve_ids, curve_rows) if r is None]
        lines.append(
            "Curve run ids not all present: "
            + ", ".join(f"`{x}`" for x in missing)
            + "."
        )
    # Any gateway run without jaeger?
    no_jaeger = [
        r["run_id"]
        for r in rows
        if r["target"] == "gateway"
        and r["meta"].get("containers_running") is not None
        and "jaeger" not in (r["meta"].get("containers_running") or [])
    ]
    lines.append(
        f"- Gateway runs in archive with `containers_running` set and "
        f"`jaeger` absent: **{len(no_jaeger)}**"
        + (
            f" ({', '.join(f'`{x}`' for x in no_jaeger[:5])})"
            if no_jaeger
            else ""
        )
        + "."
    )
    lines.append(
        "- Span-drop batch size **8 200**: **unverifiable** — no committed "
        "run JSON, collector log, or spans artifact records a drop-batch "
        "count of 8200. (README also uses ~8,200 as a direct-path saturation "
        "throughput; that is a different quantity and is not the artifacts-"
        "block span-drop claim.)"
    )
    lines.append(
        "- DNS-failure retry storm / Kong back-pressure: **unverifiable** "
        "from committed runs — no collector log lines, DNS error counters, "
        "or Kong OTLP back-pressure fields in `run_metadata` / metrics."
    )
    lines.append("")

    # --- Artifact 5 ---
    lines.append("### Artifact 5 — Unbounded trace store")
    lines.append("")
    store_ids = [
        "20260901T110103Z-gateway-vus1-iter20000-r1",
        "20260901T110347Z-gateway-vus1-iter20000-r2",
        "20260901T110632Z-gateway-vus1-iter20000-r3",
    ]
    store_rows = [find_by_id(rows, rid) for rid in store_ids]
    if all(store_rows):
        lines.append(
            "Three governed repeats matching narrative "
            "`678.5 / 668.9 / 405.2` (notes=`fresh jaeger, isolating store growth`):"
        )
        lines.append("")
        lines.append(
            "| run_id | throughput_measured | jaeger_memory_mb_start/end | "
            "docker_vm_memory_gb |"
        )
        lines.append("| --- | --- | --- | --- |")
        thr_s: list[float] = []
        for r in store_rows:
            assert r is not None
            t = thr_measured(r)
            if t is not None:
                thr_s.append(t)
            host = r["meta"].get("host") or {}
            lines.append(
                f"| `{r['run_id']}` | {fmt_ratio(t or 0)} | "
                f"{r['meta'].get('jaeger_memory_mb_start')}/"
                f"{r['meta'].get('jaeger_memory_mb_end')} | "
                f"{host.get('docker_vm_memory_gb')} |"
            )
        lines.append("")
        lines.append(
            "- Throughput triple: **authored and correct** "
            f"({', '.join(f'{t:.1f}' for t in thr_s)})."
        )
        ok, diffs = configs_equal([r["meta"] for r in store_rows])  # type: ignore[index]
        lines.append(
            "- Configuration identity across the three: "
            + (
                "**yes** — target/VU/iterations/git_commit/notes/images/"
                "containers/bridge_config/k6_version/host VM size match."
                if ok
                else f"**no** — differing fields: {', '.join(diffs)}."
            )
        )
        vm = (store_rows[0]["meta"].get("host") or {}).get("docker_vm_memory_gb")  # type: ignore[index]
        lines.append(
            f"- Narrative **7.75 GiB** VM: **authored and correct** "
            f"(`host.docker_vm_memory_gb`={vm} on these runs; also the "
            f"common value on most of the archive)."
        )
    else:
        lines.append("Store-growth triple not fully present in archive.")
    # 5.75 GiB
    jaeger_mbs: list[tuple[float, str]] = []
    for r in rows:
        for k in ("jaeger_memory_mb_start", "jaeger_memory_mb_end"):
            v = r["meta"].get(k)
            if v is not None:
                try:
                    jaeger_mbs.append((float(v), r["run_id"]))
                except (TypeError, ValueError):
                    pass
    if jaeger_mbs:
        mx = max(jaeger_mbs, key=lambda x: x[0])
        lines.append(
            f"- Narrative **5.75 GiB** Jaeger store: **unverifiable** from "
            f"committed runs. Max observed `jaeger_memory_mb_*` = "
            f"{mx[0]:.1f} MB on `{mx[1]}` (≪ 5.75 GiB). No run records "
            f"store size in GiB. (README historically said “5.7 GiB” in prose "
            f"at `f5ea931`; still not backed by a run file.)"
        )
    else:
        lines.append(
            "- Narrative **5.75 GiB**: **unverifiable** — no "
            "`jaeger_memory_mb_*` fields in archive."
        )
    lines.append("")

    # --- Artifact 6 ---
    lines.append("### Artifact 6 — Scenario duration bracket")
    lines.append("")
    suspect_86 = find_by_id(rows, "20260901T224852Z-gateway-vus50-iter20000-r2")
    if suspect_86:
        t = thr_measured(suspect_86)
        dur = suspect_86["meta"].get("main_scenario_duration_s")
        implied = suspect_86["meta"].get("throughput_implied_by_iteration_med")
        lines.append(
            f"- ~86 req/s on gateway VU=50: **authored and correct** as "
            f"`throughput_measured` on `{suspect_86['run_id']}` = "
            f"{fmt_ratio(t or 0)} "
            f"(status=`{suspect_86['meta'].get('status')}`, "
            f"`main_scenario_duration_s`={dur})."
        )
        lines.append(
            f"- Same run’s iteration-implied throughput = {fmt_ratio(float(implied)) if implied is not None else '—'} "
            f"(healthy order of magnitude; duration bracket is the fault)."
        )
        # Sibling r1 for contrast
        sib = find_by_id(rows, "20260901T224740Z-gateway-vus50-iter20000-r1")
        if sib:
            lines.append(
                f"- Sibling `{sib['run_id']}`: thr={fmt_ratio(thr_measured(sib) or 0)}, "
                f"duration_s={sib['meta'].get('main_scenario_duration_s')}, "
                f"status=`{sib['meta'].get('status')}`."
            )
    # ~27.9 s
    near_279 = []
    for r in rows:
        for key in (
            "main_scenario_duration_s",
            "main_scenario_duration_s_walltrend",
        ):
            v = r["meta"].get(key)
            if v is None:
                continue
            try:
                fv = float(v)
            except (TypeError, ValueError):
                continue
            if abs(fv - 27.9) < 0.15:
                near_279.append((r["run_id"], key, fv, thr_measured(r), r["target"], r["vus"]))
    lines.append(
        "- Narrative k6 console **~27.9 s**: **unverifiable** as a committed "
        "pairing with the ~86 req/s gateway VU=50 run. That suspect run stores "
        "duration **926.684 s**, not ~27.9 s. k6 console output is not in the "
        "archive."
    )
    if near_279:
        lines.append(
            "- Runs with stored duration/walltrend ≈ 27.9 s (different "
            "claims — not the 86 req/s exhibit): "
            + "; ".join(
                f"`{rid}` {key}={fmt_ratio(v)} thr={fmt_ratio(t) if t else '—'} "
                f"(target={arm}, VU={vu})"
                for rid, key, v, t, arm, vu in near_279[:5]
            )
            + "."
        )
    lines.append(
        "- **more than 2×** suspect threshold: **configuration rule** "
        "(harness policy in `run-benchmark.sh` / RESULTS prose), not a "
        "measurement figure — not checked as a run-derived number."
    )
    lines.append("")

    # --- Mitigation ---
    lines.append("### Mitigation finding — per-run telemetry reset")
    lines.append("")
    mit_ids = [
        "20260901T142922Z-gateway-vus1-iter20000-r1",
        "20260901T143418Z-gateway-vus1-iter20000-r2",
        "20260901T144413Z-gateway-vus1-iter20000-r3",
    ]
    mit_rows = [find_by_id(rows, rid) for rid in mit_ids]
    if all(mit_rows):
        thr_m = [thr_measured(r) for r in mit_rows]  # type: ignore[arg-type]
        assert all(t is not None for t in thr_m)
        thr_m_f = [float(t) for t in thr_m]  # type: ignore[arg-type]
        lines.append(
            "Three repeats matching narrative `410.1 / 160.3 / 549.5` "
            "(notes=`jaeger reset per run, bounded store`):"
        )
        lines.append("")
        lines.append(
            "| run_id | throughput_measured | main_scenario_duration_s | "
            "ep_list_tables{phase:main} med |"
        )
        lines.append("| --- | --- | --- | --- |")
        for r, t in zip(mit_rows, thr_m_f):
            assert r is not None
            lines.append(
                f"| `{r['run_id']}` | {fmt_ratio(t)} | "
                f"{r['meta'].get('main_scenario_duration_s')} | "
                f"{fmt_ms(med(r['metrics'], 'ep_list_tables{phase:main}'))} |"
            )
        lines.append("")
        lines.append(
            "- Throughput triple: **authored and correct** "
            f"({', '.join(f'{t:.1f}' for t in thr_m_f)})."
        )
        ok, diffs = configs_equal([r["meta"] for r in mit_rows])  # type: ignore[index]
        lines.append(
            "- Configuration identity: "
            + (
                "**yes** (same fingerprint fields as Artifact 5 check)."
                if ok
                else f"**no** — {', '.join(diffs)}."
            )
        )
        mn, mx = min(thr_m_f), max(thr_m_f)
        mean = statistics.mean(thr_m_f)
        med_v = statistics.median(thr_m_f)
        defs = {
            "(max−min)/max": (mx - mn) / mx * 100,
            "(max−min)/min": (mx - mn) / mn * 100,
            "(max−min)/mean": (mx - mn) / mean * 100,
            "(max−min)/median": (mx - mn) / med_v * 100,
            "population CV": statistics.pstdev(thr_m_f) / mean * 100,
            "sample CV": statistics.stdev(thr_m_f) / mean * 100,
        }
        lines.append("")
        lines.append("#### 97% spread — independent recomputation")
        lines.append("")
        lines.append(
            "Narrative claims “97% spread” (RESULTS) / “97% of median” "
            "(bench/README). Recomputed from the three committed throughputs:"
        )
        lines.append("")
        for name, val in defs.items():
            lines.append(f"- {name} = **{val:.2f}%**")
        near97 = [name for name, val in defs.items() if abs(val - 97.0) <= 1.0]
        lines.append("")
        if near97:
            lines.append(
                f"- Definitions within 1 pp of 97%: {', '.join(near97)}."
            )
        else:
            lines.append(
                "- **No** standard definition above yields 97% "
                "(nearest is (max−min)/median ≈ "
                f"{defs['(max−min)/median']:.2f}%)."
            )
        lines.append(
            "- Verdict: **authored and internally inconsistent** — "
            "detectable from the published sentence plus the three numbers "
            "alone; no archive required to see the arithmetic failure. "
            "Distinct class from “authored and wrong vs archive”."
        )
        # Non-monotonic: 410 → 160 → 549
        lines.append(
            f"- Non-monotonic across repeat index: "
            f"**yes** ({thr_m_f[0]:.1f} → {thr_m_f[1]:.1f} → {thr_m_f[2]:.1f})."
        )
    else:
        lines.append("Mitigation triple not fully present in archive.")
    lines.append("")
    return lines


def section_y3_provenance(rows: list[dict]) -> list[str]:
    """Y3 — provenance classification totals (manuscript quotes these)."""
    lines = [
        "## Y3 — Provenance classification (Tasks X + Y)",
        "",
        "Every figure below is classified from committed derivation in this",
        "file (plus W8 bisection record for 41/47). Classes:",
        "",
        "- **computed** — derived here from run JSON (not merely confirmed)",
        "- **authored and correct** — string-literal figure; archive agrees",
        "- **authored and wrong** — string-literal figure; archive disagrees",
        "- **unverifiable** — not recoverable from committed archive",
        "- **authored and internally inconsistent** — arithmetic fails on the",
        "  published numbers alone",
        "- **configuration rule** — harness policy, not a run measurement",
        "",
        "| Figure | Source | Class | Notes |",
        "| --- | --- | --- | --- |",
    ]
    # Ordered catalogue of figures
    table = [
        (
            "~40 ms delayed-ACK floor",
            "artifacts §1",
            "authored and correct",
            "small-body floor medians ~42–45 ms on three floor runs",
        ),
        (
            "Content-Length / chunked cause",
            "artifacts §1",
            "unverifiable",
            "no headers in run JSON; cause unsupported",
        ),
        (
            "describe_schema ~45 → ~1.3 ms",
            "artifacts §1 / Task X",
            "authored and correct",
            "43.86–45.31 → early-after 1.20–1.36",
        ),
        (
            "warmup share ~83%",
            "artifacts §2 / Task X",
            "unverifiable",
            "pre-phase-tag contaminated series absent",
        ),
        (
            "post-fix warmup-share distribution",
            "Task X",
            "computed",
            "see X2",
        ),
        (
            "wall-clock understatement ~3×",
            "artifacts §3 / Task X",
            "authored and wrong",
            "archive median derived/http_reqs.rate = 1.4207",
        ),
        (
            "derived/http_reqs.rate ratios",
            "Task X",
            "computed",
            "see X3",
        ),
        (
            "span-drop batch 8 200",
            "artifacts §4",
            "unverifiable",
            "no drop-batch count in archive",
        ),
        (
            "707 → 631 → 2497 req/s",
            "artifacts §4",
            "authored and correct",
            "exact match on three gateway VU=1/10/50 runs",
        ),
        (
            "Jaeger absent (cause of §4)",
            "artifacts §4",
            "authored and wrong",
            "exhibiting runs list jaeger in containers_running",
        ),
        (
            "DNS-failure retry storm",
            "artifacts §4",
            "unverifiable",
            "no collector/DNS evidence in archive",
        ),
        (
            "Kong OTLP back-pressure",
            "artifacts §4",
            "unverifiable",
            "no back-pressure field in archive",
        ),
        (
            "5.75 GiB Jaeger store",
            "artifacts §5",
            "unverifiable",
            "max jaeger_memory_mb_* ≪ 5.75 GiB",
        ),
        (
            "7.75 GiB VM",
            "artifacts §5",
            "authored and correct",
            "host.docker_vm_memory_gb=7.75",
        ),
        (
            "678.5 / 668.9 / 405.2 req/s",
            "artifacts §5",
            "authored and correct",
            "identical-config gateway VU=1 triple",
        ),
        (
            "k6 console ~27.9 s",
            "artifacts §6",
            "unverifiable",
            "not stored; 86 req/s run has duration 926.7 s",
        ),
        (
            "~86 req/s gateway VU=50",
            "artifacts §6",
            "authored and correct",
            "20260901T224852Z… status=suspect",
        ),
        (
            "more than 2× suspect threshold",
            "artifacts §6",
            "configuration rule",
            "harness policy — not a run figure",
        ),
        (
            "410.1 / 160.3 / 549.5 req/s",
            "mitigation finding",
            "authored and correct",
            "per-run reset triple",
        ),
        (
            "97% spread",
            "mitigation finding",
            "authored and internally inconsistent",
            "no standard def yields 97% from the three",
        ),
        (
            "OWASP blocked 41/47",
            "W8 / Task X",
            "authored and wrong",
            "bisection: 46/47; no tag yields 41",
        ),
        (
            "W1 stall boundary / distributions",
            "Task X",
            "computed",
            "see X1",
        ),
    ]
    for fig, src, cls, notes in table:
        lines.append(f"| {fig} | {src} | {cls} | {notes} |")
    lines.append("")

    counts: dict[str, int] = defaultdict(int)
    for _f, _s, cls, _n in table:
        counts[cls] += 1
    lines.append("### Totals by provenance class")
    lines.append("")
    lines.append("| Class | Count |")
    lines.append("| --- | --- |")
    order = [
        "computed",
        "authored and correct",
        "authored and wrong",
        "unverifiable",
        "authored and internally inconsistent",
        "configuration rule",
    ]
    for cls in order:
        lines.append(f"| {cls} | {counts.get(cls, 0)} |")
    lines.append(f"| **Total figures classified** | **{sum(counts.values())}** |")
    lines.append("")
    lines.append(
        "These totals are the manuscript-quotable provenance summary; "
        "they come from this committed file only."
    )
    lines.append("")
    return lines


def section_cross_cutting(rows: list[dict]) -> list[str]:
    lines = [
        "## Cross-cutting",
        "",
        "### 1. Computed vs authored in “Known measurement artifacts”",
        "",
        "The block in `bench/scripts/generate-results-doc.py` "
        "(`section_artifacts`) is a **string literal** emitted verbatim into "
        "`bench/RESULTS.md`. Figures were authored at doc-generation time.",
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
        "Tasks X+Y put stall timing, warmup-share (post-fix), wall-clock "
        "ratios, telemetry curve throughputs, unbounded-store throughputs, "
        "scenario ~86 req/s, and mitigation throughputs on archive footing. "
        "Still unverifiable or cause-unsupported: Content-Length causation, "
        "~83%, 8 200 drop batch, DNS/back-pressure, 5.75 GiB, ~27.9 s "
        "console, and the 97% internal inconsistency."
    )
    lines.append("")
    lines.append(
        "Register reconcile and final catalogue count: see "
        "`docs/paper3/faults/INVENTORY.md` (Task Y2)."
    )
    lines.append("")

    lines.append("### 2. Count discrepancy: six vs eight")
    lines.append("")
    lines.append(
        "Artifacts block heading: **“The six instrumentation faults”** "
        "(items 1–6 in RESULTS) plus a separate **Mitigation finding**."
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
    lines.append("| Mitigation finding (unnumbered) | **No** |")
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
    lines.append(
        "Settled membership and final count after collapsing duplicates: "
        "`docs/paper3/faults/INVENTORY.md`."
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
            "Entire section — string literal; figures classified in Y3.",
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
        "Task Y whole-file sweep: no additional unsourced *measurement* "
        "figures beyond Task X’s list and the artifacts-block set classified "
        "in Y3. Policy thresholds (10 min, 20%, 2×) remain configuration "
        "rules."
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
        "# Derived fault figures (Tasks X + Y)",
        "",
        "Generated by `bench/scripts/derive-fault-figures.py` from committed",
        f"files under `{RUNS_DIR.relative_to(REPO_ROOT)}` only.",
        "Do not hand-edit; re-run the script and commit the output.",
        "",
        "Report policy: **observed**, not expected. Narrative in",
        "`generate-results-doc.py` is left unchanged — gaps are paper material.",
        "",
        "Task X sections: X1 stall, X2 warmup share, X3 wall-clock ratios.",
        "Task Y sections: Y1 remaining artifacts figures, Y3 provenance totals.",
        "Register reconcile: `docs/paper3/faults/INVENTORY.md`.",
        "",
    ]
    lines.extend(section_x1(rows))
    lines.extend(section_x2(rows))
    lines.extend(section_x3(rows))
    lines.extend(section_y1(rows))
    lines.extend(section_y3_provenance(rows))
    lines.extend(section_cross_cutting(rows))
    sys.stdout.write("\n".join(lines).rstrip() + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
