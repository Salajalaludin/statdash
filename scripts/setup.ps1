$ErrorActionPreference = "Stop"

Write-Host "Setting up StatDash backend..."
python -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements-dev.txt -c backend/requirements-lock.txt

Write-Host "Setting up StatDash frontend..."
Push-Location frontend
npm ci
Pop-Location

Write-Host "StatDash is ready. Run scripts/start-dev.ps1 to start both services."
