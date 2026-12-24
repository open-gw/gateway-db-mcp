# Paper 3 archive release note (Task AB)

Observed facts for the proposed paper 3 archive release of `open-gw/gateway-db-mcp`.
No script, log, figure, or derived output under `docs/paper3/` was modified.
No figures were regenerated. No derivation was re-run. No missing path was created.

## Decision

**Release not cut.** AB2 found three required paths absent at the verified revision.
Tagging stopped before AB3. No GitHub release was created. No Zenodo deposit was requested.

A release that omits a Table 2 file is worse than no new release.

## AB1 — Revision

| Field | Observed value |
| --- | --- |
| PR | [#74](https://github.com/open-gw/gateway-db-mcp/pull/74) merged |
| Merge commit SHA (full) | `3f6e2bb86b70515151975dc56c53c0f25a6d20ec` |
| Merge commit SHA (abbrev) | `3f6e2bb` |
| Commit date (ISO) | `2026-12-22T09:21:49-05:00` |
| PR mergedAt | `2026-12-22T14:21:49Z` |
| Subject | `Merge pull request #74 from open-gw/task-aa-w8-scorer-rerun` |
| `origin/main` after fetch | `3f6e2bb86b70515151975dc56c53c0f25a6d20ec` |
| Commits on `origin/main` after #74 | none |

Expected SHA `3f6e2bb86b70515151975dc56c53c0f25a6d20ec` matches the fetched default-branch tip.
This SHA is the Table 2 candidate revision. It was not tagged.

This note is committed on a later documentation commit. That later SHA is not a software revision for Table 2.

## AB2 — Tree at `3f6e2bb86b70515151975dc56c53c0f25a6d20ec`

Checked with `git cat-file` at that commit. Present means the blob exists and has size greater than zero.
Working-tree presence matched the committed tree for every path below.

| Path | At revision | Bytes (if present) | Working tree |
| --- | --- | --- | --- |
| `docs/paper3/scripts/make-figures.py` | **absent** | — | absent |
| `docs/paper3/scripts/run-w8-bisection.py` | present | 9809 | present |
| `docs/paper3/scripts/dump-w8-provenance.py` | present | 14977 | present |
| `docs/paper3/scripts/reclassify-twenty-two.py` | present | 22946 | present |
| `docs/paper3/faults/derived-figures.md` | present | 57570 | present |
| `docs/paper3/faults/W8-bisection.log` | present | 6884 | present |
| `docs/paper3/faults/W8-bisection-rerun.log` | present | 6863 | present |
| `docs/paper3/faults/W8-bisection-comparison.md` | present | 1722 | present |
| `docs/paper3/faults/W8-provenance.md` | present | 9634 | present |
| `docs/paper3/faults/reclassification.md` | present | 6916 | present |
| `docs/paper3/figures/fig1_throughput_ratio.pdf` | **absent** | — | absent |
| `docs/paper3/figures/fig2_propagation.pdf` | **absent** | — | absent |
| `bench/scripts/derive-fault-figures.py` | present | 56607 | present |
| `docs/paper3/scripts/ScoreCorpus.java` | present | 2358 | present |

ScoreCorpus driver named by the re-run log:

| Item | Observation |
| --- | --- |
| Re-run log scorer path | `# Scorer source: docs/paper3/scripts/ScoreCorpus.java (ORIGINAL recovered file; scoring body unaltered)` |
| `docs/paper3/scripts/ScoreCorpus.java` | present, 2358 bytes, blob `622f46445e7e4d2342d689051aa8def9107ed803` |
| Driver | `docs/paper3/scripts/run-w8-bisection.py` present, 9809 bytes; `SCORER` resolves to sibling `ScoreCorpus.java` |

Additional tree observations at the same commit:

- `docs/paper3/` contains directories `faults/`, `provenance/`, and `scripts/`. Directory `docs/paper3/figures/` is absent.
- `git log --all` for `docs/paper3/scripts/make-figures.py` and `docs/paper3/figures/` returned no commits.
- `git rev-list --all --objects` found no object path matching `make-figures`, `fig1_throughput`, `fig2_propagation`, or `paper3/figures`.

### Absent required paths

1. `docs/paper3/scripts/make-figures.py`
2. `docs/paper3/figures/fig1_throughput_ratio.pdf`
3. `docs/paper3/figures/fig2_propagation.pdf`

## AB3 — Tag and GitHub release

Not executed.

| Field | Observed value |
| --- | --- |
| Latest existing version tag | `v1.5.1` (annotated) |
| Next tag if AB2 had passed | would follow existing `v1.5.x` sequence; not created |
| Tag pushed | none |
| GitHub release URL | none |

Prior tags `v1.5.0` and `v1.5.1` are annotated tags with GitHub releases. That convention was recorded and left unused.

## AB4 — Zenodo deposit

Not executed. No new archive was requested. No new DOI is reported.

Historical concept DOI named in the task (`10.5281/zenodo.20174425`) was not re-verified against a new record, because no new record exists.

## Discrepancies

- Three AB2 paths required for Table 2 are absent from revision `3f6e2bb86b70515151975dc56c53c0f25a6d20ec`.
- Those three paths are also absent from the working tree and from all fetched refs.
- Manuscript “Testing the Instrument” currently cites Zenodo `10.5281/zenodo.25201018` (release `v1.5.1`). This task did not mint a successor deposit.
- This file documents the stop. It is not a substitute for the missing Table 2 files.

## Task AC — Figure script recovered, Table 2 filenames still absent

The preceding AB1–AB4 record, including the absences observed at `3f6e2bb86b70515151975dc56c53c0f25a6d20ec` after PR #74, is historical and is left unchanged.

A later figure-script source was supplied and committed as written to `docs/paper3/scripts/make-figures.py`. The script was executed on a full (not shallow) clone. Generated files were committed under the names the script wrote. Table 2 filenames `fig1_throughput_ratio.pdf` and `fig2_propagation.pdf` were not produced. They were not renamed into place. **Release not cut.** Tagging stopped before AB3.

### Script commit

| Field | Observed value |
| --- | --- |
| Path | `docs/paper3/scripts/make-figures.py` |
| Mode | `100755` |
| Bytes | 5400 |
| SHA-256 of committed source | `602ab09e31e498da923b38367473727bca8f67b5e88e1dc5b54e4c6412b4e73b` |
| Blob | `94aab121641ea5465549a378066bf09d4cac7ea6` |
| Commit SHA (full) | `685f5e49d31f7733cfc2b37374fb2886c5cdb2c7` |
| Commit SHA (abbrev) | `685f5e4` |
| Source edits | none; filename is the only path change from the supplied source |

### AC2 — Run

| Field | Observed value |
| --- | --- |
| Clone | full; `git rev-parse --is-shallow-repository` = `false` |
| Command | `python3 docs/paper3/scripts/make-figures.py <repo-root> docs/paper3/figures` |
| Exit | 0 |
| stdout | `fig1: n=252 median=1.4207 below_parity=90 near3=2` |
| stdout | `fig2: [('README.md', '2026-05-08'), ('CHANGELOG.md', '2026-05-12'), ('QueryValidator.java', '2026-05-12'), ('OWASPValidatorTest.java', '2026-05-13'), ('setup-github.sh', '2026-05-13'), ('owasp-sqli.txt', '2026-08-02')]` |
| Font requested by script | `Liberation Sans` |
| Font actually used | `DejaVu Sans` (`Liberation Sans` not installed; matplotlib `findfont` fell back; PDF `/BaseFont` is `DejaVuSans`) |

Files the script actually wrote:

| Path | Bytes |
| --- | --- |
| `docs/paper3/figures/Fig1.png` | 99805 |
| `docs/paper3/figures/Fig1.pdf` | 15796 |
| `docs/paper3/figures/Fig2.png` | 93631 |
| `docs/paper3/figures/Fig2.pdf` | 19527 |

The script as written writes `Fig1.png`, `Fig1.pdf`, `Fig2.png`, and `Fig2.pdf`. It does not write `fig1_throughput_ratio.*` or `fig2_propagation.*`. That filename mismatch versus manuscript Table 2 is a finding.

### AC3 — Comparison, values not adjusted

| Check | Manuscript expected | Observed | Match |
| --- | --- | --- | --- |
| Figure 1 run count | n = 252 | stdout `n=252`; Fig1.pdf title `Throughput ratio across 252 archived runs` | yes |
| Figure 1 median ratio | 1.4207 | stdout `median=1.4207`; Fig1.pdf annotation `median 1.42` (script formats the line label with `%.2f`) | stdout yes; PDF label is rounded |
| Figure 1 reference lines | parity, median, 3.0 | Fig1.pdf text: `parity`, `median 1.42`, `register claims ~3x` | yes |
| Figure 2 README.md first | 8 May 2026 | stdout `README.md` `2026-05-08`; Fig2.pdf labels the series `README.md` | yes |
| Figure 2 owasp-sqli.txt last | 2 August 2026 | stdout `owasp-sqli.txt` `2026-08-02`; Fig2.pdf labels the series `owasp-sqli.txt` | yes |

Fig2.pdf axis tick labels extracted from the PDF are `2026-05-15`, `2026-06-01`, `2026-06-15`, `2026-07-01`, `2026-07-15`, `2026-08-01`. The point dates themselves are on stdout, not as PDF tick strings.

### AC4 — Output commit

| Field | Observed value |
| --- | --- |
| Commit SHA (full) | `e870a73d30fc9b7d25dfc32f60978aa17ef3dfe4` |
| Commit SHA (abbrev) | `e870a73` |
| Files | `Fig1.png`, `Fig1.pdf`, `Fig2.png`, `Fig2.pdf` under `docs/paper3/figures/` |

### AB2 re-check at `e870a73d30fc9b7d25dfc32f60978aa17ef3dfe4`

Checked with `git cat-file` at that commit. Present means the blob exists and has size greater than zero.

| Path | At revision | Bytes (if present) | Working tree |
| --- | --- | --- | --- |
| `docs/paper3/scripts/make-figures.py` | present | 5400 | present |
| `docs/paper3/scripts/run-w8-bisection.py` | present | 9809 | present |
| `docs/paper3/scripts/dump-w8-provenance.py` | present | 14977 | present |
| `docs/paper3/scripts/reclassify-twenty-two.py` | present | 22946 | present |
| `docs/paper3/faults/derived-figures.md` | present | 57570 | present |
| `docs/paper3/faults/W8-bisection.log` | present | 6884 | present |
| `docs/paper3/faults/W8-bisection-rerun.log` | present | 6863 | present |
| `docs/paper3/faults/W8-bisection-comparison.md` | present | 1722 | present |
| `docs/paper3/faults/W8-provenance.md` | present | 9634 | present |
| `docs/paper3/faults/reclassification.md` | present | 6916 | present |
| `docs/paper3/figures/fig1_throughput_ratio.pdf` | **absent** | — | absent |
| `docs/paper3/figures/fig2_propagation.pdf` | **absent** | — | absent |
| `bench/scripts/derive-fault-figures.py` | present | 56607 | present |
| `docs/paper3/scripts/ScoreCorpus.java` | present | 2358 | present |

Actual script outputs present at the same revision: `docs/paper3/figures/Fig1.pdf` (15796), `Fig1.png` (99805), `Fig2.pdf` (19527), `Fig2.png` (93631).

`git rev-list --all --objects` found no object path matching `fig1_throughput` or `fig2_propagation`.

### Absent required Table 2 paths after the run

1. `docs/paper3/figures/fig1_throughput_ratio.pdf`
2. `docs/paper3/figures/fig2_propagation.pdf`

### Decision after Task AC

**Release not cut.** AB2 still fails because the Table 2 figure paths are absent. The script wrote `Fig1.pdf` and `Fig2.pdf`. Files were not renamed to satisfy AB2. No tag was created. No GitHub release was created. No Zenodo deposit was requested.

A release that omits a Table 2 file, or that asserts Table 2 paths the script does not produce, is worse than no new release.

## Task AD — Liberation Sans lettering, then archive release v1.5.2

The preceding AB and AC records, including the #74 absences and the AC filename finding, are historical and are left unchanged.

Table 2 now cites `Fig1.pdf` and `Fig2.pdf`. Those names were kept. Font fallback to DejaVu Sans was recorded in AC and is not accepted for the archive figures. Submitted figures used Liberation Sans.

### Font finding

AC regenerated figures requested `Liberation Sans` in `rcParams`. Liberation Sans was not installed. matplotlib fell back. PDF `/BaseFont` was `DejaVuSans`. DejaVu Sans lettering is a different face from the submitted figures.

AD installed Liberation Sans via Homebrew cask `font-liberation` into `~/Library/Fonts/`. matplotlib font cache under `~/.matplotlib` was cleared. After install, `matplotlib.font_manager.findfont("Liberation Sans", fallback_to_default=False)` resolved to `/Users/rinudhanaraj/Library/Fonts/LiberationSans-Regular.ttf`.

### AD1 — Regenerated figures

| Field | Observed value |
| --- | --- |
| Clone | full; `git rev-parse --is-shallow-repository` = `false` |
| Command | `python3 docs/paper3/scripts/make-figures.py <repo-root> docs/paper3/figures/` |
| Exit | 0 |
| stdout | `fig1: n=252 median=1.4207 below_parity=90 near3=2` |
| stdout | `fig2: [('README.md', '2026-05-08'), ('CHANGELOG.md', '2026-05-12'), ('QueryValidator.java', '2026-05-12'), ('OWASPValidatorTest.java', '2026-05-13'), ('setup-github.sh', '2026-05-13'), ('owasp-sqli.txt', '2026-08-02')]` |
| Font requested | `Liberation Sans` |
| Font resolved by findfont | `Liberation Sans` at `~/Library/Fonts/LiberationSans-Regular.ttf` |
| Fig1.pdf `/BaseFont` | `FRZNSF+LiberationSans` |
| Fig2.pdf `/BaseFont` | `FRZNSF+LiberationSans` |
| DejaVu in regenerated PDFs | absent |

AD1 PNG files were saved aside as `/tmp/ad1-Fig1.png` and `/tmp/ad1-Fig2.png` before the script edit.

### AD1 / AC3 value checks, restated

| Check | Manuscript expected | Observed | Match |
| --- | --- | --- | --- |
| Figure 1 run count | n = 252 | stdout `n=252`; Fig1.pdf title `Throughput ratio across 252 archived runs` | yes |
| Figure 1 median ratio | 1.4207 | stdout `median=1.4207`; Fig1.pdf annotation `median 1.42` (script formats the line label with `%.2f`) | stdout yes; PDF label is rounded |
| Figure 1 reference lines | parity, median, 3.0 | Fig1.pdf text: `parity`, `median 1.42`, `register claims ~3x` | yes |
| Figure 2 README.md first | 8 May 2026 | stdout `README.md` `2026-05-08`; Fig2.pdf labels the series `README.md` | yes |
| Figure 2 owasp-sqli.txt last | 2 August 2026 | stdout `owasp-sqli.txt` `2026-08-02`; Fig2.pdf labels the series `owasp-sqli.txt` | yes |

### AD2 — Explicit font dependency

The only source change after the supplied script: after the `rcParams` block, a comment that Liberation Sans is metrically Arial-compatible and the journal requires Arial or Helvetica lettering, plus a check that the resolved family is Liberation Sans. If it is not, the script raises and names Liberation Sans. Plotting logic, colours, limits, labels, and output filenames were not changed.

AD2 regeneration stdout matched AD1. PNG comparison of AD1 versus AD2:

| File | AD1 SHA-256 | AD2 SHA-256 | Pixel diffs |
| --- | --- | --- | --- |
| Fig1.png | `92e2c0546cecd67dfc136b7a9980e319cdf9e3e8705a0c7a16d1adc2ca44da1a` | `92e2c0546cecd67dfc136b7a9980e319cdf9e3e8705a0c7a16d1adc2ca44da1a` | 0 of 1785600 |
| Fig2.png | `49cb4718986107911954dc4c1f5f41bf0f628853065e11a566c309b6ef1b951a` | `49cb4718986107911954dc4c1f5f41bf0f628853065e11a566c309b6ef1b951a` | 0 of 1497600 |

PDF bytes were not compared.

### AD3 — Revision Table 2 cites

| Field | Observed value |
| --- | --- |
| Commit SHA (full) | `be0ec17c92acf2b0398717e0f1b71a8ab70c3d85` |
| Commit SHA (abbrev) | `be0ec17` |
| Commit date (ISO) | `2026-12-24T05:31:31-05:00` |
| Subject | `docs(paper3): regenerate Fig1 and Fig2 with Liberation Sans lettering` |
| Files | `make-figures.py`, `Fig1.png`, `Fig1.pdf`, `Fig2.png`, `Fig2.pdf` |
| Script bytes | 5835 |
| Script SHA-256 | `b50ebeb0743d04b7e22fc0e7275ea224c3203037e6c3c3d5f5accfe6b67f015e` |
| Script blob | `8a6c7169c456cf060d41808f3175261d5cfa4cac` |
| Fig1.pdf bytes / SHA-256 | 16336 / `4ccfa51d26e8d4f7e7cc9127f5eea2ac784e2d4bf6895b4910f46e227e77ae33` |
| Fig2.pdf bytes / SHA-256 | 20769 / `0257e798136ed12a03a2611d42d44fdf01224492d059c38404879e1471c60f50` |
| PR | [#77](https://github.com/open-gw/gateway-db-mcp/pull/77) merged |
| Merge commit SHA (full) | `f62452109a5e39e82afe82fd4a67225873280f5d` |
| Merge commit SHA (abbrev) | `f624521` |

This AD3 SHA is the Table 2 revision. This note is committed on a later documentation commit. That later SHA is not the Table 2 revision.

### AB2 re-check at `be0ec17c92acf2b0398717e0f1b71a8ab70c3d85`

Checked with `git cat-file` at that commit. Present means the blob exists and has size greater than zero. Figure paths are `Fig1.pdf` and `Fig2.pdf`.

| Path | At revision | Bytes (if present) | Working tree |
| --- | --- | --- | --- |
| `docs/paper3/scripts/make-figures.py` | present | 5835 | present |
| `docs/paper3/scripts/run-w8-bisection.py` | present | 9809 | present |
| `docs/paper3/scripts/dump-w8-provenance.py` | present | 14977 | present |
| `docs/paper3/scripts/reclassify-twenty-two.py` | present | 22946 | present |
| `docs/paper3/faults/derived-figures.md` | present | 57570 | present |
| `docs/paper3/faults/W8-bisection.log` | present | 6884 | present |
| `docs/paper3/faults/W8-bisection-rerun.log` | present | 6863 | present |
| `docs/paper3/faults/W8-bisection-comparison.md` | present | 1722 | present |
| `docs/paper3/faults/W8-provenance.md` | present | 9634 | present |
| `docs/paper3/faults/reclassification.md` | present | 6916 | present |
| `docs/paper3/figures/Fig1.pdf` | present | 16336 | present |
| `docs/paper3/figures/Fig2.pdf` | present | 20769 | present |
| `bench/scripts/derive-fault-figures.py` | present | 56607 | present |
| `docs/paper3/scripts/ScoreCorpus.java` | present | 2358 | present |

ScoreCorpus driver named by the re-run log:

| Item | Observation |
| --- | --- |
| Re-run log scorer path | `# Scorer source: docs/paper3/scripts/ScoreCorpus.java (ORIGINAL recovered file; scoring body unaltered)` |
| `docs/paper3/scripts/ScoreCorpus.java` | present, 2358 bytes, blob `622f46445e7e4d2342d689051aa8def9107ed803` |
| Driver | `docs/paper3/scripts/run-w8-bisection.py` present, 9809 bytes; `SCORER` resolves to sibling `ScoreCorpus.java` |

All AB2 paths were present. Tagging proceeded.

### AB3 — Tag and GitHub release

| Field | Observed value |
| --- | --- |
| Latest existing version tag before this release | `v1.5.1` (annotated) |
| New tag | `v1.5.2` (annotated) |
| Tag object | `9836576d85cb4711bf93aad19c37982864457df4` |
| Tagged commit | `be0ec17c92acf2b0398717e0f1b71a8ab70c3d85` |
| Tag message | `v1.5.2 — paper 3 archive instruments and Liberation Sans figures; no software change` |
| GitHub release | https://github.com/open-gw/gateway-db-mcp/releases/tag/v1.5.2 |
| Release notes | paper 3 instruments, outputs, ScoreCorpus, figure script, Liberation Sans figures; not a change to software under study |

### AB4 — Zenodo deposit

| Field | Observed value |
| --- | --- |
| Record | https://zenodo.org/records/25597612 |
| Version DOI | `10.5281/zenodo.25597612` |
| Concept DOI | `10.5281/zenodo.20174425` |
| Version | `v1.5.2` |
| Created | `2026-12-24T10:32:23.619442+00:00` |
| File served | `open-gw/gateway-db-mcp-v1.5.2.zip` |
| Size | 9114707 |
| Checksum | `md5:044549eba267ed6d992967f49f1087e4` |
| Zip comment | `be0ec17c92acf2b0398717e0f1b71a8ab70c3d85` |
| Archive root | `open-gw-gateway-db-mcp-9836576/` |

Downloaded from `https://zenodo.org/api/records/25597612/files/open-gw/gateway-db-mcp-v1.5.2.zip/content`. Local MD5 matched the Zenodo checksum.

Archive file count: 607. Git tree file count at AD3: 607. Git paths missing from archive: none.

AB2 paths inside the downloaded archive:

| Path | In archive | Bytes |
| --- | --- | --- |
| `docs/paper3/scripts/make-figures.py` | present | 5835 |
| `docs/paper3/scripts/run-w8-bisection.py` | present | 9809 |
| `docs/paper3/scripts/dump-w8-provenance.py` | present | 14977 |
| `docs/paper3/scripts/reclassify-twenty-two.py` | present | 22946 |
| `docs/paper3/faults/derived-figures.md` | present | 57570 |
| `docs/paper3/faults/W8-bisection.log` | present | 6884 |
| `docs/paper3/faults/W8-bisection-rerun.log` | present | 6863 |
| `docs/paper3/faults/W8-bisection-comparison.md` | present | 1722 |
| `docs/paper3/faults/W8-provenance.md` | present | 9634 |
| `docs/paper3/faults/reclassification.md` | present | 6916 |
| `docs/paper3/figures/Fig1.pdf` | present | 16336 |
| `docs/paper3/figures/Fig2.pdf` | present | 20769 |
| `bench/scripts/derive-fault-figures.py` | present | 56607 |
| `docs/paper3/scripts/ScoreCorpus.java` | present | 2358 |

Archive Fig1.pdf and Fig2.pdf `/BaseFont` is `FRZNSF+LiberationSans`. DejaVu is absent.

`docs/paper3/` listing inside the archive:

| Path | Bytes |
| --- | --- |
| `docs/paper3/RELEASE-NOTE.md` | 10511 |
| `docs/paper3/faults/INVENTORY.md` | 5603 |
| `docs/paper3/faults/README.md` | 6113 |
| `docs/paper3/faults/W1-response-write-stall.md` | 5433 |
| `docs/paper3/faults/W2-warmup-contamination.md` | 4619 |
| `docs/paper3/faults/W3-dual-loadgen.md` | 3073 |
| `docs/paper3/faults/W4-annotation-as-input.md` | 3776 |
| `docs/paper3/faults/W5-manifest-no-control.md` | 2980 |
| `docs/paper3/faults/W6-rest-cost-as-mcp.md` | 3030 |
| `docs/paper3/faults/W7-residual-wrong-control.md` | 2874 |
| `docs/paper3/faults/W8-bisection-comparison.md` | 1722 |
| `docs/paper3/faults/W8-bisection-rerun.log` | 6863 |
| `docs/paper3/faults/W8-bisection.log` | 6884 |
| `docs/paper3/faults/W8-figure-never-produced.md` | 4260 |
| `docs/paper3/faults/W8-provenance.md` | 9634 |
| `docs/paper3/faults/X3-wall-clock-throughput.md` | 2147 |
| `docs/paper3/faults/derived-figures.md` | 57570 |
| `docs/paper3/faults/reclassification.md` | 6916 |
| `docs/paper3/figures/Fig1.pdf` | 16336 |
| `docs/paper3/figures/Fig1.png` | 100524 |
| `docs/paper3/figures/Fig2.pdf` | 20769 |
| `docs/paper3/figures/Fig2.png` | 92548 |
| `docs/paper3/provenance/external/TanStack-query-QueriesResults.md` | 1578 |
| `docs/paper3/provenance/external/TanStack-query-generate-docs.ts` | 37965 |
| `docs/paper3/provenance/external/calor-benchmark-results.json` | 126879 |
| `docs/paper3/provenance/external/calor-generate-results-md.js` | 3735 |
| `docs/paper3/provenance/external/calor-results.md` | 1999 |
| `docs/paper3/provenance/external/jevbench-RESULTS.md` | 17358 |
| `docs/paper3/provenance/external/jevbench-results_md.py` | 12331 |
| `docs/paper3/provenance/external/jevbench-summarize.py` | 3940 |
| `docs/paper3/provenance/external/jevbench-v1-results.json` | 305651 |
| `docs/paper3/provenance/github-filter-log.md` | 3996 |
| `docs/paper3/provenance/github-search-hits.json` | 98496 |
| `docs/paper3/provenance/github-search-log.md` | 20569 |
| `docs/paper3/provenance/numeric-claim-classification.md` | 6790 |
| `docs/paper3/provenance/second-subject.md` | 7942 |
| `docs/paper3/scripts/ScoreCorpus.java` | 2358 |
| `docs/paper3/scripts/classify-numeric-claims.py` | 20586 |
| `docs/paper3/scripts/dump-w8-provenance.py` | 14977 |
| `docs/paper3/scripts/make-figures.py` | 5835 |
| `docs/paper3/scripts/reclassify-twenty-two.py` | 22946 |
| `docs/paper3/scripts/run-w8-bisection.py` | 9809 |
| `docs/paper3/scripts/select-second-subjects.py` | 17539 |

The archive `RELEASE-NOTE.md` is the AC text (10511 bytes). This AD append lands after the tag.

### Decision after Task AD

**Release cut** as annotated tag `v1.5.2` on `be0ec17c92acf2b0398717e0f1b71a8ab70c3d85`. Version DOI `10.5281/zenodo.25597612`. Concept DOI `10.5281/zenodo.20174425`. Table 2 cites the AD3 revision. This note records both the AD3 SHA and the later note SHA.

## Task AG — Three figures regenerated; histogram is Fig. 3

The preceding AB, AC, and AD records, including the #74 absences, the AC filename mismatch, and the AD font divergence, are historical and are left unchanged.

Release `v1.5.3` at `ebf6bcccd77d914e2fecfade8ed35c93cdf91a57` (DOI `10.5281/zenodo.25598602`) stands. `v1.5.2` also stands. Neither tag nor DOI was deleted, re-pointed, or withdrawn.

The manuscript now has three figures. New script output names: `Fig1.pdf` (schematic), `Fig2.pdf` (redrawn timeline), `Fig3.pdf` (histogram, formerly Fig. 1). Blob mismatch versus `v1.5.3` is expected.

A later figure-script source was supplied twice concatenated. It was committed as written, once, to `docs/paper3/scripts/make-figures.py`. Plotting logic, colours, limits, labels, `_require_font`, and output names were not edited. The docstring still describes Fig. 1 as the histogram; that docstring was not rewritten.

### AG1 — Script commit

| Field | Observed value |
| --- | --- |
| Path | `docs/paper3/scripts/make-figures.py` |
| Mode | `100755` |
| Bytes | 9524 |
| SHA-256 of committed source | `df2765cb71ac90e56f36a64260f1e7fcc53c0bbf95a7d8826efec435c5216a15` |
| Blob | `ee2e5e571968684b077cc32c0203dc1b529cb444` |
| Commit SHA (full) | `247d10368614259f982141eb8d529a48ffc75ea9` |
| Commit SHA (abbrev) | `247d103` |
| Commit date (ISO) | `2026-12-24T11:00:28-05:00` |
| Subject | `docs(paper3): two figures were redrawn for legibility, one was added, and no measured value changed` |
| Copies committed | one; shebang count 1; `draw_architecture` count 1 |
| Source edits | none |

### AG2 — Run

| Field | Observed value |
| --- | --- |
| Clone | full GitHub clone at `/tmp/ag2-full-clone-gateway-db-mcp`; `git rev-parse --is-shallow-repository` = `false` |
| Checkout | `247d10368614259f982141eb8d529a48ffc75ea9` |
| Command | `python3 docs/paper3/scripts/make-figures.py <repo-root> docs/paper3/figures/` |
| Exit | 0 |
| stdout | `fig1: n=252 median=1.4207 below_parity=90 near3=2` |
| stdout | `fig2: [('README.md', '2026-05-08'), ('CHANGELOG.md', '2026-05-12'), ('QueryValidator.java', '2026-05-12'), ('OWASPValidatorTest.java', '2026-05-13'), ('setup-github.sh', '2026-05-13'), ('owasp-sqli.txt', '2026-08-02')]` |
| stdout | `Fig1 (architecture): schematic, no measured value` |
| `_require_font` | did not raise; Liberation Sans already installed |
| Fig1.pdf `/BaseFont` | `FRZNSF+LiberationSans`, `FRZNSF+LiberationSans-Bold`, `FRZNSF+LiberationSans-Italic` |
| Fig2.pdf `/BaseFont` | `FRZNSF+LiberationSans` |
| Fig3.pdf `/BaseFont` | `FRZNSF+LiberationSans` |
| DejaVu in regenerated PDFs | absent |

The script still prints `fig1:` for the histogram. That histogram is now written as `Fig3.pdf` and `Fig3.png`.

### AG2 value checks, restated

| Check | Manuscript expected | Observed | Match |
| --- | --- | --- | --- |
| Figure 3 run count | n = 252 | stdout `n=252` | yes |
| Figure 3 median ratio | 1.4207 | stdout `median=1.4207`; Fig3.pdf legend `median 1.42` (script formats the line label with `%.2f`) | stdout yes; PDF label is rounded |
| Figure 3 reference lines | parity, median, 3.0 | Fig3.pdf text: `parity`, `median 1.42`, `value the register claims`; rendered Fig3.png shows a dotted line at 1, a solid line at the median, and a dashed line at 3 | yes |
| Figure 2 README.md first | 2026-05-08 | stdout `README.md` `2026-05-08`; Fig2.pdf labels the series `README.md` | yes |
| Figure 2 owasp-sqli.txt last | 2026-08-02 | stdout `owasp-sqli.txt` `2026-08-02`; Fig2.pdf labels the series `owasp-sqli.txt` | yes |
| Figure 2 file count | six files | stdout lists six names | yes |
| Figure 1 | no data series and no axis values of any kind | Fig1.pdf / Fig1.png: schematic boxes and arrows; axes off; extracted PDF text has no tick labels | yes |

Fig1 carries drawing labels that include numbers (`327`, `18`, `14`, `4`, `7`, `2`, `1`, `3`). Those strings are schematic text. They are not axis values.

No measured value was adjusted.

### AG3 — Directory listing after the run

`docs/paper3/figures/` held exactly six files:

| Path | Bytes |
| --- | --- |
| `docs/paper3/figures/Fig1.pdf` | 33534 |
| `docs/paper3/figures/Fig1.png` | 196000 |
| `docs/paper3/figures/Fig2.pdf` | 19362 |
| `docs/paper3/figures/Fig2.png` | 72294 |
| `docs/paper3/figures/Fig3.pdf` | 14543 |
| `docs/paper3/figures/Fig3.png` | 66523 |

No other files were present. Nothing was deleted.

### AG4 — Figure commit (Table 2 citation candidate)

| Field | Observed value |
| --- | --- |
| Commit SHA (full) | `1933de542bb8493cd8c8d470cb0a6226eec31eb4` |
| Commit SHA (abbrev) | `1933de5` |
| Commit date (ISO) | `2026-12-24T11:01:33-05:00` |
| Subject | `docs(paper3): commit regenerated Fig1, Fig2, and Fig3 written by make-figures.py` |
| Files | `Fig1.png`, `Fig1.pdf`, `Fig2.png`, `Fig2.pdf`, `Fig3.png`, `Fig3.pdf` under `docs/paper3/figures/` |
| Fig1.pdf bytes / SHA-256 | 33534 / `1011dd56a038cc246baa48c7c83252c45a6ae1c8901dff077d26071b815f031f` |
| Fig1.png SHA-256 | `559137c6b2451e9831be6249151709e8c8ddfaf4c5c67b461025a0b589a4f759` |
| Fig2.pdf bytes / SHA-256 | 19362 / `b06ae3e6194d71ef62fd494b67b647fbb49e18127c566dcc31d8489ac92e00e6` |
| Fig2.png SHA-256 | `d1f39cf2bfb6ec336ef198c48c0613ae657a89746660fb75f5ec3c0a4e533443` |
| Fig3.pdf bytes / SHA-256 | 14543 / `c1ae6476422261693a4679d582520d275318f12efe668f1bccc91efc05011149` |
| Fig3.png SHA-256 | `9ceae3a5ad162ea2106d0947797a3424282922a13583c10b93e0b5f1c93b01a6` |
| Fig1.pdf blob | `1eb909f2bdfa2dc3bcae922e75c2c04fd44f9b32` |
| Fig2.pdf blob | `98864513f426f3480dd28279162ca46aa337ab5f` |
| Fig3.pdf blob | `766ded38f6ca53d6a72866f1df5aa5dc20fabc1e` |

This AG4 SHA is the Table 2 revision candidate. This note is committed on a later documentation commit. That later SHA is not the Table 2 revision.

### AB2 re-check at `1933de542bb8493cd8c8d470cb0a6226eec31eb4`

Checked with `git cat-file` at that commit. Present means the blob exists and has size greater than zero. Figure paths are `Fig1.pdf`, `Fig2.pdf`, and `Fig3.pdf`.

| Path | At revision | Bytes (if present) | Working tree |
| --- | --- | --- | --- |
| `docs/paper3/scripts/make-figures.py` | present | 9524 | present |
| `docs/paper3/scripts/run-w8-bisection.py` | present | 9809 | present |
| `docs/paper3/scripts/dump-w8-provenance.py` | present | 14977 | present |
| `docs/paper3/scripts/reclassify-twenty-two.py` | present | 22946 | present |
| `docs/paper3/faults/derived-figures.md` | present | 57570 | present |
| `docs/paper3/faults/W8-bisection.log` | present | 6884 | present |
| `docs/paper3/faults/W8-bisection-rerun.log` | present | 6863 | present |
| `docs/paper3/faults/W8-bisection-comparison.md` | present | 1722 | present |
| `docs/paper3/faults/W8-provenance.md` | present | 9634 | present |
| `docs/paper3/faults/reclassification.md` | present | 6916 | present |
| `docs/paper3/figures/Fig1.pdf` | present | 33534 | present |
| `docs/paper3/figures/Fig2.pdf` | present | 19362 | present |
| `docs/paper3/figures/Fig3.pdf` | present | 14543 | present |
| `bench/scripts/derive-fault-figures.py` | present | 56607 | present |
| `docs/paper3/scripts/ScoreCorpus.java` | present | 2358 | present |

ScoreCorpus driver named by the re-run log:

| Item | Observation |
| --- | --- |
| Re-run log scorer path | `# Scorer source: docs/paper3/scripts/ScoreCorpus.java (ORIGINAL recovered file; scoring body unaltered)` |
| `docs/paper3/scripts/ScoreCorpus.java` | present, 2358 bytes, blob `622f46445e7e4d2342d689051aa8def9107ed803` |
| Driver | `docs/paper3/scripts/run-w8-bisection.py` present, 9809 bytes; `SCORER` resolves to sibling `ScoreCorpus.java` |

All AB2 paths named for the three-figure archive were present. Tagging is the next step after this note lands on `main`. The tag, GitHub release, and Zenodo record are written after this append.

### Decision after Task AG

This append records the AG1–AG4 observations so the archive note carries them. `v1.5.3` remains the two-figure set. No earlier finding in this file was rewritten.
