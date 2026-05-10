# Deletes SQLite DB so the next API run recreates tables with current schema.
$RepoRoot = Split-Path -Parent $PSScriptRoot
$db = Join-Path $RepoRoot "backend\neuroflow.db"
if (Test-Path $db) {
  Remove-Item -Force $db
  Write-Host "Removed $db" -ForegroundColor Green
} else {
  Write-Host "No database at $db (nothing to delete)." -ForegroundColor Yellow
}
