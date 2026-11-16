#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-$HOME/apps/ai-learning-workspace}"
exec "$APP_DIR/deploy/backend.sh" start
