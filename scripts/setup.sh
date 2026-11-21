#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
required="3.12"

version_of() {
  "$@" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || true
}

python=""
for candidate in python3.12 python3 python; do
  if command -v "$candidate" >/dev/null 2>&1 && [ "$(version_of "$candidate")" = "$required" ]; then
    python="$candidate"
    break
  fi
done
if [ -z "$python" ]; then
  echo "StatDash needs Python $required (found: $(version_of python3 || true))." >&2
  echo "Install Python $required and run this script again." >&2
  exit 1
fi

echo "Setting up StatDash backend with $python..."
if [ -x backend/.venv/bin/python ] && [ "$(version_of backend/.venv/bin/python)" != "$required" ]; then
  echo "Existing backend/.venv uses another Python version; recreating it with $required."
  "$python" -m venv --clear backend/.venv
elif [ ! -x backend/.venv/bin/python ]; then
  "$python" -m venv backend/.venv
fi
backend/.venv/bin/python -m pip install -r backend/requirements-dev.txt -c backend/requirements-lock.txt
(cd frontend && npm ci)
echo "StatDash is ready. Run scripts/start-dev.sh."
