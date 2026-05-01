# ─────────────────────────────────────────────────────────────────
# run.ps1  –  Start the SearchX FastAPI backend
#
# Usage (from the project root):
#   .\backend\run.ps1
#
# Steps:
#   1. Activate the project venv
#   2. Optionally upload data: pass -Upload flag
#   3. Start uvicorn on port 5000 with hot-reload
# ─────────────────────────────────────────────────────────────────
param(
    [switch]$Upload   # pass -Upload to run upload.py before starting the server
)

$ErrorActionPreference = "Stop"
$root   = Split-Path $PSScriptRoot -Parent
$venv   = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venv)) {
    Write-Error "Virtual environment not found at $venv`nRun: python -m venv backend\.venv  then  pip install -r backend\requirements.txt"
    exit 1
}

if ($Upload) {
    Write-Host "`n[*] Uploading Hadoop data to Elasticsearch..." -ForegroundColor Cyan
    & $venv "$PSScriptRoot\upload.py"
}

Write-Host "`n[*] Starting FastAPI on http://localhost:5000 ..." -ForegroundColor Green
& $venv -m uvicorn backend.app:app --reload --port 5000 --host 0.0.0.0
