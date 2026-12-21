# Paper 3 — instrumentation fault evidence (Tasks W / X / Y)

Evidence consolidation only. No SoftX manuscript body edits; no QueryValidator /
corpus / harness logic changes in these tasks.

**Settled catalogue (Task Y):** **13** distinct faults under the membership
criterion in [`INVENTORY.md`](INVENTORY.md) (reconciles RESULTS artifacts
register A with W1–W8; admits the mitigation finding; collapses A1≡W1 and
A2≡W2). Figure provenance classes: [`derived-figures.md`](derived-figures.md).

Files: `W1-response-write-stall.md` … `W8-figure-never-produced.md`, plus
`W8-bisection.log`. Task X adds `derived-figures.md` (script output) and
`X3-wall-clock-throughput.md` (artifacts-block item 3; not a W-number). Task Y
extends the derivation script / `derived-figures.md` and adds `INVENTORY.md`.

## Summary (W-register)

| Fault | Detection route | Reader-detectability | Published reach | Correction status |
| --- | --- | --- | --- | --- |
| W1 Response-write stall | adversarial re-measurement | Only with the archive (not SoftX Table 6 alone) | Pre-fix run JSON + RESULTS prose; SoftX revision tables post-fix (~1.2 ms) | Fixed `2f4e646` / PR #20; citable sweep clean |
| W2 Warmup contamination | adversarial re-measurement | Only with the archive (run JSON phase counts / RESULTS) | RESULTS ~83% narrative; SoftX Table 6 post-phase-tag | Fixed `b236d4e` / PR #21 |
| W3 Dual loadgen | inspection of published artifacts | Yes with archive CSV/README; No from Table 6 REST-only view | Dual generators in harness metadata; SoftX Table 6 same-k6 | `rest-python` control `44c20ca`; metadata present |
| W4 Annotation as input | inspection / re-score | Yes for docs (corpus/Javadoc); archive needed for harness | SoftX first submission; Zenodo v1.0.2–v1.4.0; SSRN | Harness `6c9ebd0`; revision corrected; old Zenodo immutable |
| W5 Manifest no control | control arm | No from abstract alone; Yes with `manifest-comparison/` | SoftX abstract still leads on identity | Control captured 2026-12-14; manuscript claim still present |
| W6 REST cost as MCP | inspection of published artifacts | Yes with CSV/mapping; No from abstract alone | SoftX abstract/§4.2 0.21–0.26 ms | Evidence in V1 docs; abstract still unqualified |
| W7 Residual wrong control | control arm | No from SoftX `secure_file_priv`-only prose; Yes with containment md | SoftX residual wording; Zenodo partially fixed | Experiment + Fig. 2; prose still incomplete |
| W8 Figure never produced | bisection | Only with archive (+ re-score); arithmetic visible in corpus header | SoftX first submission; Zenodo v1.0.2–v1.4.0; SSRN | Revision + v1.5.0; `W8-bisection.log` |

## Instrumentation surface

Components between the system under test and a reported number. “Own-behaviour test” means a test that asserts the instrument’s behaviour (distinct from asserting the product).

| Component | Role | Own-behaviour test? |
| --- | --- | --- |
| k6 load generator (`bench/k6/latency.js`) | REST arms; warmup/main scenarios; custom Trends | **No** dedicated unit test of phase tagging / Trend exclusion; thresholds force `{phase:main}` materialisation at run time |
| Python load generator (`bench/mcp-server/loadgen.py`) | `rest-python` / MCP arms; warmup/main | **No** unit test of phase filtering / loadgen metadata |
| Warmup / sampling config (30 s × 3 VU warmup; main shared-iterations) | Defines discarded vs measured samples | **No** — config in script only; verified by run JSON shape |
| Run summariser (`bench/scripts/summarise-runs.py`) | Builds RESULTS / feeds table pipelines; skips pre-phase-tag | **No** automated test of skip/proximity rules observed in-repo |
| Metric writers (k6 `handleSummary` / python collector → `bench/results/runs/*.json`, `results/metrics/latency-full.csv`) | Persist percentiles and metadata | **No** schema/contract test for `loadgen`/`protocol` fields |
| Corpus parser (`OWASPValidatorTest.loadCorpus`) | Splits payload vs `[BYPASS-L4]` | **Yes** — `corpus_parses_annotation_off_the_payload` |
| Outcome harness (`OWASPValidatorTest.observed_outcome_matches_annotation`) | Scores Layer 4; writes `owasp-run.csv` | **Yes** — asserts annotation↔outcome; artifact write |
| Sidecar response writer (`SidecarServer.writeJson`) | Content-Length / non-chunked path (W1 fix) | **Yes** — `SidecarServerTest` Content-Length assertions |
| Conformance capture (`bench/scripts/gateway-conformance.sh`, `gateway_conformance.py`) | tools/list, denials, spans | **Partial** — scripts assert tool-set equality in places; no separate test that capture ignores gateway translation for manifests |
| Manifest comparison / control (`results/conformance/manifest-comparison/`) | FastMCP-direct vs Kong vs APISIX digests | **No** committed automated test; README records manual canonical equality |
| LOAD_FILE containment experiment record | Control for residual attribution | **No** automated test (throwaway MySQL; markdown record) |
| Table renderers (`results/metrics/render-table6.py`, `docs/manuscript/render-table3.py`) | Derive manuscript tables from CSV | **Partial** — `render-table3.py` asserts totals 47/46; table6 renderer not evidenced as self-testing here |

## Evidence gaps (cross-cutting)

- SoftX **first-submission** full body not stored in this repo; reach for W1–W3/W6 first-submission latency wording uses cover letter / point-by-point / revision contrast.
- Exact run id underlying RESULTS “~83%” warmup claim not separately cited beyond RESULTS / `75e1102` prose. **Task X:** figure remains **unverifiable** from committed runs; post-fix warmup-share distribution is a different quantity (`derived-figures.md`).
- Live SSRN HTML after Dec 2026 revision not re-fetched in this task.
- W4/W8: no-strip re-score yields 47/47, not 41 — 41 is documentation arithmetic (flagged in W4).
- Artifacts block says **six** faults (+ mitigation paragraph); Paper 3 packs **eight** (W1–W8). Overlap is only W1/W2. Settled union under membership criterion: **13** — see `INVENTORY.md`. Derived figures and provenance class totals: `derived-figures.md`.
