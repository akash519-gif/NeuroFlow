# Save a PNG from a short-lived URL returned by Figma MCP get_screenshot / get_design_context.
# Usage: .\fetch_figma_mcp_png.ps1 -Url "https://..." -OutFile "..\neuroflow_app\assets\images\card_om_hero.png"
param(
    [Parameter(Mandatory = $true)][string]$Url,
    [Parameter(Mandatory = $true)][string]$OutFile
)
$dir = Split-Path -Parent $OutFile
if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
Invoke-WebRequest -Uri $Url -OutFile $OutFile -UseBasicParsing
Write-Host "Wrote $OutFile"
