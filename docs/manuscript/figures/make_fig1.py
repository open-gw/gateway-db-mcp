#!/usr/bin/env python3
"""Figure 1: request pipeline and sidecar chains (Kong / APISIX).

Redraws the camera-ready layout: no Apigee embedded panel. Adapter box
states sidecar mode (validated) vs embedded mode (generator output only).

    python3 docs/manuscript/figures/make_fig1.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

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


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=10,
            linewidth=1.0,
            color="#444444",
        )
    )


def stage_box(ax, x, y, w, h, title, lines, fc, ec):
    rounded(ax, x, y, w, h, fc, ec, lw=1.0, radius=0.06)
    ax.text(x + 0.08, y + h - 0.12, title, ha="left", va="top", fontsize=8, fontweight="bold")
    ax.text(x + 0.08, y + 0.10, lines, ha="left", va="bottom", fontsize=6.2, color="#222222")


def main() -> None:
    fig, ax = plt.subplots(figsize=(13.8, 8.8), dpi=DPI)
    ax.set_xlim(0, 13.8)
    ax.set_ylim(0, 8.8)
    ax.axis("off")

    ax.text(
        0.15,
        8.55,
        "(a) End-to-end flow — MCP client through gateway policy plane and deployment adapter",
        fontsize=10,
        fontweight="bold",
    )

    cols = [
        (0.2, "#dbe9f6", "#2b6cb0", "1. MCP client"),
        (2.85, "#dbe9f6", "#2b6cb0", "2. Gateway policy plane"),
        (5.5, "#fce8d5", "#c05621", "3. Deployment adapter"),
        (8.15, "#fdebd0", "#b7791f", "4. Shared bridge runtime"),
        (10.8, "#fadbd8", "#c0392b", "5. Database layer"),
    ]
    for x, fc, ec, title in cols:
        rounded(ax, x, 4.35, 2.5, 4.0, fc, ec, lw=1.2, radius=0.08)
        ax.text(x + 1.25, 8.10, title, ha="center", va="center", fontsize=8, fontweight="bold")

    inner(ax, 0.38, 6.95, 2.14, 0.85, "AI agent", "Claude / custom agent\nIDE extension / LLM pipeline")
    inner(ax, 0.38, 5.80, 2.14, 0.90, "MCP invocation", "tools/call\nJSON-RPC 2.0 over HTTP", fc="#e8f0fe")
    inner(ax, 0.38, 4.55, 2.14, 1.00, "Agent identity", "Bearer token\ntoken.client_id")
    arrow(ax, 1.45, 6.95, 1.45, 6.70)
    arrow(ax, 1.45, 5.80, 1.45, 5.55)

    inner(ax, 3.03, 7.10, 2.14, 0.70, "JWT / OAuth 2.1", "Verify token before bridge")
    inner(ax, 3.03, 6.20, 2.14, 0.70, "Rate limiting", "Per-agent cap\nroute / consumer")
    inner(ax, 3.03, 5.30, 2.14, 0.70, "HTTP proxy", "MCP or REST mapping\nto sidecar :8080")
    inner(ax, 3.03, 4.50, 2.14, 0.62, "OTel", "W3C traceparent\nstructured JSON")
    ax.text(4.10, 4.42, "Native gateway controls — validated end to end", ha="center", fontsize=5.6, color="#2b6cb0")

    inner(
        ax,
        5.68,
        6.55,
        2.14,
        1.30,
        "sidecar mode (validated)",
        "Kong OSS 3.9.3 / APISIX 3.13.0\nHTTP proxy → bridge :8080\nDocker / Cloud Run / K8s",
        fc="#fff7ed",
    )
    ax.text(6.75, 6.32, "OR", ha="center", fontsize=7, fontweight="bold", color="#c05621")
    inner(
        ax,
        5.68,
        4.55,
        2.14,
        1.55,
        "embedded mode\n(generator output only)",
        "Shaded JAR / OpenAPI emit\nnot a measured arm\nApigee X / others: documented",
        fc="#ffffff",
    )

    inner(ax, 8.33, 7.05, 1.02, 0.78, "Config", "CalloutConfig\ntyped properties")
    inner(ax, 9.42, 7.05, 1.02, 0.78, "Pools", "HikariCP\nsingleton")
    inner(ax, 8.33, 5.95, 1.02, 0.85, "Router", "MCP ops\n+ health")
    inner(ax, 9.42, 5.95, 1.02, 0.85, "Validator", "8 checks\nin sequence")
    inner(ax, 8.33, 4.55, 2.14, 1.15, "GenerateOpenAPI", "OpenAPI 3.0.3\nservers + tool schemas\nO(1+2n) metadata queries")
    arrow(ax, 8.84, 7.05, 8.84, 6.80)
    arrow(ax, 9.93, 7.05, 9.93, 6.80)
    arrow(ax, 8.84, 5.95, 9.40, 5.70)

    inner(ax, 10.98, 7.05, 2.14, 0.78, "JDBC / TCP", "Private network\nDB-specific driver")
    inner(ax, 10.98, 6.05, 2.14, 0.78, "Schema metadata", "tables · columns\nkeys · types", fc="#e8f5e9")
    inner(ax, 10.98, 5.22, 2.14, 0.62, "Read execution", "SELECT only · maxRows")
    inner(ax, 10.98, 4.50, 2.14, 0.55, "Mandatory floor", "Read-only DB user", fc="#fadbd8")
    arrow(ax, 12.05, 7.05, 12.05, 6.83)
    arrow(ax, 12.05, 6.05, 12.05, 5.84)
    arrow(ax, 12.05, 5.22, 12.05, 5.05)

    for x1, x2 in ((2.70, 2.85), (5.35, 5.50), (8.00, 8.15), (10.65, 10.80)):
        arrow(ax, x1, 6.20, x2, 6.20)

    ax.text(
        0.15,
        4.05,
        "(b) Kong OSS 3.9.3 sidecar — JWT, rate limit, HTTP proxy to bridge, OTel  ·  validated end to end",
        fontsize=10,
        fontweight="bold",
    )
    rounded(ax, 0.2, 2.35, 13.4, 1.55, "#eaf4fb", "#2b6cb0", lw=1.2, radius=0.08)
    kong = [
        (0.4, "JWT", "oauth2 / jwt plugin\nverify issuer + exp"),
        (3.55, "Rate limit", "kong rate-limiting\nper consumer"),
        (6.7, "HTTP proxy", "upstream bridge :8080\nsame JAR"),
        (9.85, "OTel", "opentelemetry plugin\ntrace export"),
    ]
    for i, (x, title, body) in enumerate(kong):
        stage_box(ax, x, 2.58, 2.95, 1.10, title, body, "#ffffff", "#2b6cb0")
        if i < 3:
            arrow(ax, x + 2.95, 3.13, kong[i + 1][0], 3.13)
    ax.text(6.9, 2.42, "Linear plugin chain · validated end to end on Kong OSS 3.9.3", ha="center", fontsize=6.2, color="#2b6cb0")

    ax.text(
        0.15,
        2.10,
        "(c) Apache APISIX 3.13.0 sidecar — same four stages, different chain shape, same bridge",
        fontsize=10,
        fontweight="bold",
    )
    rounded(ax, 0.2, 0.12, 13.4, 1.85, "#eafaf1", "#1e8449", lw=1.2, radius=0.08)

    # Visibly different: two-row route then plugins fan-in to the same bridge.
    apisix = [
        (0.4, 0.95, "JWT", "jwt-auth\niss match ≥ 3.12"),
        (3.3, 0.35, "Rate limit", "limit-count\nper consumer"),
        (6.2, 0.95, "HTTP proxy", "proxy-rewrite\nbridge :8080"),
        (9.1, 0.35, "OTel", "opentelemetry\nspan export"),
    ]
    for x, y, title, body in apisix:
        stage_box(ax, x, y, 2.7, 0.88, title, body, "#ffffff", "#1e8449")
    arrow(ax, 3.10, 1.39, 3.30, 0.79)
    arrow(ax, 6.00, 0.79, 6.20, 1.39)
    arrow(ax, 8.90, 1.39, 9.10, 0.79)
    inner(ax, 11.95, 0.70, 1.40, 0.80, "Bridge", "same JAR", fc="#fff7ed", ec="#c05621")
    arrow(ax, 11.80, 0.79, 11.95, 1.05)
    ax.text(6.9, 0.18, "Zigzag plugin graph · same four stages · same unmodified bridge container", ha="center", fontsize=6.2, color="#1e8449")

    fig.savefig(OUT, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {OUT.relative_to(ROOT)} at {DPI} dpi")


if __name__ == "__main__":
    main()
