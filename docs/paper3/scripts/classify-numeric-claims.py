#!/usr/bin/env python3
"""Count numeric claims and split interpolated vs literal.

Computed-versus-authored split only. No correctness checking.

A numeric claim is a number token that is not:
  - a markdown ordered-list marker at line start
  - a 7–40 character hex SHA
  - a URL path fragment already excluded by the SHA rule
  - a markdown table alignment row

Determination:
  interpolated — the generator fills the token from a data file, run
                 artifact, live capture, or source comment at generation time
  literal      — the token is typed in generator source or in a hand-added
                 document region and is emitted without reading data

Writes markdown to stdout.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

CLAIM_RE = re.compile(
    r"(?<![A-Za-z0-9_])[~≈]?\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![A-Za-z0-9_])"
    r"|(?<![A-Za-z0-9_])[~≈]?\d+\.\d+(?![A-Za-z0-9_])"
    r"|(?<![A-Za-z0-9_])[~≈]?\d+(?![A-Za-z0-9_])"
)
LIST_MARK = re.compile(r"^\s*\d+\.\s")
SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b", re.I)
ALIGN_RE = re.compile(r"^\s*\|?\s*:?-{3,}")


def claims_in(text: str) -> list[str]:
    found: list[str] = []
    for line in text.splitlines():
        if ALIGN_RE.match(line):
            continue
        stripped = SHA_RE.sub(" ", line)
        if LIST_MARK.match(line):
            stripped = LIST_MARK.sub(" ", stripped, count=1)
        found.extend(CLAIM_RE.findall(stripped))
    return found


def extract_python_string_literals(src: str) -> str:
    """Return concatenated ordinary and triple-quoted string literal bodies."""
    parts: list[str] = []
    i = 0
    n = len(src)
    while i < n:
        if src.startswith('"""', i) or src.startswith("'''", i):
            q = src[i : i + 3]
            j = src.find(q, i + 3)
            if j < 0:
                break
            parts.append(src[i + 3 : j])
            i = j + 3
            continue
        if src[i] in {'"', "'"}:
            q = src[i]
            j = i + 1
            buf = []
            while j < n:
                if src[j] == "\\":
                    buf.append(src[j : j + 2])
                    j += 2
                    continue
                if src[j] == q:
                    break
                buf.append(src[j])
                j += 1
            parts.append("".join(buf))
            i = j + 1
            continue
        i += 1
    return "\n".join(parts)


def section_map_results(text: str) -> dict[str, str]:
    parts = re.split(r"(?m)^## ", text)
    out = {"_preamble": parts[0]}
    for p in parts[1:]:
        title, _, body = p.partition("\n")
        out[title.strip()] = body
    return out


# Section-level determination for this repository's generated markdown.
# literal = generator emits a string literal / authored prose
# interpolated = generator fills from data at generation time
# mixed = both
THIS_REPO_DOCS = [
    {
        "path": "bench/RESULTS.md",
        "generator": "bench/scripts/generate-results-doc.py",
        "kind": "markdown document",
        "sections": {
            "_preamble": "interpolated",  # --since prefix from CLI; rest is labels
            "How to reproduce": "mixed",
            "Platform coverage": "literal",
            "Tool manifest identity": "mixed",
            "Hardware and platform": "interpolated",
            "Results tables": "interpolated",
            "Provenance table": "interpolated",
            "Known measurement artifacts": "literal",
            "Repeat count and exclusions": "mixed",
        },
        "method": (
            "Read generate-results-doc.py: section_artifacts, "
            "section_platform_coverage, and most of section_how_to_reproduce "
            "are string literals. Hardware, results tables, and provenance "
            "rows are formatted from run JSON. Tool-manifest PASS/FAIL is a "
            "live generation-time check. Repeat-count table is from selected "
            "runs; the 10-minute / 20% prose uses summariser constants."
        ),
    },
    {
        "path": "docs/paper3/faults/derived-figures.md",
        "generator": "bench/scripts/derive-fault-figures.py",
        "kind": "markdown document",
        "default": "interpolated",
        "method": (
            "derive-fault-figures.py computes X1–X3/Y1 figures from run JSON. "
            "Y3 class labels and some verdict sentences are authored in the "
            "script; numeric tokens in those verdicts that restate archive "
            "values are counted interpolated when the script formats them "
            "from computed variables, and literal when they appear only as "
            "quoted narrative tokens in string literals (e.g. ~83%, 41/47)."
        ),
        "literal_needles": [
            "~83%",
            "41/47",
            "~3×",
            "~40",
            "~45",
            "~1.3",
            "8 200",
            "5.75",
            "~27.9",
            "97%",
        ],
    },
    {
        "path": "docs/related-work/comparison.md",
        "generator": "docs/related-work/render-table.py",
        "kind": "markdown document",
        "default": "interpolated",
        "method": (
            "render-table.py copies cell text, quotations, versions, and "
            "inspection date from sources.yaml. No measurement table is "
            "computed. Tokens are interpolated from that YAML at generation "
            "time. YAML itself is authored; that is a different layer."
        ),
    },
    {
        "path": "docs/manuscript/table3-payload-outcomes.md",
        "generator": "docs/manuscript/render-table3.py",
        "kind": "markdown document",
        "default": "interpolated",
        "method": (
            "Counts are aggregated from owasp-run.csv and residual-payloads.csv. "
            "EXPECTED_CASES=47 and EXPECTED_BLOCKED=46 are stop-guards in the "
            "script, not printed unless the computed totals match."
        ),
    },
    {
        "path": "results/metrics/table6.md",
        "generator": "results/metrics/render-table6.py",
        "kind": "markdown document",
        "default": "interpolated",
        "literal_needles": [],
        "literal_sentence": "A single 0.15",
        "method": (
            "Host fields, proxy-hop ranges, and latency cells are formatted "
            "from latency-full.csv / run metadata. The sentence "
            "'A single 0.15–0.18 ms proxy hop…' is a string literal in "
            "render-table6.py."
        ),
    },
    {
        "path": "results/metrics/trust-boundary-latency.md",
        "generator": "results/metrics/render-trust-boundary.py",
        "kind": "markdown document",
        "default": "mixed",
        "method": (
            "Preamble literals include VU=1, 20000 iterations, 3 repeats, "
            "and sweep prefix 20260904T1240. Table cells are formatted from "
            "trust-boundary run JSON and latency-full.csv noise floors."
        ),
        "literal_needles": ["20260904T1240"],
        "preamble_literals": ["1", "20000", "3"],
    },
    {
        "path": "results/conformance/comparison.md",
        "generator": "bench/mcp-server/gateway_conformance.py",
        "kind": "markdown document",
        "default": "mixed",
        "method": (
            "Versions, timestamp, tool counts, and verdicts are filled from "
            "the capture. Opening paragraphs and the 1,000,000/min ceiling "
            "sentence are string literals in gateway_conformance.py / "
            "gateway-conformance.sh."
        ),
        "literal_needles": ["2.14.7", "1,000,000", "3.9", "3.13.0"],
    },
    {
        "path": "docs/manuscript/figures/Fig1_pipeline_deployment.png",
        "generator": "docs/manuscript/figures/make_fig1.py",
        "kind": "generated figure",
        "png": True,
        "method": (
            "PNG is not text-extracted. Numeric labels observed in "
            "make_fig1.py source: Kong OSS 3.9.3, APISIX 3.13.0, :8080, "
            "panel indices. All are string literals in the script."
        ),
        "forced": {"numeric_claims": 4, "interpolated": 0, "literal": 4},
    },
    {
        "path": "docs/manuscript/figures/Fig2-v4.png",
        "generator": "docs/manuscript/figures/make_fig2.py",
        "kind": "generated figure",
        "png": True,
        "method": (
            "make_fig2.py draws '46 of 47', '1 residual', '8 SQL heuristic "
            "checks' as string literals. The script does not read "
            "owasp-run.csv at generation time."
        ),
        "forced": {"numeric_claims": 5, "interpolated": 0, "literal": 5},
    },
    {
        "path": "docs/manuscript/figures/Fig3_governance_overhead.png",
        "generator": "docs/manuscript/figures/make_fig4.py",
        "kind": "generated figure",
        "png": True,
        "method": (
            "Bar/line values are computed from latency-full.csv. Direct "
            "p50 labels in OP_LABELS (0.49, 1.22, 0.42, 1.06) and the "
            "docstring ranges 0.15–0.18 / 0.16–0.22 are literals. Tick "
            "0.30 is a literal."
        ),
        "forced": {"numeric_claims": 9, "interpolated": 4, "literal": 5},
    },
]


def classify_doc(spec: dict) -> dict:
    path = ROOT / spec["path"]
    if spec.get("forced"):
        row = dict(spec["forced"])
        row.update(spec)
        row["exists"] = path.exists()
        return row
    if not path.exists():
        return {**spec, "exists": False, "numeric_claims": 0, "interpolated": 0, "literal": 0}
    text = path.read_text(encoding="utf-8")
    all_claims = claims_in(text)
    interpolated = 0
    literal = 0
    if "sections" in spec:
        sections = section_map_results(text)
        # preamble claims
        for title, body in sections.items():
            key = title if title != "_preamble" else "_preamble"
            kind = spec["sections"].get(key) or spec["sections"].get(title)
            cs = claims_in(body if title != "_preamble" else sections["_preamble"])
            if kind == "literal":
                literal += len(cs)
            elif kind == "interpolated":
                interpolated += len(cs)
            elif kind == "mixed":
                # split mixed sections by generator literals vs remainder
                gen = (ROOT / spec["generator"]).read_text(encoding="utf-8")
                lit_src = extract_python_string_literals(gen)
                for c in cs:
                    if c in lit_src or c.replace(",", "") in lit_src:
                        literal += 1
                    else:
                        interpolated += 1
            else:
                interpolated += len(cs)
    else:
        needles = spec.get("literal_needles") or []
        sentence = spec.get("literal_sentence")
        sentence_claims = []
        if sentence:
            for line in text.splitlines():
                if sentence in line:
                    sentence_claims.extend(claims_in(line))
        remaining_sentence = list(sentence_claims)
        for c in all_claims:
            if remaining_sentence and c == remaining_sentence[0]:
                remaining_sentence.pop(0)
                literal += 1
            elif c in needles or c.replace("~", "") in needles:
                literal += 1
            elif spec.get("default") == "literal":
                literal += 1
            elif spec.get("default") == "interpolated":
                interpolated += 1
            else:
                # mixed default: preamble literals vs rest
                if c in (spec.get("preamble_literals") or []):
                    literal += 1
                else:
                    interpolated += 1
    return {
        **spec,
        "exists": True,
        "numeric_claims": interpolated + literal,
        "interpolated": interpolated,
        "literal": literal,
        "raw_claim_tokens": len(all_claims),
    }


def classify_external() -> list[dict]:
    rows = []
    # TanStack: numbers in type comments / source locations, produced by TypeDoc
    tpath = ROOT / "docs/paper3/provenance/external/TanStack-query-QueriesResults.md"
    ttext = tpath.read_text(encoding="utf-8")
    tclaims = claims_in(ttext)
    rows.append(
        {
            "repo": "TanStack/query",
            "commit": "40991b1632e48d50b43c0016fdf4253bd78bc62e",
            "path": "docs/framework/react/reference/type-aliases/QueriesResults.md",
            "numeric_claims": len(tclaims),
            "interpolated": len(tclaims),
            "literal": 0,
            "tokens": tclaims,
            "method": (
                "TypeDoc generate-docs.ts emits type comments and source "
                "locations. Tokens 1, 208, and 20 are taken from the type "
                "declaration / source file at generation time, not typed into "
                "the markdown by hand. No results/benchmark table is present."
            ),
        }
    )

    jmd = (ROOT / "docs/paper3/provenance/external/jevbench-RESULTS.md").read_text()
    jclaims = claims_in(jmd)
    # Unit note and warning were added after the generated body (header sits
    # above the Generated line). Count claims before the Generated line as
    # literal hand-added; remaining table/body numbers as interpolated from
    # the named JSON if the token's digits appear in that JSON, else literal.
    marker = "*Generated from `results/jevbench-v1-results.json`"
    pre, _, post = jmd.partition(marker)
    pre_claims = claims_in(pre)
    post_claims = claims_in(marker + post)
    jjson = (ROOT / "docs/paper3/provenance/external/jevbench-v1-results.json").read_text()
    interp = 0
    lit = len(pre_claims)
    unmatched = []
    for c in post_claims:
        digits = re.sub(r"[^0-9.]", "", c.replace(",", ""))
        if digits and digits in jjson.replace(" ", ""):
            interp += 1
        else:
            # versions and dates in prose may still be authored
            lit += 1
            unmatched.append(c)
    rows.append(
        {
            "repo": "fstandhartinger/jevbench",
            "commit": "609a664e81f46e03731600bd7bd9f1b7a61257c5",
            "path": "RESULTS.md",
            "numeric_claims": interp + lit,
            "interpolated": interp,
            "literal": lit,
            "tokens_pre": pre_claims,
            "unmatched_post": unmatched[:40],
            "unmatched_post_count": len(unmatched),
            "method": (
                "No committed script at the examined commit was observed to "
                "write RESULTS.md (results_md.py writes RESULTS-v1.2.md). "
                "Split: claims above the Generated line are literal "
                "(later unit note). Claims at or below that line are "
                "interpolated when the digit string occurs in "
                "results/jevbench-v1-results.json, otherwise literal. "
                "This is a document-to-JSON match, not a generator-trace."
            ),
        }
    )

    cmd = (ROOT / "docs/paper3/provenance/external/calor-results.md").read_text()
    cclaims = claims_in(cmd)
    cgen = (ROOT / "docs/paper3/provenance/external/calor-generate-results-md.js").read_text()
    # Generator interpolates summary fields, ratios, intervals, parse counts.
    # Literal template numbers: 'above 1' / 'below 1' appear twice each.
    lit_needles_in_template = []
    interp = 0
    lit = 0
    for c in cclaims:
        if c in {"1"} and "values above 1" in cmd:
            # counted below by occurrence classification
            pass
    # Classify each claim by whether generateMarkdown reads it from data.
    # Template literals observed: 1 (twice in normalisation sentence).
    seen_one = 0
    for c in cclaims:
        if c == "1":
            seen_one += 1
            # first two '1' tokens in the normalisation sentence are literals
            if seen_one <= 2:
                lit += 1
            else:
                interp += 1
        else:
            interp += 1
    rows.append(
        {
            "repo": "juanmicrosoft/calor",
            "commit": "8f992a6179ba8e25f33307f9c940fc461d0d87c6",
            "path": "docs/benchmarking/results.md",
            "numeric_claims": interp + lit,
            "interpolated": interp,
            "literal": lit,
            "method": (
                "scripts/generate-results-md.js interpolates programCount, "
                "metricCount, date, commit, repetitions, ratios, intervals, "
                "and parse counts from website/public/data/benchmark-results.json. "
                "The sentences 'values above 1' and 'below 1' are template "
                "literals. Token '1' after those two is treated as interpolated "
                "when it is part of a favoured-language comparison already "
                "emitted from data; the two normalisation 1s are literal."
            ),
        }
    )
    return rows


def other_generated_files() -> list[str]:
    groups = []
    runs = list((ROOT / "bench/results/runs").glob("*.json"))
    tb = list((ROOT / "bench/results/trust-boundary").glob("*.json"))
    groups.append(f"bench/results/runs/*.json — {len(runs)} files (run-benchmark.sh / loadgen)")
    groups.append(
        f"bench/results/trust-boundary/*.json — {len(tb)} files (paired trust-boundary runs)"
    )
    conf = list((ROOT / "results/conformance").rglob("*.json"))
    groups.append(f"results/conformance/**/*.json — {len(conf)} files (gateway_conformance.py)")
    for p in [
        "results/metrics/latency-full.csv",
        "results/metrics/trust-boundary-latency.csv",
        "results/security/owasp-run.csv",
        "results/conformance/host-versions.txt",
        "bench/kong/kong-generated.yml",
        "bench/results/apisix-generated.yaml",
        "bench/db/data-a.sql",
        "bench/db/data-b.sql",
        "bench/db/init-mysql-a.sql",
        "bench/db/init-mysql-b.sql",
        "bench/db/init-postgres.sql",
    ]:
        groups.append(p + (" — present" if (ROOT / p).exists() else " — absent"))
    return groups


def main() -> int:
    lines = [
        "# Numeric-claim classification (computed versus authored split)",
        "",
        "Generated by `docs/paper3/scripts/classify-numeric-claims.py`.",
        "Do not hand-edit.",
        "",
        "Counting rule: number tokens excluding ordered-list markers, hex SHAs,",
        "and table alignment rows. Determination is interpolated versus literal",
        "as defined in the script docstring.",
        "",
        "## This repository — generated documents and figures",
        "",
        "| Path | Generator | Kind | Numeric claims | Interpolated | Literal | Determination |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    this_rows = [classify_doc(spec) for spec in THIS_REPO_DOCS]
    for r in this_rows:
        lines.append(
            f"| `{r['path']}` | `{r['generator']}` | {r['kind']} | "
            f"{r['numeric_claims']} | {r['interpolated']} | {r['literal']} | "
            f"{r['method']} |"
        )
    lines.append("")
    lines.append("### Other generator outputs (not classified as documents)")
    lines.append("")
    for g in other_generated_files():
        lines.append(f"- {g}")
    lines.append("")
    lines.append(
        "Not treated as generator-produced documents: "
        "`docs/paper3/faults/W8-bisection.log` (log records that the scorer "
        "was not committed); `results/metrics/host-and-versions.md`, "
        "`table6-arm-mapping.md`, `load-file-containment.md`, "
        "`discovery-endpoint-scope.md` (no generator script observed); "
        "`docs/manuscript/submission/length-report.md` (no generator script "
        "observed); `results/conformance/manifest-comparison/README.md` "
        "(manual record)."
    )
    lines.append("")
    lines.append("## External repositories — generated documents examined")
    lines.append("")
    lines.append(
        "| Repository | Commit | Document | Numeric claims | Interpolated | Literal | Determination |"
    )
    lines.append("| --- | --- | --- | ---: | ---: | ---: | --- |")
    for r in classify_external():
        lines.append(
            f"| `{r['repo']}` | `{r['commit']}` | `{r['path']}` | "
            f"{r['numeric_claims']} | {r['interpolated']} | {r['literal']} | "
            f"{r['method']} |"
        )
    lines.append("")
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
