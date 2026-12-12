#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "[robotos-motion-workshop] Setting up Python environment for macOS/Linux..."

if command -v uv >/dev/null 2>&1; then
  echo "[setup] Using uv to create .venv (Python 3.12)..."
  uv venv --python 3.12 .venv || uv venv .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  PY="${PYTHON:-python3}"
  if ! command -v "$PY" >/dev/null 2>&1; then
    echo "ERROR: python3 not found. Install Python 3.10+ (https://python.org) or uv (https://astral.sh/uv)." >&2
    exit 1
  fi
  echo "[setup] Creating .venv with $PY..."
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
fi

echo ""
echo "[setup] Running pre-flight diagnostics (doctor.py)..."
.venv/bin/python doctor.py || true

echo ""
echo "Setup complete! Activate the environment before running labs:"
echo "  source .venv/bin/activate"
