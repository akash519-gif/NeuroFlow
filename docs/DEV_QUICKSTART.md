# NeuroFlow — developer quickstart (Flutter, Android emulator, API, simulator)

**Step-by-step happy path (Connect Device → meditation → report):** [HAPPY_PATH_ANDROID_TEST.md](HAPPY_PATH_ANDROID_TEST.md)

## 1. Flutter in this repo (PATH)

A Flutter SDK lives at **`tools/flutter/`** (project root). Use it without a global install:

**PowerShell (current window only):**

```powershell
cd D:\NeuroFlow
. .\scripts\env_flutter.ps1
flutter --version
flutter doctor
```

To use a different install, set **`FLUTTER_ROOT`** before dot-sourcing `env_flutter.ps1`.

## 2. Android emulator

1. Install **Android Studio**: https://developer.android.com/studio  
2. Open **SDK Manager** → install **Android SDK**, **Platform Tools**, and at least one **system image** (e.g. Pixel + API 34).  
3. Open **Device Manager** → **Create Device** → finish the wizard (this creates an **AVD**).

**Environment (PowerShell, adjust paths if yours differ):**

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
$env:PATH = "$env:ANDROID_HOME\platform-tools;$env:ANDROID_HOME\emulator;$env:PATH"
```

**List AVDs and start one:**

```powershell
& "$env:ANDROID_HOME\emulator\emulator.exe" -list-avds
& "$env:ANDROID_HOME\emulator\emulator.exe" -avd YOUR_AVD_NAME
```

Wait until the home screen appears, then run the app (next section).

## 3. Run the Flutter app (`neuroflow_app`)

```powershell
cd D:\NeuroFlow
. .\scripts\env_flutter.ps1
cd neuroflow_app
flutter pub get
```

**Physical device / emulator attached — normal run:**

```powershell
flutter devices
flutter run
```

**Android emulator talking to API on your PC** (emulator `localhost` is `10.0.2.2`):

```powershell
flutter run --dart-define=NEUROFLOW_API=http://10.0.2.2:8000
```

**Windows desktop / Chrome** (API on same machine):

```powershell
flutter run -d windows --dart-define=NEUROFLOW_API=http://127.0.0.1:8000
```

## 4. Run the backend API

```powershell
cd D:\NeuroFlow\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r ..\backend\requirements.txt
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Or from repo root: **`.\scripts\run_backend.ps1`** (after venv + pip as above).

Swagger: http://127.0.0.1:8000/docs  

## 5. Reset SQLite (`neuroflow.db`)

After schema changes or corrupted local data:

```powershell
cd D:\NeuroFlow
.\scripts\reset_neuroflow_db.ps1
```

## 6. Interactive EEG simulator (no headset)

CLI to drive **presets** or **custom band weights** against either **local PRD classification** or the **live HTTP API**.

From **repo root**:

```powershell
cd D:\NeuroFlow
.\backend\.venv\Scripts\Activate.ps1   # if you use the venv
python tools\interactive_eeg_simulator.py --help
```

**Local mode** (no server; uses `EmotionClassifier` in-process):

```powershell
python tools\interactive_eeg_simulator.py local
```

**API mode** (needs uvicorn on port 8000; full session + `/eeg/analyze`):

```powershell
python tools\interactive_eeg_simulator.py api --base http://127.0.0.1:8000
```

**Automated checks** (classifier + HTTP smoke if server up):

```powershell
python tools\interactive_eeg_simulator.py validate --base http://127.0.0.1:8000
```

In the menu, pick a preset (stressed / active / calm / deep / baseline) or enter custom relative weights for delta–gamma; each iteration generates a 10 s @ 256 Hz chunk and prints state, M.Ex, bands, and recommended audio.

## 7. Tests (backend)

```powershell
cd D:\NeuroFlow\backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r ..\requirements-dev.txt
pytest tests\ -q
```

**Automated simulator checks** (optional HTTP smoke — start API first for full run):

```powershell
cd D:\NeuroFlow
python tools\interactive_eeg_simulator.py validate
python tools\interactive_eeg_simulator.py validate --base http://127.0.0.1:8000
```
