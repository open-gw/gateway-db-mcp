#!/usr/bin/env bash
# gateway-conformance.sh — MCP client captures through Kong and APISIX.
#
# FastMCP 2.14.7 ingests the bridge OpenAPI document and exposes MCP tools.
# Kong and APISIX only proxy that stream. Neither translates OpenAPI to MCP.
#
# Writes ../results/conformance/{kong,apisix}/ and comparison.md.
# Does not write bench/results/runs and does not recreate mysql-a.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(cd .. && pwd)"
OUT="$ROOT/results/conformance"
mkdir -p "$OUT"

export DOCKER_HOST="${DOCKER_HOST:-unix:///Users/rinudhanaraj/.docker/run/docker.sock}"
export JAVA_HOME="${JAVA_HOME:-/opt/homebrew/Cellar/openjdk/25.0.2/libexec/openjdk.jdk/Contents/Home}"
export PATH="$JAVA_HOME/bin:$PATH"
COMPOSE=(docker compose -f docker-compose.bench.yml)

write_failure() {
  local reason="$1"
  cat > "$OUT/comparison.md" <<EOF
# MCP conformance comparison

FastMCP 2.14.7 ingests the generated OpenAPI specification and exposes the operations as MCP tools. No vendor MCP proxy is exercised. Kong's MCP proxy requires its commercial AI Gateway tier and is not used. APISIX has no OpenAPI-to-MCP translation. The gateway only proxies the MCP stream to that FastMCP server.

## Incomplete

- run: ${reason}

No client responses, denial bodies, or spans were invented.
EOF
  printf '%s\n' "$reason" > "$OUT/INCOMPLETE.txt"
  echo "Recorded failure: $reason" >&2
}

if ! docker info >/dev/null 2>&1; then
  write_failure "Docker daemon was not reachable at ${DOCKER_HOST}."
  exit 1
fi

echo "Starting the published bench stack. Existing mysql-a is not recreated." >&2
"${COMPOSE[@]}" up -d --no-recreate mysql-a bridge keycloak otel-collector jaeger mcp-server kong apisix

# t5/t5b inject BRIDGE_SHARED_SECRET. The published bench does not. Recreate
# only the bridge when that variable is set. Leave mysql-a alone.
if "${COMPOSE[@]}" ps --status running --services | grep -qx bridge; then
  secret="$("${COMPOSE[@]}" exec -T bridge printenv BRIDGE_SHARED_SECRET 2>/dev/null || true)"
  if [[ -n "${secret}" ]]; then
    echo "Bridge has BRIDGE_SHARED_SECRET. Recreating bridge from this compose file. mysql-a is untouched." >&2
    "${COMPOSE[@]}" up -d --force-recreate --no-deps bridge
  fi
fi

# Declarative Kong reads kong.yml at process start. Restart picks up the
# conformance route without recreating mysql-a. APISIX watches its file;
# restart makes the new /mcp route load from a known state.
echo "Restarting kong and apisix so they load the MCP proxy routes." >&2
"${COMPOSE[@]}" restart kong apisix

wait_http() {
  local url="$1"
  local deadline=$((SECONDS + 180))
  until curl -fsS "$url" >/dev/null 2>&1; do
    if (( SECONDS >= deadline )); then
      return 1
    fi
    sleep 2
  done
}

echo "Waiting for bridge, Keycloak, FastMCP, and Jaeger." >&2
wait_http "http://localhost:8080/health" || { write_failure "bridge :8080/health did not become ready"; exit 1; }
wait_http "http://localhost:9090/health" || { write_failure "FastMCP :9090/health did not become ready"; exit 1; }
wait_http "http://localhost:8081/realms/mcp" || { write_failure "Keycloak :8081/realms/mcp did not become ready"; exit 1; }
wait_http "http://localhost:8001/status" || { write_failure "Kong admin :8001/status did not become ready"; exit 1; }
wait_http "http://localhost:16686/api/services" || { write_failure "Jaeger :16686/api/services did not become ready"; exit 1; }

apisix_deadline=$((SECONDS + 90))
while true; do
  apisix_code="$(curl -s --max-time 5 -o /dev/null -w '%{http_code}' http://localhost:9080/mcp || true)"
  if [[ "$apisix_code" != "000" ]]; then
    break
  fi
  if (( SECONDS >= apisix_deadline )); then
    write_failure "APISIX :9080 did not accept a connection (last code ${apisix_code})."
    exit 1
  fi
  sleep 2
done

{
  echo "=== kong version ==="
  "${COMPOSE[@]}" exec -T kong kong version 2>&1 || true
  echo "=== kong image ==="
  docker inspect -f '{{.Config.Image}} {{.Image}}' "$("${COMPOSE[@]}" ps -q kong)" 2>&1 || true
  echo "=== apisix version ==="
  "${COMPOSE[@]}" exec -T apisix apisix version 2>&1 || true
  echo "=== apisix image ==="
  docker inspect -f '{{.Config.Image}} {{.Image}}' "$("${COMPOSE[@]}" ps -q apisix)" 2>&1 || true
} | tee "$OUT/host-versions.txt"

echo "Running the MCP client inside the FastMCP image." >&2
"${COMPOSE[@]}" run --rm --no-deps \
  --user "$(id -u):$(id -g)" \
  --entrypoint python \
  -e PYTHONUNBUFFERED=1 \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -e HOME=/tmp \
  -e KEYCLOAK_URL=http://keycloak:8080 \
  -e JAEGER_URL=http://jaeger:16686 \
  -e KONG_MCP_URL=http://kong:8000/mcp \
  -e KONG_RL_URL=http://kong:8000/conformance-rl \
  -e APISIX_MCP_URL=http://apisix:9080/mcp \
  -e APISIX_RL_URL=http://apisix:9080/conformance-rl \
  -e OUT_DIR=/results/conformance \
  -v "$OUT:/results/conformance" \
  -v "$(pwd)/mcp-server/gateway_conformance.py:/app/gateway_conformance.py:ro" \
  mcp-server /app/gateway_conformance.py --out /results/conformance

echo "Wrote $OUT" >&2
