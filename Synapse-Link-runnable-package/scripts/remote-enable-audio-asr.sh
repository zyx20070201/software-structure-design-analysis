#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/home/public/apps/ai-learning-workspace}"
BACKEND_DIR="$APP_DIR/backend"
ENV_FILE="$BACKEND_DIR/.env"
ASR_URL="${ASR_URL:-http://127.0.0.1:18765}"
NODE_BIN_DIR="${NODE_BIN_DIR:-/home/public/opt/node-v22.23.1-linux-x64/bin}"

if [[ -d "$NODE_BIN_DIR" ]]; then
  export PATH="$NODE_BIN_DIR:$PATH"
fi

cd "$APP_DIR"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Missing backend .env: $ENV_FILE" >&2
  exit 1
fi

cp "$ENV_FILE" "$ENV_FILE.asr-backup-$(date +%Y%m%d%H%M%S)"

set_env_var() {
  local key="$1"
  local value="$2"
  if grep -q "^${key}=" "$ENV_FILE"; then
    sed -i "s#^${key}=.*#${key}=${value}#" "$ENV_FILE"
  else
    printf "\n%s=%s\n" "$key" "$value" >> "$ENV_FILE"
  fi
}

set_env_var "AUDIO_NOTE_PROVIDER" "faster-whisper"
set_env_var "FASTER_WHISPER_API_URL" "$ASR_URL"
set_env_var "AUDIO_NOTE_ASR_TIMEOUT_MS" "1200000"

echo "Updated ASR env:"
grep -nE "AUDIO_NOTE_PROVIDER|FASTER_WHISPER_API_URL|AUDIO_NOTE_ASR_TIMEOUT_MS" "$ENV_FILE"

echo "Stopping existing backend processes..."
pkill -f "$BACKEND_DIR/node_modules/.bin/ts-node src/index.ts" || true
pkill -f "npm start" || true
sleep 2

echo "Starting backend..."
cd "$BACKEND_DIR"
nohup npm start > backend.log 2>&1 &
echo "$!" > backend.pid
sleep 3

echo "Backend process:"
ps -ef | grep -E "ts-node src/index.ts|npm start" | grep -v grep || true

echo "Backend health:"
curl -sS --max-time 10 http://127.0.0.1:3001/health || true
echo
