#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

PID_FILE="${ASR_PID_FILE:-asr.pid}"

if [[ ! -f "$PID_FILE" ]]; then
  echo "ASR service is not running"
  exit 0
fi

PID="$(cat "$PID_FILE")"
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  echo "Stopped ASR service with PID $PID"
else
  echo "ASR service PID $PID is not alive"
fi
rm -f "$PID_FILE"
