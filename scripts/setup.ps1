$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$required = "3.12"
$venv = Join-Path $root "backend/.venv"
$venvPython = Join-Path $venv "Scripts/python.exe"

function Get-PythonVersion([string[]]$command) {
    # A missing interpreter writes to stderr; under "Stop" that would abort the whole script.
    $ErrorActionPreference = "Continue"
    try {
        $exe = $command[0]
        $prefix = @($command | Select-Object -Skip 1)
        $version = & $exe @prefix -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
        if ($LASTEXITCODE -eq 0) { return "$version".Trim() }
    } catch {}
    return $null
}

# Prefer the Windows launcher's 3.12, then whatever "python" is, but only if it is 3.12.
$python = $null
$found = @()
foreach ($candidate in @(@("py", "-$required"), @("python"))) {
    $version = Get-PythonVersion $candidate
    if ($version) { $found += "$($candidate -join ' ') -> $version" }
    if ($version -eq $required) { $python = $candidate; break }
}
if (-not $python) {
    $seen = if ($found) { $found -join "; " } else { "no Python found" }
    throw "StatDash needs Python $required ($seen). Install Python $required from python.org and run this script again."
}

Write-Host "Setting up StatDash backend with $($python -join ' ') ($required)..."
$pythonArgs = @($python | Select-Object -Skip 1)
if (Test-Path $venvPython) {
    $venvVersion = Get-PythonVersion @($venvPython)
    if ($venvVersion -ne $required) {
        Write-Host "Existing backend/.venv uses Python $venvVersion; recreating it with $required."
        & $python[0] @pythonArgs -m venv --clear $venv
    }
} else {
    & $python[0] @pythonArgs -m venv $venv
}
& $venvPython -m pip install -r (Join-Path $root "backend/requirements-dev.txt") -c (Join-Path $root "backend/requirements-lock.txt")
if ($LASTEXITCODE -ne 0) { throw "Installing backend dependencies failed." }

Write-Host "Setting up StatDash frontend..."
Push-Location (Join-Path $root "frontend")
try {
    npm ci
    if ($LASTEXITCODE -ne 0) { throw "npm ci failed." }
} finally {
    Pop-Location
}

Write-Host "StatDash is ready. Run scripts/start-dev.ps1 to start both services."
