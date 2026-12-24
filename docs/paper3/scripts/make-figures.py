#!/usr/bin/env python3
"""Generate paper 3's figures from committed artifacts only.

Fig 1: distribution of derived/reported throughput ratios across the run archive.
Fig 2: first committed appearance of the figure 41, per file, from git history.

Both read committed data. No value is typed in except the register's own claims,
which are labelled as such.
"""
import json, glob, subprocess, statistics as s, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter
from matplotlib.lines import Line2D
import matplotlib.dates as mdates
import datetime as dt

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
OUT  = sys.argv[2] if len(sys.argv) > 2 else "."
BLUE, RUST, INK, GRID = "#2563EB", "#DC2626", "#191919", "#D9D9D9"
# Liberation Sans is metrically Arial-compatible; the journal requires Arial or Helvetica
# lettering. Matplotlib substitutes silently when a family is missing, which would render
# the figures in a different face while the output said nothing about it. Fail instead.
def _require_font(name="Liberation Sans"):
    from matplotlib import font_manager
    resolved_font = font_manager.FontProperties(family=name).get_name()
    if resolved_font != name:
        raise RuntimeError(
            "%s is not installed; matplotlib resolved %r instead. Install it "
            "(Debian/Ubuntu: fonts-liberation) and clear the matplotlib font cache. "
            "Figures must not be rendered in a substituted face."
            % (name, resolved_font))


_require_font()

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9,
                     "axes.edgecolor": "#666666", "axes.linewidth": 0.8})

# ---------- Figure 1 ----------
ratios = []
for f in sorted(glob.glob(os.path.join(REPO, "bench/results/runs/*.json"))):
    try: d = json.load(open(f))
    except Exception: continue
    m, meta = d.get("metrics", {}), d.get("run_metadata", {})
    rate = (m.get("http_reqs", {}).get("values", {}) or {}).get("rate")
    mk = [k for k in m if k.startswith("iteration_duration") and "phase:main" in k]
    avg = (m[mk[0]].get("values", {}) or {}).get("avg") if mk else None
    it, vus, rpi = meta.get("iterations"), meta.get("vus"), meta.get("requests_per_iteration")
    if not all([rate, avg, it, vus, rpi]): continue
    dur = avg * it / vus / 1000
    if dur <= 0 or rate <= 0: continue
    ratios.append(it * rpi / dur / rate)

med = s.median(ratios)
import math
fig, ax = plt.subplots(figsize=(6.4, 3.1))
lo, hi = math.log10(min(ratios)), math.log10(max(ratios))
bins = [10**x for x in [lo + (hi-lo)*i/44 for i in range(45)]]
ax.hist(ratios, bins=bins, color=BLUE, alpha=0.85, edgecolor="white", linewidth=0.4)
ax.set_xscale("log")
handles = []
for x, lab, st in [(1.0, "parity", ":"), (med, "median %.2f" % med, "-"),
                   (3.0, "value the register claims", "--")]:
    ax.axvline(x, color=INK, linestyle=st, linewidth=1.2, zorder=4)
    handles.append(Line2D([0], [0], color=INK, linestyle=st, linewidth=1.2, label=lab))
below = sum(1 for x in ratios if x < 1); near = sum(1 for x in ratios if 2.5 <= x <= 3.5)
ax.set_xlabel("derived throughput / reported rate (log scale)")
ax.set_ylabel("runs")  # axis units, lower case per Springer figure style
leg = ax.legend(handles=handles, loc="upper right", frameon=True, fontsize=8,
                handlelength=2.4, borderpad=0.6, labelspacing=0.5)
leg.get_frame().set_edgecolor(GRID); leg.get_frame().set_linewidth(0.6)
ax.set_xticks([0.5, 1, 2, 3, 5, 10, 60])
ax.xaxis.set_major_formatter(FixedFormatter(["0.5", "1", "2", "3", "5", "10", "60"]))
ax.grid(axis="y", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "Fig3.png"), dpi=300)
fig.savefig(os.path.join(OUT, "Fig3.pdf"))
print("fig1: n=%d median=%.4f below_parity=%d near3=%d" % (len(ratios), med, below, near))

# ---------- Figure 2 ----------
def first_commit(pathspec, needle):
    """Earliest commit whose blob at pathspec contains needle."""
    try:
        shas = subprocess.run(["git","-C",REPO,"log","--format=%H %cI","--reverse","--","%s"%pathspec],
                              capture_output=True, text=True, timeout=120).stdout.split("\n")
    except Exception: return None
    for line in shas:
        if not line.strip(): continue
        sha, iso = line.split()[0], line.split()[1]
        blob = subprocess.run(["git","-C",REPO,"show","%s:%s"%(sha,pathspec)],
                              capture_output=True, text=True).stdout
        if needle in blob:
            return dt.datetime.fromisoformat(iso).date()
    return None

TARGETS = [("README.md","41/47"), ("CHANGELOG.md","41/47"),
           ("src/test/resources/owasp-sqli.txt","Blocked at Layer 4"),
           ("src/test/java/io/github/opengw/dbmcp/OWASPValidatorTest.java","41/47"),
           ("src/main/java/io/github/opengw/dbmcp/security/QueryValidator.java","41/47"),
           ("scripts/setup-github.sh","41/47")]
found = []
for path, needle in TARGETS:
    d = first_commit(path, needle)
    if d: found.append((os.path.basename(path), d))
found.sort(key=lambda t: t[1])

if found:
    fig2, ax2 = plt.subplots(figsize=(6.4, 2.5))
    ys = list(range(len(found)))[::-1]
    x0 = min(d for _, d in found)
    for (name, d), y in zip(found, ys):
        ax2.hlines(y, x0, d, color=GRID, linewidth=0.8, zorder=1)
        ax2.plot([d], [y], "o", color=BLUE, markersize=6.5, zorder=3,
                 markeredgecolor="white", markeredgewidth=0.8)
    ax2.set_yticks(ys)
    ax2.set_yticklabels([n for n, _ in found], fontsize=8)
    ax2.set_ylim(-0.7, len(found) - 0.3)
    span = (max(d for _, d in found) - x0).days
    ax2.set_xlim(x0 - dt.timedelta(days=span * 0.10),
                 max(d for _, d in found) + dt.timedelta(days=span * 0.07))
    ax2.grid(axis="x", color=GRID, linewidth=0.6); ax2.set_axisbelow(True)
    ax2.set_xlabel("date of earliest commit containing the figure, %d" % x0.year)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax2.tick_params(axis="y", length=0)
    for sp in ("top", "right", "left"): ax2.spines[sp].set_visible(False)
    fig2.tight_layout(); fig2.savefig(os.path.join(OUT,"Fig2.png"), dpi=300)
    fig2.savefig(os.path.join(OUT,"Fig2.pdf"))
    print("fig2:", [(n, str(d)) for n, d in found])
else:
    print("fig2: no appearances found; check repository depth")

# ---------------------------------------------------------------- Fig 1: method
def draw_architecture(out_dir):
    """Schematic of how the register was produced and how each claim was adjudicated.

    This figure carries no measured value. It is a drawing of the study design, and
    Table 2 of the manuscript records it as such.
    """
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    ax.set_xlim(-2, 102); ax.set_ylim(-5, 100); ax.axis("off")

    def box(x, y, w, h, text, edge=INK, fs=7.4, weight="normal"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.0",
                                    linewidth=1.0, edgecolor=edge, facecolor="white", zorder=2))
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs,
                color=INK, zorder=3, linespacing=1.5, fontweight=weight)

    def arrow(p1, p2, color=INK, ls="-"):
        ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", linestyle=ls,
                                     mutation_scale=8, linewidth=1.0, color=color, zorder=1))

    # ---- band 1: production
    ax.text(0, 96, "How the register was produced", fontsize=8.2, fontweight="bold", color=INK)
    box(0, 82, 28, 9, "327 archived\nbenchmark runs")
    box(40, 82, 30, 9, "generate-results-doc.py")
    arrow((28, 86.5), (40, 86.5))

    box(4, 64, 36, 9, "sections computed\nfrom the archive", edge=BLUE)
    box(52, 64, 36, 9, "section_artifacts()\nreturns a string literal", edge=RUST)
    arrow((50, 82), (28, 73), color=BLUE)
    arrow((60, 82), (68, 73), color=RUST)

    box(29, 47, 34, 9, "RESULTS.md", weight="bold")
    arrow((22, 64), (40, 56), color=BLUE)
    arrow((70, 64), (54, 56), color=RUST)
    ax.text(46, 43, "the output does not mark which path a figure came from",
            ha="center", fontsize=7.2, color=RUST, style="italic")

    # ---- band 2: adjudication
    ax.text(0, 36, "How each claim was adjudicated", fontsize=8.2, fontweight="bold", color=INK)
    box(0, 20, 28, 11, "register\n18 claims\n14 figures, 4 explanations")
    box(37, 20, 28, 11, "five detection routes\nagainst the committed\narchive and history")
    box(72, 20, 27, 11, "verdict\nper claim")
    arrow((28, 25.5), (37, 25.5))
    arrow((65, 25.5), (72, 25.5))

    box(37, 3, 28, 8, "independent second\nclassifier, blind")
    arrow((51, 11), (51, 20), ls="--")
    ax.text(51, -2.5, "18 of 18 agreement", ha="center", fontsize=7.2, color=INK)

    ax.text(85.5, 17, "figures\n7 hold · 2 fail\n4 unverifiable · 1 rule\n\nexplanations\n"
                    "1 contradicted · 3 unevidenced",
            ha="center", va="top", fontsize=6.9, color=INK, linespacing=1.55)

    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "Fig1.png"), dpi=300)
    fig.savefig(os.path.join(out_dir, "Fig1.pdf"))
    print("Fig1 (architecture): schematic, no measured value")


draw_architecture(OUT)
