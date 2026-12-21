# W1 — Response-write stall creating a latency floor on small bodies

| Field | Content |
| --- | --- |
| Symptom | Small-body endpoints reported a ~40–45 ms floor while larger bodies did not. Committed pre-fix runs show `ep_list_tables` / `ep_describe_schema` medians ≈ 42–45 ms versus `ep_get_rows` / `ep_run_query` ≈ 1–3 ms on the same run (`bench/results/runs/20260901T060904Z-direct-vus10-iter1000.json`). Harness narrative: `describe_schema` p50 fell from ~45 ms to ~1.3 ms once fixed (`bench/RESULTS.md` “Known measurement artifacts”; commit `75e1102` message). |
| Exhibiting artifact | **Pre-fix runs (HEAD):** `bench/results/runs/20260901T060904Z-direct-vus10-iter1000.json` (git `915d2efbd42877c552667685120eef3b7266c064`, notes `acceptance test`); also `20260901T061046Z-direct-vus10-iter1000.json`, `20260901T061141Z-gateway-vus10-iter1000.json`. Observed medians (060904): list_tables 42.274 ms, describe_schema 43.858 ms, get_rows 1.197 ms, run_query 1.955 ms. **Harness path:** JDK `HttpServer` chunked write without `Content-Length` → delayed-ACK stall on small TCP segments. **Fix commit:** `2f4e646c0ede1a8ca060d93af177fef8bd067467` (`Fix sidecar 40ms write stall…`); exhibiting corrected code `src/main/java/io/github/opengw/dbmcp/server/SidecarServer.java` `writeJson` (explicit `Content-Length` + single body write; Javadoc documents the ~40 ms stall). Merged via PR #20 (`afe6219`). Post-fix acceptance on same day: `ced22c8` archive notes / `20260901T063033Z-direct-vus1-iter5000.json` (git `2f4e646…`, notes `post stall fix`) with describe_schema med ≈ 1.23 ms (blob in `ced22c8`; not present on current HEAD tree). |
| Published reach | **Not found** in SoftX OSP revision tables: manuscript Table 6 / Fig. 3 cite sweep `20260904T1240` / commit `e43f351` (`results/metrics/table6.md`, `latency-full.csv`), where VU=1 describe_schema direct p50 is **1.22 ms**, not ~45 ms. SoftX first-submission body is **not** in this repo; no committed evidence that the ~45 ms floor appeared in a published percentile table. Contaminated figures live in harness archives and `bench/RESULTS.md` / `bench/README.md` threats-to-validity text. SSRN 6763918 / Zenodo deposits: no committed deposit text in-repo quoting ~45 ms describe_schema (evidence gap for preprint latency tables). |
| Detection route | adversarial re-measurement (stall diagnosed while building the harness; small-body vs large-body contrast in acceptance runs) |
| Corrected value | Post-fix small-body latency on the order of ~1 ms for describe_schema (post-fix run med 1.23 ms at `2f4e646`; citable Table 6 direct describe_schema p50 **1.22 ms** in `results/metrics/table6.md`). Established by commit `2f4e646`. Regression test: `SidecarServerTest` asserts `Content-Length` present and matching body length (`src/test/java/io/github/opengw/dbmcp/server/SidecarServerTest.java`). |
| Reader-detectability | **Only with the archive** for the stall itself: a reader of the SoftX OSP revision’s Table 6 alone sees ~1 ms baselines and would **not** infer a prior 40 ms floor. Detectable from published **repository/archive** material that includes pre-fix run JSON under `bench/results/runs/20260901T060904Z-*` and the RESULTS “Known measurement artifacts” section — not from the manuscript percentile table alone. |
| Correction status | Fix landed in `2f4e646` / PR #20; citable latency (`20260904T1240`, Table 6, Fig. 3) is post-fix. Pre-fix JSON remains on HEAD as non-citable evidence. No manuscript table on HEAD still shows ~45 ms. |

## Sweep ids affected (contaminated)

| Run id (HEAD) | Target | Contaminated endpoints (med ~40 ms+) |
| --- | --- | --- |
| `20260901T060904Z-direct-vus10-iter1000` | direct | list_tables, describe_schema |
| `20260901T061046Z-direct-vus10-iter1000` | direct | list_tables, describe_schema |
| `20260901T061141Z-gateway-vus10-iter1000` | gateway | list_tables, describe_schema |

Larger-body endpoints on the same runs were not at the floor (get_rows / run_query medians 1–3 ms).

## Flag vs task narrative

Task text says the floor appeared “only on small response bodies” — **observed** and consistent with the three acceptance runs above. Claim that a published percentile table carried the floor: **not established** from committed manuscript artifacts in this tree.

## Task X derived figures (committed runs)

Full derivation: [`derived-figures.md`](derived-figures.md) (from `bench/scripts/derive-fault-figures.py`). Narrative in `generate-results-doc.py` / RESULTS was **not** edited to match.

| Derived claim | Observed |
| --- | --- |
| Boundary | Last with floor: `20260901T061141Z-gateway-vus10-iter1000` (2026-09-01T06:11:41Z). First without: `20260901T073524Z-direct-vus10-iter5000` (2026-09-01T07:35:24Z). |
| describe_schema before | Untagged med **43.86 / 44.06 / 45.31 ms** (n=3 floor runs above). |
| describe_schema after | First three after-boundary untagged med **1.20 / 1.20 / 1.36 ms**; VU≤10 after-boundary distribution median **1.66 ms** (n=238). |
| Small-body confinement | Floor runs: list_tables + describe_schema ≥ 30 ms; get_rows + run_query stay 1–3 ms. Archive supports the **timing pattern**, not Content-Length causation (headers absent from run JSON). |
| Narrative ~45→~1.3 | **Consistent** with derived values (unsourced-but-correct). Gap left open for the paper. |
