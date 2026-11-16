#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
export APP_DIR

BACKEND="$APP_DIR/deploy/backend.sh"
JUDGE0="$APP_DIR/deploy/judge0.sh"
ASR_DIR="$APP_DIR/services/faster-whisper-asr"
ASR_URL="${ASR_URL:-http://127.0.0.1:18765}"
PUBLIC_URL="${PUBLIC_URL:-http://127.0.0.1:${GATEWAY_PORT:-8080}}"

say() {
  printf '[all] %s\n' "$*"
}

die() {
  printf '[all] ERROR: %s\n' "$*" >&2
  exit 1
}

wait_for_url() {
  local name="$1"
  local url="$2"
  local attempts="${3:-90}"

  for ((i = 1; i <= attempts; i++)); do
    if curl -fsS --max-time 3 "$url" >/dev/null 2>&1; then
      say "$name is ready: $url"
      return 0
    fi
    sleep 1
  done

  return 1
}

start_asr() {
  [[ -x "$ASR_DIR/.venv/bin/python" ]] || die \
    "Faster Whisper environment is missing: $ASR_DIR/.venv"
  "$ASR_DIR/start.sh"
  if ! wait_for_url 'ASR' "$ASR_URL/health" 90; then
    tail -n 100 "$ASR_DIR/asr.log" >&2 || true
    die 'ASR failed to become healthy'
  fi
}

start_all() {
  command -v curl >/dev/null 2>&1 || die 'curl is required'
  say 'Starting Judge0'
  "$JUDGE0" start
  say 'Starting Faster Whisper ASR'
  start_asr
  say 'Starting API backend and public gateway'
  "$BACKEND" start
  wait_for_url 'public gateway' "$PUBLIC_URL/health" 10 || die 'gateway is unhealthy'
  say "All services are ready. Open: $PUBLIC_URL/"
}

stop_all() {
  say 'Stopping API backend and public gateway'
  "$BACKEND" stop || true
  say 'Stopping Faster Whisper ASR'
  "$ASR_DIR/stop.sh" || true
  say 'Stopping Judge0'
  "$JUDGE0" stop || true
}

status_all() {
  local failed=0
  "$BACKEND" status || failed=1
  "$JUDGE0" status || failed=1
  if curl -fsS --max-time 3 "$ASR_URL/health" >/dev/null 2>&1; then
    say "asr: healthy ($ASR_URL)"
  else
    say 'asr: stopped or unhealthy'
    failed=1
  fi
  return "$failed"
}

show_logs() {
  "$BACKEND" logs || true
  docker compose -f "$APP_DIR/docker-compose.judge0.yml" logs \
    --tail=120 judge0-server judge0-worker || true
  printf '\n==> %s <==\n' "$ASR_DIR/asr.log"
  tail -n 120 "$ASR_DIR/asr.log" || true
}

case "${1:-start}" in
  prepare)
    "$BACKEND" prepare
    ;;
  start)
    start_all
    ;;
  stop)
    stop_all
    ;;
  restart)
    stop_all
    start_all
    ;;
  status)
    status_all
    ;;
  logs)
    show_logs
    ;;
  *)
    echo "Usage: $0 {prepare|start|stop|restart|status|logs}" >&2
    exit 2
    ;;
esac
