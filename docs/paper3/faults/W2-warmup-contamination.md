# W2 — Warmup contamination

| Field | Content |
| --- | --- |
| Symptom | Custom k6 Trends aggregated warmup with measured iterations, so percentiles were dominated by the discarded phase. Documented as “~83% of samples in every percentile came from the discarded phase” in `bench/RESULTS.md` (“Known measurement artifacts”) and commit `75e1102` (`bench: archive pre-hardening benchmark runs`). |
| Exhibiting artifact | **Warmup configuration (current, post-fix):** `bench/k6/latency.js` — scenario `warmup`: `constant-vus`, `vus: 3`, `duration: '30s'`, tags `{phase:warmup}`; scenario `main`: `shared-iterations`, starts at `35s`, tags `{phase:main}`. **Commit that introduced phase tagging / exclusion:** `b236d4e944b840118e9ef97d0545be87d099a92c` (`Exclude warmup from latency metrics…`); PR #21 (`4d4fe57`). Pre-phase-tag harness lacked `{phase:main}` series; summariser later skips pre-phase-tag archives (`0d5daab`). |
| Published reach | SoftX OSP revision Table 6 / Fig. 3 are built from phase-tagged citable sweep `20260904T1240` (`results/metrics/latency-full.csv`, `table6.md`) after the fix — those published figures are **not** the contaminated series. First-submission latency body **not** in repo. Contaminated behaviour is documented in archive/harness prose (`bench/RESULTS.md`, `75e1102`), not as a separate SoftX table value. |
| Detection route | adversarial re-measurement / harness inspection (phase counts vs intended discard window) |
| Corrected value | Summariser reads only `{phase:main}` series (`bench/k6/latency.js` thresholds force materialisation; `bench/scripts/summarise-runs.py`). Established by `b236d4e`. On a post-fix citable run (`20260904T124010Z-direct-vus1-iter20000-r1.json` on HEAD): each `ep_*{phase:main}` has **count=20000**; untagged `ep_*` still has count=44337 (warmup_est 24337 ≈ **54.9%** of untagged) — showing warmup volume remains in the raw file but is excluded from cited percentiles when phase filters are used. |
| Reader-detectability | **Only with the archive.** Manuscript Table 6 does not disclose warmup sample fractions. A reader with the run JSON can compare untagged vs `{phase:main}` counts; without archive run files, the SoftX percentile table alone does not reveal contamination. The “~83%” figure appears in `bench/RESULTS.md` (repository), which is stronger than the manuscript but still archive/repo material rather than the OSP table. |
| Correction status | Phase tagging landed `b236d4e` / PR #21. Citable SoftX latency uses post-fix runs. Pre-phase-tag archives retained as non-citable; summariser skips them for `--latest`. |

## Sample landing in discarded phase

| Evidence | Warmup share of untagged Trend samples |
| --- | --- |
| Documented harness finding (`bench/RESULTS.md`, `75e1102`) | ~**83%** (narrative; specific pre-fix run id for that exact percentage **not** separately cited beyond RESULTS prose) |
| Phase-tag verification run in `ced22c8` (`20260901T065042Z-direct-vus10-iter5000.json`, not on current HEAD tree): untagged count 23336, `{phase:main}` 5000 | **78.6%** warmup of untagged |
| HEAD citable `20260904T124010Z-direct-vus1-iter20000-r1.json` | **54.9%** of untagged still warmup; cited path uses `{phase:main}` only |

## Flag vs task narrative

“Most samples fell inside the phase intended to be discarded” — **established** for the pre-tag / RESULTS narrative (~83%) and for short main windows; on the long citable VU=1 20k run the untagged warmup share is lower (~55%) but still a majority of the *discarded* phase relative to a 30 s warmup. Published SoftX figures computed over contaminated samples: **not established** for the revision Table 6 (post-fix).

## Task X derived figures (committed runs)

Full derivation: [`derived-figures.md`](derived-figures.md). **Do not** treat post-fix warmup share as a substitute for the authored ~83%.

| Derived claim | Observed |
| --- | --- |
| Pre-fix ~83% | **Unverifiable** — no pre-phase-tag contaminated percentile series on HEAD; cited `20260901T065042Z-direct-vus10-iter5000` absent. |
| Post-fix warmup share | `(untagged − phase:main) / untagged` over 324 runs × 4 endpoints (n=1296): min **0.0477**, median **0.4468**, max **1.0000**. |
| By VU (mean share / run) | VU=1 median 0.4116; VU=10 median 0.4770; VU=50 median 0.4754. |
| Correct W2 statement | Fault existed in harness; fixed before citable sweep; never reached a published SoftX figure from contaminated series in this tree. |
| Narrative gap | RESULTS ~83% remains authored; post-fix distribution is a different quantity — gap left for the paper. |
