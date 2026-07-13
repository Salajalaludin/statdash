#!/usr/bin/env bash
set -euo pipefail
trap 'kill 0' EXIT
backend/.venv/bin/python -m uvicorn app.main:app --reload --app-dir backend &
(cd frontend && npm run dev) &
wait

