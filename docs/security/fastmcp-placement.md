# V4 — FastMCP placement in the reference / bench deployment

Observed from `bench/docker-compose.bench.yml`, `bench/mcp-server/server.py`,
`bench/kong/kong.yml`, `bench/apisix/apisix.yaml`, and
`docs/security/gateway-trust-boundary.md`.

## Where it runs

- Service name: `mcp-server` (build context `bench/mcp-server/`).
- Process: FastMCP 2.14.7 (`requirements.txt` pin), `server.py`.
- Role: OpenAPI → MCP translation via `FastMCP.from_openapi`, then streamable
  HTTP at `/mcp`. Fetches `OPENAPI_URL` (default `http://bridge:8080/openapi`)
  once at startup; tools call the bridge over `BRIDGE_BASE`.

## Interfaces and exposure

| Interface | Binding | Published on host? |
|---|---|---|
| FastMCP HTTP `/mcp` | container `0.0.0.0:8080` | **yes** — `9090:8080` |
| FastMCP `/health` | same listener | via host `:9090/health` |
| Bridge REST | bridge `:8080` | **yes** — `8080:8080` (bench) |
| Kong proxy to FastMCP | Kong `:8000/mcp` → `http://mcp-server:8080` | **yes** — `8000:8000` |
| APISIX proxy to FastMCP | APISIX `:9080/mcp` → mcp-server | **yes** — `9080:9080` |

No vendor MCP proxy is configured. Kong OSS and APISIX only reverse-proxy the
FastMCP stream (see `results/conformance/comparison.md` caption).

## `BRIDGE_SHARED_SECRET` / `X-Gateway-Trust`

- Bench `bridge` service: `BRIDGE_SHARED_SECRET: ${BRIDGE_SHARED_SECRET:-}`
  (empty by default). Trust check optional; latency sweep path leaves it unset.
- `mcp-server` does **not** set or forward `X-Gateway-Trust`. Its httpx client
  calls the bridge with no trust header.
- Therefore, when the secret is set on the bridge, **FastMCP→bridge calls fail**
  unless the server is taught to send the header (not implemented today).
- When the secret is unset (default bench), any holder of host `:9090` or Docker
  network access to `mcp-server:8080/mcp` can invoke tools, and FastMCP can
  reach the bridge without gateway JWT.

Sidecar compose (`sidecar/docker-compose.yml`) requires `BRIDGE_SHARED_SECRET`
for the bridge; it does **not** ship a FastMCP service. FastMCP is a **bench /
evaluation** component, not part of the production sidecar reference file.

## Own enforcement?

FastMCP in this tree performs **no** JWT validation, rate limiting, or SQL
policy of its own. It maps OpenAPI operations to tools and proxies HTTP to the
bridge. AuthZ/authN for governed MCP paths are gateway plugins on `/mcp`.
SQL validation remains on the bridge (`QueryValidator`), not in FastMCP.

## Direct tool invoke possible?

**Yes.** Host port `9090` publishes FastMCP without the Kong/APISIX JWT chain.
`mcp-direct` latency arms use that path. A caller who can reach `:9090` (or
`mcp-server` on the compose network) can `tools/call` without gateway
governance. That is intentional for the protocol-overhead arm and is a
deployment footgun if left published outside a lab.

## References list

`docs/manuscript/references.md` already lists FastMCP v2.14.7 as **[22]**
(PrefectHQ/fastmcp). No addition required there. Author should confirm the
OSP submission reference numbering still cites that entry where FastMCP is named
in §3 / §4.1.

## Manuscript consequences (author edit; do not edit body here)

- State clearly that FastMCP is the OpenAPI→MCP converter **in the evaluation
  harness**, proxied by both gateways, not a production sidecar default.
- Any implication that MCP clients must pass the gateway to reach tools is
  **false** while `:9090` is published and bridge trust is unset.
- Pair with §2.2.2 / trust-boundary text: FastMCP→bridge needs the trust header
  once `BRIDGE_SHARED_SECRET` is required.
- Keep the FastMCP version citation aligned with references [22].
