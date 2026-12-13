#!/usr/bin/env bash
# Offline Classroom Wheelhouse Helper (macOS / Linux)
#
# 1) Instructor (while online): download all wheels into ./wheels/ for USB distribution
#      ./setup-offline.sh --pack
#
# 2) Student (100% offline classroom): install from ./wheels/ with zero internet
#      ./setup-offline.sh
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
WHEELS_DIR="$ROOT_DIR/wheels"

if [[ "${1:-}" == "--pack" ]]; then
  echo "[offline-pack] Downloading all macOS/Linux wheels into $WHEELS_DIR ..."
  mkdir -p "$WHEELS_DIR"
  "$PYTHON_BIN" -m pip download -r requirements.txt -d "$WHEELS_DIR"
  echo "[offline-pack] Ready! Copy this folder (including wheels/) onto USB drives for students."
  exit 0
fi

if [[ ! -d "$WHEELS_DIR" ]] || [[ -z "$(ls -A "$WHEELS_DIR" 2>/dev/null)" ]]; then
  echo "[offline-setup] ERROR: $WHEELS_DIR not found or empty."
  echo "  Run './setup-offline.sh --pack' while online first, or run './setup.sh' with internet."
  exit 1
fi

echo "[offline-setup] Creating .venv and installing 100% offline from $WHEELS_DIR ..."
"$PYTHON_BIN" -m venv .venv
".venv/bin/python" -m pip install --no-index --find-links="$WHEELS_DIR" -r requirements.txt
".venv/bin/python" doctor.py || true
echo "[offline-setup] Done! Launch examples with: ./run.sh"
