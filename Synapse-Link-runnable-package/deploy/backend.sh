#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-$HOME/apps/ai-learning-workspace}"
NODE_DIR="${NODE_DIR:-$HOME/opt/node-v22.23.1-linux-x64/bin}"
BACKEND_URL="${BACKEND_URL:-http://127.0.0.1:3001}"
PUBLIC_URL="${PUBLIC_URL:-http://127.0.0.1:${GATEWAY_PORT:-8080}}"
export PATH="$HOME/bin:$NODE_DIR:$PATH"

BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIR="$APP_DIR/frontend"
RUN_DIR="$APP_DIR/run"
LOG_DIR="$APP_DIR/logs"
BACKEND_PIDFILE="$RUN_DIR/backend.pid"
GATEWAY_PIDFILE="$RUN_DIR/gateway.pid"

mkdir -p "$RUN_DIR" "$LOG_DIR" "$BACKEND_DIR/uploads"

say() {
  printf '[backend] %s\n' "$*"
}

die() {
  printf '[backend] ERROR: %s\n' "$*" >&2
  exit 1
}

require_file() {
  [[ -f "$1" ]] || die "Missing required file: $1"
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || die "Missing command: $1"
}

pid_is_running() {
  [[ -f "$1" ]] || return 1
  local pid
  pid="$(cat "$1")"
  [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null
}

stop_service() {
  local name="$1"
  local pidfile="$2"
  if ! pid_is_running "$pidfile"; then
    rm -f "$pidfile"
    say "$name is already stopped"
    return
  fi

  local pid
  pid="$(cat "$pidfile")"
  say "Stopping $name (pid $pid)"
  kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null || true
  for _ in {1..20}; do
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.25
  done
  if kill -0 "$pid" 2>/dev/null; then
    kill -KILL -- "-$pid" 2>/dev/null || kill -KILL "$pid" 2>/dev/null || true
  fi
  rm -f "$pidfile"
}

wait_for_url() {
  local name="$1"
  local url="$2"
  local pidfile="$3"
  for _ in {1..60}; do
    if curl -fsS --max-time 2 "$url" >/dev/null 2>&1; then
      say "$name is ready: $url"
      return 0
    fi
    if ! pid_is_running "$pidfile"; then
      say "$name exited during startup"
      return 1
    fi
    sleep 1
  done
  say "$name did not become ready within 60 seconds"
  return 1
}

prepare() {
  require_command node
  require_command npm
  require_command npx
  require_file "$BACKEND_DIR/package-lock.json"
  require_file "$FRONTEND_DIR/package-lock.json"

  say 'Installing backend dependencies'
  (
    cd "$BACKEND_DIR"
    # hyperframes currently pulls an ONNX installer that fails on redirected
    # downloads. Core server features use remote providers, so install packages
    # first and generate the required Prisma client explicitly.
    npm ci --ignore-scripts --no-audit --no-fund
    npx prisma generate
    if [[ ! -s prisma/dev.db ]]; then
      say 'Creating initial database schema'
      npx prisma db push --skip-generate
    fi
  )

  say 'Installing and building frontend'
  (
    cd "$FRONTEND_DIR"
    npm ci --no-audit --no-fund
    npm run build:web
  )
}

start() {
  require_command node
  require_command npm
  require_command npx
  require_command curl
  require_command setsid
  require_file "$BACKEND_DIR/.env"
  require_file "$BACKEND_DIR/node_modules/.prisma/client/default.js"
  require_file "$FRONTEND_DIR/dist/index.html"
  require_file "$APP_DIR/scripts/production-gateway.mjs"

  stop_service gateway "$GATEWAY_PIDFILE"
  stop_service backend "$BACKEND_PIDFILE"

  say 'Starting API server'
  (
    cd "$BACKEND_DIR"
    nohup setsid env NODE_ENV=production npm start \
      > "$LOG_DIR/backend.log" 2>&1 < /dev/null &
    echo $! > "$BACKEND_PIDFILE"
  )
  if ! wait_for_url backend "$BACKEND_URL/health" "$BACKEND_PIDFILE"; then
    tail -n 100 "$LOG_DIR/backend.log" >&2 || true
    die 'Backend startup failed'
  fi

  say 'Starting public gateway'
  (
    cd "$APP_DIR"
    nohup setsid env NODE_ENV=production GATEWAY_PORT="${GATEWAY_PORT:-8080}" \
      node scripts/production-gateway.mjs \
      > "$LOG_DIR/gateway.log" 2>&1 < /dev/null &
    echo $! > "$GATEWAY_PIDFILE"
  )
  if ! wait_for_url gateway "$PUBLIC_URL/health" "$GATEWAY_PIDFILE"; then
    tail -n 100 "$LOG_DIR/gateway.log" >&2 || true
    die 'Gateway startup failed'
  fi
}

stop() {
  stop_service gateway "$GATEWAY_PIDFILE"
  stop_service backend "$BACKEND_PIDFILE"
}

status() {
  local failed=0
  if pid_is_running "$BACKEND_PIDFILE" && curl -fsS --max-time 2 "$BACKEND_URL/health" >/dev/null; then
    say "backend: running (pid $(cat "$BACKEND_PIDFILE"))"
  else
    say 'backend: stopped or unhealthy'
    failed=1
  fi
  if pid_is_running "$GATEWAY_PIDFILE" && curl -fsS --max-time 2 "$PUBLIC_URL/health" >/dev/null; then
    say "gateway: running (pid $(cat "$GATEWAY_PIDFILE"))"
  else
    say 'gateway: stopped or unhealthy'
    failed=1
  fi
  return "$failed"
}

logs() {
  touch "$LOG_DIR/backend.log" "$LOG_DIR/gateway.log"
  tail -n "${LOG_LINES:-120}" "$LOG_DIR/backend.log" "$LOG_DIR/gateway.log"
}

usage() {
  cat <<'EOF'
Usage: deploy/backend.sh <command>

Commands:
  prepare   Install dependencies and build the frontend
  start     Start backend + public gateway
  stop      Stop backend + public gateway
  restart   Stop and start all services
  status    Show process and health status
  logs      Show recent logs (set LOG_LINES to change the line count)
  deploy    Run prepare, then restart

The backend applies its additive runtime schema checks during startup. This
script deliberately does not run `prisma db push`, because the database also
contains runtime-managed tables that are not declared in schema.prisma.

Optional Judge0, Qdrant and local BGE services are not started by this script.
EOF
}

case "${1:-start}" in
  prepare) prepare ;;
  start) start ;;
  stop) stop ;;
  restart) start ;;
  status) status ;;
  logs) logs ;;
  deploy) prepare; start ;;
  help|-h|--help) usage ;;
  *) usage; exit 2 ;;
esac
