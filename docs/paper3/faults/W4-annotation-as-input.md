# W4 — Annotation text reaching the validator as input

| Field | Content |
| --- | --- |
| Symptom | Corpus lines carry payload + `[BYPASS-L4]` expectation annotation. The pre-fix harness passed the **entire line** to `QueryValidator.validate`, so annotation text was part of the validated string. Documented in commit `6c9ebd0` message: “The suite was validating the trailing [BYPASS-L4] text.” |
| Exhibiting artifact | **Conflating harness:** `OWASPValidatorTest.loadPayloads()` before `6c9ebd037f10f4b305f22117cec4e8c7c2c5ca2c` added every non-comment line verbatim (`git show 6c9ebd0^:src/test/java/io/github/opengw/dbmcp/OWASPValidatorTest.java`). Class Javadoc claimed “Known result: 41/47 …”. Corpus header at `c110c89` (`v1.0.0`/`v1.4.0` blob) stated “Blocked at Layer 4: 41 — 87%” / “Expected failures …: 6”. **Separating commit:** `6c9ebd0` (`test: score OWASP payloads without their annotations`) — `loadCorpus()` splits on `[BYPASS-L4]` and validates payload only; test `corpus_parses_annotation_off_the_payload`. |
| Published reach | SoftX **first submission** Layer 4 figure **41 of 47 (87%), six residuals** — recorded in `docs/manuscript/submission/point-by-point-response.md` summary table and cover letter. Zenodo deposit descriptions v1.0.2–v1.4.0 (immutable) — `docs/release/zenodo-description-v1.5.0.md` correction notice. QueryValidator Javadoc / SECURITY.md / README historically (`v1.4.0` SECURITY.md: “41 of 47 (87%)”). SSRN 6763918 (preprint; revised Dec 2026 per manuscript data-availability note). SoftX OSP **revision** uses 46 of 47 (`docs/manuscript/submission/manuscript-osp.md`). |
| Detection route | inspection of published artifacts / control re-score with stripped payloads (leads into W8 bisection) |
| Corrected value | Payload-only scoring: **46 blocked / 1 residual** of 47 (`results/security/owasp-run.csv`; `OWASPValidatorTest`). Established by `6c9ebd0` (+ corpus annotation realignment `8721a3d` / PR #49 for payloads 42–46). |
| Reader-detectability | **Yes** for the documentation claim (corpus header and Javadoc stating 41/47 and six `[BYPASS-L4]` markers are in the published archive). **Only with the archive** to see that the *test* fed full lines: requires reading `OWASPValidatorTest` in the deposit. A reader who only saw the SoftX prose “41 of 47” would not, without the corpus file, know the figure was annotation arithmetic (W8). |
| Correction status | Harness fix `6c9ebd0`; docs sweep T1e (`865d685`); SoftX revision and v1.5.0 Zenodo description corrected. Immutable Zenodo v1.0.2–v1.4.0 descriptions and any unrevised SSRN snapshot may still carry 41 of 47. |

## Figures produced while conflated

| Artifact | Figure while annotations reached validator / were counted as residuals |
| --- | --- |
| Corpus header blob `c110c89` | 41 blocked / 6 expected failures |
| QueryValidator Javadoc (through v1.4.0) | 41/47 (87%) |
| SoftX first submission (per point-by-point summary) | 41 of 47, six residuals |
| Zenodo v1.0.2–v1.4.0 descriptions | six bypasses / 41 of 47 (per v1.5.0 correction notice) |

## Observed disagreement (important)

Re-scoring tag `v1.4.0` **without** stripping annotations yields **47 blocked / 0 residual** (annotation text changes outcomes — e.g. `;` inside the LOAD_FILE annotation triggers stacked-query denial). Re-scoring **with** strip yields **46/1**. Therefore the published **41** is **not** the no-strip measurement output; it matches **47 − 6 annotations** in documentation. W4 still holds (annotations were input); W8 holds (41 never produced by a run). Zenodo v1.5.0 description wording that equates “harness did not strip” directly with the 41 figure over-simplifies this observed split — recorded here as a flag.
