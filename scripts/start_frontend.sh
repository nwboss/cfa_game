#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FRONTEND_DIR="$ROOT_DIR/frontend"

cd "$FRONTEND_DIR"

if ! command -v npm >/dev/null 2>&1; then
  echo "npm 未安装，无法启动前端。"
  exit 1
fi

if [ ! -d node_modules ]; then
  echo "前端依赖未安装，先运行: cd frontend && npm install"
  exit 1
fi

echo "启动 Uni-app 前端开发服务..."
exec npm run dev:h5
