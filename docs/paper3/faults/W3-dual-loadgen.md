# W3 — Protocol comparison confounded by two load generators

| Field | Content |
| --- | --- |
| Symptom | Protocol arms were (or risked being) compared across generators in different languages: REST gateway arms via **k6** (JS), MCP arms via **Python** (`httpx` / FastMCP client). Without a same-language REST control, “protocol overhead” absorbs load-generator cost. |
| Exhibiting artifact | **Arm → generator mapping (committed):** `bench/README.md` measurement arms table; `results/metrics/table6-arm-mapping.md`; every row of `results/metrics/latency-full.csv` carries `loadgen` (`k6` \| `python`) and `protocol` (`rest` \| `mcp`). Sweep commit on CSV rows: `e43f35140259206deb6333416bc5c1b411dde917`. **Generators:** `bench/k6/latency.js` (k6); `bench/mcp-server/loadgen.py` (python). **Control arm introduced:** commit `44c20ca032b88d53d7859a26668f6bdfcd40c653` (`feat: consumable OpenAPI and isolated MCP protocol overhead`) adds `rest-python` so protocol overhead is `mcp-direct − rest-python` and loadgen artifact is `rest-python − direct`. |
| Published reach | SoftX OSP revision **Table 6** columns are REST/k6 only (`table6-arm-mapping.md`) — not a dual-loadgen protocol claim. Abstract / §4.2 **0.21–0.26 ms** policy cost is REST governed−passthrough (same loadgen), but can be read as MCP-path cost (see W6). Protocol decomposition table in `results/metrics/table6.md` (“VU=1 protocol decomposition”) correctly separates Δ loadgen vs Δ protocol using `rest-python`. Whether SoftX first submission claimed MCP vs REST latency without disclosing two generators: **first-submission body not in repo** (evidence gap). |
| Detection route | inspection of published artifacts / harness source (`loadgen` metadata in CSV; README decomposition table) |
| Corrected value | Decomposition recorded in `bench/README.md` and `table6.md`: Δ loadgen = rest-python − direct (~0.39–0.43 ms); Δ protocol = mcp-direct − rest-python (~2.6–5.4 ms); MCP Δ policy = mcp-governed − mcp-direct (~1.3–1.9 ms). Established with `44c20ca` + sweep `20260904T1240` / `e43f351`. |
| Reader-detectability | **Yes** from archive that includes `latency-full.csv` / `table6-arm-mapping.md` / `bench/README.md` (loadgen column and decomposition). **No** from SoftX Table 6 alone if the reader only sees REST columns without metadata. Confound is recoverable from published **repository/Zenodo tree**, not only from private harness knowledge. |
| Correction status | `rest-python` control and `run_metadata.loadgen` present from `44c20ca` / v1.5.0 CHANGELOG. Citable sweep includes three `rest-python` repeats. Manuscript still risks implying a single protocol story for 0.21–0.26 ms (W6); dual-loadgen confound for Table 6 REST columns is mitigated (same k6). |

## Generator → arm (observed)

| Arm | protocol | loadgen | Source |
| --- | --- | --- | --- |
| direct, kong-*, apisix-* | rest | k6 | `latency-full.csv` / `table6-arm-mapping.md` |
| rest-python | rest | python | same |
| mcp-direct, mcp-governed | mcp | python | same |
