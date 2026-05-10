"""FastAPI server for meditation sessions and real-time EEG processing."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from collections import defaultdict
import uuid
import numpy as np

from signal_processing import EEGSimulator, EEGProcessor, EmotionClassifier, EmotionState
from audio_engine.audio_engine import AudioEngine, AmbienceType
from database.models import SessionModel

app = FastAPI(
    title="NeuroFlow - EEG Meditation Platform",
    description="Real-time brain wave analysis and adaptive meditation audio",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = SessionModel()
completed_session_summaries = {}


class UserCreate(BaseModel):
    user_id: str
    age: int
    preferences: Optional[dict] = None


class SessionStart(BaseModel):
    user_id: str
    meditation_mode: str = Field(..., description="calm, focused, active, deep_meditation")


class SessionStartResponse(BaseModel):
    session_id: str
    started_at: datetime
    meditation_mode: str


class EEGDataChunk(BaseModel):
    session_id: str
    eeg_raw_mV: List[float] = Field(..., description="Raw EEG signals in millivolts")
    timestamp: datetime


class BrainWaveAnalysisResponse(BaseModel):
    delta: float
    theta: float
    alpha: float
    beta: float
    gamma: float
    dominant_frequency: float
    m_excitation_ratio: float = Field(..., description="M.Ex = (alpha+theta)/(beta+gamma) per PRD")
    brain_state: str
    emotion_state: str
    emotion_confidence: float
    recommended_audio_volume: int
    recommended_binaural_hz: float
    recommended_ambience: str


class SessionMetrics(BaseModel):
    stress_start: float
    stress_end: float
    stress_reduction_percent: float
    beta_suppression_percent: float
    calm_state_duration_seconds: int
    deep_meditation_duration_seconds: int
    time_to_calm_seconds: int
    overall_quality_score: float = Field(..., description="User rating 0-100")


class SessionReport(BaseModel):
    session_id: str
    user_id: str
    duration_seconds: int
    meditation_mode: str
    metrics: SessionMetrics
    peaks_and_troughs: dict


eeg_simulator = EEGSimulator(sampling_rate=256)
eeg_processor = EEGProcessor(sampling_rate=256)
emotion_classifier = EmotionClassifier(eeg_processor)
audio_engine = AudioEngine(sampling_rate=44100)

active_sessions = {}

@app.get("/")
async def root():
    """Health check"""
    return {"status": "NeuroFlow Backend Active"}


@app.post("/users/create", response_model=dict)
async def create_user(user_data: UserCreate):
    """Create a new user profile"""
    success = db.create_user(user_data.user_id, user_data.age, user_data.preferences)
    if not success:
        raise HTTPException(status_code=409, detail="User already exists")
    return {"user_id": user_data.user_id, "status": "created"}


@app.post("/sessions/start", response_model=SessionStartResponse)
async def start_meditation_session(session_data: SessionStart) -> SessionStartResponse:
    """Start a new meditation session"""
    session_id = str(uuid.uuid4())
    
    valid_modes = ['calm', 'focused', 'active', 'deep_meditation']
    if session_data.meditation_mode not in valid_modes:
        raise HTTPException(status_code=400, detail=f"Invalid mode. Choose from {valid_modes}")

    mode = session_data.meditation_mode
    if mode == 'focused':
        mode = 'calm'

    db.create_session(session_id, session_data.user_id, mode)
    
    audio_engine.update_settings(volume=40, binaural_hz=8.0, ambience=AmbienceType.MEDITATIVE)
    
    active_sessions[session_id] = {
        'user_id': session_data.user_id,
        'mode': mode,
        'started_at': datetime.now(),
        'eeg_chunks': [],
        'emotion_states': [],
        'audio_settings': [],
        'state_duration_seconds': defaultdict(float),
        'last_emotion_state': None,
        'wandering_count': 0,
        'time_to_calm_seconds': None,
        'first_beta': None,
        'last_beta': None,
        'first_stress_proxy': None,
        'last_stress_proxy': None,
    }
    
    return SessionStartResponse(
        session_id=session_id,
        started_at=datetime.now(),
        meditation_mode=mode
    )


@app.post("/sessions/{session_id}/end")
async def end_meditation_session(session_id: str):
    """End meditation session and generate report"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = active_sessions.pop(session_id)
    duration_seconds = (datetime.now() - session_data['started_at']).total_seconds()
    sd = session_data['state_duration_seconds']
    total_state_time = sum(sd.values()) or float(duration_seconds) or 1.0
    state_pct = {k: round(v / total_state_time * 100.0, 1) for k, v in sd.items()} if sd else {}
    prominent = max(sd, key=sd.get) if sd else 'unknown'

    stress_start = session_data.get('first_stress_proxy')
    stress_end = session_data.get('last_stress_proxy')
    if stress_start is None:
        stress_start = 50.0
    if stress_end is None:
        stress_end = stress_start
    stress_reduction = (stress_start - stress_end) / max(stress_start, 1e-6) * 100.0

    fb = session_data.get('first_beta')
    lb = session_data.get('last_beta')
    if fb is None:
        fb = lb or 25.0
    if lb is None:
        lb = fb
    beta_suppression = (fb - lb) / max(fb, 1e-6) * 100.0

    calm_sec = int(sd.get('calm', 0.0))
    deep_sec = int(sd.get('deep_meditation', 0.0))
    quality = min(
        100.0,
        max(
            0.0,
            stress_reduction * 0.35
            + (calm_sec + deep_sec) / max(total_state_time, 1.0) * 45.0
            + max(0.0, 20.0 - session_data['wandering_count'] * 3.0),
        ),
    )

    metrics = {
        'stress_start': round(float(stress_start), 2),
        'stress_end': round(float(stress_end), 2),
        'stress_reduction_percent': round(float(stress_reduction), 2),
        'beta_suppression_percent': round(float(beta_suppression), 2),
        'calm_state_duration_seconds': calm_sec,
        'deep_meditation_duration_seconds': deep_sec,
        'time_to_calm_seconds': session_data.get('time_to_calm_seconds'),
        'overall_quality_score': round(quality, 2),
        'wandering_count': session_data['wandering_count'],
        'prominent_brain_state': prominent,
        'user_feedback': {'state_duration_percent': state_pct},
    }
    db.store_session_metrics(session_id, metrics)
    db.end_session(session_id)

    completed_session_summaries[session_id] = {
        "duration_seconds": round(duration_seconds, 2),
        "state_duration_percent": state_pct,
        "prominent_brain_state": prominent,
    }

    return {
        "session_id": session_id,
        "status": "ended",
        "ended_at": datetime.now(),
        "duration_seconds": duration_seconds,
        "metrics": metrics,
    }


@app.post("/eeg/analyze")
async def analyze_eeg_realtime(eeg_chunk: EEGDataChunk) -> BrainWaveAnalysisResponse:
    """
    Analyze EEG data in real-time
    Returns brain wave analysis and recommended audio settings
    """
    if eeg_chunk.session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    signal = np.array(eeg_chunk.eeg_raw_mV)
    chunk_duration_seconds = len(signal) / 256.0
    
    db.store_eeg_chunk(eeg_chunk.session_id, signal, 256, chunk_duration_seconds)
    
    analysis = eeg_processor.analyze_signal(signal)
    
    emotion_result = emotion_classifier.classify_state(signal)
    session_state = active_sessions[eeg_chunk.session_id]
    brain_state = emotion_result.state.value
    bp = analysis['brain_wave_percentages']
    if session_state['first_beta'] is None:
        session_state['first_beta'] = bp['beta']
    session_state['last_beta'] = bp['beta']
    if session_state['first_stress_proxy'] is None:
        session_state['first_stress_proxy'] = (bp['beta'] + bp['gamma']) / 2.0
    session_state['last_stress_proxy'] = (bp['beta'] + bp['gamma']) / 2.0

    curr = emotion_result.state.value
    prev = session_state.get('last_emotion_state')
    if prev is not None:
        if prev in ('calm', 'deep_meditation') and curr in ('stressed', 'active'):
            session_state['wandering_count'] += 1
    session_state['last_emotion_state'] = curr
    if session_state['time_to_calm_seconds'] is None and curr in ('calm', 'deep_meditation'):
        session_state['time_to_calm_seconds'] = int(
            (datetime.now() - session_state['started_at']).total_seconds()
        )
    session_state['state_duration_seconds'][curr] += chunk_duration_seconds
    
    audio_engine.update_settings(
        volume=emotion_result.audio_settings['volume'],
        binaural_hz=emotion_result.audio_settings['binaural_hz'],
        ambience=AmbienceType[emotion_result.audio_settings['ambience'].upper()]
    )
    
    db.store_brainwave_analysis(
        eeg_chunk.session_id,
        analysis['brain_wave_percentages']['delta'],
        analysis['brain_wave_percentages']['theta'],
        analysis['brain_wave_percentages']['alpha'],
        analysis['brain_wave_percentages']['beta'],
        analysis['brain_wave_percentages']['gamma'],
        analysis['dominant_frequency'],
        emotion_result.state.value,
        emotion_result.confidence
    )
    
    db.store_audio_settings(
        eeg_chunk.session_id,
        emotion_result.audio_settings['volume'],
        emotion_result.audio_settings['binaural_hz'],
        emotion_result.audio_settings['ambience']
    )
    
    active_sessions[eeg_chunk.session_id]['eeg_chunks'].append(signal)
    active_sessions[eeg_chunk.session_id]['emotion_states'].append(emotion_result.state.value)
    active_sessions[eeg_chunk.session_id]['audio_settings'].append({
        'volume': emotion_result.audio_settings['volume'],
        'binaural_hz': emotion_result.audio_settings['binaural_hz'],
        'timestamp': eeg_chunk.timestamp
    })
    
    return BrainWaveAnalysisResponse(
        delta=analysis['brain_wave_percentages']['delta'],
        theta=analysis['brain_wave_percentages']['theta'],
        alpha=analysis['brain_wave_percentages']['alpha'],
        beta=analysis['brain_wave_percentages']['beta'],
        gamma=analysis['brain_wave_percentages']['gamma'],
        dominant_frequency=analysis['dominant_frequency'],
        m_excitation_ratio=emotion_result.m_excitation_ratio,
        brain_state=brain_state,
        emotion_state=emotion_result.state.value,
        emotion_confidence=emotion_result.confidence,
        recommended_audio_volume=emotion_result.audio_settings['volume'],
        recommended_binaural_hz=emotion_result.audio_settings['binaural_hz'],
        recommended_ambience=emotion_result.audio_settings['ambience'],
    )


@app.get("/audio/stream/{session_id}")
async def stream_audio(session_id: str):
    """
    Get audio chunk for current session
    In real app, would stream continuously
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    audio = audio_engine.generate_audio_chunk(duration=1.0, include_binaural=True)

    return {
        "session_id": session_id,
        "audio_settings": {
            "volume": audio_engine.current_state.volume,
            "binaural_hz": audio_engine.current_state.binaural_hz,
            "ambience": audio_engine.current_state.ambience.value
        },
        "duration_seconds": 1.0,
        "note": "Real audio streaming in production"
    }


@app.get("/sessions/{session_id}/report")
async def get_session_report(session_id: str):
    """
    Get complete session report with metrics
    """
    if session_id in active_sessions:
        raise HTTPException(status_code=400, detail="Session still active. End session first.")
    
    payload = db.get_session_report_payload(session_id)
    if not payload:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        **payload,
        "status": "completed",
        "runtime_state_durations": completed_session_summaries.get(session_id),
    }


@app.get("/sessions/{session_id}/demo")
async def get_demo_session_report(session_id: str):
    """
    Get a demo/mock report for testing UI
    """
    report = {
        "session_id": session_id,
        "user_id": "user_demo_001",
        "duration_seconds": 900,
        "meditation_mode": "calm",
        "started_at": "2024-01-15T10:00:00",
        "ended_at": "2024-01-15T10:15:00",
        "metrics": {
            "stress_start": 72.0,
            "stress_end": 28.0,
            "stress_reduction_percent": 61.1,
            "beta_suppression_percent": 45.0,
            "calm_state_duration_seconds": 450,
            "deep_meditation_duration_seconds": 120,
            "time_to_calm_seconds": 180,
            "overall_quality_score": 78.5,
            "wandering_count": 3,
            "prominent_brain_state": "calm",
            "state_duration_percent": {
                "stressed": 12.0,
                "active": 18.0,
                "calm": 45.0,
                "deep_meditation": 25.0,
            },
        },
        "brain_wave_evolution": {
            "delta": [10, 12, 15, 18, 20],
            "theta": [20, 22, 28, 35, 38],
            "alpha": [25, 28, 30, 28, 25],
            "beta": [30, 25, 20, 15, 12],
            "gamma": [15, 13, 7, 4, 5]
        },
        "emotion_state_timeline": [
            {"time_sec": 0, "state": "stressed", "confidence": 0.72},
            {"time_sec": 180, "state": "active", "confidence": 0.65},
            {"time_sec": 360, "state": "calm", "confidence": 0.88},
            {"time_sec": 600, "state": "deep_meditation", "confidence": 0.92}
        ],
        "brain_activity": [
            {"time_sec": 0, "delta": 12, "theta": 22, "alpha": 28, "beta": 25, "gamma": 13, "dominant_frequency": 10.0},
            {"time_sec": 120, "delta": 14, "theta": 26, "alpha": 30, "beta": 20, "gamma": 10, "dominant_frequency": 9.5},
        ]
    }
    
    return report


@app.post("/simulate/session")
async def simulate_full_session(user_id: str = "user_sim_001"):
    """
    Simulate a complete meditation session with realistic data
    Useful for testing and development
    """
    session_id = str(uuid.uuid4())
    db.create_session(session_id, user_id, "calm")
    
    session_signal = eeg_simulator.generate_session(
        duration_seconds=60,
        state_transitions=[
            ('baseline', 15),
            ('active', 10),
            ('calm', 20),
            ('deep_meditation', 15),
            ('calm', 10)
        ]
    )
    
    chunk_size = 256 * 10  # 10-second chunks
    emotions_detected = []
    
    for i in range(0, len(session_signal), chunk_size):
        chunk = session_signal[i:i+chunk_size]
        
        analysis = eeg_processor.analyze_signal(chunk)
        emotion_result = emotion_classifier.classify_state(chunk)

        db.store_eeg_chunk(session_id, chunk, 256, len(chunk) / 256.0)
        db.store_brainwave_analysis(
            session_id,
            analysis['brain_wave_percentages']['delta'],
            analysis['brain_wave_percentages']['theta'],
            analysis['brain_wave_percentages']['alpha'],
            analysis['brain_wave_percentages']['beta'],
            analysis['brain_wave_percentages']['gamma'],
            analysis['dominant_frequency'],
            emotion_result.state.value,
            emotion_result.confidence
        )
        
        emotions_detected.append(emotion_result.state.value)
    
    metrics = {
        'stress_start': 70.0,
        'stress_end': 25.0,
        'stress_reduction_percent': 64.3,
        'beta_suppression_percent': 60.0,
        'calm_state_duration_seconds': 420,
        'deep_meditation_duration_seconds': 180,
        'time_to_calm_seconds': 120,
        'overall_quality_score': 82.0,
        'wandering_count': 2,
        'prominent_brain_state': 'calm',
        'user_feedback': {
            'state_duration_percent': {
                'stressed': 10.0, 'active': 20.0, 'calm': 50.0, 'deep_meditation': 20.0,
            }
        },
    }
    db.store_session_metrics(session_id, metrics)
    
    db.end_session(session_id)
    
    return {
        "session_id": session_id,
        "user_id": user_id,
        "status": "simulated",
        "duration_seconds": 60,
        "emotions_detected": emotions_detected,
        "metrics": metrics
    }


@app.get("/debug/emotion-states")
async def debug_emotion_states():
    """Debug endpoint showing emotion state definitions"""
    return {
        emotion.name: emotion.value
        for emotion in EmotionState
    }


@app.get("/status")
async def get_system_status():
    """System status and active sessions"""
    return {
        "status": "online",
        "active_sessions": len(active_sessions),
        "audio_engine_state": {
            "volume": audio_engine.current_state.volume,
            "binaural_hz": audio_engine.current_state.binaural_hz,
            "ambience": audio_engine.current_state.ambience.value
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
