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
    static-key RS256 JWT (no rotation, no audience check; no revocation).
Panel (b): eight sequential Layer 4 checks; 46 of 47 payloads blocked;
1 residual. Corpus file supplies payloads; OWASP supplies categories only.
Panel (c): residual contained by Layer 1 (no FILE privilege → NULL).
secure_file_priv is a second, independent control — emptying it still
returns NULL. Not drawn as outside the five-layer stack or as primary.

    python3 docs/manuscript/figures/make_fig2.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[3]
# New filename so the prior Fig2_security_model.png bytes cannot be confused.
OUT = Path(__file__).resolve().parent / "Fig2-v3.png"
# Camera-ready rule shared with Fig. 1 v3 target: ≥1000 dpi and ≥7480 px wide.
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


def layer_bar(ax, y, tag, tag_fc, title, body, h=0.48, tag_fs=5.6):
    rounded(ax, 2.55, y, 7.55, h, "#ffffff", "#888888", lw=0.7, radius=0.04)
    rounded(ax, 2.55, y, 1.05, h, tag_fc, tag_fc, lw=0, radius=0.04)
    ax.text(
        3.07,
        y + h / 2,
        tag,
        ha="center",
        va="center",
        fontsize=tag_fs,
        color="white",
        fontweight="bold",
        linespacing=1.05,
    )
    ax.text(3.72, y + h * 0.68, title, ha="left", va="center", fontsize=6.8, fontweight="bold")
    ax.text(3.72, y + h * 0.28, body, ha="left", va="center", fontsize=5.6, color="#333333")


def main() -> None:
    # Wide canvas so bbox-tight export stays ≥7480 px at 1000 dpi.
    fig, ax = plt.subplots(figsize=(14.0, 8.4), dpi=DPI)
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 8.4)
    ax.axis("off")

    ax.text(
        0.2,
        8.15,
        "(a) Five-layer enforcement pipeline — Layer 1 is the mandatory floor",
        fontsize=10,
        fontweight="bold",
    )

    # Inbound request column — bottom at 4.05 so L1 / note clear the border
    rounded(ax, 0.2, 4.05, 2.15, 3.85, "#dbe9f6", "#2b6cb0", lw=1.1)
    ax.text(1.27, 7.65, "1. Inbound request", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 0.38, 6.75, 1.8, 0.70, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 7.25, "MCP request", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 6.95, "Bearer token\nagent identity", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 5.75, 1.8, 0.80, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 6.32, "Requested operation", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 5.95, "tables · schema · rows\nquery · openapi · health", ha="center", fontsize=5.8)
    rounded(ax, 0.38, 4.40, 1.8, 1.10, "#ffffff", "#4a4a4a", lw=0.7)
    ax.text(1.28, 5.20, "Request bounds", ha="center", fontsize=7, fontweight="bold")
    ax.text(1.28, 4.75, "payload length\nroute + method", ha="center", fontsize=5.8)
    arrow(ax, (1.28, 6.75), (1.28, 6.55))
    arrow(ax, (1.28, 5.75), (1.28, 5.50))

    # Five-layer stack — panel bottom 4.05; L1 bar fully inside (≥4.15)
    rounded(ax, 2.45, 4.05, 7.75, 3.85, "#f4e6f7", "#6c3483", lw=1.1)
    ax.text(
        6.32,
        7.65,
        "2. Independent security controls (five layers)",
        ha="center",
        fontsize=8,
        fontweight="bold",
    )
    layer_bar(
        ax,
        6.95,
        "L2\nIdentity",
        "#1a5276",
        "Gateway",
        "static-key RS256 JWT — blocks unauthenticated / malformed / expired"
        "     (no rotation, no audience check)",
        h=0.48,
    )
    layer_bar(
        ax,
        6.32,
        "L3\nSchema",
        "#196f3d",
        "Bridge metadata",
        "allowedTables allowlist     Hides non-listed tables at discovery endpoints only",
        h=0.48,
    )
    layer_bar(
        ax,
        5.69,
        "L4\nQuery",
        "#b9770e",
        "Bridge POST /query",
        "8 SQL heuristic checks     Blocks 46 of 47 regression payloads",
        h=0.48,
    )
    layer_bar(
        ax,
        5.06,
        "L5\nResources",
        "#5b2c6f",
        "Bridge all endpoints",
        "maxRows + queryTimeout     Bounds dumps, long queries, pool use",
        h=0.48,
    )
    # Slightly smaller tag font so "L1 / Floor" clears the red cell edges
    layer_bar(
        ax,
        4.18,
        "L1\nFloor",
        "#922b21",
        "Database server",
        "read-only credential (no FILE)     Blocks writes/DDL; contains LOAD_FILE → NULL",
        h=0.48,
        tag_fs=4.6,
    )

    # Outcomes — lengthened so residual + L1 note sit inside the border
    rounded(ax, 10.35, 4.05, 3.45, 3.85, "#fadbd8", "#c0392b", lw=1.1)
    ax.text(12.07, 7.65, "3. Outcome", ha="center", fontsize=8, fontweight="bold")
    rounded(ax, 10.52, 6.85, 3.12, 0.58, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(12.08, 7.28, "Allowed request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 7.02, "Read operation within table scope", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 6.10, 3.12, 0.58, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(12.08, 6.53, "Rejected request", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 6.27, "401 / 403 / 400 policy or validation", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 5.35, 3.12, 0.58, "#e8daef", "#6c3483", lw=0.7)
    ax.text(12.08, 5.78, "Bounded response", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(12.08, 5.52, "maxRows · timeout · audit trace", ha="center", fontsize=5.5)
    rounded(ax, 10.52, 4.50, 3.12, 0.68, "#fdebd0", "#b9770e", lw=0.7)
    ax.text(12.08, 5.00, "Residual read path", ha="center", fontsize=6.5, fontweight="bold")
    ax.text(
        12.08,
        4.68,
        "1 of 47: SELECT LOAD_FILE\n(see panel c — contained at Layer 1)",
        ha="center",
        fontsize=5.3,
    )
    ax.text(
        12.07,
        4.22,
        "Layer 1 remains effective if L2–L5 fail",
        ha="center",
        fontsize=5.4,
        color="#922b21",
    )
    arrow(ax, (10.00, 5.90), (10.35, 6.35))

    # Panel (b) Layer 4 checks
    ax.text(
        0.2,
        3.75,
        "(b) Layer 4 QueryValidator — eight checks in sequence",
        fontsize=10,
        fontweight="bold",
    )
    rounded(ax, 0.2, 0.12, 7.55, 3.45, "#fdebd0", "#b9770e", lw=1.1)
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
        rounded(ax, x, 2.10, 0.82, 1.15, "#ffffff", "#b9770e", lw=0.7)
        ax.text(x + 0.41, 3.00, n, ha="center", fontsize=8, fontweight="bold")
        ax.text(x + 0.41, 2.40, label, ha="center", fontsize=5.6)
        if i < 7:
            arrow(ax, (x + 0.82, 2.67), (x + 0.90, 2.67))

    rounded(ax, 0.45, 0.35, 3.30, 1.50, "#e8f5e9", "#1e8449", lw=0.7)
    ax.text(2.10, 1.55, "Result", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        2.10,
        0.85,
        "46 of 47 payloads blocked\n1 residual\n(regression corpus)",
        ha="center",
        fontsize=6.2,
    )

    rounded(ax, 4.00, 0.35, 3.50, 1.50, "#fadbd8", "#c0392b", lw=0.7)
    ax.text(5.75, 1.55, "Residual (L4)", ha="center", fontsize=7, fontweight="bold")
    ax.text(
        5.75,
        0.85,
        "SELECT LOAD_FILE(...)\npasses SELECT-prefix check",
        ha="center",
        fontsize=6.0,
    )

    # Panel (c) — residual containment by Layer 1 (replace prior outside-stack wording)
    ax.text(
        7.95,
        3.75,
        "(c) Residual containment — Layer 1",
        fontsize=9.5,
        fontweight="bold",
    )
    rounded(ax, 7.90, 0.12, 5.90, 3.45, "#fdf2f0", "#922b21", lw=1.3, radius=0.06)

    # Payload reaching past L4
    rounded(ax, 8.15, 2.70, 5.40, 0.60, "#ffffff", "#c0392b", lw=0.8)
    ax.text(
        10.85,
        3.12,
        "One residual from the regression corpus",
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

    arrow(ax, (10.85, 2.70), (10.85, 2.45), color="#922b21", lw=1.1, ms=10)

    # Primary containment — Layer 1 (exact replacement text)
    rounded(ax, 8.15, 1.55, 5.40, 0.85, "#922b21", "#922b21", lw=0)
    ax.text(
        10.85,
        2.10,
        "Contained by Layer 1: read-only credential lacks FILE privilege",
        ha="center",
        color="white",
        fontsize=6.4,
        fontweight="bold",
    )
    ax.text(
        10.85,
        1.78,
        "→ LOAD_FILE returns NULL (file bytes withheld)",
        ha="center",
        color="#fadbd8",
        fontsize=5.8,
    )

    arrow(ax, (10.85, 1.55), (10.85, 1.30), color="#6c757d", lw=0.9, ms=9)

    # Second, independent control — not primary, not "outside the stack"
    rounded(ax, 8.15, 0.30, 5.40, 0.95, "#eef2f5", "#6c757d", lw=0.7)
    ax.text(
        10.85,
        0.95,
        "secure_file_priv is a second, independent control;",
        ha="center",
        fontsize=6.2,
        fontweight="bold",
        color="#343a40",
    )
    ax.text(
        10.85,
        0.65,
        "emptying it still returns NULL",
        ha="center",
        fontsize=6.2,
        fontweight="bold",
        color="#343a40",
    )
    ax.text(
        10.85,
        0.42,
        "(Layer 1 FILE absence alone is sufficient)",
        ha="center",
        fontsize=5.4,
        color="#6c757d",
    )

    # Visual callout from L1 bar down toward panel (c)
    arrow(ax, (6.32, 4.18), (8.50, 3.40), color="#922b21", lw=1.0, ms=9)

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
