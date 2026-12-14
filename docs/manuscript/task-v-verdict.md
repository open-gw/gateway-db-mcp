# Task V — summary verdict (establish / refute / not determinable)

Author manuscript edits only; this task does not modify manuscript body,
QueryValidator, corpus, or harness (except throwaway MySQL for V2).

| ID | Claim / question | Verdict | Artifact |
|---|---|---|---|
| V1 | Table 6 columns map to REST arms in sweep `20260904T1240` / `e43f351` | **Established** | `results/metrics/table6-arm-mapping.md` |
| V1 | FastMCP on Table 6 measured path | **Refuted** (adjacent MCP arms only; pin 2.14.7 present) | same |
| V1 | mcp-direct / mcp-governed data exist | **Established** (3+3 runs; MCP Δ policy ≫ REST policy) | same |
| V1 | §4.2 latency without `X-Gateway-Trust` | **Established** (secret absent at `e43f351`) | same |
| V2 | Residual `LOAD_FILE` contained by `secure_file_priv` only | **Refuted** as sole control | `results/security/load-file-containment.md` |
| V2 | Missing FILE sufficient when priv emptied | **Established** | same |
| V2 | Reference uses both FILE revoke + `secure_file_priv` | **Established** | same |
| V3 | tools/list identical: FastMCP / Kong / APISIX | **Established** | `results/conformance/manifest-comparison/` |
| V3 | Manifest identity is a gateway-differentiation finding | **Refuted** (one FastMCP upstream) | same |
| V4 | FastMCP placement, `:9090` exposure, no own JWT/SQL | **Established** | `docs/security/fastmcp-placement.md` |
| V4 | Direct tool invoke possible bypassing gateway | **Established** | same |
| V4 | FastMCP in references list | **Established** (`references.md` [22]) | same |
| V5 | Host/CPU/mem/OS/images/samples from run records | **Established** | `results/metrics/host-and-versions.md` |
| V5 | Kernel build / innodb_page_size in run JSON | **Not determinable** (unrecorded) | same |
| V6 | FreePeak rate limit = max_rows/query_timeout | **Refuted** | `docs/related-work/v6-table5-findings.md` |
| V6 | dbread rate limit “not established” | **Refuted** (`rate_limit_per_min` documented) | same |
| V6 | CentralMind compared in Table 5 | **Refuted** (no column); matrix omit recorded | `sources.yaml` |
| V6 | “Three closer analogues [20,21]” | **Refuted** (count/cite mismatch) | findings |
| V6 | `x-mcp-tool` is an Apigee X convention | **Not established** | findings |

## Consolidated manuscript sentence cuts (author)

### From V1
- Sentences attributing Table 6 / abstract policy ms to MCP or FastMCP.
- Sentences implying `20260904T1240` already enforced `BRIDGE_SHARED_SECRET`.
- Sentences treating mcp-governed as 1-of-3 without CSV correction.

### From V2
- Table 3 / prose: residual “Returns NULL under … `secure_file_priv`” alone.
- “an operator who relaxes `secure_file_priv` loses it” for the read-only user without FILE.
- Abstract/conclusions residual containment naming only `secure_file_priv`.

### From V3
- Abstract “identical eight-tool manifests” as gateway agreement result.
- §1.1 identical tool manifest behind differing plugin models (as contribution).
- §3.2 “informative rather than trivial.”
- §4.1 leading on manifest identity (lead with divergences).
- §5 “same eight-tool manifest behind two gateways” as primary result.

### From V4
- Any implication that MCP clients must traverse the gateway while `:9090` is published and bridge trust unset.
- Clarify FastMCP is harness converter, not sidecar default.

### From V5
- Do not invent hardware, page size, or non-MySQL latency; cite host-and-versions / table6 Host.

### From V6
- FreePeak Rate limiting cell `max_rows and query_timeout`.
- dbread Rate limiting `Not established`.
- §1.2 CentralMind + “three closer analogues [20,21]” as written.
- §2.1 “which are an Apigee X convention.”
- Claim that printed Table 5 is generated from `sources.yaml` alone while PostgREST/CentralMind/FreePeak cells disagree.

## PR index

| Vx | Branch | PR |
|---|---|---|
| V1 | `v1-table6-arms` | https://github.com/open-gw/gateway-db-mcp/pull/61 |
| V2 | `v2-load-file-containment` | https://github.com/open-gw/gateway-db-mcp/pull/62 |
| V3 | `v3-manifest-comparison` | https://github.com/open-gw/gateway-db-mcp/pull/63 |
| V4 | `v4-fastmcp-placement` | https://github.com/open-gw/gateway-db-mcp/pull/64 |
| V5 | `v5-measurement-environment` | https://github.com/open-gw/gateway-db-mcp/pull/65 |
| V6 | `v6-table5-sourcing` | https://github.com/open-gw/gateway-db-mcp/pull/66 |
