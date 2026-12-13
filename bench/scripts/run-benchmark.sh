#!/usr/bin/env bash
# run-benchmark.sh — immutable, self-describing k6 runs.
#
# Refuses to measure when preconditions fail (broken telemetry, wrong routes,
# extra containers, dirty tree). Archives every attempt; marks aborted runs.
set -euo pipefail
cd "$(dirname "$0")/.."
COMPOSE=(docker compose -f docker-compose.bench.yml)
mkdir -p results/runs
: > results/spans.jsonl 2>/dev/null || true

TARGET=""
VUS=""
ITERATIONS=""
NOTE=""
FORCE=0
SWEEP=0
ALLOW_EXTRA=0
REPEATS=3
NO_SPAN_FILE=0
RESET_TELEMETRY=0
RESET_TELEMETRY_ONCE=0
GATEWAY_FILTER="both"
RESULTS_SUBDIR="runs"
# Lab-only value for direct-trust. Runs record gateway_trust=required, not this value.
DIRECT_TRUST_SECRET="bench-gateway-trust"

LATENCY_SERVICES=(mysql-a bridge keycloak kong apisix otel-collector jaeger mcp-server)
EXTRA_SERVICES=(mysql-b bridge-b postgres bridge-pg mariadb bridge-mariadb)

usage() {
  cat <<'EOF'
Usage:
  ./scripts/run-benchmark.sh --target TARGET --vus N --iterations N
      [--gateway kong|apisix|both] [--note TEXT] [--force] [--allow-extra-containers]
      [--repeats N] [--no-span-file] [--reset-telemetry | --reset-telemetry-once]
      [--results-subdir NAME]
  ./scripts/run-benchmark.sh --sweep --iterations N
      [--gateway kong|apisix|both] [--note TEXT] [--force] [--allow-extra-containers]
      [--repeats N] [--no-span-file] [--reset-telemetry | --reset-telemetry-once]

Targets (canonical):
  direct
  direct-trust   (bridge BRIDGE_SHARED_SECRET set; k6 sends X-Gateway-Trust)
  kong-passthrough, kong-governed
  apisix-passthrough, apisix-governed
  rest-python
  mcp-direct, mcp-governed

Deprecated aliases (normalized before run):
  passthrough → kong-passthrough
  gateway     → kong-governed

--gateway filters which arms a --sweep includes (default: both):
  both   — all five REST targets (direct + kong-* + apisix-*)
  kong   — direct, kong-passthrough, kong-governed
  apisix — direct, apisix-passthrough, apisix-governed
MCP / rest-python / direct-trust targets are not part of --sweep; run them with --target explicitly.
direct-trust recreates the bridge with a lab secret and is not the published direct arm.
--results-subdir defaults to runs (bench/results/runs). Use trust-boundary for the
paired trust measurement so those run ids stay out of --since 20260904T1240.
Single --target runs ignore --gateway (except known-target validation).

A full sweep (--gateway both, VU 1/10/50, --repeats 3) is 45 runs, roughly 90 minutes.
With --sweep, optional --vus N restricts the sweep to that single VU level
(e.g. --sweep --vus 1 for a short five-target smoke).

Telemetry reset (governed targets only; diagnostic — not for citable runs):
  (default)                 no per-run reset
  --reset-telemetry         full reset before every governed run/repeat
  --reset-telemetry-once    full reset once before the first run (sweep or repeats)
EOF
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --vus) VUS="${2:-}"; shift 2 ;;
    --iterations) ITERATIONS="${2:-}"; shift 2 ;;
    --note) NOTE="${2:-}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    --sweep) SWEEP=1; shift ;;
    --allow-extra-containers) ALLOW_EXTRA=1; shift ;;
    --repeats) REPEATS="${2:-}"; shift 2 ;;
    --no-span-file) NO_SPAN_FILE=1; shift ;;
    --reset-telemetry) RESET_TELEMETRY=1; shift ;;
    --reset-telemetry-once) RESET_TELEMETRY_ONCE=1; shift ;;
    --gateway) GATEWAY_FILTER="${2:-}"; shift 2 ;;
    --results-subdir) RESULTS_SUBDIR="${2:-}"; shift 2 ;;
    -h|--help) usage ;;
    *) echo "Unknown arg: $1" >&2; usage ;;
  esac
done

if [[ "$SWEEP" -eq 1 ]]; then
  [[ -n "$ITERATIONS" ]] || { echo "--sweep requires --iterations" >&2; exit 2; }
elif [[ -z "$TARGET" || -z "$VUS" || -z "$ITERATIONS" ]]; then
  usage
fi

if ! [[ "$REPEATS" =~ ^[1-9][0-9]*$ ]]; then
  echo "REFUSE: --repeats must be a positive integer (got '$REPEATS')" >&2
  exit 2
fi

if [[ "$RESET_TELEMETRY" -eq 1 && "$RESET_TELEMETRY_ONCE" -eq 1 ]]; then
  echo "REFUSE: use only one of --reset-telemetry / --reset-telemetry-once" >&2
  exit 2
fi

# Session-level mode recorded on every run_metadata.telemetry_reset.
if [[ "$RESET_TELEMETRY" -eq 1 ]]; then
  TELEMETRY_RESET_MODE=per_run
elif [[ "$RESET_TELEMETRY_ONCE" -eq 1 ]]; then
  TELEMETRY_RESET_MODE=once
else
  TELEMETRY_RESET_MODE=none
fi
TELEMETRY_ONCE_DONE=0

case "$GATEWAY_FILTER" in
  kong|apisix|both) ;;
  *) echo "REFUSE: --gateway must be kong|apisix|both (got '$GATEWAY_FILTER')" >&2; exit 2 ;;
esac

if ! [[ "$RESULTS_SUBDIR" =~ ^[A-Za-z0-9_-]+$ ]]; then
  echo "REFUSE: --results-subdir must be a single path segment (got '$RESULTS_SUBDIR')" >&2
  exit 2
fi
mkdir -p "results/${RESULTS_SUBDIR}"

# Canonicalize deprecated aliases; map target → gateway metadata field.
canonicalize_target() {
  case "$1" in
    passthrough) printf '%s\n' "kong-passthrough" ;;
    gateway) printf '%s\n' "kong-governed" ;;
    direct|direct-trust|kong-passthrough|kong-governed|apisix-passthrough|apisix-governed|rest-python|mcp-direct|mcp-governed) printf '%s\n' "$1" ;;
    *) return 1 ;;
  esac
}

gateway_of_target() {
  case "$1" in
    direct|direct-trust|rest-python|mcp-direct) printf '%s\n' "none" ;;
    kong-passthrough|kong-governed|mcp-governed) printf '%s\n' "kong" ;;
    apisix-passthrough|apisix-governed) printf '%s\n' "apisix" ;;
    *) return 1 ;;
  esac
}

protocol_of_target() {
  case "$1" in
    mcp-direct|mcp-governed) printf '%s\n' "mcp" ;;
    *) printf '%s\n' "rest" ;;
  esac
}

loadgen_of_target() {
  case "$1" in
    mcp-direct|mcp-governed|rest-python) printf '%s\n' "python" ;;
    *) printf '%s\n' "k6" ;;
  esac
}

is_governed_target() {
  case "$1" in
    kong-governed|apisix-governed|mcp-governed) return 0 ;;
    *) return 1 ;;
  esac
}

# Python mcp-loadgen service (FastMCP Client and/or httpx rest-python).
is_python_loadgen_target() {
  case "$1" in
    mcp-direct|mcp-governed|rest-python) return 0 ;;
    *) return 1 ;;
  esac
}

jaeger_service_of_target() {
  case "$1" in
    kong-governed|mcp-governed) printf '%s\n' "kong-bench" ;;
    apisix-governed) printf '%s\n' "apisix-bench" ;;
    *) printf '%s\n' "" ;;
  esac
}

if [[ "$SWEEP" -ne 1 ]]; then
  _raw_target="$TARGET"
  if ! TARGET="$(canonicalize_target "$_raw_target")"; then
    echo "REFUSE: --target must be direct|direct-trust|kong-passthrough|kong-governed|apisix-passthrough|apisix-governed|rest-python|mcp-direct|mcp-governed (or aliases passthrough|gateway) (got '$_raw_target')" >&2
    exit 2
  fi
  unset _raw_target
fi

require_cmd() { command -v "$1" >/dev/null 2>&1 || { echo "missing command: $1" >&2; exit 1; }; }
require_cmd docker
require_cmd jq
require_cmd git
require_cmd python3
require_cmd curl

# ── health helpers ───────────────────────────────────────────────────────────
require_healthy() {
  local name="$1" st
  if ! docker inspect "$name" >/dev/null 2>&1; then
    echo "REFUSE: container $name not found — is the stack up?" >&2
    return 1
  fi
  st=$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$name")
  if [[ "$st" != "healthy" && "$st" != "running" ]]; then
    echo "REFUSE: container $name is '$st' (need healthy/running)" >&2
    return 1
  fi
  if docker inspect -f '{{if .State.Health}}yes{{else}}no{{end}}' "$name" | grep -qx yes; then
    st=$(docker inspect -f '{{.State.Health.Status}}' "$name")
    if [[ "$st" != "healthy" ]]; then
      echo "REFUSE: container $name health=$st" >&2
      return 1
    fi
  fi
  return 0
}

# ── span-file mode ───────────────────────────────────────────────────────────
# Never pull Jaeger back up as a side effect of refreshing the collector
# (depends_on would restart it and defeat the telemetry preflight).
if [[ "$NO_SPAN_FILE" -eq 1 ]]; then
  export OTEL_COLLECTOR_CONFIG=./collector-jaeger-only.yaml
  echo "Using collector-jaeger-only.yaml (--no-span-file)" >&2
  "${COMPOSE[@]}" up -d --no-deps --force-recreate otel-collector >/dev/null
else
  export OTEL_COLLECTOR_CONFIG=./collector.yaml
fi

# direct-trust is the same bridge process with the trust check enabled.
# Recreate only that container so mysql data and the other services stay up.
# The secret is a lab value; it is not written into run metadata.
prepare_direct_trust_bridge() {
  export BRIDGE_SHARED_SECRET="$DIRECT_TRUST_SECRET"
  echo "direct-trust: recreating bridge with BRIDGE_SHARED_SECRET set (value not logged)" >&2
  "${COMPOSE[@]}" up -d --no-deps --force-recreate bridge
  local deadline=$((SECONDS + 240)) st=""
  while true; do
    st=$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}missing{{end}}' \
      gatewaydb-mcp-bench-bridge-1 2>/dev/null || true)
    if [[ "$st" == "healthy" ]]; then
      echo "direct-trust: bridge healthy" >&2
      return 0
    fi
    if (( SECONDS >= deadline )); then
      echo "REFUSE: bridge did not become healthy within 240s (status=${st})" >&2
      return 1
    fi
    sleep 2
  done
}

if [[ "$SWEEP" -ne 1 && "$TARGET" == "direct-trust" ]]; then
  prepare_direct_trust_bridge || exit 1
fi

# ── base container health ────────────────────────────────────────────────────
bad=0
for c in gatewaydb-mcp-bench-bridge-1 gatewaydb-mcp-bench-kong-1 \
         gatewaydb-mcp-bench-apisix-1 gatewaydb-mcp-bench-keycloak-1 \
         gatewaydb-mcp-bench-mysql-a-1 gatewaydb-mcp-bench-mcp-server-1; do
  require_healthy "$c" || bad=1
done
if [[ "$bad" -ne 0 ]]; then
  echo "Start the latency stack: docker compose -f docker-compose.bench.yml up -d" >&2
  exit 1
fi

running_services=$("${COMPOSE[@]}" ps --status running --format '{{.Service}}' 2>/dev/null | sort -u || true)
CONTAINERS_RUNNING_JSON=$(printf '%s\n' "$running_services" | python3 -c '
import json, sys
print(json.dumps(sorted({ln.strip() for ln in sys.stdin if ln.strip()})))
')

extra_running=()
for svc in "${EXTRA_SERVICES[@]}"; do
  if printf '%s\n' "$running_services" | grep -qx "$svc"; then
    extra_running+=("$svc")
  fi
done
if [[ ${#extra_running[@]} -gt 0 && "$ALLOW_EXTRA" -ne 1 ]]; then
  echo "REFUSE: containers outside the latency set are running:" >&2
  printf '  %s\n' "${extra_running[@]}" >&2
  echo "Stop with: docker compose -f docker-compose.bench.yml --profile extra stop" >&2
  echo "Or pass --allow-extra-containers (not for paper figures)." >&2
  exit 1
fi

# ── git provenance ───────────────────────────────────────────────────────────
REPO_ROOT=$(cd .. && pwd)
GIT_COMMIT=$(git -C "$REPO_ROOT" rev-parse HEAD)
GIT_BRANCH=$(git -C "$REPO_ROOT" rev-parse --abbrev-ref HEAD)
if git -C "$REPO_ROOT" status --porcelain -- . \
   ':(exclude)bench/results/runs/' \
   ':(exclude)bench/results/trust-boundary/' \
  | grep -q .; then
  GIT_DIRTY=true
else
  GIT_DIRTY=false
fi
if [[ "$GIT_DIRTY" == "true" ]]; then
  echo "WARNING: git working tree is DIRTY. A dirty run is not reproducible." >&2
  if [[ "$FORCE" -ne 1 ]]; then
    echo "Refusing to run. Pass --force to override." >&2
    exit 1
  fi
  echo "WARNING: continuing because --force was set." >&2
fi

# ── host / images / bridge config ────────────────────────────────────────────
HOST_JSON=$(python3 - <<'PY'
import json, platform, subprocess

def sh(*args):
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""

os_name = f"{platform.system()} {platform.release()} {platform.machine()}"
if platform.system() == "Darwin":
    cpu_model = sh("sysctl", "-n", "machdep.cpu.brand_string")
    cpu_cores = int(sh("sysctl", "-n", "hw.ncpu") or "0")
    mem = int(sh("sysctl", "-n", "hw.memsize") or "0")
    memory_gb = round(mem / (1024 ** 3), 2) if mem else 0.0
else:
    cpu_model = sh("bash", "-lc", "grep -m1 'model name' /proc/cpuinfo | cut -d: -f2").strip() or sh("uname", "-m")
    cpu_cores = int(sh("bash", "-lc", "nproc 2>/dev/null || getconf _NPROCESSORS_ONLN") or "0")
    mem_kb = sh("bash", "-lc", "awk '/MemTotal/ {print $2}' /proc/meminfo")
    memory_gb = round(int(mem_kb or 0) / (1024 ** 2), 2)

docker_cpus = sh("docker", "info", "--format", "{{.NCPU}}")
docker_mem = sh("docker", "info", "--format", "{{.MemTotal}}")
print(json.dumps({
    "os": os_name,
    "cpu_model": cpu_model,
    "cpu_cores": cpu_cores,
    "memory_gb": memory_gb,
    "docker_vm_cpus": int(docker_cpus) if docker_cpus.isdigit() else None,
    "docker_vm_memory_gb": round(int(docker_mem) / (1024 ** 3), 2) if docker_mem.isdigit() else None,
}))
PY
)

IMAGES_JSON=$(python3 - <<'PY'
import json, subprocess

def digest(cname):
    try:
        img_id = subprocess.check_output(
            ["docker", "inspect", "-f", "{{.Image}}", cname],
            text=True, stderr=subprocess.DEVNULL).strip()
        tag = subprocess.check_output(
            ["docker", "inspect", "-f", "{{.Config.Image}}", cname],
            text=True, stderr=subprocess.DEVNULL).strip()
        repo = subprocess.check_output(
            ["docker", "inspect", "-f",
             "{{if index .RepoDigests 0}}{{index .RepoDigests 0}}{{end}}",
             img_id],
            text=True, stderr=subprocess.DEVNULL).strip()
        return repo or f"{tag} {img_id}"
    except Exception as e:
        return f"unknown ({e})"

print(json.dumps({
    "bridge": digest("gatewaydb-mcp-bench-bridge-1"),
    "kong": digest("gatewaydb-mcp-bench-kong-1"),
    "apisix": digest("gatewaydb-mcp-bench-apisix-1"),
    "mysql": digest("gatewaydb-mcp-bench-mysql-a-1"),
    "keycloak": digest("gatewaydb-mcp-bench-keycloak-1"),
    "mcp_server": digest("gatewaydb-mcp-bench-mcp-server-1"),
}))
PY
)

BRIDGE_ENV_RAW=$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' gatewaydb-mcp-bench-bridge-1)
BRIDGE_CFG_JSON=$(BRIDGE_ENV_RAW="$BRIDGE_ENV_RAW" python3 - <<'PY'
import json, os
wanted = {
  "SECURITY_READ_ONLY": "security_read_only",
  "SECURITY_ALLOWED_TABLES": "security_allowed_tables",
  "SECURITY_MAX_ROWS": "security_max_rows",
  "SECURITY_QUERY_TIMEOUT": "security_query_timeout",
  "DB_TYPE": "db_type",
}
out = {v: "" for v in wanted.values()}
trust = "open"
for line in os.environ.get("BRIDGE_ENV_RAW", "").splitlines():
    if "=" not in line: continue
    k, _, v = line.partition("=")
    if k == "BRIDGE_SHARED_SECRET":
        # Record only whether the check is on. Never store the secret.
        trust = "required" if v.strip() else "open"
        continue
    if k in wanted: out[wanted[k]] = v
out["gateway_trust"] = trust
print(json.dumps(out))
PY
)

K6_VERSION=$(docker image inspect grafana/k6:0.54.0 --format '{{index .Config.Labels "org.opencontainers.image.version"}}' 2>/dev/null || true)
[[ -n "$K6_VERSION" && "$K6_VERSION" != "<no value>" ]] || K6_VERSION="0.54.0"

# ── Jaeger store reset (governed targets only) ────────────────────────────────
# Empty in-memory store before every governed run so throughput is not a
# function of prior run ordering. See README "Telemetry confounds".
JAEGER_CONTAINER=gatewaydb-mcp-bench-jaeger-1
JAEGER_MEM_LIMIT_MB="${JAEGER_MEM_LIMIT_MB:-1024}"
# After reset + traces_arriving seed, RSS should stay near a fresh process.
# ~100 MB at start means Kong flushed a leftover OTLP queue into the store.
JAEGER_MEM_START_MAX_MB="${JAEGER_MEM_START_MAX_MB:-64}"
JAEGER_RESET_SETTLE_S="${JAEGER_RESET_SETTLE_S:-5}"

jaeger_memory_mb() {
  python3 - <<'PY'
import re, subprocess, sys
out = subprocess.check_output(
    ["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", "gatewaydb-mcp-bench-jaeger-1"],
    text=True, stderr=subprocess.DEVNULL,
).strip()
# e.g. "123.4MiB / 7.748GiB"
used = out.split("/", 1)[0].strip()
m = re.match(r"([0-9.]+)\s*([KMGT]?i?B)", used, re.I)
if not m:
    print(f"cannot parse MemUsage={out!r}", file=sys.stderr)
    sys.exit(1)
val, unit = float(m.group(1)), m.group(2).lower()
mult = {
    "b": 1 / (1024 * 1024),
    "kib": 1 / 1024, "kb": 1 / 1000,
    "mib": 1, "mb": 1,
    "gib": 1024, "gb": 1000,
    "tib": 1024 * 1024, "tb": 1000 * 1000,
}.get(unit)
if mult is None:
    print(f"unknown unit in MemUsage={out!r}", file=sys.stderr)
    sys.exit(1)
print(f"{val * mult:.3f}")
PY
}

wait_jaeger_ui() {
  local deadline=$((SECONDS + 90))
  until curl -sf -o /dev/null "http://localhost:16686/" \
        && curl -sf -o /dev/null "http://localhost:16686/api/services"; do
    if (( SECONDS >= deadline )); then
      echo "REFUSE: jaeger UI (http://localhost:16686) did not become ready within 90s after restart" >&2
      exit 1
    fi
    sleep 1
  done
}

# True when /api/services has none of the given governed service names.
# Args: one or more Jaeger service.name values (e.g. kong-bench apisix-bench).
jaeger_store_empty_of() {
  JAEGER_EMPTY_SVCS="$*" python3 - <<'PY'
import json, os, sys, urllib.request
want = [s for s in os.environ.get("JAEGER_EMPTY_SVCS", "").split() if s]
with urllib.request.urlopen("http://localhost:16686/api/services", timeout=15) as resp:
    payload = json.loads(resp.read().decode())
names = payload if isinstance(payload, list) else payload.get("data", payload)
flat = []
for n in (names or []):
    if isinstance(n, str):
        flat.append(n)
    elif isinstance(n, dict) and "name" in n:
        flat.append(n["name"])
present = [s for s in want if s in flat]
sys.exit(0 if not present else 1)
PY
}

start_otel_collector() {
  echo "Starting otel-collector (--no-deps, recreate)…" >&2
  "${COMPOSE[@]}" up -d --no-deps --force-recreate otel-collector >/dev/null
  local deadline=$((SECONDS + 60))
  until docker inspect -f '{{.State.Status}}' gatewaydb-mcp-bench-otel-collector-1 2>/dev/null | grep -qx running; do
    if (( SECONDS >= deadline )); then
      echo "REFUSE: otel-collector did not become running within 60s after start" >&2
      exit 1
    fi
    sleep 1
  done
}

# Stop collector, wipe Jaeger, confirm no governed services. Leaves collector stopped.
# Checks both kong-bench and apisix-bench: either gateway may flush during drain.
wipe_jaeger_store() {
  echo "Stopping otel-collector…" >&2
  "${COMPOSE[@]}" stop otel-collector >/dev/null || true
  sleep 2
  echo "Restarting jaeger for empty in-memory store…" >&2
  "${COMPOSE[@]}" restart jaeger
  wait_jaeger_ui
  jaeger_store_empty_of kong-bench apisix-bench
}

# Soft pre-sweep clean start: restart Jaeger only (no Kong bounce). Collector
# stays up; MEMORY_MAX_TRACES keeps the store from growing unbounded.
restart_jaeger_once() {
  echo "Restarting jaeger once for a clean in-memory store…" >&2
  "${COMPOSE[@]}" restart jaeger
  wait_jaeger_ui
  "${COMPOSE[@]}" up -d --no-deps otel-collector >/dev/null
  local deadline=$((SECONDS + 60))
  until docker inspect -f '{{.State.Status}}' gatewaydb-mcp-bench-otel-collector-1 2>/dev/null | grep -qx running; do
    if (( SECONDS >= deadline )); then
      echo "REFUSE: otel-collector did not become running within 60s after jaeger restart" >&2
      exit 1
    fi
    sleep 1
  done
  sleep "${JAEGER_RESET_SETTLE_S}"
}

# Full diagnostic reset (opt-in via --reset-telemetry / --reset-telemetry-once).
# Gateways buffer OTLP while the collector is down; restarting Jaeger alone leaves
# buffered spans that flush into the new store, so this escalates to bouncing the
# gateway under test (kong and/or apisix). Introduces more variance than it
# removes — not for citable runs.
# Args: gateway compose service name(s) to restart — "kong", "apisix", or both.
reset_jaeger_store() {
  local JAEGER_DRAIN_S="${JAEGER_DRAIN_S:-8}"
  local attempt gw container deadline
  local -a gateways=("$@")
  if [[ ${#gateways[@]} -eq 0 ]]; then
    gateways=(kong)
  fi

  if ! wipe_jaeger_store; then
    echo "WARNING: governed services present after first wipe; retrying…" >&2
    if ! wipe_jaeger_store; then
      echo "REFUSE: jaeger store still contains kong-bench/apisix-bench after reset" >&2
      exit 1
    fi
  fi

  for attempt in 1 2; do
    echo "Draining gateway OTLP buffer into disposable Jaeger store (${JAEGER_DRAIN_S}s, attempt $attempt)…" >&2
    start_otel_collector
    sleep "$JAEGER_DRAIN_S"
    if ! wipe_jaeger_store; then
      echo "WARNING: governed services still present after drain wipe attempt $attempt…" >&2
    fi
  done

  for gw in "${gateways[@]}"; do
    echo "Restarting ${gw} to drop residual OTLP buffer…" >&2
    "${COMPOSE[@]}" restart "$gw"
    container="gatewaydb-mcp-bench-${gw}-1"
    deadline=$((SECONDS + 120))
    until docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' \
          "$container" 2>/dev/null | grep -Eq '^(healthy|running)$'; do
      if (( SECONDS >= deadline )); then
        echo "REFUSE: ${gw} did not become healthy within 120s after restart" >&2
        exit 1
      fi
      sleep 2
    done
  done
  start_otel_collector
  sleep 3
  if ! wipe_jaeger_store; then
    echo "REFUSE: jaeger store not empty after gateway restart + drain" >&2
    exit 1
  fi
  echo "Jaeger store empty; gateway(s) restarted (${gateways[*]}); collector left stopped for preflight." >&2
}



# ── preflight ────────────────────────────────────────────────────────────────
# Returns JSON map of check -> pass|fail|skipped via stdout. Exits 1 on any fail.
# For governed targets with a fresh opt-in reset: empty-store gates run while the
# collector is still stopped; the collector is started only after those gates
# pass. Without a fresh reset the collector is already up and the store may
# hold prior traces — only the RSS ceiling is enforced.
run_preflight() {
  local target="$1"
  local fresh_reset="${2:-0}"
  local store_json rest_json

  store_json=$(
    FORCE="$FORCE" GIT_DIRTY="$GIT_DIRTY" JAEGER_MEM_LIMIT_MB="$JAEGER_MEM_LIMIT_MB" \
      FRESH_RESET="$fresh_reset" \
      python3 - "$target" <<'PY'
import json, os, re, subprocess, sys, urllib.parse, urllib.request

target = sys.argv[1]
fresh = os.environ.get("FRESH_RESET", "0") == "1"
checks = {}
failed = []
mem_limit = float(os.environ.get("JAEGER_MEM_LIMIT_MB", "1024"))

def fail(name, why):
    checks[name] = "fail"
    failed.append(f"{name}: {why}")
    print(f"PREFLIGHT FAIL: {name} — {why}", file=sys.stderr)

def pass_(name):
    checks[name] = "pass"

def skip(name):
    checks[name] = "skipped"

def sh(*args, timeout=30):
    return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=timeout).strip()

def parse_mem_mb(usage: str) -> float:
    used = usage.split("/", 1)[0].strip()
    m = re.match(r"([0-9.]+)\s*([KMGT]?i?B)", used, re.I)
    if not m:
        raise ValueError(f"cannot parse MemUsage={usage!r}")
    val, unit = float(m.group(1)), m.group(2).lower()
    mult = {
        "b": 1 / (1024 * 1024),
        "kib": 1 / 1024, "kb": 1 / 1000,
        "mib": 1, "mb": 1,
        "gib": 1024, "gb": 1000,
        "tib": 1024 * 1024, "tb": 1000 * 1000,
    }.get(unit)
    if mult is None:
        raise ValueError(f"unknown unit in MemUsage={usage!r}")
    return val * mult

def service_names(payload):
    names = payload if isinstance(payload, list) else payload.get("data", payload)
    flat = []
    for n in (names or []):
        if isinstance(n, str):
            flat.append(n)
        elif isinstance(n, dict) and "name" in n:
            flat.append(n["name"])
    return flat

governed = target in ("kong-governed", "apisix-governed", "mcp-governed")
# After opt-in reset, either gateway may have flushed — both service names mean "not empty".
empty_svcs = ("kong-bench", "apisix-bench")

if not governed:
    for n in ("jaeger_reset", "jaeger_running", "jaeger_memory", "jaeger_trace_count"):
        skip(n)
else:
    if fresh:
        pass_("jaeger_reset")
    else:
        skip("jaeger_reset")
    try:
        st = sh("docker", "inspect", "-f", "{{.State.Status}}", "gatewaydb-mcp-bench-jaeger-1")
        if st != "running":
            fail("jaeger_running", f"gatewaydb-mcp-bench-jaeger-1 status={st}")
        else:
            pass_("jaeger_running")
    except Exception as e:
        fail("jaeger_running", str(e))

    try:
        usage = sh("docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", "gatewaydb-mcp-bench-jaeger-1")
        mb = parse_mem_mb(usage)
        checks["jaeger_memory_mb"] = round(mb, 3)
        if mb > mem_limit:
            fail(
                "jaeger_memory",
                f"{mb:.1f} MB exceeds JAEGER_MEM_LIMIT_MB={mem_limit:g} "
                f"(usage={usage!r}) — governed run against a loaded store is invalid",
            )
        else:
            pass_("jaeger_memory")
    except Exception as e:
        fail("jaeger_memory", str(e))

    if not fresh:
        skip("jaeger_trace_count")
    else:
        try:
            with urllib.request.urlopen("http://localhost:16686/api/services", timeout=15) as resp:
                services = json.loads(resp.read().decode())
            flat = service_names(services)
            present = [s for s in empty_svcs if s in flat]
            n_traces = 0
            for svc in present:
                q = urllib.parse.urlencode({"service": svc, "limit": "20"})
                with urllib.request.urlopen(f"http://localhost:16686/api/traces?{q}", timeout=15) as resp:
                    body = json.loads(resp.read().decode())
                data = body.get("data", body) if isinstance(body, dict) else body
                n_traces += len(data or [])
            checks["jaeger_trace_count_value"] = n_traces
            if n_traces > 0 or present:
                fail(
                    "jaeger_trace_count",
                    f"store not empty after reset (services={flat!r}, present={present!r}, traces≈{n_traces})",
                )
            else:
                pass_("jaeger_trace_count")
        except Exception as e:
            fail("jaeger_trace_count", str(e))

print(json.dumps(checks, separators=(",", ":")))
if failed:
    print("REFUSE: preflight failed — measurement would be invalid:", file=sys.stderr)
    for f in failed:
        print(f"  {f}", file=sys.stderr)
    sys.exit(1)
PY
  ) || return 1

  if is_governed_target "$target" && [[ "$fresh_reset" -eq 1 ]]; then
    start_otel_collector
    echo "settle ${JAEGER_RESET_SETTLE_S}s after collector start..." >&2
    sleep "$JAEGER_RESET_SETTLE_S"
  fi

  rest_json=$(
    FORCE="$FORCE" GIT_DIRTY="$GIT_DIRTY" python3 - "$target" <<'PY'
import json, os, subprocess, sys, time, urllib.parse, urllib.request

target = sys.argv[1]
checks = {}
failed = []

def fail(name, why):
    checks[name] = "fail"
    failed.append(f"{name}: {why}")
    print(f"PREFLIGHT FAIL: {name} — {why}", file=sys.stderr)

def pass_(name):
    checks[name] = "pass"

def skip(name):
    checks[name] = "skipped"

def sh(*args, timeout=30):
    return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL, timeout=timeout).strip()

def service_names(payload):
    names = payload if isinstance(payload, list) else payload.get("data", payload)
    flat = []
    for n in (names or []):
        if isinstance(n, str):
            flat.append(n)
        elif isinstance(n, dict) and "name" in n:
            flat.append(n["name"])
    return flat

# Always assert Kong + APISIX REST routes (both in default stack).
# direct-trust: the bridge requires X-Gateway-Trust. These gateways do not
# inject it, so /raw is 401 from the bridge. /db is still 401 from jwt.
trust_arm = target == "direct-trust"
raw_expect = "401" if trust_arm else "200"
raw_label = "raw_401" if trust_arm else "raw_200"
try:
    for label, base in (("kong", "http://localhost:8000"), ("apisix", "http://localhost:9080")):
        code_db = sh("curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"{base}/db/tables")
        code_raw = sh("curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", f"{base}/raw/tables")
        if code_db != "401":
            fail(f"routes_{label}_db_401", f"{base}/db/tables without token returned {code_db}")
        else:
            pass_(f"routes_{label}_db_401")
        if code_raw != raw_expect:
            fail(
                f"routes_{label}_{raw_label}",
                f"{base}/raw/tables without token returned {code_raw}, expected {raw_expect}",
            )
        else:
            pass_(f"routes_{label}_{raw_label}")
except Exception as e:
    fail("routes", str(e))

if trust_arm:
    secret = os.environ.get("BRIDGE_SHARED_SECRET", "")
    if not secret:
        fail("trust_secret_set", "BRIDGE_SHARED_SECRET is empty")
    else:
        pass_("trust_secret_set")
    try:
        code_open = sh(
            "curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
            "http://localhost:8080/tables",
        )
        if code_open != "401":
            fail("trust_refuses_without_header", f"GET /tables without header returned {code_open}")
        else:
            pass_("trust_refuses_without_header")
        code_ok = sh(
            "curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
            "-H", f"X-Gateway-Trust: {secret}",
            "http://localhost:8080/tables",
        )
        if code_ok != "200":
            fail("trust_accepts_header", f"GET /tables with trust header returned {code_ok}")
        else:
            pass_("trust_accepts_header")
    except Exception:
        # Do not include the exception text: curl's argv carries the secret.
        fail("trust_direct", "header probe failed")
else:
    for n in ("trust_secret_set", "trust_refuses_without_header", "trust_accepts_header"):
        skip(n)

# MCP server health (latency stack includes mcp-server).
try:
    code_h = sh("curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "http://localhost:9090/health")
    if code_h != "200":
        fail("mcp_server_health", f"http://localhost:9090/health returned {code_h}")
    else:
        pass_("mcp_server_health")
except Exception as e:
    fail("mcp_server_health", str(e))

# mcp-governed: Kong /mcp must require JWT (401 without token).
# mcp-direct: skip Kong MCP route check (hits mcp-server:9090 directly).
if target == "mcp-governed":
    try:
        code_mcp = sh(
            "curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
            "-X", "POST", "http://localhost:8000/mcp",
            "-H", "Content-Type: application/json",
            "-H", "Accept: application/json, text/event-stream",
            "-d", '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"preflight","version":"0"}}}',
        )
        if code_mcp != "401":
            fail("routes_kong_mcp_401", f"Kong /mcp without token returned {code_mcp}")
        else:
            pass_("routes_kong_mcp_401")
    except Exception as e:
        fail("routes_kong_mcp_401", str(e))
else:
    skip("routes_kong_mcp_401")

pass_("no_extra_containers")

if os.environ.get("GIT_DIRTY", "false").lower() == "true" and os.environ.get("FORCE", "0") != "1":
    fail("git_clean", "working tree dirty")
else:
    pass_("git_clean")

governed = target in ("kong-governed", "apisix-governed", "mcp-governed")
jaeger_svc = {
    "kong-governed": "kong-bench",
    "mcp-governed": "kong-bench",
    "apisix-governed": "apisix-bench",
}.get(target, "")
probe_url = {
    "kong-governed": "http://localhost:8000/db/tables",
    "apisix-governed": "http://localhost:9080/db/tables",
    # MCP governed: JWT is enforced on /mcp; a bare GET may 404 — use REST /db
    # for the OTel seed probe (same kong-bench service.name on the plugin).
    "mcp-governed": "http://localhost:8000/db/tables",
}.get(target, "")

if not governed:
    for n in ("otel_collector_running", "otel_collector_logs_clean", "traces_arriving"):
        skip(n)
else:
    try:
        st = sh("docker", "inspect", "-f", "{{.State.Status}}", "gatewaydb-mcp-bench-otel-collector-1")
        if st != "running":
            fail("otel_collector_running", f"gatewaydb-mcp-bench-otel-collector-1 status={st}")
        else:
            pass_("otel_collector_running")
    except Exception as e:
        fail("otel_collector_running", str(e))

    try:
        logs = subprocess.check_output(
            ["docker", "logs", "--since", "2m", "gatewaydb-mcp-bench-otel-collector-1"],
            text=True, stderr=subprocess.STDOUT, timeout=30,
        )
        real = [ln for ln in logs.splitlines() if any(
            tok in ln.lower() for tok in (
                "dropping data", "no more retries left", "failed to",
                "lookup jaeger", "connection refused", "no such host",
            )
        )]
        if real:
            fail("otel_collector_logs_clean", f"{len(real)} export error line(s); e.g. {real[-1][:160]}")
        else:
            pass_("otel_collector_logs_clean")
    except Exception as e:
        fail("otel_collector_logs_clean", str(e))

    try:
        req = urllib.request.Request(
            "http://localhost:8081/realms/mcp/protocol/openid-connect/token",
            data=urllib.parse.urlencode({
                "grant_type": "client_credentials",
                "client_id": "mcp-agent",
                "client_secret": "mcp-agent-secret",
            }).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            token = json.loads(resp.read().decode())["access_token"]
        flat = []
        for _attempt in range(8):
            for _ in range(5):
                r = urllib.request.Request(
                    probe_url,
                    headers={"Authorization": f"Bearer {token}"},
                )
                with urllib.request.urlopen(r, timeout=15) as resp:
                    resp.read()
            time.sleep(2)
            with urllib.request.urlopen("http://localhost:16686/api/services", timeout=15) as resp:
                services = json.loads(resp.read().decode())
            flat = service_names(services)
            if jaeger_svc in flat:
                break
        if jaeger_svc not in flat:
            fail("traces_arriving", f"jaeger services={flat!r} — missing {jaeger_svc}")
        else:
            pass_("traces_arriving")
    except Exception as e:
        fail("traces_arriving", str(e))

print(json.dumps(checks, separators=(",", ":")))
if failed:
    print("REFUSE: preflight failed — measurement would be invalid:", file=sys.stderr)
    for f in failed:
        print(f"  {f}", file=sys.stderr)
    sys.exit(1)
PY
  ) || return 1

  A="$store_json" B="$rest_json" python3 - <<'PY'
import json, os
a = json.loads(os.environ["A"])
b = json.loads(os.environ["B"])
a.update(b)
print(json.dumps(a, separators=(",", ":")))
PY
}


run_one() {
  local target="$1" vus="$2" iterations="$3" repeat_index="$4" repeat_group_id="$5"
  local ts_compact ts_iso run_id out_path meta preflight spans_start spans_end k6_rc status
  local jaeger_mem_start="" jaeger_mem_end=""
  local fresh_reset=0 telemetry_reset_seconds="" reset_t0
  local gateway_meta reset_gw

  if ! target="$(canonicalize_target "$target")"; then
    echo "REFUSE: unknown target '$1'" >&2
    exit 2
  fi
  gateway_meta="$(gateway_of_target "$target")"
  protocol_meta="$(protocol_of_target "$target")"
  loadgen_meta="$(loadgen_of_target "$target")"

  # Truncate spans before each run (and each repeat).
  : > results/spans.jsonl
  spans_start=$(wc -c < results/spans.jsonl | tr -d ' ')

  if is_governed_target "$target"; then
    # mcp-governed uses Kong plugins → kong-bench traces / kong restart target.
    reset_gw="$gateway_meta"  # kong or apisix
    if [[ "$TELEMETRY_RESET_MODE" == "per_run" ]]; then
      reset_t0=$SECONDS
      reset_jaeger_store "$reset_gw"
      telemetry_reset_seconds=$((SECONDS - reset_t0))
      fresh_reset=1
    elif [[ "$TELEMETRY_RESET_MODE" == "once" && "$TELEMETRY_ONCE_DONE" -eq 0 ]]; then
      reset_t0=$SECONDS
      reset_jaeger_store "$reset_gw"
      telemetry_reset_seconds=$((SECONDS - reset_t0))
      fresh_reset=1
      TELEMETRY_ONCE_DONE=1
    else
      echo "Skipping per-run telemetry reset (mode=$TELEMETRY_RESET_MODE)" >&2
    fi
  else
    echo "Skipping jaeger reset (target=$target — no telemetry in path)" >&2
  fi

  preflight=$(run_preflight "$target" "$fresh_reset") || exit 1

  if is_governed_target "$target"; then
    jaeger_mem_start=$(jaeger_memory_mb)
    # Start-RSS ceiling only applies after a fresh opt-in reset; without a reset
    # the store may already hold prior traces up to MEMORY_MAX_TRACES.
    if [[ "$fresh_reset" -eq 1 ]]; then
      if awk -v m="$jaeger_mem_start" -v lim="$JAEGER_MEM_START_MAX_MB" 'BEGIN { exit (m+0 > lim+0) ? 0 : 1 }'; then
        echo "REFUSE: jaeger_memory_mb_start=${jaeger_mem_start} exceeds JAEGER_MEM_START_MAX_MB=${JAEGER_MEM_START_MAX_MB}" >&2
        echo "        Gateway likely flushed a buffered OTLP queue into the store after reset — not a comparable run." >&2
        exit 1
      fi
    fi
  fi

  ts_compact=$(date -u +%Y%m%dT%H%M%SZ)
  ts_iso=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  run_id="${ts_compact}-${target}-vus${vus}-iter${iterations}"
  if [[ "$REPEATS" -gt 1 ]]; then
    run_id="${run_id}-r${repeat_index}"
  fi
  out_path="results/${RESULTS_SUBDIR}/${run_id}.json"

  if [[ -e "$out_path" ]]; then
    echo "REFUSE: $out_path already exists — refusing to overwrite" >&2
    exit 1
  fi

  meta=$(
    export RUN_ID="$run_id" TS="$ts_iso" TARGET="$target" GATEWAY="$gateway_meta" PROTOCOL="$protocol_meta" LOADGEN="$loadgen_meta" VUS="$vus" ITER="$iterations"
    export GIT_COMMIT GIT_DIRTY GIT_BRANCH K6_VERSION NOTE
    export IMAGES_JSON HOST_JSON BRIDGE_CFG_JSON CONTAINERS_RUNNING_JSON
    export PREFLIGHT_JSON="$preflight" REPEAT_INDEX="$repeat_index" REPEAT_GROUP="$repeat_group_id"
    export SPANS_START="$spans_start" NO_SPAN_FILE
    export JAEGER_MEM_START="${jaeger_mem_start}"
    export TELEMETRY_RESET_MODE TELEMETRY_RESET_SECONDS="${telemetry_reset_seconds}"
    python3 - <<'PY'
import json, os
meta = {
  "run_id": os.environ["RUN_ID"],
  "timestamp_utc": os.environ["TS"],
  "target": os.environ["TARGET"],
  "gateway": os.environ["GATEWAY"],
  "protocol": os.environ.get("PROTOCOL", "rest"),
  "loadgen": os.environ.get("LOADGEN", "k6"),
  "vus": int(os.environ["VUS"]),
  "iterations": int(os.environ["ITER"]),
  "git_commit": os.environ["GIT_COMMIT"],
  "git_dirty": os.environ["GIT_DIRTY"].lower() == "true",
  "git_branch": os.environ["GIT_BRANCH"],
  "k6_version": os.environ["K6_VERSION"],
  "images": json.loads(os.environ["IMAGES_JSON"]),
  "host": json.loads(os.environ["HOST_JSON"]),
  "bridge_config": json.loads(os.environ["BRIDGE_CFG_JSON"]),
  "containers_running": json.loads(os.environ["CONTAINERS_RUNNING_JSON"]),
  "preflight": json.loads(os.environ["PREFLIGHT_JSON"]),
  "repeat_index": int(os.environ["REPEAT_INDEX"]),
  "repeat_group_id": os.environ["REPEAT_GROUP"],
  "spans_bytes_start": int(os.environ["SPANS_START"]),
  "no_span_file": os.environ.get("NO_SPAN_FILE", "0") == "1",
  "notes": os.environ.get("NOTE", ""),
  "telemetry_reset": os.environ.get("TELEMETRY_RESET_MODE", "none"),
}
start = os.environ.get("JAEGER_MEM_START", "").strip()
if start:
    meta["jaeger_memory_mb_start"] = float(start)
sec = os.environ.get("TELEMETRY_RESET_SECONDS", "").strip()
if sec != "":
    meta["telemetry_reset_seconds"] = float(sec)
print(json.dumps(meta, separators=(",", ":")))
PY
  )

  echo "== run $run_id (repeat $repeat_index/$REPEATS) ==" >&2
  set +e
  if is_python_loadgen_target "$target"; then
    # Python loadgen: FastMCP Client (mcp-*) or httpx (rest-python).
    "${COMPOSE[@]}" --profile bench run --rm \
        -e "TARGET=$target" \
        -e "VUS=$vus" \
        -e "ITERATIONS=$iterations" \
        -e "RUN_ID=$run_id" \
        -e "RUN_METADATA_JSON=$meta" \
        -e "MCP_DIRECT_URL=http://mcp-server:8080/mcp" \
        -e "MCP_GOVERNED_URL=http://kong:8000/mcp" \
        -e "REST_PYTHON_URL=http://bridge:8080" \
        -e "DIRECT_URL=http://bridge:8080" \
        -e "KEYCLOAK_URL=http://keycloak:8080" \
        -e "RESULTS_SUBDIR=${RESULTS_SUBDIR}" \
        mcp-loadgen
    k6_rc=$?
  else
    "${COMPOSE[@]}" --profile bench run --rm \
        -e "TARGET=$target" \
        -e "VUS=$vus" \
        -e "ITERATIONS=$iterations" \
        -e "RUN_ID=$run_id" \
        -e "RUN_METADATA_JSON=$meta" \
        -e "MCP_DIRECT_URL=http://mcp-server:8080/mcp" \
        -e "MCP_GOVERNED_URL=http://kong:8000/mcp" \
        -e "RESULTS_SUBDIR=${RESULTS_SUBDIR}" \
        -e "BRIDGE_SHARED_SECRET=${BRIDGE_SHARED_SECRET:-}" \
        k6 run /scripts/latency.js
    k6_rc=$?
  fi
  set -e

  spans_end=$(wc -c < results/spans.jsonl | tr -d ' ')
  if is_governed_target "$target"; then
    jaeger_mem_end=$(jaeger_memory_mb) || jaeger_mem_end=""
  fi

  if [[ ! -f "$out_path" ]]; then
    echo "ERROR: loadgen finished (rc=$k6_rc) but $out_path was not written" >&2
    exit 1
  fi

  # Patch spans_bytes_end / jaeger memory; enforce abort on non-zero k6 or incomplete metrics.
  export OUT_PATH="$out_path" K6_RC="$k6_rc" SPANS_END="$spans_end" ITERATIONS="$iterations"
  export JAEGER_MEM_END="${jaeger_mem_end}"
  python3 - <<'PY'
import json, os
path = os.environ["OUT_PATH"]
with open(path, encoding="utf-8") as f:
    data = json.load(f)
meta = data.setdefault("run_metadata", {})
meta["spans_bytes_end"] = int(os.environ["SPANS_END"])
end = os.environ.get("JAEGER_MEM_END", "").strip()
if end:
    meta["jaeger_memory_mb_end"] = float(end)
status = data.get("status") or meta.get("status") or "complete"
reason = meta.get("abort_reason") or meta.get("suspect_reason")
k6_rc = int(os.environ["K6_RC"])
iterations = int(os.environ["ITERATIONS"])
if k6_rc != 0:
    status = "aborted"
    reason = f"k6 exit status {k6_rc}" + (f"; {reason}" if reason else "")
main = ((data.get("metrics") or {}).get("ep_list_tables{phase:main}") or {}).get("values") or {}
count = main.get("count")
if status not in ("aborted", "suspect") and count != iterations:
    status = "aborted"
    reason = f"ep_list_tables{{phase:main}}.count={count} != ITERATIONS={iterations}"
if status not in ("aborted", "suspect") and meta.get("main_scenario_duration_s") is None:
    status = "aborted"
    reason = "main_scenario_duration_s is null"
data["status"] = status
meta["status"] = status
if reason:
    if status == "suspect":
        meta["suspect_reason"] = reason
    else:
        meta["abort_reason"] = reason
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
print(status)
if reason:
    print(reason)
PY

  status=$(jq -r '.status' "$out_path")
  export INDEX_META="$meta" INDEX_PATH="$out_path" INDEX_STATUS="$status"
  export INDEX_FILE="results/${RESULTS_SUBDIR}/index.jsonl"
  python3 - <<'PY'
import json, os
meta = json.loads(os.environ["INDEX_META"])
row = {
  "run_id": meta["run_id"],
  "timestamp_utc": meta["timestamp_utc"],
  "target": meta["target"],
  "vus": meta["vus"],
  "iterations": meta["iterations"],
  "git_commit": meta["git_commit"],
  "git_dirty": meta["git_dirty"],
  "notes": meta.get("notes", ""),
  "filename": os.environ["INDEX_PATH"],
  "status": os.environ["INDEX_STATUS"],
  "repeat_index": meta.get("repeat_index"),
  "repeat_group_id": meta.get("repeat_group_id"),
}
with open(os.environ["INDEX_FILE"], "a", encoding="utf-8") as f:
    f.write(json.dumps(row, separators=(",", ":")) + "\n")
PY

  echo "Wrote $out_path status=$status" >&2
  if [[ "$status" == "aborted" ]]; then
    echo "REFUSE: run aborted — see $out_path" >&2
    exit 1
  fi
  if [[ "$status" == "suspect" ]]; then
    echo "WARNING: run marked suspect — archived and continuing (see $out_path)" >&2
  fi
  printf '%s\n' "$out_path"
}

run_config() {
  local target="$1" vus="$2" iterations="$3"
  local group_id i
  group_id="$(date -u +%Y%m%dT%H%M%SZ)-${target}-vus${vus}-iter${iterations}"
  for i in $(seq 1 "$REPEATS"); do
    run_one "$target" "$vus" "$iterations" "$i" "$group_id"
    if [[ "$i" -lt "$REPEATS" ]]; then
      echo "settle 5s between repeats…" >&2
      sleep 5
    fi
  done
}

# Pre-sweep / pre-session telemetry preparation.
if [[ "$TELEMETRY_RESET_MODE" == "once" ]]; then
  : # full reset happens on first governed run_one
elif [[ "$SWEEP" -eq 1 ]]; then
  # Soft clean start for sweeps without the opt-in full reset.
  restart_jaeger_once
fi

if [[ "$SWEEP" -eq 1 ]]; then
  case "$GATEWAY_FILTER" in
    both)   SWEEP_TARGETS=(direct kong-passthrough kong-governed apisix-passthrough apisix-governed) ;;
    kong)   SWEEP_TARGETS=(direct kong-passthrough kong-governed) ;;
    apisix) SWEEP_TARGETS=(direct apisix-passthrough apisix-governed) ;;
  esac
  if [[ -n "$VUS" ]]; then
    SWEEP_VUS=("$VUS")
  else
    SWEEP_VUS=(1 10 50)
  fi
  for target in "${SWEEP_TARGETS[@]}"; do
    for vus in "${SWEEP_VUS[@]}"; do
      run_config "$target" "$vus" "$ITERATIONS"
      echo "settle 5s…" >&2
      sleep 5
    done
  done
  echo >&2
  echo "== sweep complete — see results/runs/index.jsonl ==" >&2
else
  run_config "$TARGET" "$VUS" "$ITERATIONS"
fi
