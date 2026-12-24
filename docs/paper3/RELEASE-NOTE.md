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
