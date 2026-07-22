#!/usr/bin/env bash
set -euo pipefail
python3 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements-dev.txt -c backend/requirements-lock.txt
(cd frontend && npm ci)
echo "StatDash is ready. Run scripts/start-dev.sh."
