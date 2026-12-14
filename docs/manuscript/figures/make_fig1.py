#!/usr/bin/env python3
"""Figure 1: request pipeline and sidecar chains (Kong / APISIX).

Panel (a): MCP client → gateway policy plane (JWT RS256) → deployment
adapter → X-Gateway-Trust checkpoint → shared bridge runtime → DB with
mandatory read-only floor. Adapter: sidecar mode (validated) and
embedded mode (generator output only). No Apigee / Azure panels.

Panels (b)/(c): Kong OSS 3.9.3 and Apache APISIX 3.13.0 four-stage
sidecar chains, visibly different shapes, same bridge; both labelled
validated end to end.

    python3 docs/manuscript/figures/make_fig1.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "Fig1_pipeline_deployment.png"
DPI = 600


def rounded(ax, x, y, w, h, facecolor, edgecolor, lw=1.1, radius=0.08):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.012,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
    )
    ax.add_patch(box)
    return box


def inner(ax, x, y, w, h, title, body, fc="#ffffff", ec="#4a4a4a"):
    rounded(ax, x, y, w, h, fc, ec, lw=0.7, radius=0.05)
    ax.text(x + w / 2, y + h - 0.11, title, ha="center", va="top", fontsize=7.2, fontweight="bold")
    ax.text(x + w / 2, y + 0.08, body, ha="center", va="bottom", fontsize=5.8, color="#333333")


def arrow(ax, x1, y1, x2, y2, color="#444444"):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=10,
            linewidth=1.0,
            color=color,
        )
    )


def stage_box(ax, x, y, w, h, title, lines, fc, ec):
    rounded(ax, x, y, w, h, fc, ec, lw=1.0, radius=0.06)
    ax.text(x + 0.08, y + h - 0.12, title, ha="left", va="top", fontsize=8, fontweight="bold")
    ax.text(x + 0.08, y + 0.10, lines, ha="left", va="bottom", fontsize=6.2, color="#222222")


def trust_gate(ax, cx, cy):
    """Diamond checkpoint for X-Gateway-Trust between adapter and bridge."""
    hw, hh = 0.42, 0.38
    pts = [
        (cx, cy + hh),
        (cx + hw, cy),
        (cx, cy - hh),
        (cx - hw, cy),
    ]
    ax.add_patch(
        Polygon(pts, closed=True, facecolor="#fff3cd", edgecolor="#856404", linewidth=1.2)
    )
    ax.text(cx, cy + 0.08, "X-Gateway-Trust", ha="center", va="center", fontsize=5.4, fontweight="bold")
    ax.text(cx, cy - 0.12, "shared secret", ha="center", va="center", fontsize=4.8, color="#5c4800")


def main() -> None:
    fig, ax = plt.subplots(figsize=(14.2, 9.2), dpi=DPI)
    ax.set_xlim(0, 14.2)
    ax.set_ylim(0, 9.2)
    ax.axis("off")

    ax.text(
        0.15,
        8.95,
        "(a) End-to-end flow — MCP client through gateway policy plane and deployment adapter",
        fontsize=10,
        fontweight="bold",
    )

    # Five columns with a trust gate between adapter and bridge.
    cols = [
        (0.15, 2.35, "#dbe9f6", "#2b6cb0", "1. MCP client"),
        (2.65, 2.35, "#dbe9f6", "#2b6cb0", "2. Gateway policy plane"),
        (5.15, 2.35, "#fce8d5", "#c05621", "3. Deployment adapter"),
        (8.55, 2.35, "#fdebd0", "#b7791f", "4. Shared bridge runtime"),
        (11.55, 2.35, "#fadbd8", "#c0392b", "5. Database layer"),
    ]
    for x, w, fc, ec, title in cols:
        rounded(ax, x, 4.55, w, 4.15, fc, ec, lw=1.2, radius=0.08)
        ax.text(x + w / 2, 8.45, title, ha="center", va="center", fontsize=8, fontweight="bold")

    # Column 1 — MCP client
    inner(ax, 0.28, 7.25, 2.08, 0.85, "AI agent", "Claude / custom agent\nIDE extension / LLM pipeline")
    inner(ax, 0.28, 6.10, 2.08, 0.90, "MCP invocation", "tools/call\nJSON-RPC 2.0 over HTTP", fc="#e8f0fe")
    inner(ax, 0.28, 4.75, 2.08, 1.10, "Agent identity", "Bearer token\ntoken.client_id")
    arrow(ax, 1.32, 7.25, 1.32, 7.00)
    arrow(ax, 1.32, 6.10, 1.32, 5.85)

    # Column 2 — policy plane: JWT RS256 (not OAuth 2.1)
    inner(ax, 2.78, 7.40, 2.08, 0.70, "JWT validation (RS256)", "Verify token before bridge")
    inner(ax, 2.78, 6.50, 2.08, 0.70, "Rate limiting", "Per-agent cap\nroute / consumer")
    inner(ax, 2.78, 5.60, 2.08, 0.70, "HTTP proxy", "MCP or REST mapping\nto sidecar :8080")
    inner(ax, 2.78, 4.75, 2.08, 0.65, "OTel", "W3C traceparent\nstructured JSON")
    ax.text(
        3.82,
        4.62,
        "Native gateway controls — validated end to end",
        ha="center",
        fontsize=5.4,
        color="#2b6cb0",
    )

    # Column 3 — deployment adapter
    inner(
        ax,
        5.28,
        6.85,
        2.08,
        1.30,
        "sidecar mode (validated)",
        "Kong OSS 3.9.3 / APISIX 3.13.0\nHTTP proxy → bridge :8080\nDocker / Cloud Run / K8s",
        fc="#fff7ed",
    )
    ax.text(6.32, 6.58, "OR", ha="center", fontsize=7, fontweight="bold", color="#c05621")
    inner(
        ax,
        5.28,
        4.75,
        2.08,
        1.60,
        "embedded mode\n(generator output only)",
        "Shaded JAR / OpenAPI emit\nnot a measured arm\ngenerator output only",
        fc="#ffffff",
    )

    # X-Gateway-Trust checkpoint between adapter and bridge
    trust_gate(ax, 7.95, 6.45)
    ax.text(
        7.95,
        5.85,
        "Bridge refuses all requests\nincluding /health without it",
        ha="center",
        fontsize=5.2,
        color="#856404",
    )
    arrow(ax, 7.50, 6.45, 7.53, 6.45, color="#856404")
    arrow(ax, 8.37, 6.45, 8.55, 6.45, color="#856404")

    # Column 4 — shared bridge runtime
    inner(ax, 8.70, 7.40, 0.95, 0.75, "Config", "CalloutConfig\ntyped props")
    inner(ax, 9.75, 7.40, 0.95, 0.75, "Pools", "HikariCP\nsingleton")
    inner(ax, 8.70, 6.30, 0.95, 0.85, "Router", "MCP ops\n+ health")
    inner(ax, 9.75, 6.30, 0.95, 0.85, "Validator", "8 checks\nin sequence")
    inner(
        ax,
        8.70,
        4.75,
        2.00,
        1.30,
        "GenerateOpenAPI",
        "OpenAPI 3.0.3\nservers + tool schemas\nO(1+2n) metadata queries",
    )
    arrow(ax, 9.17, 7.40, 9.17, 7.15)
    arrow(ax, 10.22, 7.40, 10.22, 7.15)
    arrow(ax, 9.17, 6.30, 9.70, 6.05)

    # Column 5 — database with mandatory floor
    inner(ax, 11.70, 7.40, 2.05, 0.75, "JDBC / TCP", "Private network\nDB-specific driver")
    inner(ax, 11.70, 6.40, 2.05, 0.75, "Schema metadata", "tables · columns\nkeys · types", fc="#e8f5e9")
    inner(ax, 11.70, 5.55, 2.05, 0.62, "Read execution", "SELECT only · maxRows")
    inner(ax, 11.70, 4.75, 2.05, 0.55, "Mandatory floor", "Read-only DB user", fc="#fadbd8")
    arrow(ax, 12.72, 7.40, 12.72, 7.15)
    arrow(ax, 12.72, 6.40, 12.72, 6.17)
    arrow(ax, 12.72, 5.55, 12.72, 5.30)

    # Flow arrows between columns (skip trust gate which has its own)
    arrow(ax, 2.50, 6.45, 2.65, 6.45)
    arrow(ax, 5.00, 6.45, 5.15, 6.45)
    arrow(ax, 10.90, 6.45, 11.55, 6.45)

    # Panel (b) Kong — linear chain, JWT RS256
    ax.text(
        0.15,
        4.25,
        "(b) Kong Gateway OSS 3.9.3 sidecar — JWT RS256 → rate-limiting → HTTP proxy → OTel"
        "  ·  validated end to end",
        fontsize=9.5,
        fontweight="bold",
    )
    rounded(ax, 0.15, 2.45, 13.9, 1.60, "#eaf4fb", "#2b6cb0", lw=1.2, radius=0.08)
    kong = [
        (0.35, "JWT RS256", "jwt plugin\nissuer + exp + RS256"),
        (3.55, "Rate limiting", "rate-limiting plugin\nper consumer"),
        (6.75, "HTTP proxy", "upstream bridge :8080\nsame JAR"),
        (9.95, "OTel", "opentelemetry plugin\ntrace export"),
    ]
    for i, (x, title, body) in enumerate(kong):
        stage_box(ax, x, 2.70, 2.95, 1.10, title, body, "#ffffff", "#2b6cb0")
        if i < 3:
            arrow(ax, x + 2.95, 3.25, kong[i + 1][0], 3.25)
    ax.text(
        7.1,
        2.55,
        "Linear plugin chain · validated end to end on Kong Gateway OSS 3.9.3",
        ha="center",
        fontsize=6.2,
        color="#2b6cb0",
    )

    # Panel (c) APISIX — zigzag shape, same four stages
    ax.text(
        0.15,
        2.20,
        "(c) Apache APISIX 3.13.0 sidecar — same four stages, different chain shape, same bridge"
        "  ·  validated end to end",
        fontsize=9.5,
        fontweight="bold",
    )
    rounded(ax, 0.15, 0.12, 13.9, 1.95, "#eafaf1", "#1e8449", lw=1.2, radius=0.08)

    apisix = [
        (0.35, 1.00, "JWT RS256", "jwt-auth\nRS256 / iss match"),
        (3.25, 0.35, "Rate limiting", "limit-count\nper consumer"),
        (6.15, 1.00, "HTTP proxy", "proxy-rewrite\nbridge :8080"),
        (9.05, 0.35, "OTel", "opentelemetry\nspan export"),
    ]
    for x, y, title, body in apisix:
        stage_box(ax, x, y, 2.70, 0.88, title, body, "#ffffff", "#1e8449")
    arrow(ax, 3.05, 1.44, 3.25, 0.79)
    arrow(ax, 5.95, 0.79, 6.15, 1.44)
    arrow(ax, 8.85, 1.44, 9.05, 0.79)
    inner(ax, 12.00, 0.75, 1.50, 0.80, "Bridge", "same JAR", fc="#fff7ed", ec="#c05621")
    arrow(ax, 11.75, 0.79, 12.00, 1.10)
    ax.text(
        7.1,
        0.20,
        "Zigzag plugin graph · validated end to end · same unmodified bridge container",
        ha="center",
        fontsize=6.2,
        color="#1e8449",
    )

    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")


if __name__ == "__main__":
    main()
