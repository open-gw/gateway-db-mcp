# Manuscript figures

Generate from the committed scripts (Fig. 2 and Fig. 3 at 1000 dpi; Fig. 1 as scripted). Do not paint PNGs by hand.

```bash
python3 docs/manuscript/figures/make_fig1.py
python3 docs/manuscript/figures/make_fig2.py   # writes Fig2-v4.png
python3 docs/manuscript/figures/make_fig4.py   # writes Fig3_governance_overhead.png
```

## Number sources

Every quantitative label in a figure must match a committed repo artifact.
If a manuscript claim disagrees with the artifact, stop and report — do not
edit the CSV or invent numbers to match a figure.

| Figure | Output | Script | Committed artifact(s) supplying numbers |
|---|---|---|---|
| Fig. 1 | `Fig1_pipeline_deployment.png` | `make_fig1.py` | Architecture / deployment labels only (Kong OSS **3.9.3**, Apache APISIX **3.13.0**, JWT RS256, `X-Gateway-Trust`). No measured latency or OWASP counts. Versions align with `results/metrics/latency-full.csv` gateway images and the sidecar validation docs. |
| Fig. 2 | `Fig2-v4.png` | `make_fig2.py` | **`results/security/owasp-run.csv`**: 46 blocked / 1 residual (payload 47). **`results/security/residual-payloads.csv`**: residual `SELECT LOAD_FILE('/etc/passwd')` → NULL under read-only user. **`results/security/load-file-containment.md`**: missing FILE alone keeps NULL even with `secure_file_priv` emptied. Panel (c): residual contained at Layer 1; `secure_file_priv` is a second, independent control. |
| Fig. 3 | `Fig3_governance_overhead.png` | `make_fig4.py` | **`results/metrics/latency-full.csv`**. Panel (a): VU=1 p50 deltas — proxy = passthrough − direct, policy = governed − passthrough — per operation for Kong and APISIX separately. Panel (b): mean policy delta p50/p95 across the four operations at VU ∈ {1, 10, 50}, log scale. Manuscript proxy ranges (Kong **0.15–0.18 ms**, APISIX **0.16–0.22 ms**) are the min–max of those per-operation VU=1 proxy deltas; the figure must not merge them into one shared range. Camera-ready: ≥1000 dpi, ≥7480 px wide. |

## Notes

- `make_fig4.py` retains its historical script name; the PNG is `Fig3_…`.
- Layer 4 logic, `QueryValidator`, and corpus payloads are out of scope for figure work.
