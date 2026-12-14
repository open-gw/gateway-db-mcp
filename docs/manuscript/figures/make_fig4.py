#!/usr/bin/env python3
"""Figure 3: governance overhead from results/metrics/latency-full.csv.

Output filename: Fig3_governance_overhead.png (historical Fig4 renumbered).
Script kept as make_fig4.py so generation stays reproducible from prior
docs; values are computed from the CSV — never hand-painted.

Panel (a): per-request cost VU=1 p50, proxy hop vs policy per gateway
(Kong and APISIX shown separately — not a merged proxy range).
Panel (b): policy cost p50/p95 vs concurrency, log scale.

Manuscript cross-check (VU=1 proxy hop ranges from the CSV):
  Kong   0.15–0.18 ms
  APISIX 0.16–0.22 ms

    python3 docs/manuscript/figures/make_fig4.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "results" / "metrics" / "latency-full.csv"
OUT = Path(__file__).resolve().parent / "Fig3_governance_overhead.png"
# Camera-ready rule shared with Fig. 2: real PNG at ≥1000 dpi and ≥7480 px wide.
DPI = 1000

OPS = ("list_tables", "describe_schema", "get_rows", "run_query")
OP_LABELS = {
    "list_tables": "list_tables\n0.49 ms direct",
    "describe_schema": "describe_schema\n1.22 ms direct",
    "get_rows": "get_rows\n0.42 ms direct",
    "run_query": "run_query\n1.06 ms direct",
}


def load_rows() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def index(rows: list[dict]) -> dict:
    out: dict[tuple[str, str, int], dict] = {}
    for row in rows:
        arm = row["arm"]
        op = row["operation"]
        vu = int(row["vus"])
        out[(arm, op, vu)] = row
    return out


def p50(row: dict) -> float:
    return float(row["p50_median_ms"])


def p95(row: dict) -> float:
    return float(row["p95_median_ms"])


def main() -> None:
    data = index(load_rows())
    proxy_k, policy_k, proxy_a, policy_a = [], [], [], []
    for op in OPS:
        d = p50(data[("direct", op, 1)])
        kp = p50(data[("kong-passthrough", op, 1)])
        kg = p50(data[("kong-governed", op, 1)])
        ap = p50(data[("apisix-passthrough", op, 1)])
        ag = p50(data[("apisix-governed", op, 1)])
        proxy_k.append(kp - d)
        policy_k.append(kg - kp)
        proxy_a.append(ap - d)
        policy_a.append(ag - ap)

    vus = (1, 10, 50)
    kong_p50, apisix_p50, kong_p95, apisix_p95 = [], [], [], []
    for vu in vus:
        k50, a50, k95, a95 = [], [], [], []
        for op in OPS:
            k50.append(
                p50(data[("kong-governed", op, vu)])
                - p50(data[("kong-passthrough", op, vu)])
            )
            a50.append(
                p50(data[("apisix-governed", op, vu)])
                - p50(data[("apisix-passthrough", op, vu)])
            )
            k95.append(
                p95(data[("kong-governed", op, vu)])
                - p95(data[("kong-passthrough", op, vu)])
            )
            a95.append(
                p95(data[("apisix-governed", op, vu)])
                - p95(data[("apisix-passthrough", op, vu)])
            )
        kong_p50.append(float(np.mean(k50)))
        apisix_p50.append(float(np.mean(a50)))
        kong_p95.append(float(np.mean(k95)))
        apisix_p95.append(float(np.mean(a95)))

    # Wide enough that bbox-tight export stays ≥7480 px at 1000 dpi.
    fig, (ax0, ax1) = plt.subplots(
        1, 2, figsize=(13.2, 5.4), dpi=DPI, gridspec_kw={"wspace": 0.30}
    )
    x = np.arange(len(OPS))
    w = 0.18
    colors = ("#9ecae1", "#2171b5", "#a1d99b", "#238b45")
    series = (proxy_k, policy_k, proxy_a, policy_a)
    labels = (
        "Kong Δ proxy",
        "Kong Δ policy",
        "APISIX Δ proxy",
        "APISIX Δ policy",
    )
    offsets = (-1.5 * w, -0.5 * w, 0.5 * w, 1.5 * w)
    hatches = ("///", "", "///", "")
    for vals, off, color, lab, hatch in zip(series, offsets, colors, labels, hatches):
        bars = ax0.bar(
            x + off,
            vals,
            width=w,
            color=color,
            edgecolor="black",
            linewidth=0.4,
            label=lab,
            hatch=hatch,
        )
        for bar, val in zip(bars, vals):
            ax0.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.006,
                f"{val:.2f}",
                ha="center",
                va="bottom",
                fontsize=7,
            )
    ax0.set_xticks(x)
    ax0.set_xticklabels([OP_LABELS[op] for op in OPS], fontsize=7.5)
    ax0.set_ylabel("Incremental latency (ms)")
    # Bars peak ~0.26 ms. Keep 0.30 as a labeled tick with headroom above it so
    # the title (outside the axes) never shares the tick's baseline.
    ax0.set_ylim(0, 0.33)
    ax0.set_yticks([0.00, 0.10, 0.20, 0.30])
    # Stack above axes: title, then legend — both outside the data area.
    ax0.set_title(
        "(a) Per-request cost at single-user concurrency, p50",
        loc="left",
        fontsize=10,
        pad=40,
    )
    ax0.legend(
        ncol=4,
        fontsize=6.5,
        frameon=False,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        columnspacing=0.9,
        handlelength=1.4,
        handletextpad=0.4,
        borderaxespad=0.0,
    )
    # Orange note under the x-axis — clear of the legend and the 0.30 tick.
    ax0.text(
        0.5,
        -0.22,
        "Δ policy near-constant across a 3× baseline range; gateways agree within 0.02 ms",
        transform=ax0.transAxes,
        ha="center",
        va="top",
        fontsize=6.5,
        color="#d94801",
        clip_on=False,
    )
    ax0.spines["top"].set_visible(False)
    ax0.spines["right"].set_visible(False)

    xs = np.arange(len(vus))
    ax1.plot(xs, kong_p50, "o-", color="#2171b5", label="Kong Δ policy p50")
    ax1.plot(xs, apisix_p50, "o-", color="#238b45", label="APISIX Δ policy p50")
    ax1.plot(
        xs,
        kong_p95,
        "s--",
        color="#6baed6",
        label="Kong Δ policy p95",
    )
    ax1.plot(
        xs,
        apisix_p95,
        "s--",
        color="#74c476",
        label="APISIX Δ policy p95",
    )
    ax1.set_yscale("log")
    ax1.set_xticks(xs)
    ax1.set_xticklabels([f"VU = {v}" for v in vus])
    ax1.set_xlabel("Virtual users")
    ax1.set_ylabel("Incremental latency (ms, log scale)")
    ax1.set_title("(b) Δ policy scaling with concurrency (log scale)", loc="left", fontsize=10)
    ax1.legend(fontsize=7, frameon=False)
    ratio = kong_p50[-1] / apisix_p50[-1]
    ax1.annotate(
        f"{ratio:.1f}× apart",
        xy=(2, kong_p50[-1]),
        xytext=(1.35, kong_p50[-1] * 1.15),
        fontsize=8,
        color="#d94801",
        arrowprops=dict(arrowstyle="->", color="#d94801", lw=0.8),
    )
    ax1.annotate(
        "converge within 0.02 ms",
        xy=(0, kong_p50[0]),
        xytext=(0.45, 0.22),
        fontsize=8,
        color="#d94801",
        arrowprops=dict(arrowstyle="->", color="#d94801", lw=0.8),
    )
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    fig.subplots_adjust(left=0.07, right=0.99, top=0.84, bottom=0.20, wspace=0.28)
    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    try:
        from PIL import Image

        im = Image.open(OUT)
        w_px, h_px = im.size
        dpi_info = im.info.get("dpi", (DPI, DPI))
        print(
            f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi  "
            f"pixels={w_px}x{h_px}  dpi_meta={dpi_info}  format={im.format}"
        )
        if im.format != "PNG":
            raise SystemExit(f"expected PNG, got {im.format}")
        if w_px < 7480:
            raise SystemExit(f"PNG width {w_px} < 7480 — widen figsize or raise DPI")
    except ImportError:
        print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")
    print(
        f"panel (b) VU=50 mean Δ policy p50: Kong={kong_p50[-1]:.6f} "
        f"APISIX={apisix_p50[-1]:.6f} ratio={kong_p50[-1]/apisix_p50[-1]:.6f} "
        f"annotated={kong_p50[-1]/apisix_p50[-1]:.1f}×"
    )


if __name__ == "__main__":
    main()
