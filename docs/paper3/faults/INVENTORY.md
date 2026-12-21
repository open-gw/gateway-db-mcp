# Paper 3 — fault catalogue inventory (Task Y2)

Reconciles the two in-repo registers that list instrumentation faults for
this project. Observed from git history and committed evidence files; does
not edit RESULTS narrative.

## Membership criterion

**An instrumentation fault** is a defect in the path between system-under-test
behaviour and a reported figure — load generator, metric aggregation, telemetry
backend or exporter, harness procedure that overlaps the measured window,
scoring harness, or missing/wrong comparative control — that systematically
distorts or misattributes that figure relative to the intended construct.

**Not a fault under this criterion:**

- Product or protocol design choices (what the sidecar *should* do).
- Intentional harness **configuration rules** used to *flag* bad runs (e.g. the
  “more than 2×” suspect threshold) — those are detection policy, not the
  distorting defect itself.
- Manuscript wording alone, unless the wording figure was produced by a
  defective instrument (W8’s 41/47 is in: the figure was never produced by any
  scored run).

### Mitigation finding (hard case)

The per-run telemetry reset (stop collector / restart Jaeger / drain Kong /
restart Kong before every governed repeat) is **in**: it is a harness
procedure that contaminated `main_scenario_duration_s` and reported
throughputs (committed triple 410.1 / 160.3 / 549.5). That is measurement-path
distortion, distinct in mechanism from unbounded store growth (Artifact 5).
The artifacts block labels it “Mitigation finding” rather than fault 7; under
this criterion the label does not demote it.

### Outside both registers

**Unrotated spans file** (`bench/README.md` “Telemetry confounds” item 2,
first at `f5ea931`) meets the criterion but was never entered into the RESULTS
artifacts six-list nor into W1–W8. It is adjacent evidence, **not** counted in
the reconciled catalogue below.

## Final catalogue count

**13 distinct faults** after collapsing the two-register overlap (W1≡A1,
W2≡A2) and admitting the mitigation finding under the criterion above.

Pre-task sketch “~10” was 6+8−2=12 without the mitigation paragraph; the
criterion adds that thirteenth.

## Registers

| Register | Location | How many named | Role (as history shows) |
| --- | --- | --- | --- |
| **A** — artifacts block | `bench/scripts/generate-results-doc.py` → `bench/RESULTS.md` “Known measurement artifacts” | Six numbered + separate mitigation paragraph | Harness threats-to-validity while building latency/throughput measurement; first full six-list at `760dfbb` (2026-09-01). Earlier README “Telemetry confounds” at `f5ea931` seeded A1/A4/A5/mitigation themes. |
| **W** — Paper 3 pack | `docs/paper3/faults/W1`…`W8` + README | Eight (W1–W8) | Evidence consolidation for SoftX / Paper 3 claims spanning scoring, controls, and dual loadgen; first landed `4a28371` (2026-12-21, PR #70). |

Overlap observed: **only A1↔W1 and A2↔W2**. Neither register is a complete
superset of the other.

### Divergence (paper material)

Two registers, same author/project, overlap 2 of 13 under the settled
criterion. **A** grew from operational harness debugging of the REST/k6
path and its telemetry side-effects; it never absorbed corpus/scoring or
conformance-control faults. **W** was assembled later to support Paper 3’s
eight-fault claim and SoftX revision narrative; it kept A1/A2 for continuity
but framed the rest around published SoftX figures (annotation scoring,
manifest control, REST-as-MCP cost, residual attribution, 41/47) rather than
re-importing A3–A6 or the mitigation paragraph. History shows no commit that
tried to merge the lists before Task Y.

## Inventory (one row per distinct fault)

| ID | Name | Register A id | Register W id | First carried (register, commit, date) | Notes |
| --- | --- | --- | --- | --- | --- |
| F1 | Response-write stall | A1 | W1 | **A** (theme): `f5ea931` 2026-09-01 README; **A** (RESULTS six-list): `760dfbb` 2026-09-01; **W**: `4a28371` 2026-12-21 | Shared. Fix `2f4e646`. |
| F2 | Warmup contamination | A2 | W2 | **A**: `760dfbb` 2026-09-01; **W**: `4a28371` 2026-12-21 | Shared. Phase tags `b236d4e` lineage. |
| F3 | Wall-clock throughput | A3 | — | **A**: `760dfbb` 2026-09-01; Task X note `555ec10` as X3 | A only. |
| F4 | Telemetry backend absent | A4 | — | **A** theme: `f5ea931` README “Jaeger absent”; **A** RESULTS: `760dfbb` | A only. Exhibiting curve runs still list `jaeger` in containers — see `derived-figures.md` Y1. |
| F5 | Unbounded trace store | A5 | — | **A** theme: `f5ea931`; **A** RESULTS: `760dfbb` | A only. Bound `MEMORY_MAX_TRACES`. |
| F6 | Scenario duration bracket | A6 | — | **A**: `760dfbb` 2026-09-01 | A only. |
| F7 | Per-run telemetry reset (mitigation finding) | Mitigation para (unnumbered) | — | **A** theme: `abecaa0` / README; RESULTS mitigation para: `760dfbb` | A only under criterion; in. |
| F8 | Dual loadgen | — | W3 | **W**: `4a28371` 2026-12-21 | W only. |
| F9 | Annotation as input | — | W4 | **W**: `4a28371` 2026-12-21 | W only. |
| F10 | Manifest no control | — | W5 | **W**: `4a28371` 2026-12-21 | W only. |
| F11 | REST cost as MCP | — | W6 | **W**: `4a28371` 2026-12-21 | W only. |
| F12 | Residual wrong control | — | W7 | **W**: `4a28371` 2026-12-21 | W only. |
| F13 | Figure never produced (41/47) | — | W8 | **W**: `4a28371` 2026-12-21 | W only. |

## Figure evidence

Numeric checks for A-register figures: `derived-figures.md` (script output).
W-register case files: `W1-*.md` … `W8-*.md`.
