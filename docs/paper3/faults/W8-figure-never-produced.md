# W8 — A figure no run produced (41 of 47)

| Field | Content |
| --- | --- |
| Symptom | Published Layer 4 figure **41 of 47 (87%)** with six residuals. No software release yields blocked=41 when the corpus is scored with annotations stripped. |
| Exhibiting artifact | **Documentation of the false figure:** corpus header blob `c110c89b716179eb760a5162cf5781b924923280` (“Blocked … 41 — 87%”; six `[BYPASS-L4]` payload lines → 47−6=41); QueryValidator Javadoc through `v1.4.0`; SoftX first submission (SOFTX-D-26-00994) per `point-by-point-response.md` summary table; Zenodo descriptions v1.0.2–v1.4.0 (`docs/release/zenodo-description-v1.5.0.md`). **Bisection record:** `results/security/validator-version-history.csv` (commit `53a3799`, PR #47); re-derived log `docs/paper3/faults/W8-bisection.log` (this task). **Only QueryValidator change in v1.0.0–v1.4.0:** Javadoc/comment blob `e7805bd` → `05cf096` at `v1.2.0` (`13d09fe`) — no detection logic change. |
| Published reach | SoftX first submission SOFTX-D-26-00994 (41 of 47). Zenodo deposits v1.0.2–v1.4.0 (immutable descriptions). SSRN 6763918 (revised Dec 2026 per manuscript). CHANGELOG / SECURITY / README historically. SoftX OSP **revision** corrected to 46 of 47. |
| Detection route | bisection |
| Corrected value | **46 of 47** blocked, 1 residual (`LOAD_FILE`), except `v1.0.1` shorter corpus **45/45**. Established in suite by `6c9ebd0` + recorded history `53a3799`; docs `865d685` / `3c10d33`; v1.5.0. |
| Reader-detectability | **Only with the archive** (and re-measurement): SoftX first submission stated 41 of 47 as if measured; a reader without running tags would not know no release produces it. With Zenodo/GitHub tags + corpus + validator, bisection (or `validator-version-history.csv` / `W8-bisection.log`) reveals it. Corpus header “41” plus six markers makes the arithmetic **inspectable** once the corpus file is open — partial detectability by archive inspection without executing code, but confirming “never produced by any run” requires the bisection/re-score. |
| Correction status | SoftX revision, README, CHANGELOG, v1.5.0 Zenodo description corrected. Immutable earlier Zenodo descriptions cannot be amended. SSRN revised Dec 2026 (per manuscript); unverified here against live SSRN HTML. |

## Bisection summary (re-derived 2026-12-21)

Source: `docs/paper3/faults/W8-bisection.log` (parsed-payload scorer; disposable worktree).

| Tag | total | blocked | residual | Notes |
| --- | --- | --- | --- | --- |
| v1.0.0 | 47 | 46 | 1 | corpus `c110c89`; 6 BYPASS payload lines |
| v1.0.1 | 45 | 45 | 0 | shorter corpus `074f208`; no BYPASS markers |
| v1.0.2 | 47 | 46 | 1 | |
| v1.1.0 | 47 | 46 | 1 | |
| v1.2.0 | 47 | 46 | 1 | QueryValidator blob comment-only change |
| v1.3.0 | 47 | 46 | 1 | |
| v1.4.0 | 47 | 46 | 1 | |
| v1.5.0 | 47 | 46 | 1 | 1 BYPASS payload line (LOAD_FILE); matches corrected suite |

Matches `results/security/validator-version-history.csv` for v1.0.0–v1.4.0. **No tag yields 41.**

## Reviewer engagement with the figure (no reviewer prose reproduced)

Engagement is taken from the **author** point-by-point response structure (`docs/manuscript/submission/point-by-point-response.md`), which records which review points touched security/OWASP figures. Reviewer letter text is **not** quoted.

| Report | Point | Engagement with 41-of-47 / Layer 4 table (as reflected in author response headings) |
| --- | --- | --- |
| Reviewer 1 | **R1.5** | OWASP suite scope / not a penetration test — author response states corrected **46 of 47** Layer 4 figure |
| Reviewer 2 | **R2.5** | SQL injection results table — author response regenerates Table 3 to **46** blocked / **1** residual |
| Reviewer 3 | **R3.5** (performance) / security comparison table | Author **summary substitution table** lists first submission “Layer 4 OWASP \| 41 of 47 (87%), six residuals” → revision “46 of 47”; R3 points do not dedicate a numbered OWASP-count challenge comparable to R2.5 — engagement with the false figure is via the global substitution table covering all three reports |

Cover letter (`cover-letter.md`) also states security reporting corrected from 41 of 47 to 46 of 47 for the resubmission package.
