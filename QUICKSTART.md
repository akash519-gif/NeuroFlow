# NeuroFlow Quickstart Guide

Get the NeuroFlow meditation platform running in 5 minutes! 🚀

---

## Step 1: System Requirements

### Windows
- Python 3.9 or higher
- PowerShell or Command Prompt
- 500MB disk space
- 2GB RAM

### Mac/Linux
- Python 3.9 or higher
- Bash/Zsh terminal
- 500MB disk space
- 2GB RAM

**Check Python version:**
```bash
python --version
```

---

## Step 2: Create Virtual Environment

Navigate to the NeuroFlow folder and create a Python virtual environment:

### Windows (PowerShell)
```bash
cd "D:\NeuroFlow"
python -m venv venv
venv\Scripts\Activate.ps1
```

### Windows (Command Prompt)
```bash
cd D:\NeuroFlow
python -m venv venv
venv\Scripts\activate.bat
```

### Mac/Linux
```bash
cd ~/NeuroFlow
python3 -m venv venv
source venv/bin/activate
```

**Verify activation:** Your terminal should show `(venv)` at the start of the prompt.

---

## Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Expected packages:**
```
fastapi==0.104.1
uvicorn==0.24.0
numpy==1.24.3
scipy==1.11.3
pydantic==2.1.0
```

**Expected install time:** 2-3 minutes

---

## Step 4: Initialize Database

```bash
cd backend
python -c "from database.models import SessionModel; db = SessionModel(); print('✓ Database initialized')"
```

**Expected output:**
```
✓ Database initialized
```

This creates `neuroflow.db` with 6 optimized tables.

---

## Step 5: Start the Backend Server

```bash
python -m uvicorn api.main:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

The server is now running! ✅

---

## Step 6: Access the API

### Interactive Documentation (Swagger UI)
```
http://localhost:8000/docs
```

### Alternative (ReDoc)
```
http://localhost:8000/redoc
```

### Health Check
```
http://localhost:8000/
```

Expected response:
```json
{"status": "NeuroFlow Backend Active"}
```

---

## First Test: Run a Simulation

### Using Swagger UI (Easiest)
1. Open http://localhost:8000/docs
2. Click "Expand All"
3. Find endpoint: `POST /simulate/session`
4. Click "Try it out"
5. Click "Execute"

### Expected Result:
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user_sim_001",
  "status": "simulated",
  "duration_seconds": 60,
  "emotions_detected": ["baseline", "calm", "deep_meditation", "calm"],
  "metrics": {
    "stress_start": 70.0,
    "stress_end": 25.0,
    "stress_reduction_percent": 64.3,
    ...
  }
}
```

Great! The backend is working! 🎉

---

## Manual API Testing (curl)

### 1. Create a User
```bash
curl -X POST "http://localhost:8000/users/create" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alice_001",
    "age": 28,
    "preferences": {"language": "english"}
  }'
```

### 2. Start Meditation Session
```bash
curl -X POST "http://localhost:8000/sessions/start" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alice_001",
    "meditation_mode": "calm"
  }'
```

Save the `session_id` from the response (you'll need it next).

### 3. Send EEG Data (Replace SESSION_ID)
```bash
curl -X POST "http://localhost:8000/eeg/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "eeg_raw_mV": [-2.3, -1.8, -0.5, 0.2, 1.1, -1.2, -0.8, 0.3, 0.9, -1.5, 
                   -2.0, -1.3, -0.7, 0.1, 1.0, -1.1, -0.9, 0.2, 0.8, -1.4],
    "timestamp": "2024-01-15T10:00:10Z"
  }'
```

### 4. End Session
```bash
curl -X POST "http://localhost:8000/sessions/550e8400-e29b-41d4-a716-446655440000/end"
```

### 5. Get Session Report
```bash
curl -X GET "http://localhost:8000/sessions/550e8400-e29b-41d4-a716-446655440000/report"
```

---

## Testing with Python (Recommended)

Create `test_api.py` in the backend folder:

```python
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

# 1. Create user
print("1. Creating user...")
user_response = requests.post(
    f"{BASE_URL}/users/create",
    json={
        "user_id": "user_test_001",
        "age": 30,
        "preferences": {}
    }
)
print(f"   Status: {user_response.status_code}")
print(f"   Response: {user_response.json()}\n")

# 2. Start session
print("2. Starting meditation session...")
session_response = requests.post(
    f"{BASE_URL}/sessions/start",
    json={
        "user_id": "user_test_001",
        "meditation_mode": "calm"
    }
)
session_data = session_response.json()
session_id = session_data['session_id']
print(f"   Status: {session_response.status_code}")
print(f"   Session ID: {session_id}\n")

# 3. Send EEG data
print("3. Analyzing EEG data...")
eeg_data = [-2.3, -1.8, -0.5, 0.2, 1.1, -1.2, -0.8, 0.3, 0.9, -1.5] * 50  # 500 samples
eeg_response = requests.post(
    f"{BASE_URL}/eeg/analyze",
    json={
        "session_id": session_id,
        "eeg_raw_mV": eeg_data,
        "timestamp": datetime.now().isoformat()
    }
)
analysis = eeg_response.json()
print(f"   Status: {eeg_response.status_code}")
print(f"   Emotion State: {analysis['emotion_state']}")
print(f"   Stress Level: {100 - analysis['emotion_confidence'] * 100:.1f}%")
print(f"   Recommended Volume: {analysis['recommended_audio_volume']}%\n")

# 4. End session
print("4. Ending session...")
end_response = requests.post(f"{BASE_URL}/sessions/{session_id}/end")
print(f"   Status: {end_response.status_code}")
print(f"   Response: {end_response.json()}\n")

# 5. Get report
print("5. Retrieved session report...")
report_response = requests.get(f"{BASE_URL}/sessions/{session_id}/report")
report = report_response.json()
print(f"   Status: {report_response.status_code}")
print(f"   Duration: {report['report']['session_info'][1]} seconds")
print(f"   Stress Reduction: {report['report']['session_info'][4]}%")
```

Run it:
```bash
python test_api.py
```

---

## Jupyter Notebook Testing

For detailed visualization and AI model examples:

1. Start Jupyter in the notebooks directory:
```bash
cd notebooks
jupyter notebook
```

2. Open `NeuroFlow_Signal_Processing_Prototype.ipynb`

3. Run cells sequentially (Shift+Enter)

**What you'll see:**
- ✅ Section 1: Library imports
- ✅ Section 2: EEG signal generation
- ✅ Section 3: FFT analysis visualization
- ✅ Section 4: Brain wave band extraction charts
- ✅ Section 5: Emotion classification heatmaps
- ✅ Section 6: Meditation mode selection
- ✅ Section 7: Audio engine modulation tracking
- ✅ Section 8: Post-meditation feedback
- ✅ Section 9: Session data storage demo
- ✅ Section 10: AI training & personalization

---

## Project Structure Overview

```
NeuroFlow/
├── backend/
│   ├── signal_processing/
│   │   ├── eeg_simulator.py      (EEG signal generator)
│   │   ├── eeg_processor.py      (FFT analysis)
│   │   ├── emotion_classifier.py (State detection)
│   │   └── __init__.py
│   │
│   ├── audio_engine/
│   │   ├── audio_engine.py       (Binaural beats, modulation)
│   │   └── __init__.py
│   │
│   ├── database/
│   │   ├── models.py             (SQLite ORM)
│   │   └── __init__.py
│   │
│   ├── api/
│   │   ├── main.py               (FastAPI server - 12+ endpoints)
│   │   └── __init__.py
│   │
│   └── neuroflow.db              (SQLite database, created after Step 4)
│
├── notebooks/
│   └── NeuroFlow_Signal_Processing_Prototype.ipynb
│
├── requirements.txt              (Python dependencies)
├── README.md                     (Full documentation)
├── QUICKSTART.md                 (This file)
└── PROJECT_COMPLETION_REPORT.md  (Technical specifications)
```

---

## Common Issues & Solutions

### ❌ "Port 8000 already in use"
**Solution:** Use a different port:
```bash
python -m uvicorn api.main:app --port 8001 --reload
```

### ❌ "ModuleNotFoundError: No module named 'fastapi'"
**Solution:** Make sure venv is activated and requirements installed:
```bash
venv\Scripts\activate.ps1  # Windows
source venv/bin/activate    # Mac/Linux
pip install -r requirements.txt
```

### ❌ "Database locked" error
**Solution:** Close other terminal windows using the database, then restart:
```bash
python -m uvicorn api.main:app --reload
```

### ❌ Jupyter notebook kernel not found
**Solution:** Install Jupyter and restart kernel:
```bash
pip install jupyter notebook
jupyter notebook
```

### ❌ "Permission denied" on Mac/Linux
**Solution:** Make script executable:
```bash
chmod +x venv/bin/activate
source venv/bin/activate
```

---

## Next Steps

### 🎯 Short-term (This Week)
1. ✅ Backend running & tested
2. ⭐ Next: Start React frontend (see FRONTEND_SETUP.md)
3. ⭐ Create user management UI
4. ⭐ Build meditation mode selector

### 🎯 Medium-term (Next Month)
1. Real-time brain wave visualization (Chart.js)
2. Session history view
3. Session report with metrics
4. Audio player integration

### 🎯 Long-term (Next Quarter)
1. Hardware integration (real EEG headset)
2. AI personalization training
3. Social features (streaks, leaderboards)
4. Cloud deployment

---

## Performance Tuning

### Increase Concurrent Sessions
Edit `api/main.py`:
```python
# Increase pool size for more concurrent sessions
SESSION_POOL_SIZE = 100  # Default 50
```

### Faster Database Queries
Enable WAL mode in `database/models.py`:
```python
self.conn.execute("PRAGMA journal_mode=WAL")
```

### Optimize FFT Analysis
Reduce chunk size for faster analysis:
```python
# In eeg_processor.py
chunk_size = 256 * 5  # 5 seconds instead of 10
```

---

## Debugging

### Enable Detailed Logging
```bash
python -m uvicorn api.main:app --reload --log-level debug
```

### Check Database Contents
```bash
cd backend
python -c "
from database.models import SessionModel
db = SessionModel()
conn = db.conn
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type=\"table\"')
print('Tables:', cursor.fetchall())
"
```

### Monitor Active Sessions
Open http://localhost:8000/status in browser while server running

---

## Production Deployment

### Docker (Recommended)
```bash
docker build -t neuroflow .
docker run -p 8000:8000 neuroflow
```

### Kubernetes
```bash
kubectl apply -f deployment.yaml
```

### Cloud (AWS/GCP)
See `PROJECT_COMPLETION_REPORT.md` for deployment instructions

---

## Support & Documentation

- **Full Technical Specs:** [PROJECT_COMPLETION_REPORT.md](PROJECT_COMPLETION_REPORT.md)
- **Architecture Deep Dive:** [README.md](README.md)
- **API Reference:** http://localhost:8000/docs (while server running)
- **Code Examples:** `test_api.py`, `notebooks/NeuroFlow_Signal_Processing_Prototype.ipynb`

---

## What's Next?

You're ready to:
- ✅ Understand the signal processing pipeline
- ✅ Test all API endpoints
- ✅ Build the React frontend
- ✅ Integrate real EEG hardware
- ✅ Deploy to production

**Happy meditating!** 🧘‍♀️🧠💜

---

**Need help?** Check the troubleshooting section above or review the code comments in each module.

**Want to contribute?** Reach out - we're building the future of meditation tech! 🚀
