#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -x backend/.venv/bin/python ]; then
  echo "backend/.venv is missing. Run scripts/setup.sh first." >&2
  exit 1
fi
if ! backend/.venv/bin/python -c 'import sys; sys.path.insert(0, "backend"); import app.main'; then
  echo "The backend cannot start (see the error above). Run scripts/setup.sh to rebuild backend/.venv." >&2
  exit 1
fi

trap 'kill 0' EXIT
backend/.venv/bin/python -m uvicorn app.main:app --reload --app-dir backend &
(cd frontend && npm run dev) &
wait
