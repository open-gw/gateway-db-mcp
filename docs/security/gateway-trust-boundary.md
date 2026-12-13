# Gateway-to-bridge trust boundary

The bridge does not implement gateway policy. Authentication, rate limiting, and audit export stay on the gateway. That delegation holds only when a caller cannot reach the bridge except through the gateway.

## What the reference compose does today

`sidecar/docker-compose.yml` publishes `8080:8080`. `bench/docker-compose.bench.yml` does the same for the direct latency arm. Nothing in those files binds the listener to a private interface, requires a client certificate, or checks a caller identity. A process that can open `localhost:8080` — on the host, because the port is published, or on the Docker network — talks to the bridge with no gateway in front of it. That skips Layer 2, the rate limit, and the audit export.

The Docker network is not a boundary. The published port is the opposite of one.

## The boundary the bridge enforces

Set `BRIDGE_SHARED_SECRET`. The sidecar then refuses every request, including `GET /health`, that does not carry the same value in `X-Gateway-Trust`.

The header is not the caller's OAuth bearer token. The gateway validates that token and then adds `X-Gateway-Trust` on the upstream request. A client who presents a stolen access token directly to the bridge still fails this check.

The comparison hashes both values with SHA-256 before `MessageDigest.isEqual`. The refusal body is the same when the header is missing and when it is wrong:

```json
{"error":{"code":"UNAUTHORIZED","message":"Gateway trust secret is required"}}
```

`GatewayTrustBoundaryTest` is that check.

When `BRIDGE_SHARED_SECRET` is unset, the listener accepts any caller and logs a warning. The bench compose leaves it empty unless the `direct-trust` arm sets it for that arm's runs, so the published latency sweep is still the unauthenticated direct path. Those figures do not include this check.

## What an adopter must do

1. Set `BRIDGE_SHARED_SECRET` to a value the gateway holds and the client does not.
2. Configure the gateway to inject `X-Gateway-Trust` on every upstream request to the bridge. On Kong and APISIX that is a request transformer. Do not forward the header from the client.
3. Do not publish port 8080 on a reachable interface. The secret is what holds outside Docker Compose; an unpublished port is additional, and it does not replace the secret.
4. Point container health checks at `GET /health` with the same header. The image health check sends it when the variable is set.

`sidecar/docker-compose.yml` refuses to start until `BRIDGE_SHARED_SECRET` is set. The bench compose does not, because the direct arm is the measurement baseline.

## Latency

The v1.4.0 sweep (`--since 20260904T1240`) was not re-run. `results/metrics/latency-full.csv` is still that unauthenticated path. The bench compose still leaves `BRIDGE_SHARED_SECRET` empty by default. The `direct-trust` arm sets the secret, sends `X-Gateway-Trust`, and writes its runs under `bench/results/trust-boundary/` so they are not part of that sweep. The paired result (trust-secret minus unauthenticated direct, same four operations, VU=1) is `results/metrics/trust-boundary-latency.csv`.
