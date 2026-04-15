#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

PYTHON_BIN="python3"
if [ -x "$ROOT/backend/.venv/bin/python" ]; then
  PYTHON_BIN="$ROOT/backend/.venv/bin/python"
fi

(cd "$ROOT/backend" && "$PYTHON_BIN" -m compileall app tests)
if [ -x "$ROOT/backend/.venv/bin/pytest" ]; then
  (cd "$ROOT/backend" && .venv/bin/pytest -q)
else
  echo "[WARN] pytest not installed in backend virtualenv, skip tests"
fi

(cd "$ROOT/frontend" && npm run build)
