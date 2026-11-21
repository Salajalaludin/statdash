$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$python = Join-Path $root "backend/.venv/Scripts/python.exe"

# The backend runs in a hidden window, so check that it can start before hiding it.
if (-not (Test-Path $python)) {
    throw "backend/.venv is missing. Run scripts/setup.ps1 first."
}
# Windows PowerShell turns native stderr into terminating errors under "Stop"; relax it for this probe.
$ErrorActionPreference = "Continue"
$check = & $python -c "import sys; sys.path.insert(0, sys.argv[1]); import app.main; print('%d.%d' % sys.version_info[:2])" (Join-Path $root "backend") 2>&1
$exitCode = $LASTEXITCODE
$ErrorActionPreference = "Stop"
if ($exitCode -ne 0) {
    $check | ForEach-Object { Write-Host "$_" }
    throw "The backend cannot start (see the error above). Run scripts/setup.ps1 to rebuild backend/.venv."
}
if ("$($check | Select-Object -Last 1)".Trim() -ne "3.12") {
    throw "backend/.venv uses Python $($check | Select-Object -Last 1), not 3.12. Run scripts/setup.ps1 to rebuild it."
}

Start-Process -FilePath $python -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--app-dir", "backend" -WorkingDirectory $root -WindowStyle Hidden
Start-Process -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory (Join-Path $root "frontend") -WindowStyle Hidden

Write-Host "StatDash is starting at http://localhost:5173"
Write-Host "Both services run in the background. To stop them:"
Write-Host "  Get-NetTCPConnection -LocalPort 8000,5173 -State Listen | ForEach-Object { Stop-Process -Id `$_.OwningProcess }"
