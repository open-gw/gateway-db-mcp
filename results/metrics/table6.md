# Table 6 source

Regenerated from `results/metrics/latency-full.csv`. Do not retype.

## Host (once)

- CPU: Apple M3 Pro (12 cores)
- Memory: 18 GB
- Container runtime: Docker, VM 8 vCPU / 7.75 GB
- OS: Darwin 25.5.0 arm64
- Co-location: load generator, gateway, bridge, database, and identity provider share this host.
- Engine for every row: mysql (this sweep did not measure PostgreSQL or MariaDB latency).
- Deployment: sidecar. Gateway pins from the sweep commit `e43f35140259206deb6333416bc5c1b411dde917`: Kong `kong:3.9`, APISIX `apache/apisix:3.13.0-debian`.
- FastMCP pin from that commit's requirements.txt: `2.14.7`.
- REST rows use k6 except `rest-python` (httpx). MCP rows use FastMCP.

## Proxy hop (p50 passthrough − direct)

- kong p50 Δ proxy at VU=1: 0.15 ms (run_query VU=1) to 0.18 ms (describe_schema VU=1)
- kong p50 Δ proxy across all recorded VU: 0.15 ms (run_query VU=1) to 2.74 ms (describe_schema VU=50)
- apisix p50 Δ proxy at VU=1: 0.16 ms (get_rows VU=1) to 0.22 ms (describe_schema VU=1)
- apisix p50 Δ proxy across all recorded VU: 0.16 ms (get_rows VU=1) to 1.58 ms (describe_schema VU=50)

A single 0.15–0.18 ms proxy hop does not fit both gateways. At VU=1 the Kong span is about that interval; the APISIX span is wider (describe_schema is the high end). Across VU levels both spans are larger. Cite the per-gateway lines above, not one combined interval.

### VU=1 p50 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 0.49 [0.48–0.50] | 0.65 [0.65–0.66] | 0.89 [0.89–0.90] | 0.16 | 0.67 [0.67–0.67] | 0.93 [0.88–0.93] | 0.18 |
| describe_schema | 1.22 [1.21–1.22] | 1.39 [1.38–1.40] | 1.65 [1.65–1.65] | 0.18 | 1.43 [1.43–1.43] | 1.69 [1.63–1.72] | 0.22 |
| get_rows | 0.42 [0.41–0.43] | 0.57 [0.57–0.57] | 0.80 [0.79–0.80] | 0.16 | 0.58 [0.58–0.58] | 0.79 [0.76–0.80] | 0.16 |
| run_query | 1.06 [1.05–1.06] | 1.21 [1.20–1.21] | 1.45 [1.44–1.46] | 0.15 | 1.23 [1.22–1.23] | 1.49 [1.46–1.51] | 0.17 |

### VU=1 p95 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 0.66 [0.65–0.68] | 0.97 [0.95–0.97] | 1.61 [1.60–1.61] | 0.31 | 1.17 [1.15–1.19] | 1.83 [1.74–1.94] | 0.51 |
| describe_schema | 1.48 [1.46–1.48] | 1.86 [1.81–1.87] | 2.59 [2.56–2.60] | 0.38 | 2.14 [2.13–2.16] | 2.85 [2.73–3.03] | 0.66 |
| get_rows | 0.53 [0.52–0.54] | 0.80 [0.79–0.80] | 1.40 [1.39–1.40] | 0.27 | 0.89 [0.87–0.90] | 1.43 [1.36–1.56] | 0.36 |
| run_query | 1.26 [1.25–1.26] | 1.59 [1.56–1.60] | 2.24 [2.21–2.26] | 0.33 | 1.77 [1.75–1.79] | 2.43 [2.42–2.60] | 0.51 |

### VU=1 p99 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 1.04 [0.99–1.05] | 1.60 [1.60–1.60] | 2.87 [2.86–2.95] | 0.56 | 2.18 [2.15–2.20] | 3.89 [3.81–4.19] | 1.14 |
| describe_schema | 2.04 [2.01–2.06] | 2.81 [2.79–2.95] | 4.36 [4.11–4.39] | 0.78 | 3.55 [3.52–3.60] | 5.15 [4.67–5.71] | 1.52 |
| get_rows | 0.76 [0.74–0.76] | 1.38 [1.33–1.41] | 2.56 [2.53–2.72] | 0.63 | 1.63 [1.60–1.65] | 2.86 [2.64–3.13] | 0.87 |
| run_query | 1.83 [1.79–1.84] | 2.56 [2.54–2.67] | 3.95 [3.71–4.10] | 0.73 | 3.32 [2.99–3.33] | 4.91 [4.65–4.99] | 1.49 |

### VU=1 protocol decomposition p50 (ms)

| operation | direct (k6) | rest-python | mcp-direct | Δ loadgen | Δ protocol |
|---|---|---|---|---|---|
| list_tables | 0.49 [0.48–0.50] | 0.91 [0.90–0.91] | 3.56 [3.53–3.59] | 0.42 | 2.65 |
| describe_schema | 1.22 [1.21–1.22] | 1.62 [1.62–1.62] | 4.22 [4.20–4.25] | 0.40 | 2.60 |
| get_rows | 0.42 [0.41–0.43] | 0.81 [0.81–0.82] | 4.22 [4.21–4.23] | 0.39 | 3.41 |
| run_query | 1.06 [1.05–1.06] | 1.48 [1.48–1.49] | 6.87 [6.86–6.92] | 0.43 | 5.39 |

### VU=10 p50 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 0.80 [0.80–0.80] | 1.18 [1.16–1.20] | 2.70 [2.60–2.86] | 0.37 | 1.10 [1.08–1.12] | 1.56 [1.53–1.60] | 0.30 |
| describe_schema | 1.64 [1.64–1.64] | 2.12 [2.11–2.19] | 3.85 [3.74–4.04] | 0.48 | 2.02 [1.99–2.03] | 2.53 [2.51–2.62] | 0.38 |
| get_rows | 0.71 [0.70–0.71] | 1.10 [1.08–1.12] | 2.61 [2.51–2.76] | 0.39 | 1.02 [1.00–1.02] | 1.47 [1.43–1.51] | 0.31 |
| run_query | 1.42 [1.41–1.42] | 1.84 [1.83–1.87] | 3.42 [3.34–3.60] | 0.43 | 1.77 [1.74–1.77] | 2.24 [2.21–2.32] | 0.35 |

### VU=10 p95 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 1.64 [1.62–1.67] | 2.44 [2.34–2.47] | 6.23 [6.15–7.21] | 0.80 | 2.44 [2.37–2.45] | 3.27 [3.14–3.66] | 0.80 |
| describe_schema | 2.77 [2.77–2.82] | 3.86 [3.69–3.89] | 7.86 [7.76–8.92] | 1.09 | 3.93 [3.75–3.99] | 4.88 [4.74–5.43] | 1.16 |
| get_rows | 1.61 [1.61–1.64] | 2.36 [2.32–2.39] | 6.10 [5.99–6.88] | 0.75 | 2.34 [2.25–2.36] | 3.21 [3.09–3.49] | 0.73 |
| run_query | 2.52 [2.49–2.56] | 3.44 [3.28–3.47] | 7.38 [7.26–8.32] | 0.92 | 3.48 [3.31–3.52] | 4.34 [4.21–4.88] | 0.96 |

### VU=10 p99 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 2.42 [2.35–2.58] | 3.75 [3.34–4.01] | 10.30 [9.88–12.10] | 1.33 | 4.83 [4.04–4.90] | 6.76 [5.54–7.06] | 2.41 |
| describe_schema | 3.83 [3.80–3.96] | 5.71 [5.12–6.45] | 12.63 [12.41–14.87] | 1.88 | 8.33 [6.29–8.36] | 9.49 [7.66–9.88] | 4.50 |
| get_rows | 2.37 [2.35–2.51] | 3.67 [3.42–3.86] | 9.89 [9.49–11.81] | 1.29 | 4.61 [3.81–4.92] | 6.14 [5.22–6.59] | 2.24 |
| run_query | 3.48 [3.46–3.67] | 5.13 [4.81–5.31] | 11.75 [11.61–13.51] | 1.65 | 7.22 [5.33–7.68] | 8.63 [6.41–9.24] | 3.74 |

### VU=50 p50 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 4.78 [4.64–4.84] | 7.12 [6.84–7.85] | 14.68 [13.54–14.73] | 2.33 | 6.18 [5.83–6.31] | 7.97 [7.93–8.17] | 1.39 |
| describe_schema | 5.88 [5.72–5.94] | 8.62 [8.24–9.41] | 17.42 [16.50–17.51] | 2.74 | 7.46 [7.05–7.64] | 9.64 [9.58–9.84] | 1.58 |
| get_rows | 4.68 [4.53–4.70] | 7.00 [6.71–7.68] | 14.47 [13.31–14.58] | 2.32 | 6.03 [5.67–6.12] | 7.81 [7.73–8.02] | 1.35 |
| run_query | 5.48 [5.32–5.53] | 7.92 [7.64–8.67] | 15.87 [14.79–15.94] | 2.44 | 6.93 [6.56–7.04] | 8.87 [8.81–9.05] | 1.45 |

### VU=50 p95 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 9.31 [8.18–9.76] | 16.65 [13.25–23.35] | 48.73 [41.04–57.05] | 7.34 | 11.79 [11.52–12.01] | 18.12 [17.89–19.02] | 2.48 |
| describe_schema | 11.01 [9.56–11.44] | 19.82 [15.66–28.23] | 52.68 [46.37–62.69] | 8.81 | 14.08 [13.43–14.36] | 20.57 [20.52–22.09] | 3.06 |
| get_rows | 9.09 [8.07–9.42] | 16.21 [12.92–22.33] | 48.00 [41.54–55.78] | 7.12 | 11.64 [11.17–11.66] | 17.53 [17.42–18.44] | 2.54 |
| run_query | 10.18 [9.10–10.75] | 17.98 [14.39–24.95] | 49.46 [42.94–59.27] | 7.80 | 12.89 [12.48–13.20] | 19.47 [19.01–20.32] | 2.71 |

### VU=50 p99 (ms)

| operation | direct | kong-passthrough | kong-governed | kong Δ proxy | apisix-passthrough | apisix-governed | apisix Δ proxy |
|---|---|---|---|---|---|---|---|
| list_tables | 14.50 [11.02–18.24] | 31.87 [19.59–64.57] | 87.76 [74.15–121.39] | 17.37 | 18.19 [17.80–19.54] | 30.68 [30.03–33.52] | 3.69 |
| describe_schema | 16.92 [12.92–20.60] | 36.84 [23.03–84.26] | 89.40 [80.31–130.48] | 19.93 | 20.81 [20.27–22.78] | 36.20 [30.94–36.28] | 3.89 |
| get_rows | 13.72 [10.92–17.43] | 30.46 [19.22–67.94] | 86.06 [80.37–124.55] | 16.74 | 16.82 [16.71–17.72] | 30.20 [28.22–32.31] | 3.11 |
| run_query | 15.47 [12.15–19.13] | 33.85 [21.50–72.84] | 85.66 [78.91–122.79] | 18.38 | 18.87 [18.61–19.60] | 32.61 [30.53–34.21] | 3.40 |

