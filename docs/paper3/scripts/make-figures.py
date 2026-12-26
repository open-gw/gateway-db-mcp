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
BLUE, RUST, INK, GRID = "#5C94C8", "#C0504A", "#2B2B2B", "#E2E2E2"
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

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8.5,
                     "pdf.fonttype": 42, "ps.fonttype": 42,
                     "axes.edgecolor": "#8A8A8A", "axes.linewidth": 0.8,
                     "axes.labelsize": 8.7, "xtick.labelsize": 8.3,
                     "ytick.labelsize": 8.3, "legend.fontsize": 8.2,
                     "xtick.major.size": 3.0, "ytick.major.size": 3.0,
                     "xtick.color": "#5A5A5A", "ytick.color": "#5A5A5A"})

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
fig, ax = plt.subplots(figsize=(6.4, 2.7))
lo, hi = math.log10(min(ratios)), math.log10(max(ratios))
bins = [10**x for x in [lo + (hi-lo)*i/44 for i in range(45)]]
ax.hist(ratios, bins=bins, color=BLUE, edgecolor="white", linewidth=0.35, zorder=2)
ax.set_xscale("log")
handles = []
for x, lab, st, col in [(1.0, "parity", ":", "#5A5A5A"),
                        (med, "median %.2f" % med, "-", INK),
                        (3.0, "value the register claims", "--", RUST)]:
    ax.axvline(x, color=col, linestyle=st, linewidth=1.1, zorder=4)
    handles.append(Line2D([0], [0], color=col, linestyle=st, linewidth=1.1, label=lab))
below = sum(1 for x in ratios if x < 1); near = sum(1 for x in ratios if 2.5 <= x <= 3.5)
ax.set_xlabel("derived throughput / reported rate (log scale)")
ax.set_ylabel("runs")  # axis units, lower case per Springer figure style
leg = ax.legend(handles=handles, loc="upper right", frameon=True,
                handlelength=2.2, borderpad=0.55, labelspacing=0.45)
leg.get_frame().set_edgecolor(GRID); leg.get_frame().set_linewidth(0.6)
leg.get_frame().set_boxstyle("round,pad=0.3,rounding_size=0.2")
ax.set_xticks([0.5, 1, 2, 3, 5, 10, 60])
ax.xaxis.set_major_formatter(FixedFormatter(["0.5", "1", "2", "3", "5", "10", "60"]))
ax.grid(axis="y", color=GRID, linewidth=0.6); ax.set_axisbelow(True)
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "Fig4.png"), dpi=300)
fig.savefig(os.path.join(OUT, "Fig4.pdf"))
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
    fig2, ax2 = plt.subplots(figsize=(6.4, 2.4))
    ys = list(range(len(found)))[::-1]
    x0 = min(d for _, d in found)
    last = max(d for _, d in found)
    for (name, d), y in zip(found, ys):
        # the corpus is last: the instrument was edited to agree with the manuscript
        is_last = (d == last)
        col = RUST if is_last else BLUE
        ax2.hlines(y, x0, d, color=GRID, linewidth=0.9, zorder=1)
        ax2.plot([d], [y], "o", color=col, markersize=5.6, zorder=3,
                 markeredgecolor="white", markeredgewidth=0.9)
    ax2.set_yticks(ys)
    ax2.set_yticklabels([n for n, _ in found])
    for lbl, (name, d) in zip(ax2.get_yticklabels(), found):
        lbl.set_color(RUST if d == last else INK)
    ax2.set_ylim(-0.75, len(found) - 0.25)
    ax2.annotate("committed last, after the\nfigure was already published",
                 xy=(last, 0), xytext=(-6, 14), textcoords="offset points",
                 ha="right", va="bottom", fontsize=8.0, color=RUST, linespacing=1.5)
    span = (max(d for _, d in found) - x0).days
    ax2.set_xlim(x0 - dt.timedelta(days=span * 0.10),
                 max(d for _, d in found) + dt.timedelta(days=span * 0.07))
    ax2.grid(axis="x", color=GRID, linewidth=0.55); ax2.set_axisbelow(True)
    ax2.set_xlabel("date of earliest commit containing the figure, %d" % x0.year)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax2.tick_params(axis="y", length=0)
    for sp in ("top", "right", "left"): ax2.spines[sp].set_visible(False)
    fig2.tight_layout(); fig2.savefig(os.path.join(OUT,"Fig3.png"), dpi=300)
    fig2.savefig(os.path.join(OUT,"Fig3.pdf"))
    print("fig2:", [(n, str(d)) for n, d in found])
else:
    print("fig2: no appearances found; check repository depth")

# ------------------------------------------------------- Fig 1: C4 container diagram
# ---------------------------------------------------------------- Figures 1 and 2 (Graphviz)
import collections, glob, json, subprocess

FONT = "Liberation Sans"
INK, MUTE, DIRECT, BOUNDC = "#2B2B2B", "#5A6168", "#B03A34", "#8A9199"
CONTAINER = ("#E8F1FB", "#3C7EBF")
STORE     = ("#EDEEEF", "#8A9199")
AUTHORED  = ("#FBEAEA", "#C0504A")
HUMAN     = ("#C3D6EC", "#1F4668")
SUPPORT   = ("#FFFFFF", "#8A9199")

def _arm_counts():
    """Runs per arm, computed from the committed archive. Legacy target names are
    folded the way canonicalizeTarget() in bench/k6/latency.js folds them."""
    alias = {"gateway": "kong-governed", "passthrough": "kong-passthrough"}
    c = collections.Counter()
    for f in glob.glob(os.path.join(REPO, "bench/results/runs/*.json")):
        with open(f) as fh:
            t = json.load(fh)["run_metadata"]["target"]
        c[alias.get(t, t)] += 1
    return c

class _Canvas:
    """Pinned-coordinate Graphviz drawing (neato -n2). Units are points,
    y is measured from the top. Every box and connector is placed explicitly."""
    ARROW = 6.0

    def __init__(self, w, h):
        self.w, self.h, self.items, self.k = w, h, [], 0

    def _pt(self, x, y):
        return f"{x:.1f},{self.h - y:.1f}"

    def node(self, x, y, w, h, label, colors=("none", "none"), shape="box",
             style="rounded,filled", nid=None, pen=1.0):
        self.k += 1
        nid = nid or f"n{self.k}"
        fill, edge = colors
        self.items.append(f'{nid} [pos="{self._pt(x, y)}!", width={w/72:.3f}, height={h/72:.3f}, fixedsize=true, '
                          f'shape={shape}, style="{style}", fillcolor="{fill}", color="{edge}", penwidth={pen}, '
                          f'margin=0, label={label}];')

    def boundary(self, x0, y0, x1, y1, color=BOUNDC):
        self.node((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, '""', ("none", color), style="dashed", pen=0.9)

    def text(self, x, y, label, color=INK, size=8.5, bold=False, w=10, h=8):
        lab = label.replace("\n", "<BR/>")
        if bold:
            lab = f"<B>{lab}</B>"
        self.items.append(f't{len(self.items)} [pos="{self._pt(x, y)}!", shape=plaintext, width={w/72:.3f}, '
                          f'height={h/72:.3f}, margin=0, style="", '
                          f'label=<<FONT COLOR="{color}" POINT-SIZE="{size}">{lab}</FONT>>];')

    def path(self, pts, color=INK, dashed=False, arrow=True):
        """Orthogonal polyline through pts; arrow head at the last point."""
        pts = list(pts)
        tip = pts[-1]
        if arrow:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
            pts[-1] = (x1 - (x1 - x0) / L * self.ARROW, y1 - (y1 - y0) / L * self.ARROW)
        spl = [self._pt(*pts[0])]
        for p0, p1 in zip(pts, pts[1:]):
            spl += [self._pt(*p0), self._pt(*p1), self._pt(*p1)]
        pos = " ".join(spl)
        if arrow:
            pos = f"e,{self._pt(*tip)} " + pos
        for end in ("a", "b"):
            self.items.append(f'{end}{len(self.items)} [shape=point, width=0.001, style=invis, pos="{self._pt(*pts[0])}!"];')
        a_id, b_id = self.items[-2].split()[0], self.items[-1].split()[0]
        st = ', style=dashed' if dashed else ''
        self.items.append(f'{a_id} -> {b_id} [pos="{pos}", color="{color}", penwidth=0.9, arrowsize=0.6{st}'
                          f'{"" if arrow else ", dir=none"}];')

    def render(self, out_dir, stem):
        anchor = [f'c0 [shape=point, style=invis, pos="0,0!", width=0.001];',
                  f'c1 [shape=point, style=invis, pos="{self.w},{self.h}!", width=0.001];']
        dot = (f'digraph G {{\ngraph [fontname="{FONT}", pad=0.02, margin=0, splines=true, outputorder=nodesfirst];\n'
               f'node [fontname="{FONT}", fontsize=8, fontcolor="{INK}"];\nedge [fontname="{FONT}"];\n'
               + "\n".join(anchor + self.items) + "\n}\n")
        src = os.path.join(out_dir, stem + ".dot")
        with open(src, "w") as fh:
            fh.write(dot)
        for fmt, extra in (("pdf", []), ("png", ["-Gdpi=300"])):
            subprocess.run(["neato", "-n2", "-T" + fmt, *extra, src, "-o",
                            os.path.join(out_dir, f"{stem}.{fmt}")], check=True)

def _lab(title, tech, lines=(), title_color=INK, ts=9.5, hs=8.0, bs=8.5):
    rows = [f'<TR><TD><B><FONT POINT-SIZE="{ts}" COLOR="{title_color}">{title}</FONT></B></TD></TR>']
    rows += [f'<TR><TD><FONT POINT-SIZE="{hs}" COLOR="{MUTE}">{t}</FONT></TD></TR>'
             for t in tech.split("\n") if t]
    rows += [f'<TR><TD><FONT POINT-SIZE="{bs}">{l}</FONT></TD></TR>' for l in lines]
    return '<<TABLE BORDER="0" CELLSPACING="0" CELLPADDING="0">' + "".join(rows) + "</TABLE>>"

def draw_system(out_dir):
    n = _arm_counts()
    c = _Canvas(450, 592)

    c.boundary(6, 2, 444, 88)
    c.text(78, 12, "MEASUREMENT HARNESS", BOUNDC, 8.0, True, 132)
    c.node(85, 52, 130, 46, _lab("k6 load generator", "[k6 0.54.0]", ["REST arms"]), CONTAINER)
    c.node(220, 48, 100, 56, _lab("Run archive", "[JSON + index]",
                                  [f"{sum(n.values())} runs"]), STORE,
           shape="cylinder", style="filled")
    c.node(360, 52, 130, 46, _lab("Python load generator", "[FastMCP, httpx]",
                                  ["MCP arms, REST control"]), CONTAINER)
    c.path([(150, 52), (167, 52)])
    c.path([(295, 52), (273, 52)])

    c.boundary(6, 96, 444, 432)
    c.text(68, 423, "SYSTEM UNDER TEST", BOUNDC, 8.0, True, 112)
    c.boundary(36, 118, 380, 194, "#C0504A")
    c.text(196, 128, "POLICY ENFORCEMENT BOUNDARY", "#C0504A", 8.0, True, 188)

    gw = ["governed and passthrough"]
    c.node(112, 158, 142, 46, _lab("Apache APISIX 3.13.0", "[gateway]", gw), CONTAINER)
    c.node(300, 158, 148, 46, _lab("Kong Gateway OSS 3.9.3", "[gateway]", gw), CONTAINER)
    c.node(345, 240, 150, 44, _lab("MCP server", "[FastMCP 2.14.7]",
                                   ["OpenAPI to MCP tools"]), CONTAINER)
    bridge = ('<<TABLE BORDER="0" CELLSPACING="4" CELLPADDING="2">'
              '<TR><TD COLSPAN="2"><B><FONT POINT-SIZE="9.5">GatewayDB-MCP bridge</FONT></B><BR/>'
              '<FONT POINT-SIZE="8" COLOR="' + MUTE + '">[Java, no policy plane of its own]</FONT></TD></TR>'
              '<TR><TD BORDER="1" COLOR="#7FAFD8" BGCOLOR="#F5FAFE">'
              '<FONT POINT-SIZE="8.5">OpenAPI generator</FONT></TD>'
              '<TD BORDER="1" COLOR="#7FAFD8" BGCOLOR="#F5FAFE">'
              '<FONT POINT-SIZE="8.5">QueryValidator</FONT></TD></TR></TABLE>>')
    c.node(220, 308, 262, 60, bridge, CONTAINER)
    c.node(220, 392, 136, 44, _lab("MySQL 8.0", "[data store]", ["read-only credential"]),
           STORE, shape="cylinder", style="filled")

    c.path([(92, 75), (92, 132)])
    c.text(106, 105, "REST", w=24)
    c.path([(124, 75), (124, 104), (300, 104), (300, 132)])
    c.text(202, 96, "REST", w=24)
    c.path([(336, 75), (336, 132)])
    c.text(350, 105, "MCP", w=24)
    c.path([(112, 184), (112, 275)])
    c.text(126, 230, "REST", w=24)
    c.path([(268, 184), (268, 275)])
    c.text(254, 230, "REST", w=24)
    c.path([(330, 184), (330, 215)])
    c.text(348, 205, "MCP", w=24)
    c.path([(318, 264), (318, 275)])
    c.text(356, 270, "REST, OpenAPI", w=62)
    c.path([(220, 340), (220, 367)])
    c.text(238, 355, "JDBC", w=26)

    c.path([(20, 52), (12, 52), (12, 308), (86, 308)], DIRECT, True)
    c.text(56, 296, "REST direct", DIRECT, 8.5, w=50)
    c.path([(398, 75), (398, 215)], DIRECT, True)
    c.text(416, 140, "MCP\ndirect", DIRECT, 8.5, w=24, h=20)
    c.path([(425, 52), (434, 52), (434, 322), (354, 322)], DIRECT, True)
    c.text(400, 310, "REST control", DIRECT, 8.5, w=56)

    order = [("direct", "k6", "bridge"), ("kong-passthrough", "k6", "Kong, bridge"),
             ("kong-governed", "k6", "Kong, bridge"),
             ("apisix-passthrough", "k6", "APISIX, bridge"),
             ("apisix-governed", "k6", "APISIX, bridge"), ("rest-python", "Python", "bridge"),
             ("mcp-direct", "Python", "MCP server, bridge"),
             ("mcp-governed", "Python", "Kong, MCP server, bridge")]
    assert set(n) == {x for x, _, _ in order}, set(n)

    def cell(v, align="LEFT", head=False):
        bg = ' BGCOLOR="#EDEEEF"' if head else ""
        v = "<B>%s</B>" % v if head else v
        return '<TD ALIGN="%s"%s>%s</TD>' % (align, bg, v)

    t = ('<<FONT POINT-SIZE="8"><TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" '
         'CELLPADDING="2.5" COLOR="#C9CDD1">'
         + '<TR>' + cell("Arm", head=True) + cell("Load", head=True)
         + cell("Request path to MySQL", head=True) + cell("Runs", "RIGHT", True) + '</TR>')
    for arm, g, pth in order:
        t += '<TR>' + cell(arm) + cell(g) + cell(pth) + cell(n[arm], "RIGHT") + '</TR>'
    t += "</TABLE></FONT>>"
    c.node(160, 512, 300, 145, t, shape="plaintext", style="")

    c.node(324, 448, 15, 10, '""', CONTAINER, style="filled")
    c.text(360, 448, "container", INK, 8.5, w=48)
    c.node(324, 469, 15, 11, '""', STORE, shape="cylinder", style="filled")
    c.text(362, 469, "data store", INK, 8.5, w=52)
    c.node(325, 490, 17, 10, '""', ("none", BOUNDC), style="dashed")
    c.text(359, 490, "boundary", INK, 8.5, w=46)
    c.path([(318, 511), (336, 511)])
    c.text(372, 511, "request or data", INK, 8.5, w=72)
    c.path([(318, 532), (336, 532)], DIRECT, True)
    c.text(379, 532, "bypasses gateways", DIRECT, 8.5, w=86)

    c.render(out_dir, "Fig1")

def draw_architecture(out_dir):
    c = _Canvas(450, 552)

    c.boundary(6, 2, 444, 142)
    c.text(150, 13, "(a) PRODUCTION OF THE RESULTS DOCUMENT (Section 2)", BOUNDC, 8.0, True, 284)
    c.node(56, 78, 86, 46, _lab("Run archive", "[JSON documents]"), STORE,
           shape="cylinder", style="filled")
    c.node(163, 78, 94, 38, _lab("Results generator", "[Python]"), CONTAINER)
    c.node(300, 52, 128, 36, _lab("Computed sections", "[evaluated from the archive]"), CONTAINER)
    c.node(300, 108, 128, 36, _lab("section_artifacts()", "[returns a string literal]",
                                   title_color="#8E3330"), AUTHORED)
    c.node(410, 78, 60, 54, _lab("RESULTS.md", "[one document]"), STORE)
    c.path([(99, 78), (114, 78)])
    c.path([(210, 70), (222, 70), (222, 52), (234, 52)])
    c.path([(210, 86), (222, 86), (222, 108), (234, 108)], "#C0504A")
    c.path([(364, 52), (374, 52), (374, 68), (378, 68)])
    c.path([(364, 108), (374, 108), (374, 88), (378, 88)], "#C0504A")
    c.text(225, 132, "No marker in the document separates the computed path from the authored one.",
           MUTE, 8.0, w=330)

    c.boundary(6, 158, 444, 392)
    c.text(340, 169, "(b) CENSUS: closed population (Section 5)", BOUNDC, 8.0, True, 190)
    c.path([(410, 105), (410, 152), (100, 152), (100, 188)], "#C0504A")
    c.text(165, 168, "register section", INK, 8.5, w=70)
    c.node(118, 212, 170, 52, _lab("Register", "[literal text in RESULTS.md]",
                                   ["18 claims: 14 figures,", "4 explanations"]), AUTHORED)
    c.node(336, 212, 170, 52, _lab("derive-fault-figures.py", "[script, committed output]",
                                   ["values from the run archive"]), CONTAINER)
    c.path([(118, 238), (118, 250), (336, 250), (336, 238)], arrow=False)
    c.path([(118, 250), (118, 266)])
    c.path([(336, 250), (336, 266)])
    c.node(118, 292, 170, 48, _lab("First classification", "[made for this paper]",
                                   ["recorded in Table 1"]), HUMAN)
    c.node(336, 292, 170, 48, _lab("Second classification", "[outside reader]",
                                   ["without sight of Table 1"]), HUMAN)
    c.path([(150, 316), (150, 332)])
    c.path([(304, 316), (304, 332)])
    c.node(225, 360, 290, 52, _lab("Verdicts agree on 18 of 18", "[one class per claim]",
                                   ["figures: 7 hold, 2 fail, 4 unverifiable, 1 rule",
                                    "explanations: 1 contradicted, 3 unevidenced"]), CONTAINER)

    c.boundary(6, 404, 444, 496)
    c.text(158, 415, "(c) FAULT CATALOGUE: retrospective, opportunistic (Section 4)",
           BOUNDC, 8.0, True, 296)
    c.node(80, 456, 132, 48, _lab("Project records", "[documents, harness]",
                                  ["four months of faults"]), STORE)
    c.node(238, 456, 146, 62, _lab("Five detection routes", "[no systematic search]",
                                   ["external review, control arm,", "re-measurement, bisection,",
                                    "harness inspection"]), CONTAINER)
    c.node(392, 456, 94, 42, _lab("Eight faults", "[F1 to F8]", ["no rate"]), CONTAINER)
    c.path([(146, 456), (164, 456)])
    c.path([(312, 456), (344, 456)])

    for x, y, col, label, tw in ((58, 518, CONTAINER, "program or result", 80),
                                 (238, 518, AUTHORED, "authored text, not computed", 126),
                                 (58, 538, STORE, "data or document", 80),
                                 (238, 538, HUMAN, "classification judgement", 104)):
        c.node(x, y, 15, 10, '""', col, style="filled")
        c.text(x + 12 + tw / 2, y, label, INK, 8.5, w=tw)
    c.render(out_dir, "Fig2")

draw_system(OUT)
draw_architecture(OUT)
