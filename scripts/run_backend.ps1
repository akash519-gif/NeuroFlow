# Start NeuroFlow API from repo root (after: pip install -r backend/requirements.txt).
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $RepoRoot "backend")
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
