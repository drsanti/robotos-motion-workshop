#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$ROOT_DIR/.venv/bin/python"

if [[ ! -x "$PY" ]]; then
  echo "Virtual environment not found. Run ./setup.sh first."
  exit 1
fi

exec "$PY" "$ROOT_DIR/run.py" "$@"
