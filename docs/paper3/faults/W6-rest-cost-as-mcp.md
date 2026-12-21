# W6 — Cost figure measured against a tree without the converter

| Field | Content |
| --- | --- |
| Symptom | Policy cost **0.21–0.26 ms** presented as if on the MCP / FastMCP path. Observed mapping: those deltas are **REST** `governed − passthrough` on Kong/APISIX from k6 arms — the measured tree’s Table 6 path does **not** include the MCP converter. |
| Exhibiting artifact | **Sweep:** `20260904T1240` / harness commit `e43f35140259206deb6333416bc5c1b411dde917` (`v1.3.0-4-ge43f351`; contained in tags `v1.4.0`, `v1.5.0`). **Data:** `results/metrics/latency-full.csv`, `results/metrics/table6.md`, `results/metrics/table6-arm-mapping.md` (Task V1). APISIX policy p50 span **0.21–0.26 ms**; Kong **0.23–0.26 ms** (VU=1; manuscript abstract “0.21 to 0.26 ms”). Adjacent MCP arms exist (`mcp-direct` / `mcp-governed`, `loadgen=python`) with MCP Δ policy **~1.3–1.9 ms** — not the abstract figure. FastMCP pin present in harness (`fastmcp==2.14.7`) but **not** on Table 6 measured path. |
| Published reach | SoftX OSP revision **abstract** and **§4.2 / conclusions** (`manuscript-osp.md`): “0.21 to 0.26 ms of policy execution”. Fig. 3 / Table 6 same REST deltas. SoftX first submission: **not** in repo; revision still carries the figure. SSRN 6763918: earlier release; whether it quoted the same ms band **not verified** from a committed preprint PDF in this tree (gap). Zenodo v1.5.0 archive contains the CSV/mapping that refute the MCP attribution. |
| Detection route | inspection of published artifacts (CSV `protocol`/`loadgen`/`arm` columns vs abstract wording) — Task V1 |
| Corrected value | State explicitly: 0.21–0.26 ms = REST Kong/APISIX policy deltas on `20260904T1240`. MCP policy cost on same sweep ≈ 1.3–1.9 ms (`table6-arm-mapping.md`). Correction is documentary (V1 verdict); sweep commit unchanged. |
| Reader-detectability | **Yes** if the reader has the archive’s `latency-full.csv` or `table6-arm-mapping.md` (arms labelled `protocol=rest`, `loadgen=k6`). **No** from SoftX abstract/Table 6 prose alone, which does not say “REST” or “without FastMCP” next to 0.21–0.26 ms (Table 6 host block in `table6.md` does mention FastMCP pin and that REST rows use k6 — a careful archive reader can disentangle). |
| Correction status | Evidence committed (`table6-arm-mapping.md`, Task V verdict). SoftX manuscript body **still** presents 0.21–0.26 ms without REST-path qualification in the abstract (author cut listed in `task-v-verdict.md`; not edited in this task). |

## Places presented as MCP-path cost (observed)

| Location | Text / figure | Actual arm |
| --- | --- | --- |
| Abstract | “0.21 to 0.26 ms of policy execution” next to MCP/gateway framing | REST policy Δ |
| §4.2 / conclusions | same band | REST policy Δ |
| Fig. 3 | governance overhead from `latency-full.csv` REST arms | REST |
| True MCP Δ policy (same sweep) | `table6-arm-mapping.md` MCP table | mcp-governed − mcp-direct ≈ 1.3–1.9 ms |
