# Second subject — computed versus authored split (Task Z2)

Observed from committed files and from one recorded GitHub search.
No fault analysis, correctness checking, or re-measurement.

Numbers in this file are taken from:

- `docs/paper3/provenance/numeric-claim-classification.md`
- `docs/paper3/provenance/github-search-log.md`
- `docs/paper3/provenance/github-filter-log.md`
- `docs/paper3/provenance/github-search-hits.json`

Scripts: `docs/paper3/scripts/select-second-subjects.py`,
`docs/paper3/scripts/classify-numeric-claims.py`.

## Counting rule

A numeric claim is a number token after excluding markdown ordered-list
markers, hex SHAs, and table-alignment rows. Determination:

- **interpolated** — filled from a data file, run artifact, live capture,
  YAML/CSV/JSON, or source comment at generation time
- **literal** — typed in generator source or in a hand-added document
  region and emitted without reading data

PNG figures are not text-extracted. Their counts come from numeric labels
in the generator scripts, as recorded in the classification file.

## This repository — every generated document

Enumerated generated documents and figures (classification file):

| Path | Generator | Kind | Numeric claims | Interpolated | Literal |
| --- | --- | --- | ---: | ---: | ---: |
| `bench/RESULTS.md` | `bench/scripts/generate-results-doc.py` | markdown | 1706 | 1559 | 147 |
| `docs/paper3/faults/derived-figures.md` | `bench/scripts/derive-fault-figures.py` | markdown | 646 | 623 | 23 |
| `docs/related-work/comparison.md` | `docs/related-work/render-table.py` | markdown | 333 | 333 | 0 |
| `docs/manuscript/table3-payload-outcomes.md` | `docs/manuscript/render-table3.py` | markdown | 46 | 46 | 0 |
| `results/metrics/table6.md` | `results/metrics/render-table6.py` | markdown | 699 | 696 | 3 |
| `results/metrics/trust-boundary-latency.md` | `results/metrics/render-trust-boundary.py` | markdown | 126 | 122 | 4 |
| `results/conformance/comparison.md` | `bench/mcp-server/gateway_conformance.py` | markdown | 65 | 62 | 3 |
| `docs/manuscript/figures/Fig1_pipeline_deployment.png` | `docs/manuscript/figures/make_fig1.py` | figure | 4 | 0 | 4 |
| `docs/manuscript/figures/Fig2-v4.png` | `docs/manuscript/figures/make_fig2.py` | figure | 5 | 0 | 5 |
| `docs/manuscript/figures/Fig3_governance_overhead.png` | `docs/manuscript/figures/make_fig4.py` | figure | 9 | 4 | 5 |

No generated markdown document in this list had zero figures; the three
PNGs are included because generator scripts produce them.

Determination notes (same classification file):

- `bench/RESULTS.md` mixes interpolated tables (run JSON) with literal
  sections (`Known measurement artifacts`, platform coverage, most
  reproduce-guidance integers).
- `derived-figures.md` is mostly computed from run JSON; quoted narrative
  tokens such as `~83%` and `41/47` remain literals in the derivation script.
- `comparison.md` copies numbers from `sources.yaml` at generation time.
  That YAML is authored; the split asked here is generation-time interpolation.
- `table6.md` is interpolated from `latency-full.csv` except the literal
  sentence containing `0.15–0.18`.
- `make_fig2.py` draws `46 of 47` as a string literal and does not read
  `owasp-run.csv` at generation time.
- `make_fig4.py` computes bar values from CSV and also carries literal
  direct-p50 labels.

Other generator outputs (run JSON, conformance JSON, CSVs, generated
gateway configs, generated SQL) are listed in the classification file
and are not classified as documents.

Not treated as generator-produced documents, because no generator script
was observed: `W8-bisection.log`, `host-and-versions.md`,
`table6-arm-mapping.md`, `load-file-containment.md`,
`discovery-endpoint-scope.md`, `length-report.md`,
`manifest-comparison/README.md`.

## External repositories — selection trail

Single query against GitHub code search:

- Query (verbatim): `filename:RESULTS.md "Generated from" "Do not edit"`
- Date: `2026-12-22T06:11:08Z`
- Hits recorded: **230**
- Unique repositories in first-seen order: **144**

GitHub returned a different `total_count` on successive pages of the same
query (206, then 226, then 230). The ordered list in
`github-search-log.md` is the concatenation of the pages as retrieved.

The query is a results-document query. It is not restricted to benchmark
harnesses. Hits that are not results documents remain in the ordered list
and are removed only by the stated criteria.

Inclusion criteria, applied in order (filter log):

1. repository is public and permissively licensed
2. it contains a document whose header or path identifies it as generated
3. the generator script is present in the same repository

Among the **6** unique repositories examined until three passes:

- Removed by criterion 1: **3**
- Removed by criterion 2: **0**
- Removed by criterion 3: **0**
- Failed lookups: **0**

Recorded removals:

| Order | Repository | Removal |
| --- | --- | --- |
| 1 | `shakacode/react_on_rails` | criterion 1 — GitHub SPDX `NOASSERTION`; `LICENSE.md` mixes MIT with a non-permissive Pro license |
| 3 | `DitriXNew/EDT-MCP` | criterion 1 — AGPL-3.0 |
| 5 | `datawhalechina/jev-cookbook` | criterion 1 — CC BY-NC-SA 4.0 |

## First three passing repositories

Taken in result order. Not a hand-picked interesting sample.

| Order | Repository | Commit examined | Document | License |
| --- | --- | --- | --- | --- |
| 2 | `TanStack/query` | `40991b1632e48d50b43c0016fdf4253bd78bc62e` | `docs/framework/react/reference/type-aliases/QueriesResults.md` | MIT |
| 4 | `fstandhartinger/jevbench` | `609a664e81f46e03731600bd7bd9f1b7a61257c5` | `RESULTS.md` | MIT |
| 6 | `juanmicrosoft/calor` | `8f992a6179ba8e25f33307f9c940fc461d0d87c6` | `docs/benchmarking/results.md` | Apache-2.0 |

`TanStack/query` passed the stated criteria because the hit page header
says it is autogenerated and `scripts/generate-docs.ts` is present. The
hit document is API reference, not a benchmark results table. That is
recorded as observed under the query and criteria, not replaced.

`fstandhartinger/jevbench` `RESULTS.md` header says it was generated from
`results/jevbench-v1-results.json`. At the examined commit, no script was
observed that writes `RESULTS.md`; `scripts/v1.2/results_md.py` writes
`RESULTS-v1.2.md`. Criterion 3 was satisfied by the operational fallback
in the filter script (header identifies the document as generated and a
generator-named script is present). Absence of a RESULTS.md writer is a
finding.

## External documents — computed versus authored split

| Repository | Document | Numeric claims | Interpolated | Literal |
| --- | --- | ---: | ---: | ---: |
| `TanStack/query` | `QueriesResults.md` | 5 | 5 | 0 |
| `fstandhartinger/jevbench` | `RESULTS.md` | 361 | 212 | 149 |
| `juanmicrosoft/calor` | `docs/benchmarking/results.md` | 37 | 35 | 2 |

Determination:

- TanStack/query: TypeDoc emits type-comment numbers and the source
  location `208`. No results table.
- jevbench: claims above the Generated line (later unit note) are literal.
  Claims at or below that line are interpolated when the digit string
  occurs in the named JSON, otherwise literal. This is a document-to-JSON
  match because the RESULTS.md writer was not found.
- calor: `scripts/generate-results-md.js` interpolates counts, ratios,
  intervals, and parse totals from `benchmark-results.json`. The
  normalisation sentences “above 1” / “below 1” are template literals.

Copies of the examined documents, generators, and JSON artifacts are under
`docs/paper3/provenance/external/`.

## Unestablished facts

- Whether a later jevbench commit restored a RESULTS.md writer: not examined;
  only the commit recorded above was classified.
- Whether GitHub code search ranking is stable across days: the same-day
  page `total_count` already drifted.
- PNG text extraction was not performed; figure counts are script-label
  counts.
