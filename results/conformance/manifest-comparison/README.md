# V3 — tools/list manifest comparison

Captured: 2026-12-14T02:50:11Z. FastMCP 2.14.7.

## Canonical JSON equality

| Pair | Equal | SHA-256 of canonical tools JSON |
|---|---|---|
| fastmcp-direct (self) | — | `e794d801a420f2e98d0fa12f29e664f5e0406310dfdc216875ade844aad71e66` |
| kong (self) | — | `e794d801a420f2e98d0fa12f29e664f5e0406310dfdc216875ade844aad71e66` |
| apisix (self) | — | `e794d801a420f2e98d0fa12f29e664f5e0406310dfdc216875ade844aad71e66` |
| fastmcp-direct vs kong | **True** | same digest if true |
| kong vs apisix | **True** | same digest if true |
| fastmcp-direct vs apisix | **True** | same digest if true |

All three manifests are **byte-identical** after canonicalisation (8 tools).

Committed files: `fastmcp-direct.json`, `kong.json`, `apisix.json`.


## Verdict

Tool-manifest identity across FastMCP alone, Kong-proxied MCP, and APISIX-proxied MCP is **established**. 
It is **not** a finding of gateway-specific translation: both gateways proxy the same FastMCP streamable HTTP endpoint (`bench/docker-compose.bench.yml` `mcp-server`, ports 9090 direct / Kong 8000 / APISIX 9080).


Lead §4.1 should remain on **divergences** already recorded in `results/conformance/comparison.md` 
(unauthenticated denial message; rate-limit status/body; telemetry span keys), not on tools/list identity.


## Manuscript sentences that must come out or be demoted (author edit)

Identity of the eight-tool manifest is true but **not a comparative finding** about Kong vs APISIX plugin models; both fronts share one FastMCP. Candidates:


- Abstract: “The same unmodified configuration behind Kong Gateway 3.9 and Apache APISIX 3.13 produces identical eight-tool manifests, at 0.21 to 0.26 ms of policy execution per request.” — split: keep latency; demote/remove “identical eight-tool manifests” as a gateway-agreement result (or rephrase as FastMCP identity through two proxies).

- §1.1: “The same `allowedTables`, `readOnly` and `maxRows` declaration produces an identical tool manifest [6] behind gateways whose plugin models differ…” — overclaims gateway differentiation for tools/list.

- §3.2: “…that difference is what makes agreement between them informative rather than trivial.” — **remove or rewrite**; tools/list agreement is trivial given one FastMCP upstream.

- §4.1 lead that treats identical manifests as the primary established result — lead with denial/telemetry divergences instead; keep manifest identity as background.

- §5: “A declaration of a few parameters produces the same eight-tool manifest behind two gateways…” — same demotion.

