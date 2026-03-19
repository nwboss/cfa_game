#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_SCRIPT="$ROOT_DIR/scripts/start_backend.sh"
FRONTEND_SCRIPT="$ROOT_DIR/scripts/start_frontend.sh"

cleanup() {
  if [ -n "${BACKEND_PID:-}" ] && kill -0 "$BACKEND_PID" >/dev/null 2>&1; then
    kill "$BACKEND_PID" >/dev/null 2>&1 || true
  fi
}

trap cleanup EXIT INT TERM

"$BACKEND_SCRIPT" &
BACKEND_PID=$!

sleep 2

echo "后端已尝试启动，继续启动前端..."
"$FRONTEND_SCRIPT"
