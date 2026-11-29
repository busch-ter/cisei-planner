$ErrorActionPreference = "Stop"
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    python -m pip wheel --no-deps --wheel-dir dist ./client_sdk
    if ($LASTEXITCODE -ne 0) { throw "SDK wheel build failed" }
} finally { Pop-Location }
