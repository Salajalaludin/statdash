$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")

Start-Process -FilePath (Join-Path $root "backend/.venv/Scripts/python.exe") -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--app-dir", "backend" -WorkingDirectory $root -WindowStyle Hidden
Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory (Join-Path $root "frontend") -WindowStyle Hidden

Write-Host "StatDash is starting at http://localhost:5173"

