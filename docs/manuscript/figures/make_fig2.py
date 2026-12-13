#!/usr/bin/env python3
"""Figure 2: five-layer security model (content unchanged from IEEE Access CR).

Regenerates Fig2_security_model.png at 600 dpi from the published layout.
Does not invent new residual counts.

    python3 docs/manuscript/figures/make_fig2.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "Fig2_security_model.png"
DPI = 600


def rounded(ax, x, y, w, h, fc, ec, lw=1.0, radius=0.06):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
    )
    ax.add_patch(box)


def arrow(ax, a, b):
    ax.add_patch(
        FancyArrowPatch(
            a, b, arrowstyle="-|>", mutation_scale=9, linewidth=0.9, color="#444444"
        )
    )


def layer_bar(ax, y, tag, tag_fc, title, body):
    rounded(ax, 2.55, y, 7.55, 0.52, "#ffffff", "#888888", lw=0.7, radius=0.04)
    rounded(ax, 2.55, y, 1.05, 0.52, tag_fc, tag_fc, lw=0, radius=0.04)
    ax.text(3.07, y + 0.26, tag, ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
    ax.text(3.72, y + 0.34, title, ha="left", va="center", fontsize=7, fontweight="bold")
    ax.text(3.72, y + 0.14, body, ha="left", va="center", fontsize=6, color="#333333")


def main() -> None:
    fig, ax = plt.subplots(figsize=(13.4, 7.4), dpi=DPI)
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 7.4)
    ax.axis("off")

    ax.text(
        0.2,
        7.15,
        "(a) Five-layer enforcement pipeline and bypass containment",
        fontsize=10,
        fontweight="bold",
    )

    rounded(ax, 0.2, 3.55, 2.15, 3.4, "#dbe9f6", "#2b6cb0", lw=1.1)
    ax.text(1.27, 6.72, "1. Inbound request", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 0.38, 5.85, 1.8, 0.7, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 6.35, "MCP request", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 6.05, "Bearer token\nagent identity", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 4.85, 1.8, 0.8, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 5.42, "Requested operation", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 5.05, "tables · schema · rows\nquery · openapi · health", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 3.75, 1.8, 0.9, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 4.4, "Request bounds", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 4.0, "payload length\nroute + method", ha="center", fontsize=5.8)
    arrow(ax, (1.28, 5.85), (1.28, 5.65))
    arrow(ax, (1.28, 4.85), (1.28, 4.65))

    rounded(ax, 2.45, 3.55, 7.75, 3.4, "#f4e6f7", "#6c3483", lw=1.1)
    ax.text(6.32, 6.72, "2. Independent security controls", ha="center", fontsize=8, fontweight="bold")
    layer_bar(ax, 6.05, "L2\nIdentity", "#1a5276", "Gateway", "OAuth 2.1 verify token     Blocks unauthenticated / expired / revoked")
    layer_bar(ax, 5.42, "L3\nSchema", "#196f3d", "Bridge metadata", "allowedTables allowlist     Hides non-listed tables at discovery endpoints only")
    layer_bar(ax, 4.79, "L4\nQuery", "#b9770e", "Bridge POST /query", "8 SQL heuristic checks     Blocks 41/47 regression payloads (87%)")
    layer_bar(ax, 4.16, "L5\nResources", "#5b2c6f", "Bridge all endpoints", "maxRows + queryTimeout     Bounds dumps, long queries, pool use")
    layer_bar(ax, 3.53, "L1\nMandatory floor", "#922b21", "Database server", "read-only credential     Blocks all writes and DDL regardless")

    rounded(ax, 10.35, 3.55, 2.85, 3.4, "#fadbd8", "#c0392b", lw=1.1)
    ax.text(11.77, 6.72, "3. Outcome", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 10.52, 5.95, 2.52, 0.58, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(11.78, 6.38, "Allowed request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.78, 6.12, "Read operation within table scope", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.22, 2.52, 0.58, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(11.78, 5.65, "Rejected request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.78, 5.39, "401 / 403 / 400 policy or validation", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 4.49, 2.52, 0.58, "#e8daef", "#6c3483", lw=0.7)
    ax.text(11.78, 4.92, "Bounded response", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.78, 4.66, "maxRows · timeout · audit trace", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 3.72, 2.52, 0.62, "#fdebd0", "#b9770e", lw=0.7)
    ax.text(11.78, 4.18, "Residual read path", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.78, 3.88, "POST /query target not resolved\nagainst allowlist", ha="center", fontsize=5.3)
    ax.text(11.77, 3.60, "Layer 1 remains effective if L2–L5 fail", ha="center", fontsize=5.4, color="#922b21")
    arrow(ax, (10.00, 5.05), (10.35, 5.50))

    ax.text(0.2, 3.28, "(b) Layer 4 QueryValidator — eight checks in sequence", fontsize=10, fontweight="bold")
    rounded(ax, 0.2, 0.15, 7.55, 3.0, "#fdebd0", "#b9770e", lw=1.1)
    checks = [
        ("1", "Length\n≤16,000"),
        ("2", "Strip\ncomments"),
        ("3", "Block\nDDL"),
        ("4", "Detect\nwrites"),
        ("5", "SELECT\nprefix"),
        ("6", "Stacked\nquery"),
        ("7", "UNION\npattern"),
        ("8", "Identifier\nescape"),
    ]
    for i, (n, label) in enumerate(checks):
        x = 0.38 + i * 0.90
        rounded(ax, x, 1.85, 0.82, 1.05, "#ffffff", "#b9770e", lw=0.7)
        ax.text(x + 0.41, 2.68, n, ha="center", fontsize=8, fontweight="bold")
        ax.text(x + 0.41, 2.15, label, ha="center", fontsize=5.6)
        if i < 7:
            arrow(ax, (x + 0.82, 2.37), (x + 0.90, 2.37))
    rounded(ax, 0.5, 0.45, 3.2, 1.1, "#fdebd0", "#b9770e", lw=0.7)
    ax.text(2.1, 1.25, "Result", ha="center", fontsize=7, fontweight="bold")
    ax.text(2.1, 0.75, "41/47 blocked at Layer 4 (87%)", ha="center", fontsize=6.2)
    rounded(ax, 4.0, 0.45, 3.5, 1.1, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(5.75, 1.25, "Residual", ha="center", fontsize=7, fontweight="bold")
    ax.text(5.75, 0.75, "6 BYPASS-L4 payloads continue to Layer 1", ha="center", fontsize=6.0)

    ax.text(7.95, 3.28, "(c) Residual bypass coverage by the mandatory database floor", fontsize=10, fontweight="bold")
    rounded(ax, 7.9, 0.15, 5.3, 3.0, "#fadbd8", "#c0392b", lw=1.1)
    boxes = [
        (8.05, "Bypass 1", "MySQL conditional\ncomments ×2"),
        (9.05, "Bypass 2", "Inline keyword\nsplit ×1"),
        (10.05, "Bypass 3", "Percent-decoded\nkeyword ×1"),
        (11.05, "Bypass 4", "HANDLER\nsyntax ×1"),
        (12.05, "Bypass 5", "LOAD_FILE\n×1"),
    ]
    for x, title, body in boxes:
        rounded(ax, x, 1.85, 0.95, 1.05, "#ffffff", "#888888", lw=0.6)
        ax.text(x + 0.47, 2.68, title, ha="center", fontsize=5.6, fontweight="bold")
        ax.text(x + 0.47, 2.15, body, ha="center", fontsize=5.2)
    rounded(ax, 8.4, 0.40, 4.3, 0.95, "#922b21", "#922b21", lw=0)
    ax.text(10.55, 1.05, "READ-ONLY DATABASE CREDENTIAL", ha="center", color="white", fontsize=7, fontweight="bold")
    ax.text(10.55, 0.65, "All six prevented from modifying database state", ha="center", color="white", fontsize=6)
    for x, _, _ in boxes:
        arrow(ax, (x + 0.47, 1.85), (10.55, 1.35))

    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")


if __name__ == "__main__":
    main()
