# One-shot: upgrade pip tooling, install backend deps (works better on Python 3.12+ / 3.13).
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $RepoRoot "backend")
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
Write-Host "Done. Start API with: python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Green
