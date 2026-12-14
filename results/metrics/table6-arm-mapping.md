# V1 — Table 6 arm mapping (sweep `20260904T1240`)

Observed from committed files only. Numbers from `results/metrics/latency-full.csv`,
`results/metrics/table6.md`, `bench/RESULTS.md`. Sweep filter `--since 20260904T1240`.
Harness git commit on every CSV row: `e43f35140259206deb6333416bc5c1b411dde917`
(`git describe`: `v1.3.0-4-ge43f351`; tags containing the commit include `v1.4.0`, `v1.5.0`).

## Arm → Table 6 column

Manuscript Table 6 (VU=1, p50 ms) columns are **REST / k6** arms, not MCP arms.

| Table 6 column | Arm label (`latency-full.csv` `arm`) | Derivation | Protocol / loadgen | Earliest run id in sweep |
|---|---|---|---|---|
| Direct baseline | `direct` | p50 of arm | rest / k6 | `20260904T124010Z-direct-vus1-iter20000-r1` |
| Kong proxy | Δ = `kong-passthrough` − `direct` | passthrough − direct | rest / k6 | `20260904T125106Z-kong-passthrough-vus1-iter20000-r1` |
| Kong policy | Δ = `kong-governed` − `kong-passthrough` | governed − passthrough | rest / k6 | `20260904T130329Z-kong-governed-vus1-iter20000-r1` |
| APISIX proxy | Δ = `apisix-passthrough` − `direct` | passthrough − direct | rest / k6 | `20260904T131940Z-apisix-passthrough-vus1-iter20000-r1` |
| APISIX policy | Δ = `apisix-governed` − `apisix-passthrough` | governed − passthrough | rest / k6 | `20260904T133207Z-apisix-governed-vus1-iter20000-r1` |

Rows are the four operations: `list_tables`, `describe_schema`, `get_rows`, `run_query`.

VU=1 p50 values in Table 6 match `results/metrics/table6.md` / `latency-full.csv`
(median across 3 repeats × 20 000 iterations).

## Arms measured in the same sweep but **not** Table 6 columns

| Arm | Present in `latency-full.csv` | Repeats (CSV `run_ids`) | Role |
|---|---|---|---|
| `rest-python` | yes (VU=1 only) | 3 | httpx control for loadgen artifact |
| `mcp-direct` | yes (VU=1 only) | 3 | FastMCP path, no gateway |
| `mcp-governed` | yes (VU=1 only) | **3** complete run files | FastMCP behind Kong `/mcp` |

`bench/RESULTS.md` incorrectly reports `mcp-governed=1` of 3 and lists only
`20260904T145807Z-…-r3` in one provenance line. Committed run files and
`latency-full.csv` list all three (`…-r1`, `…-r2`, `…-r3`). Prefer the CSV /
run files over that RESULTS note.

### mcp-direct / mcp-governed VU=1 p50 (ms) and deltas

From `latency-full.csv` (established):

| operation | direct (k6) | rest-python | mcp-direct | mcp-governed | Δ loadgen | Δ protocol | MCP Δ policy |
|---|---|---|---|---|---|---|---|
| list_tables | 0.49 | 0.91 | 3.56 | 5.20 | 0.42 | 2.65 | 1.64 |
| describe_schema | 1.22 | 1.62 | 4.22 | 5.67 | 0.40 | 2.60 | 1.45 |
| get_rows | 0.42 | 0.81 | 4.22 | 5.52 | 0.39 | 3.41 | 1.31 |
| run_query | 1.06 | 1.48 | 6.87 | 8.76 | 0.43 | 5.39 | 1.89 |

Δ loadgen = rest-python − direct; Δ protocol = mcp-direct − rest-python;
MCP Δ policy = mcp-governed − mcp-direct. These are **not** the Table 6
Kong/APISIX policy deltas (0.21–0.26 ms).

## Was FastMCP in the measured path for Table 6?

**No.** Table 6 columns are `protocol=rest`, `loadgen=k6`, `path=rest-k6`.
FastMCP was **present in the harness** for the same sweep commit and used for
the separate MCP arms (`path=mcp-fastmcp`, `loadgen=python`).

Pin at `e43f351:bench/mcp-server/requirements.txt`: `fastmcp==2.14.7`.
`table6.md` Host block states the same pin. Live bench container (2026-12-14)
reports FastMCP `2.14.7` (`pip show`), consistent with the pin.

## `X-Gateway-Trust` / `BRIDGE_SHARED_SECRET` in the measured tree?

**Absent from the sweep commit tree.** `git grep` on `e43f351` for
`BRIDGE_SHARED_SECRET` and `X-Gateway-Trust` returns no matches.
`e43f351:sidecar/docker-compose.yml` publishes `8080:8080` with no shared-secret
env. Trust-boundary code landed later (`d127df7` / PR #43), after this sweep.

§4.2 statement that latency figures were measured **without** the shared-secret
check: **confirmed** for this sweep.

## Consequence for abstract / §4.2

1. Abstract / §4.2 policy costs (0.21–0.26 ms) are **REST governed − passthrough**
   on Kong/APISIX, not MCP Δ policy (~1.3–1.9 ms at VU=1).
2. Saying the measurement path included FastMCP for Table 6 is **false**;
   FastMCP was an adjacent arm in the same sweep.
3. §4.2 “without that check” (shared secret) is **established** for
   `20260904T1240` / commit `e43f351`.
4. Do not cite `bench/RESULTS.md`’s “mcp-governed has 1 of 3” without
   correcting it against the three committed run files / CSV.

## Manuscript sentences that must come out or be rewritten (author edit)

Do **not** edit the manuscript body in this task. Candidates:

- Any sentence that attributes Table 6 / abstract policy milliseconds to an MCP
  or FastMCP path.
- Any sentence that implies the `20260904T1240` latency path already enforced
  `X-Gateway-Trust` / `BRIDGE_SHARED_SECRET`.
- Any sentence that treats mcp-governed as unreplicated (1 repeat) without
  checking `latency-full.csv`.
