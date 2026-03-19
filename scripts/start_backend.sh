#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8508}"

if ! command -v python >/dev/null 2>&1; then
  echo "python 未安装，无法启动后端。"
  exit 1
fi

if ! python -c "import fastapi, sqlalchemy, uvicorn" >/dev/null 2>&1; then
  echo "后端依赖未安装，先运行: pip install -r requirements.txt"
  exit 1
fi

echo "启动 FastAPI 后端: http://${HOST}:${PORT}"
exec python -m uvicorn app.main:app --host "$HOST" --port "$PORT"
