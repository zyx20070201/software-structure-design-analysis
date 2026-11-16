#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

HOST="${ASR_HOST:-127.0.0.1}"
PORT="${ASR_PORT:-18765}"
LOG_FILE="${ASR_LOG_FILE:-asr.log}"
PID_FILE="${ASR_PID_FILE:-asr.pid}"
export ASR_MODEL_SIZE="${ASR_MODEL_SIZE:-base}"
export ASR_DEVICE="${ASR_DEVICE:-cpu}"
export ASR_COMPUTE_TYPE="${ASR_COMPUTE_TYPE:-int8}"
export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export HF_HUB_DISABLE_XET="${HF_HUB_DISABLE_XET:-1}"

if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "ASR service is already running with PID $(cat "$PID_FILE")"
  exit 0
fi

source .venv/bin/activate
nohup uvicorn server:app --host "$HOST" --port "$PORT" > "$LOG_FILE" 2>&1 &
echo "$!" > "$PID_FILE"
echo "ASR service started on http://$HOST:$PORT with PID $(cat "$PID_FILE")"
