# X3 — Wall-clock throughput (artifacts-block item 3; no W-number)

Wall-clock throughput is item **3** in `bench/RESULTS.md` “Known measurement artifacts” (six-fault harness list). It is **not** one of Paper 3’s eight W1–W8 faults. Task X records derived figures here so the authored “~3×” claim has a committed, run-sourced counterpart without editing the generator narrative.

| Field | Content |
| --- | --- |
| Symptom | `http_reqs.rate` divides total requests by the full test window (warmup + idle), understating main-phase throughput. RESULTS narrative: understatement “~3×”. |
| Exhibiting artifact | Every phase-tagged run JSON under `bench/results/runs/` that carries both `http_reqs.rate` and `iteration_duration{phase:main}.avg`. Corrected formula (also in `summarise-runs.py` / RESULTS generator): `duration_s = avg_ms × iterations / vus / 1000`; `throughput = iterations × requests_per_iteration / duration_s`. |
| Published reach | SoftX tables use derived throughput from the citable sweep, not raw `http_reqs.rate` as the cited figure. The “~3×” wording lives in harness RESULTS prose. |
| Detection route | harness inspection / re-derivation from archived metrics |
| Correction status | Summariser re-derives throughput; RESULTS flags stored `throughput_measured` as untrusted. Authored ~3× factor **not** rewritten in the generator. |

## Task X derived figures (committed runs)

Full derivation: [`derived-figures.md`](derived-figures.md) (from `bench/scripts/derive-fault-figures.py`).

| Derived claim | Observed |
| --- | --- |
| Coverage | **252** / 327 runs yield both rate and usable phase-main iteration duration (75 skipped: missing/zero avg, etc.). |
| Ratio derived / `http_reqs.rate` | min **0.5049**, median **1.4207**, max **60.6951**. |
| By VU | VU=1 median **0.7359**; VU=10 median **1.6763**; VU=50 median **1.8541**. |
| Narrative ~3× | **Not consistent** with the archive-wide median (~1.42×). Understatement is load- and arm-dependent; a single ~3× factor does not describe the corpus. |

Narrative in `generate-results-doc.py` left unchanged — the gap is paper material.
