# Run neuroflow_app on the default emulator with API pointing at host :8000.
# Requires: API running on PC port 8000, emulator booted (adb devices).
$RepoRoot = Split-Path -Parent $PSScriptRoot
$env:ANDROID_HOME = Join-Path $RepoRoot "android-sdk"
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
if (-not (Test-Path "$env:JAVA_HOME\bin\java.exe")) {
  Write-Warning "JAVA_HOME not found at Android Studio jbr. Install Android Studio or set JAVA_HOME."
}
$env:PATH = "$env:JAVA_HOME\bin;$env:ANDROID_HOME\platform-tools;$env:PATH"
$FlutterBin = Join-Path $RepoRoot "tools\flutter\bin"

Set-Location (Join-Path $RepoRoot "neuroflow_app")
$dev = & "$FlutterBin\flutter.bat" devices --machine | ConvertFrom-Json
$emu = $dev | Where-Object { $_.targetPlatform -eq "android-x64" -and $_.emulator -eq $true } | Select-Object -First 1
$id = if ($emu) { $emu.id } else { "emulator-5554" }
Write-Host "Using device: $id" -ForegroundColor Cyan
& "$FlutterBin\flutter.bat" run -d $id --dart-define=NEUROFLOW_API=http://10.0.2.2:8000
