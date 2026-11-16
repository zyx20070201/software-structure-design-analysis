#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required. Please install Node.js 18+ first."
  exit 1
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "npm is required. Please install npm first."
  exit 1
fi

if [ ! -f "$BACKEND_DIR/.env" ]; then
  echo "Missing backend/.env. The runtime package is incomplete."
  exit 1
fi

if [ ! -f "$ROOT_DIR/frontend/dist/index.html" ]; then
  echo "Missing frontend/dist/index.html. Please rebuild frontend before starting."
  exit 1
fi

echo "==> Synapse-Link runtime package"
echo "==> Root: $ROOT_DIR"

cd "$BACKEND_DIR"

if [ ! -d "$BACKEND_DIR/node_modules" ]; then
  echo "==> Installing backend dependencies..."
  npm install
fi

echo "==> Generating Prisma client..."
npx prisma generate

export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-3001}"
export CORS_ALLOWED_ORIGINS="${CORS_ALLOWED_ORIGINS:-http://localhost:8080,http://127.0.0.1:8080,http://118.178.121.167:8080}"

echo "==> Starting backend on http://${HOST}:${PORT}"
npm start &
BACKEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" "$GATEWAY_PID" >/dev/null 2>&1 || true
}
trap cleanup INT TERM EXIT

cd "$ROOT_DIR"
export GATEWAY_HOST="${GATEWAY_HOST:-0.0.0.0}"
export GATEWAY_PORT="${GATEWAY_PORT:-8080}"
export BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
export BACKEND_PORT="${BACKEND_PORT:-3001}"

echo "==> Starting web gateway on http://localhost:${GATEWAY_PORT}"
node scripts/production-gateway.mjs &
GATEWAY_PID=$!

echo
echo "Synapse-Link is starting."
echo "Open: http://localhost:${GATEWAY_PORT}"
echo "Demo account: demo"
echo "Demo password: Zyx070201"
echo

wait "$BACKEND_PID" "$GATEWAY_PID"
