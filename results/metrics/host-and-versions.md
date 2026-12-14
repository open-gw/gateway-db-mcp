# V5 — Measurement environment from run records

Sources: `bench/results/runs/20260904T124010Z-direct-vus1-iter20000-r1.json`
(`run_metadata`), `results/metrics/latency-full.csv`, `bench/RESULTS.md`,
`results/metrics/table6.md`. Sweep `--since 20260904T1240`, git
`e43f35140259206deb6333416bc5c1b411dde917`.

## Host (from `run_metadata.host`)

| Field | Value |
|---|---|
| CPU model | Apple M3 Pro |
| CPU cores | 12 |
| Memory | 18 GB |
| OS / arch | Darwin 25.5.0 arm64 |
| Docker VM vCPUs | 8 |
| Docker VM memory | 7.75 GB |
| Container runtime | docker (`latency-full.csv` `container_runtime`) |
| Co-location | load generator, gateway, bridge, database, IdP on one host (`co_located=true`) |

Kernel build string beyond `Darwin 25.5.0 arm64`: **unrecorded** in run JSON.

## Container / image versions (from `run_metadata.images` + CSV)

| Component | Pin / digest |
|---|---|
| Kong | `kong:3.9` / `kong@sha256:2a8cf3b110cdaba1cb00adc665b8635ed1fc75c907f7a4298613c68e4976de0a` |
| APISIX | `apache/apisix:3.13.0-debian` / `apache/apisix@sha256:c5c7a55ebb5c07abc210dbb963a37f41030e12c91d23bacedbaa168fec633bd7` |
| MySQL | `mysql@sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b` (compose pin `mysql:8.0`) |
| Keycloak | `quay.io/keycloak/keycloak@sha256:09a381c715ab0b111835b70f2905955274843a219c6f27efb348e4d9f4086858` |
| bridge | `gatewaydb-mcp-bench-bridge@sha256:40ad8a48620f66a5199ef7d070969a2312feb9de16399cc35d1f6e84873c089a` |
| mcp_server | `gatewaydb-mcp-bench-mcp-server@sha256:4aa0b44073e5651555815d9fe0a9074dc3f70801a7c8c86e5833bddf034dddde` |
| FastMCP (requirements at sweep commit) | `2.14.7` |

Exact Keycloak / Jaeger / OTel collector version tags beyond digests above:
Keycloak digest recorded; Jaeger/OTel **not** in that run’s `images` map
(**unrecorded** in the cited run JSON).

## Database workload (committed init, not run JSON)

From `bench/db/init-mysql-a.sql` / live count on that schema (also
`SECURITY_ALLOWED_TABLES=orders,products,customers`, `SECURITY_MAX_ROWS=500`
in compose):

| Table | Row count |
|---|---|
| customers | 40 |
| products | 25 |
| orders | 2000 |
| internal_audit | 1 (not on allowlist) |

`innodb_page_size`: **unrecorded** in run JSON / CSV. (Not cited as a sweep
figure.)

Engine for every latency CSV row: **mysql** only. PostgreSQL / MariaDB latency:
**not measured** in this sweep.

## Sample counts

From `latency-full.csv` for the Table 6 REST arms:

| Field | Value |
|---|---|
| iterations per repeat | 20 000 |
| repeats | 3 (per arm × VU × …) |
| `sample_count_per_repeat` | 20 000 |
| `sample_count_total` | 60 000 |
| `suspect_repeats` | 0 on cited rows |

MCP arms: `mcp-direct` 3×20 000; `mcp-governed` 3×20 000 in CSV (see V1 on
RESULTS.md undercount).

## p50 / p95 / p99

Full matrices: `results/metrics/table6.md` and `latency-full.csv`.
Manuscript Table 6 publishes **VU=1 p50** proxy/policy deltas only.

Illustrative VU=1 p50 Direct baselines (ms, median [min–max]): list_tables
0.49 [0.48–0.50]; describe_schema 1.22 [1.21–1.22]; get_rows 0.42 [0.41–0.43];
run_query 1.06 [1.05–1.06].

p95/p99 for all arms and VU ∈ {1,10,50} are in those files; not repeated here
in full.

## Unrecorded (say so)

- Host kernel build / patch level beyond Darwin version string
- InnoDB page size in the run artifact
- Table row counts inside run JSON (only recoverable from committed SQL /
  live DB)
- Non-MySQL engine latency
- Jaeger / otel-collector digests in the cited run’s `images` object
- Whether `BRIDGE_SHARED_SECRET` was set (absent from sweep commit; see V1)

## Manuscript consequences

§4.2 / methods should cite this host block (or `table6.md` Host section) rather
than inventing hardware. Do not claim multi-engine latency. Author may add
page size only if re-measured into an artifact.
