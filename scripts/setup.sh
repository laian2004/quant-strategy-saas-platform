#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 not found"
  exit 1
fi
if ! command -v npm >/dev/null 2>&1; then
  echo "[ERROR] npm not found"
  exit 1
fi

(cd "$ROOT/backend" && python3 -m venv .venv && source .venv/bin/activate && pip install -U pip && pip install -r requirements.txt)
(cd "$ROOT/frontend" && npm install)
