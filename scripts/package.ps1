$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
& python (Join-Path $PSScriptRoot "package_release.py")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Release package is ready in $Root\release"
