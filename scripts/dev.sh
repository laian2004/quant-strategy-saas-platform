#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PIDS=()

cleanup() {
  for p in "${PIDS[@]:-}"; do
    kill "$p" >/dev/null 2>&1 || true
  done
}
trap cleanup EXIT INT TERM

PYTHON_BIN="python3"
if [ -x "$ROOT/backend/.venv/bin/python" ]; then
  PYTHON_BIN="$ROOT/backend/.venv/bin/python"
fi

(cd "$ROOT/backend" && "$PYTHON_BIN" -m uvicorn app.main:app --reload) &
PIDS+=("$!")

(cd "$ROOT/frontend" && npm run dev) &
PIDS+=("$!")

wait
