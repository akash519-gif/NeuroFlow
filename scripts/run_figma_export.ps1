# Export PNGs from Figma into neuroflow_app/assets/images (requires FIGMA_ACCESS_TOKEN).
# Usage:
#   .\scripts\run_figma_export.ps1 discover
#   .\scripts\run_figma_export.ps1 export
#   .\scripts\run_figma_export.ps1 -Token "figd_..." export
param(
    [string] $Token = ""
)
$RepoRoot = Split-Path -Parent $PSScriptRoot
if ($Token) { $env:FIGMA_ACCESS_TOKEN = $Token }
Set-Location $RepoRoot
$py = Join-Path $PSScriptRoot "figma_export_neuroflow_assets.py"
if ($args.Count -eq 0) {
    Write-Host "Run: discover | export (see docs/FIGMA_ASSETS_EXPORT.md)" -ForegroundColor Yellow
    exit 1
}
python $py @args
