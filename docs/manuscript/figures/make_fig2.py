#!/usr/bin/env python3
"""Figure 2: five-layer security model (v1.5.0 Layer 4 counts; V2 containment).

Numbers from committed artifacts (do not invent):
  results/security/owasp-run.csv          → 46 blocked / 1 residual
  results/security/residual-payloads.csv  → SELECT LOAD_FILE('/etc/passwd');
                                            file bytes NULL under read-only user
  results/security/load-file-containment.md (V2, when present)
                                          → missing FILE alone keeps NULL even
                                            with secure_file_priv emptied

Panel (a): five layers; Layer 1 mandatory floor; Layer 2 =
    static-key RS256 JWT (no rotation, no audience check).
Panel (b): eight sequential Layer 4 checks; 46 of 47 payloads blocked;
1 residual. Corpus file supplies payloads; OWASP supplies categories only.
Panel (c): residual contained by Layer 1 (no FILE privilege → NULL).
secure_file_priv is a subordinate engine-configuration note, not primary
containment and not drawn as outside the five-layer stack.

    python3 docs/manuscript/figures/make_fig2.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "Fig2_security_model.png"
# Camera-ready rule shared with Fig. 1: ≥1000 dpi and ≥7480 px wide.
DPI = 1000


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


def arrow(ax, a, b, color="#444444", lw=0.9, ms=9):
    ax.add_patch(
        FancyArrowPatch(
            a, b, arrowstyle="-|>", mutation_scale=ms, linewidth=lw, color=color
        )
    )


def layer_bar(ax, y, tag, tag_fc, title, body, h=0.50):
    rounded(ax, 2.55, y, 7.55, h, "#ffffff", "#888888", lw=0.7, radius=0.04)
    rounded(ax, 2.55, y, 1.05, h, tag_fc, tag_fc, lw=0, radius=0.04)
    ax.text(
        3.07,
        y + h / 2,
        tag,
        ha="center",
        va="center",
        fontsize=6.2,
        color="white",
        fontweight="bold",
    )
    ax.text(3.72, y + h * 0.68, title, ha="left", va="center", fontsize=6.8, fontweight="bold")
    ax.text(3.72, y + h * 0.28, body, ha="left", va="center", fontsize=5.6, color="#333333")


def main() -> None:
    # Wide canvas so bbox-tight export stays ≥7480 px at 1000 dpi.
    fig, ax = plt.subplots(figsize=(14.0, 8.2), dpi=DPI)
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(
        0.2,
        7.95,
        "(a) Five-layer enforcement pipeline — Layer 1 is the mandatory floor",
        fontsize=10,
        fontweight="bold",
    )

    # Inbound request column
    rounded(ax, 0.2, 4.20, 2.15, 3.50, "#dbe9f6", "#2b6cb0", lw=1.1)
    ax.text(1.27, 7.45, "1. Inbound request", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 0.38, 6.55, 1.8, 0.70, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 7.05, "MCP request", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 6.75, "Bearer token\nagent identity", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 5.55, 1.8, 0.80, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 6.12, "Requested operation", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 5.75, "tables · schema · rows\nquery · openapi · health", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 4.40, 1.8, 0.90, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 5.05, "Request bounds", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 4.65, "payload length\nroute + method", ha="center", fontsize=5.8)
    arrow(ax, (1.28, 6.55), (1.28, 6.35))
    arrow(ax, (1.28, 5.55), (1.28, 5.30))

    # Five-layer stack — panel bottom at 4.20; L1 bar fully inside (≥4.25)
    rounded(ax, 2.45, 4.20, 7.75, 3.50, "#f4e6f7", "#6c3483", lw=1.1)
    ax.text(
        6.32,
        7.45,
        "2. Independent security controls (five layers)",
        ha="center",
        fontsize=8,
        fontweight="bold",
    )
    layer_bar(
        ax,
        6.75,
        "L2\nIdentity",
        "#1a5276",
        "Gateway",
        "static-key RS256 JWT — blocks unauthenticated / malformed / expired"
        "     (no rotation, no audience check)",
        h=0.50,
    )
    layer_bar(
        ax,
        6.12,
        "L3\nSchema",
        "#196f3d",
        "Bridge metadata",
        "allowedTables allowlist     Hides non-listed tables at discovery endpoints only",
        h=0.50,
    )
    layer_bar(
        ax,
        5.49,
        "L4\nQuery",
        "#b9770e",
        "Bridge POST /query",
        "8 SQL heuristic checks     Blocks 46 of 47 regression payloads",
        h=0.50,
    )
    layer_bar(
        ax,
        4.86,
        "L5\nResources",
        "#5b2c6f",
        "Bridge all endpoints",
        "maxRows + queryTimeout     Bounds dumps, long queries, pool use",
        h=0.50,
    )
    layer_bar(
        ax,
        4.25,
        "L1\nFloor",
        "#922b21",
        "Database server",
        "read-only credential (no FILE)     Blocks writes/DDL; contains LOAD_FILE → NULL",
        h=0.48,
    )

    # Outcomes
    rounded(ax, 10.35, 4.20, 3.45, 3.50, "#fadbd8", "#c0392b", lw=1.1)
    ax.text(12.07, 7.45, "3. Outcome", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 10.52, 6.65, 3.12, 0.58, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(12.08, 7.08, "Allowed request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 6.82, "Read operation within table scope", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.90, 3.12, 0.58, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(12.08, 6.33, "Rejected request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 6.07, "401 / 403 / 400 policy or validation", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.15, 3.12, 0.58, "#e8daef", "#6c3483", lw=0.7)
    ax.text(12.08, 5.58, "Bounded response", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 5.32, "maxRows · timeout · audit trace", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 4.35, 3.12, 0.62, "#fdebd0", "#b9770e", lw=0.7)
    ax.text(12.08, 4.81, "Residual read path", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(
        12.08,
        4.51,
        "1 of 47: SELECT LOAD_FILE —\ncontained at Layer 1 (see panel c)",
        ha="center",
        fontsize=5.3,
    )
    ax.text(
        12.07,
        4.25,
        "Layer 1 remains effective if L2–L5 fail",
        ha="center",
        fontsize=5.4,
        color="#922b21",
    )
    arrow(ax, (10.00, 5.70), (10.35, 6.15))

    # Panel (b) Layer 4 checks
    ax.text(
        0.2,
        3.90,
        "(b) Layer 4 QueryValidator — eight checks in sequence",
        fontsize=10,
        fontweight="bold",
    )
    rounded(ax, 0.2, 0.15, 7.55, 3.55, "#fdebd0", "#b9770e", lw=1.1)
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
        rounded(ax, x, 2.20, 0.82, 1.15, "#ffffff", "#b9770e", lw=0.7)
        ax.text(x + 0.41, 3.10, n, ha="center", fontsize=8, fontweight="bold")
        ax.text(x + 0.41, 2.50, label, ha="center", fontsize=5.6)
        if i < 7:
            arrow(ax, (x + 0.82, 2.77), (x + 0.90, 2.77))

    rounded(ax, 0.45, 0.40, 3.30, 1.50, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(2.10, 1.60, "Result", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        2.10,
        0.90,
        "46 of 47 payloads blocked\n1 residual\n(corpus file)",
        ha="center",
        fontsize=6.2,
    )

    rounded(ax, 4.00, 0.40, 3.50, 1.50, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(5.75, 1.60, "Residual (L4)", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        5.75,
        0.90,
        "SELECT LOAD_FILE(...)\npasses SELECT-prefix check",
        ha="center",
        fontsize=6.0,
    )

    # Panel (c) — residual containment by Layer 1 (mandatory floor)
    ax.text(
        7.95,
        3.90,
        "(c) Residual containment — the mandatory floor",
        fontsize=9.5,
        fontweight="bold",
    )
    # Outer frame uses L1 red to tie visually to panel (a) Layer 1
    rounded(ax, 7.90, 0.15, 5.90, 3.55, "#fdf2f0", "#922b21", lw=1.3, radius=0.06)
    ax.text(
        10.85,
        3.45,
        "Inside the five-layer stack · Layer 1 (read-only credential)",
        ha="center",
        fontsize=6.2,
        color="#922b21",
        style="italic",
    )

    # Payload reaching past L4
    rounded(ax, 8.15, 2.70, 5.40, 0.60, "#ffffff", "#c0392b", lw=0.8)
    ax.text(
        10.85,
        3.12,
        "One payload reaches past Layer 4",
        ha="center",
        fontsize=6.3,
        fontweight="bold",
    )
    ax.text(
        10.85,
        2.85,
        "SELECT LOAD_FILE('/etc/passwd')",
        ha="center",
        fontsize=7.0,
        family="monospace",
    )

    arrow(ax, (10.85, 2.70), (10.85, 2.50), color="#922b21", lw=1.1, ms=10)

    # Primary containment — Layer 1
    rounded(ax, 8.15, 1.55, 5.40, 0.90, "#922b21", "#922b21", lw=0)
    ax.text(
        10.85,
        2.22,
        "Contained by Layer 1 — mandatory floor",
        ha="center",
        color="white",
        fontsize=6.8,
        fontweight="bold",
    )
    ax.text(
        10.85,
        1.90,
        "Read-only credential lacks MySQL FILE privilege",
        ha="center",
        color="white",
        fontsize=6.0,
    )
    ax.text(
        10.85,
        1.68,
        "→ LOAD_FILE returns NULL (file bytes withheld)",
        ha="center",
        color="#fadbd8",
        fontsize=5.8,
    )

    # Evidence line
    ax.text(
        10.85,
        1.38,
        "Evidence: re-run with secure_file_priv emptied — still NULL → credential alone suffices",
        ha="center",
        fontsize=5.4,
        color="#5c4800",
        fontweight="bold",
    )

    # Secondary subordinate box — engine config, not a framework layer
    rounded(ax, 8.15, 0.30, 5.40, 0.90, "#eef2f5", "#6c757d", lw=0.7)
    ax.text(
        10.85,
        0.98,
        "Also in reference deployment (subordinate)",
        ha="center",
        fontsize=5.8,
        fontweight="bold",
        color="#495057",
    )
    ax.text(
        10.85,
        0.72,
        "Engine configuration: secure_file_priv",
        ha="center",
        fontsize=6.0,
        color="#343a40",
    )
    ax.text(
        10.85,
        0.48,
        "Not a framework layer · secondary to Layer 1 FILE revoke",
        ha="center",
        fontsize=5.4,
        color="#6c757d",
    )

    # Visual callout from L1 bar down toward panel (c)
    arrow(ax, (6.32, 4.25), (8.50, 3.55), color="#922b21", lw=1.0, ms=9)

    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # Report pixel geometry for the camera-ready check.
    try:
        from PIL import Image

        im = Image.open(OUT)
        w, h = im.size
        dpi_info = im.info.get("dpi", (DPI, DPI))
        print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi  pixels={w}x{h}  dpi_meta={dpi_info}")
        if w < 7480:
            raise SystemExit(f"PNG width {w} < 7480 — widen figsize or raise DPI")
    except ImportError:
        print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")


if __name__ == "__main__":
    main()
