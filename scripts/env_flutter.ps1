# Dot-source this file so Flutter from this repo is on PATH for the current shell:
#   . D:\NeuroFlow\scripts\env_flutter.ps1
#
# Optional: override with $env:FLUTTER_ROOT before dot-sourcing (must contain a `bin` folder).

$RepoRoot = Split-Path -Parent $PSScriptRoot
$DefaultFlutter = Join-Path $RepoRoot "tools\flutter"

if (-not $env:FLUTTER_ROOT) {
  $env:FLUTTER_ROOT = $DefaultFlutter
}

$FlutterBin = Join-Path $env:FLUTTER_ROOT "bin"
if (-not (Test-Path (Join-Path $FlutterBin "flutter.bat"))) {
  Write-Warning "Flutter not found at $FlutterBin — install SDK or set FLUTTER_ROOT."
} else {
  $env:PATH = "$FlutterBin;$env:PATH"
  Write-Host "PATH updated: Flutter from $FlutterBin" -ForegroundColor Green
}
