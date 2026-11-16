#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="${APP_DIR:-$HOME/apps/ai-learning-workspace}"
COMPOSE_FILE="$APP_DIR/docker-compose.judge0.yml"
JUDGE0_URL="${JUDGE0_URL:-http://127.0.0.1:2358}"
export PATH="$HOME/bin:$PATH"

compose() {
  docker compose -f "$COMPOSE_FILE" "$@"
}

require_docker() {
  command -v docker >/dev/null 2>&1 || {
    echo 'Docker is not installed.' >&2
    exit 1
  }
  docker info >/dev/null 2>&1 || {
    echo 'Docker daemon is not available to the current user.' >&2
    exit 1
  }
}

start() {
  require_docker
  compose up -d judge0-db judge0-redis
  for _ in {1..60}; do
    if compose exec -T judge0-db pg_isready -U judge0 -d judge0 >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
  compose up -d judge0-server judge0-worker
  for _ in {1..90}; do
    if curl -fsS --max-time 3 "$JUDGE0_URL/about" >/dev/null 2>&1; then
      echo "Judge0 is ready: $JUDGE0_URL"
      return
    fi
    sleep 1
  done
  compose ps
  compose logs --tail=100 judge0-server judge0-worker
  echo 'Judge0 did not become ready in time.' >&2
  exit 1
}

case "${1:-status}" in
  start) start ;;
  restart) require_docker; compose down; start ;;
  stop) require_docker; compose down ;;
  status) require_docker; compose ps ;;
  logs) require_docker; compose logs --tail=200 -f judge0-server judge0-worker ;;
  *) echo "Usage: $0 {start|restart|stop|status|logs}" >&2; exit 2 ;;
esac
