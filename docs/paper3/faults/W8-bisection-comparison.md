# W8 bisection — original log vs re-run

Observed from the two committed logs only. Scoring method was not adjusted
to match the original result.

- Original: `docs/paper3/faults/W8-bisection.log` (blob `e7b306631ec8f638a967b6923b6b84dd435e555a`)
- Re-run: `docs/paper3/faults/W8-bisection-rerun.log` (blob `b2993176bf9c8d4dc3bdd4d0d121f1adc648e377`)
- Scorer: original recovered `docs/paper3/scripts/ScoreCorpus.java`, commit `161f7d4e222dd21de266b0feac41812b59194a5e`
- One-command invocation: `python3 docs/paper3/scripts/run-w8-bisection.py`

Counts below are the SUMMARY `blocked` of `total` lines in each log.

| Tag | Original count | Re-run count | Agree? |
| --- | --- | --- | --- |
| v1.0.0 | 46 of 47 | 46 of 47 | yes |
| v1.0.1 | 45 of 45 | 45 of 45 | yes |
| v1.0.2 | 46 of 47 | 46 of 47 | yes |
| v1.1.0 | 46 of 47 | 46 of 47 | yes |
| v1.2.0 | 46 of 47 | 46 of 47 | yes |
| v1.3.0 | 46 of 47 | 46 of 47 | yes |
| v1.4.0 | 46 of 47 | 46 of 47 | yes |
| v1.5.0 | 46 of 47 | 46 of 47 | yes |

Every tag agrees.

## Three statements

1. **Whether re-run reproduces 46 of 47 on tags where original reported it.** Yes. The original log reports blocked=46 of total=47 on v1.0.0, v1.0.2, v1.1.0, v1.2.0, v1.3.0, v1.4.0, and v1.5.0. The re-run reports the same 46 of 47 on each of those tags. Original and re-run both report 45 of 45 on v1.0.1.

2. **Whether any tag differs, and by how much.** No tag differs. For every tag, original blocked count minus re-run blocked count is 0, and total, residual, and annotations_on_payload_lines also match.

3. **Whether re-run still shows no tagged release produces 41.** Yes. No tag in the re-run log yields blocked=41. The original log also yields blocked=41 on no tag.
