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
import datetime as dt

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
OUT  = sys.argv[2] if len(sys.argv) > 2 else "."
BLUE, RUST, INK, GRID = "#2563EB", "#DC2626", "#191919", "#D9D9D9"
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9,
                     "axes.edgecolor": "#666666", "axes.linewidth": 0.8})
# Liberation Sans is metrically Arial-compatible; the journal requires Arial or Helvetica lettering.
import matplotlib.font_manager as _fm
_resolved_font = _fm.FontProperties(
    fname=_fm.findfont(_fm.FontProperties(family="Liberation Sans"))
).get_name()
if _resolved_font != "Liberation Sans":
    raise RuntimeError(
        "Required figure font Liberation Sans is missing; matplotlib resolved %r"
        % _resolved_font
    )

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
top = ax.get_ylim()[1]
for x, lab, col, st in [(1.0, "parity", "#666666", ":"), (med, "median %.2f" % med, INK, "-"),
                        (3.0, "register claims ~3x", RUST, "--")]:
    ax.axvline(x, color=col, linestyle=st, linewidth=1.4)
    ax.text(x, top*0.97, " " + lab, color=col, fontsize=8, rotation=90,
            va="top", ha="left")
below = sum(1 for x in ratios if x < 1); near = sum(1 for x in ratios if 2.5 <= x <= 3.5)
ax.set_xlabel("derived throughput / reported rate  (log scale)")
ax.set_ylabel("runs")
ax.set_title("Throughput ratio across %d archived runs" % len(ratios), loc="left", fontsize=10, color=INK)
ax.annotate("%d runs below parity: the reported rate overstates\n%d runs between 2.5 and 3.5" % (below, near),
            xy=(0.98, 0.72), xycoords="axes fraction", ha="right", fontsize=8, color="#666666")
ax.set_xticks([0.5, 1, 2, 3, 5, 10, 60])
ax.xaxis.set_major_formatter(FixedFormatter(["0.5", "1", "2", "3", "5", "10", "60"]))
ax.grid(axis="y", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "Fig1.png"), dpi=300)
fig.savefig(os.path.join(OUT, "Fig1.pdf"))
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
    fig2, ax2 = plt.subplots(figsize=(6.4, 2.6))
    ys = list(range(len(found)))[::-1]
    for (name, d), y in zip(found, ys):
        ax2.plot([d], [y], "o", color=BLUE, markersize=8, zorder=3)
        ax2.annotate("  %s" % name, (d, y), fontsize=8, va="center", color=INK)
    ax2.set_yticks([]); ax2.set_ylim(-0.8, len(found)-0.2)
    ax2.grid(axis="x", color=GRID, linewidth=0.6); ax2.set_axisbelow(True)
    ax2.set_title("First committed appearance of the figure 41, by file",
                  loc="left", fontsize=10, color=INK)
    ax2.set_xlabel("commit date")
    for sp in ("top","right","left"): ax2.spines[sp].set_visible(False)
    fig2.autofmt_xdate()
    fig2.tight_layout(); fig2.savefig(os.path.join(OUT,"Fig2.png"), dpi=300)
    fig2.savefig(os.path.join(OUT,"Fig2.pdf"))
    print("fig2:", [(n, str(d)) for n, d in found])
else:
    print("fig2: no appearances found; check repository depth")
