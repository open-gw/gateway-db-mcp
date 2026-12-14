#!/usr/bin/env python3
"""Figure 2: five-layer security model (v1.5.0 Layer 4 counts).

Numbers from committed artifacts (do not invent):
  results/security/owasp-run.csv          → 46 blocked / 1 residual
  results/security/residual-payloads.csv  → SELECT LOAD_FILE; filesystem;
                                            contained by secure_file_priv

Panel (a): five layers; Layer 1 mandatory floor; Layer 2 =
gateway JWT validation (RS256).
Panel (b): eight sequential Layer 4 checks; 46 of 47 payloads blocked;
1 residual. No 87% and no [BYPASS-L4] count label.
Panel (c): one residual SELECT LOAD_FILE(...), drawn outside the
five-layer stack as an engine dependency (secure_file_priv), not a
framework feature. Relaxing secure_file_priv removes containment.
Does not draw the five formerly-residual payloads.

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
    fig, ax = plt.subplots(figsize=(13.6, 8.0), dpi=DPI)
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 8.0)
    ax.axis("off")

    ax.text(
        0.2,
        7.75,
        "(a) Five-layer enforcement pipeline — Layer 1 is the mandatory floor",
        fontsize=10,
        fontweight="bold",
    )

    # Inbound request column
    rounded(ax, 0.2, 4.05, 2.15, 3.5, "#dbe9f6", "#2b6cb0", lw=1.1)
    ax.text(1.27, 7.30, "1. Inbound request", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 0.38, 6.40, 1.8, 0.70, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 6.90, "MCP request", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 6.60, "Bearer token\nagent identity", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 5.40, 1.8, 0.80, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 5.97, "Requested operation", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 5.60, "tables · schema · rows\nquery · openapi · health", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 4.25, 1.8, 0.90, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 4.90, "Request bounds", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 4.50, "payload length\nroute + method", ha="center", fontsize=5.8)
    arrow(ax, (1.28, 6.40), (1.28, 6.20))
    arrow(ax, (1.28, 5.40), (1.28, 5.15))

    # Five-layer stack
    rounded(ax, 2.45, 4.05, 7.75, 3.5, "#f4e6f7", "#6c3483", lw=1.1)
    ax.text(6.32, 7.30, "2. Independent security controls (five layers)", ha="center", fontsize=8, fontweight="bold")
    layer_bar(
        ax,
        6.60,
        "L2\nIdentity",
        "#1a5276",
        "Gateway",
        "gateway JWT validation (RS256)     Blocks unauthenticated / expired / revoked",
    )
    layer_bar(
        ax,
        5.95,
        "L3\nSchema",
        "#196f3d",
        "Bridge metadata",
        "allowedTables allowlist     Hides non-listed tables at discovery endpoints only",
    )
    layer_bar(
        ax,
        5.30,
        "L4\nQuery",
        "#b9770e",
        "Bridge POST /query",
        "8 SQL heuristic checks     Blocks 46 of 47 regression payloads",
    )
    layer_bar(
        ax,
        4.65,
        "L5\nResources",
        "#5b2c6f",
        "Bridge all endpoints",
        "maxRows + queryTimeout     Bounds dumps, long queries, pool use",
    )
    layer_bar(
        ax,
        4.00,
        "L1\nMandatory floor",
        "#922b21",
        "Database server",
        "read-only credential     Blocks all writes and DDL regardless of upper layers",
    )

    # Outcomes
    rounded(ax, 10.35, 4.05, 3.05, 3.5, "#fadbd8", "#c0392b", lw=1.1)
    ax.text(11.87, 7.30, "3. Outcome", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 10.52, 6.50, 2.72, 0.58, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(11.88, 6.93, "Allowed request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.88, 6.67, "Read operation within table scope", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.75, 2.72, 0.58, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(11.88, 6.18, "Rejected request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.88, 5.92, "401 / 403 / 400 policy or validation", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.00, 2.72, 0.58, "#e8daef", "#6c3483", lw=0.7)
    ax.text(11.88, 5.43, "Bounded response", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.88, 5.17, "maxRows · timeout · audit trace", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 4.20, 2.72, 0.62, "#fdebd0", "#b9770e", lw=0.7)
    ax.text(11.88, 4.66, "Residual read path", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(11.88, 4.36, "1 of 47: SELECT LOAD_FILE\n(see panel c — outside stack)", ha="center", fontsize=5.3)
    ax.text(11.87, 4.10, "Layer 1 remains effective if L2–L5 fail", ha="center", fontsize=5.4, color="#922b21")
    arrow(ax, (10.00, 5.55), (10.35, 6.00))

    # Panel (b) Layer 4 checks
    ax.text(0.2, 3.75, "(b) Layer 4 QueryValidator — eight checks in sequence", fontsize=10, fontweight="bold")
    rounded(ax, 0.2, 0.15, 7.55, 3.45, "#fdebd0", "#b9770e", lw=1.1)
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
        rounded(ax, x, 2.15, 0.82, 1.15, "#ffffff", "#b9770e", lw=0.7)
        ax.text(x + 0.41, 3.05, n, ha="center", fontsize=8, fontweight="bold")
        ax.text(x + 0.41, 2.45, label, ha="center", fontsize=5.6)
        if i < 7:
            arrow(ax, (x + 0.82, 2.72), (x + 0.90, 2.72))

    rounded(ax, 0.45, 0.40, 3.30, 1.45, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(2.10, 1.55, "Result", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        2.10,
        0.85,
        "46 of 47 payloads blocked\n1 residual",
        ha="center",
        fontsize=6.4,
    )

    rounded(ax, 4.00, 0.40, 3.50, 1.45, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(5.75, 1.55, "Residual (L4)", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        5.75,
        0.85,
        "SELECT LOAD_FILE(...)\npasses SELECT-prefix check",
        ha="center",
        fontsize=6.0,
    )

    # Panel (c) — outside the five-layer stack (engine dependency)
    ax.text(
        7.95,
        3.75,
        "(c) Residual containment — outside the five-layer stack",
        fontsize=9.5,
        fontweight="bold",
    )
    rounded(ax, 7.90, 0.15, 5.50, 3.45, "#f8f9fa", "#495057", lw=1.1, radius=0.06)
    ax.text(
        10.65,
        3.35,
        "Not a framework layer — database engine dependency",
        ha="center",
        fontsize=6.2,
        color="#495057",
        style="italic",
    )

    rounded(ax, 8.20, 2.35, 4.90, 0.80, "#ffffff", "#c0392b", lw=0.8)
    ax.text(10.65, 2.95, "One residual (from owasp-run.csv)", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(10.65, 2.55, "SELECT LOAD_FILE('/etc/passwd')", ha="center", fontsize=7.0, family="monospace")

    arrow(ax, (10.65, 2.35), (10.65, 2.05))

    rounded(ax, 8.20, 1.15, 4.90, 0.85, "#1a5276", "#1a5276", lw=0)
    ax.text(
        10.65,
        1.75,
        "Contained by engine secure_file_priv",
        ha="center",
        color="white",
        fontsize=6.8,
        fontweight="bold",
    )
    ax.text(
        10.65,
        1.40,
        "property: filesystem  ·  not a five-layer feature",
        ha="center",
        color="white",
        fontsize=5.8,
    )

    rounded(ax, 8.20, 0.30, 4.90, 0.70, "#fff3cd", "#856404", lw=0.8)
    ax.text(
        10.65,
        0.75,
        "Relaxing secure_file_priv removes containment",
        ha="center",
        fontsize=6.2,
        fontweight="bold",
        color="#856404",
    )
    ax.text(
        10.65,
        0.48,
        "Operator-controlled engine setting — outside L1–L5",
        ha="center",
        fontsize=5.5,
        color="#5c4800",
    )

    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")


if __name__ == "__main__":
    main()
