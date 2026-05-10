# Happy-path test — Android + API (Connect Device flow)

## Features in the app

| Feature | Where | Needs API? | Notes |
|--------|--------|------------|--------|
| **Live brain activity** | **Connect Device** → live screen | **Yes** | Synthetic EEG in `neuroflow_app/lib/services/eeg_demo_signal.dart`; polls `/eeg/analyze` every ~8s. Sets `NeuroflowSession.sessionId`. |
| **Meditation (timer + Om audio + report)** | **Continue to meditation** → home → pick track → **Start** | **Partial** | Timer + audio work offline. **`/eeg/analyze` + session report** only if you opened **Connect Device** first (session id set). **Preview** → home → meditation = **no** backend EEG/report. |
| **CLI EEG simulator** | Repo `tools/interactive_eeg_simulator.py` | **Yes** | Menu presets / custom weights; hits same API as hardware would. |

**Tune synthetic EEG while testing:** Home or Live Brain → **tune icon** → **Simulator & API** (sliders + presets + API ping). **Meditation setup** step timing uses the same panel’s “ms per step” slider.

---

Use this when the **backend is running** and you want to walk through the app like a real user.

## Prerequisites

1. **API** listening on **`http://0.0.0.0:8000`** (or `http://127.0.0.1:8000` on the host).
2. **Android emulator** booted (home screen ready), or a physical device with USB debugging.
3. This repo’s **Flutter** (optional PATH trick):

   ```powershell
   cd D:\NeuroFlow
   . .\scripts\env_flutter.ps1
   ```

## 1. Start the API (keep this window open)

```powershell
cd D:\NeuroFlow\backend
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Wait for: **`Application startup complete.`**

- Docs: http://127.0.0.1:8000/docs  
- If **port 8000 is already in use**, stop the other process (Ctrl+C) or use another port and change the app URL below.

## 2. Start the Android emulator

This project can use the SDK under **`D:\NeuroFlow\android-sdk`**.

**List AVDs:**

```powershell
& D:\NeuroFlow\android-sdk\emulator\emulator.exe -list-avds
```

**Start an AVD** (example name: `neuroflow_avd`):

```powershell
& D:\NeuroFlow\android-sdk\emulator\emulator.exe -avd neuroflow_avd
```

Leave it running until the device home screen appears.

**JDK:** If `flutter doctor` complains about **JAVA_HOME**, install a JDK (17 LTS is fine), set **JAVA_HOME**, and add `%JAVA_HOME%\bin` to **PATH**. Then rebuild/run Flutter as needed.

## 3. Run the Flutter app on the emulator

The emulator does **not** use `127.0.0.1` for your PC; it uses **`10.0.2.2`**.

```powershell
cd D:\NeuroFlow\neuroflow_app
flutter devices
flutter run --dart-define=NEUROFLOW_API=http://10.0.2.2:8000
```

Pick the **emulator** device when prompted.

## 4. Happy path (Connect Device → Live EEG → Meditation → Report)

| Step | What you do | What should happen |
|------|----------------|---------------------|
| 1 | Open app → **splash** → **welcome** | You see **Oum** and **Connect Device** |
| 2 | Tap **Connect Device** | **Live brain activity** opens; session starts; bands/state update every ~8s (synthetic chunk + API until real headset) |

**If you still see an old snackbar (“Connect device — wire BLE / SDK next”):** your install is **stale**. From `neuroflow_app` run **`flutter clean`**, then **`flutter run`** again (see §3).
| 3 | Tap **Continue to meditation** | **Home** with meditation cards |
| 4 | Tap **Om Chanting** (or any card) → choose duration → **Start Meditation** | Timer runs; if session is active, volume/state chips can follow API (~10s) |
| 5 | Wait until timer ends | **Session complete** loads **report** from **`GET /sessions/{id}/report`** |

**If Live screen shows an error:** API not reachable from the app — confirm uvicorn is up, firewall allows port 8000, and you used **`10.0.2.2:8000`** in `flutter run`.

## 5. Optional: CLI EEG simulator (same API, no Flutter)

```powershell
cd D:\NeuroFlow
python tools\interactive_eeg_simulator.py api --base http://127.0.0.1:8000
```

Use menu **`e`** to end the session.

## 6. Reset local database (optional)

```powershell
cd D:\NeuroFlow
.\scripts\reset_neuroflow_db.ps1
```

Restart the API afterward.

---

**TL;DR:** API on **:8000** → emulator **AVD** → `flutter run --dart-define=NEUROFLOW_API=http://10.0.2.2:8000` → **Connect Device** → **Continue** → **Om** → **Start** → wait for **Session complete**.
