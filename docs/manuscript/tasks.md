# Manuscript tasks W1–W4

Tracked work for the IEEE Access / camera-ready pass after **v1.5.0**.
W1 and W3 do not need a Zenodo version DOI. W2 and W4 wait for the
**v1.5.0 version DOI**; do not invent one. Concept DOI (always):
`10.5281/zenodo.20174425`.

Status
- W1: implementation branch `w1-table3-from-artifact`
- W2: **blocked** on Zenodo v1.5.0 version DOI
- W3: implementation branch `w3-figures`
- W4: **blocked** on Zenodo v1.5.0 version DOI

Placeholder until publish: `VERSION DOI after Zenodo publish; concept 10.5281/zenodo.20174425`.

---

## W1 — Table 3 from artifact

Branch: `w1-table3-from-artifact`.

1. Read `results/security/owasp-run.csv` (on main from #42/#49) and corpus
   `src/test/resources/owasp-sqli.txt` category labels **VERBATIM**. Do not
   rename or merge labels.

2. Emit `docs/manuscript/table3-payload-outcomes.md` pipe table: label,
   cases, blocked at L4, residual, plus totals. Extra column: property at
   risk for residual from `results/security/residual-payloads.csv` (#39).
   For categories with no residual, empty or n/a as appropriate.

3. Script regenerates from the two CSVs; table never hand-edited. Commit
   script + generated md.

4. Totals MUST reconcile to **47** cases and **46** blocked (T1d/T1e: 46
   blocked / 1 residual). If not, STOP and report — do not force grouping.

5. Do not edit either CSV.

---

## W2 — IEEE reference list (blocked on version DOI)

Branch: `w2-ieee-list` (do not open until the version DOI exists).

1. Align the IEEE reference list with the v1.5.0 tree: versions, URLs,
   and archive citations that still point at v1.4.0 or at a superseded
   security figure.

2. Do not invent bibliographic entries. Prefer repository files
   (`docs/related-work/`, `CHANGELOG.md`, `LICENSING.md`) and the
   published record.

3. Cite the **v1.5.0 version DOI** for the archive, **concept DOI
   secondary** (placeholder: `VERSION DOI after Zenodo publish; concept
   10.5281/zenodo.20174425`). Do not invent a version DOI.

4. Leave QueryValidator, CSVs, and corpus payloads untouched.

---

## W3 — Figures

Branch: `w3-figures`.

Search the repo for existing Fig1, Fig2, Fig4, `make_fig4.py`, pngs. They
may live outside this repo; glob `**/*fig*` `**/*Fig*` `**/make_fig*`.

If generation sources exist:

1. Redraw Figure 1: (a) e2e flow, adapter box "sidecar mode (validated)" /
   "embedded mode (generator output only)". (b) Kong OSS 3.9.3 sidecar:
   JWT, rate limit, HTTP proxy to bridge, OTel — "validated end to end".
   (c) APISIX 3.13.0 same four stages, visibly different chain shapes,
   same bridge. Remove Apigee embedded panel.

2. Figure 2 content unchanged, regenerate 600 dpi.

3. Figure 3 = Fig4_governance_overhead.png renumbered; re-run
   `make_fig4.py` dpi=600.

4. Line art ≥600 dpi. Output `docs/manuscript/figures/`.

5. Commit generation scripts with output.

If sources are missing: create generation scripts (matplotlib/svg/graphviz)
that produce Fig1 as specified, and search git history / sibling dirs. Do
not fake Fig2/Fig3 data — if `make_fig4.py` and Fig2 data exist, use them.
If Fig2/Fig4 sources cannot be found, produce Fig1 and report Fig2/Fig3 as
incomplete with paths searched.

---

## W4 — Integrity pass (blocked on version DOI)

Branch: `w4-integrity-pass` (do not open until the version DOI exists).

1. Integrity pass over the manuscript against the v1.5.0 tree: figures,
   tables, and claims that still describe v1.4.0, 41 of 47, or six
   residuals.

2. The manuscript describes **v1.5.0**, not v1.4.0 (trust boundary,
   corrected suite, reconciled grants).

3. Update Table 1 **C1 to v1.5.0** and **C2 to the v1.5.0 tree and
   version DOI**. Placeholder until publish: `VERSION DOI after Zenodo
   publish; concept 10.5281/zenodo.20174425`.

4. Note §4.2: latency figures were measured on a path **without** the
   shared-secret check — that becomes an accurate version statement
   (`docs/security/gateway-trust-boundary.md`;
   `results/metrics/trust-boundary-latency.md`).

5. No IEEE list edits here (that is W2). Do not modify QueryValidator,
   CSVs, or corpus payloads.

---

## Catalogue

`ReadOnlyCredentialTest` (three methods: MySQL 8.0, PostgreSQL 16,
MariaDB 11.4) skips at `@BeforeAll` when `docker info` fails. CI reports
**82 tests, 0 skipped**. A reviewer without Docker gets green without
that Layer 1 floor. Not a submission blocker; belongs in the catalogue.
