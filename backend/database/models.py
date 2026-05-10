"""SQLite models for sessions, EEG chunks, and analytics."""
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict
import json
import numpy as np


class SessionModel:
    """Database model for meditation sessions"""
    
    def __init__(self, db_path: str = "neuroflow.db"):
        """
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                age INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                preferences TEXT  -- JSON
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                started_at TIMESTAMP,
                ended_at TIMESTAMP,
                duration_seconds INTEGER,
                meditation_mode TEXT,  -- 'calm', 'focused', 'active', 'deep_meditation'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS eeg_data (
                eeg_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP,
                eeg_raw_signals BLOB,  -- NumPy array serialized
                sampling_rate INTEGER,
                chunk_duration_seconds REAL,
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS brainwave_analysis (
                analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP,
                delta_percentage REAL,
                theta_percentage REAL,
                alpha_percentage REAL,
                beta_percentage REAL,
                gamma_percentage REAL,
                dominant_frequency REAL,
                emotion_state TEXT,  -- detected state
                emotion_confidence REAL,  -- 0-1
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS session_metrics (
                metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                stress_start REAL,       -- Stress level at start (0-100)
                stress_end REAL,         -- Stress level at end
                stress_reduction_percent REAL,  -- % improvement
                beta_suppression_percent REAL,  -- % reduction in beta
                calm_state_duration_seconds INTEGER,
                deep_meditation_duration_seconds INTEGER,
                time_to_calm_seconds INTEGER,
                heart_rate_start INTEGER,
                heart_rate_end INTEGER,
                heart_rate_variability REAL,
                stillness_score REAL,    -- 0-100 (when gyroscope available)
                peak_calmness_time TIMESTAMP,
                overall_quality_score REAL,  -- 0-100 user rating
                user_feedback TEXT,      -- JSON
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audio_settings (
                setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP,
                volume INTEGER,         -- 0-100
                binaural_hz REAL,       -- frequency in Hz
                ambience_type TEXT,     -- nature, energetic, minimal, etc
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        for alter in (
            "ALTER TABLE session_metrics ADD COLUMN wandering_count INTEGER DEFAULT 0",
            "ALTER TABLE session_metrics ADD COLUMN prominent_brain_state TEXT",
        ):
            try:
                cursor.execute(alter)
            except sqlite3.OperationalError:
                pass

        conn.commit()
        conn.close()
    
    def create_user(self, user_id: str, age: int, preferences: dict = None) -> bool:
        """Create a new user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            preferences_json = json.dumps(preferences or {})
            cursor.execute(
                'INSERT INTO users (user_id, age, preferences) VALUES (?, ?, ?)',
                (user_id, age, preferences_json)
            )
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def create_session(
        self,
        session_id: str,
        user_id: str,
        meditation_mode: str
    ) -> bool:
        """Create a new meditation session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO sessions (session_id, user_id, meditation_mode, started_at)
                VALUES (?, ?, ?, ?)
            ''', (session_id, user_id, meditation_mode, datetime.now()))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def end_session(self, session_id: str) -> bool:
        """Mark session as ended"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE sessions
                SET ended_at = ?, duration_seconds = CAST((JULIANDAY(?) - JULIANDAY(started_at)) * 86400 AS INTEGER)
                WHERE session_id = ?
            ''', (datetime.now(), datetime.now(), session_id))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def store_eeg_chunk(
        self,
        session_id: str,
        eeg_signals: np.ndarray,
        sampling_rate: int,
        chunk_duration: float
    ) -> bool:
        """Store EEG data chunk"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            eeg_binary = eeg_signals.astype(np.float32).tobytes()
            
            cursor.execute('''
                INSERT INTO eeg_data (session_id, timestamp, eeg_raw_signals, sampling_rate, chunk_duration_seconds)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, datetime.now(), eeg_binary, sampling_rate, chunk_duration))
            
            conn.commit()
            return True
        finally:
            conn.close()
    
    def store_brainwave_analysis(
        self,
        session_id: str,
        delta: float,
        theta: float,
        alpha: float,
        beta: float,
        gamma: float,
        dominant_freq: float,
        emotion_state: str,
        emotion_confidence: float
    ) -> bool:
        """Store brain wave analysis results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO brainwave_analysis
                (session_id, timestamp, delta_percentage, theta_percentage, alpha_percentage,
                 beta_percentage, gamma_percentage, dominant_frequency, emotion_state, emotion_confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (session_id, datetime.now(), delta, theta, alpha, beta, gamma,
                  dominant_freq, emotion_state, emotion_confidence))
            
            conn.commit()
            return True
        finally:
            conn.close()
    
    def store_session_metrics(
        self,
        session_id: str,
        metrics: dict  # See SessionMetrics dataclass below for structure
    ) -> bool:
        """Store session performance metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO session_metrics
                (session_id, stress_start, stress_end, stress_reduction_percent,
                 beta_suppression_percent, calm_state_duration_seconds,
                 deep_meditation_duration_seconds, time_to_calm_seconds,
                 heart_rate_start, heart_rate_end, heart_rate_variability,
                 stillness_score, peak_calmness_time, overall_quality_score, user_feedback,
                 wandering_count, prominent_brain_state)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                metrics.get('stress_start'),
                metrics.get('stress_end'),
                metrics.get('stress_reduction_percent'),
                metrics.get('beta_suppression_percent'),
                metrics.get('calm_state_duration_seconds'),
                metrics.get('deep_meditation_duration_seconds'),
                metrics.get('time_to_calm_seconds'),
                metrics.get('heart_rate_start'),
                metrics.get('heart_rate_end'),
                metrics.get('heart_rate_variability'),
                metrics.get('stillness_score'),
                metrics.get('peak_calmness_time'),
                metrics.get('overall_quality_score'),
                json.dumps(metrics.get('user_feedback', {})),
                metrics.get('wandering_count', 0),
                metrics.get('prominent_brain_state'),
            ))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def store_audio_settings(
        self,
        session_id: str,
        volume: int,
        binaural_hz: float,
        ambience_type: str
    ) -> bool:
        """Store audio engine settings snapshot"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO audio_settings (session_id, timestamp, volume, binaural_hz, ambience_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (session_id, datetime.now(), volume, binaural_hz, ambience_type))
            
            conn.commit()
            return True
        finally:
            conn.close()
    
    def get_session_report(self, session_id: str) -> dict:
        """Retrieve complete session report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('SELECT * FROM sessions WHERE session_id = ?', (session_id,))
            session = cursor.fetchone()

            cursor.execute('SELECT * FROM session_metrics WHERE session_id = ?', (session_id,))
            metrics = cursor.fetchone()

            cursor.execute('SELECT * FROM brainwave_analysis WHERE session_id = ? ORDER BY timestamp', (session_id,))
            brainwave_data = cursor.fetchall()
            
            report = {
                'session_id': session_id,
                'session_info': session,
                'metrics': metrics,
                'brainwave_evolution': brainwave_data,
            }
            
            return report
        finally:
            conn.close()

    def get_session_report_payload(self, session_id: str) -> dict:
        """API-friendly session report: metrics, timelines, brain activity series."""
        raw = self.get_session_report(session_id)
        if not raw.get('session_info'):
            return {}

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        try:
            cursor.execute(
                'SELECT session_id, user_id, started_at, ended_at, duration_seconds, meditation_mode '
                'FROM sessions WHERE session_id = ?',
                (session_id,),
            )
            srow = cursor.fetchone()

            cursor.execute('SELECT * FROM session_metrics WHERE session_id = ?', (session_id,))
            mrow = cursor.fetchone()

            cursor.execute(
                'SELECT timestamp, delta_percentage, theta_percentage, alpha_percentage, '
                'beta_percentage, gamma_percentage, dominant_frequency, emotion_state, emotion_confidence '
                'FROM brainwave_analysis WHERE session_id = ? ORDER BY timestamp',
                (session_id,),
            )
            brows = cursor.fetchall()
        finally:
            conn.close()

        def _parse_dt(val):
            if val is None:
                return None
            if isinstance(val, datetime):
                return val
            try:
                return datetime.fromisoformat(str(val).replace('Z', ''))
            except ValueError:
                return None

        started = _parse_dt(srow['started_at']) if srow else None

        brain_activity = []
        emotion_timeline = []
        for i, row in enumerate(brows):
            ts = _parse_dt(row['timestamp'])
            t_sec = 0.0
            if started and ts:
                t_sec = max(0.0, (ts - started).total_seconds())
            brain_activity.append({
                'time_sec': round(t_sec, 2),
                'delta': row['delta_percentage'],
                'theta': row['theta_percentage'],
                'alpha': row['alpha_percentage'],
                'beta': row['beta_percentage'],
                'gamma': row['gamma_percentage'],
                'dominant_frequency': row['dominant_frequency'],
            })
            emotion_timeline.append({
                'time_sec': round(t_sec, 2),
                'state': row['emotion_state'],
                'confidence': row['emotion_confidence'],
            })

        metrics_out = None
        if mrow:
            uf = mrow['user_feedback']
            if isinstance(uf, str) and uf:
                try:
                    uf = json.loads(uf)
                except json.JSONDecodeError:
                    uf = {}
            elif uf is None:
                uf = {}
            metrics_out = {
                'stress_start': mrow['stress_start'],
                'stress_end': mrow['stress_end'],
                'stress_reduction_percent': mrow['stress_reduction_percent'],
                'beta_suppression_percent': mrow['beta_suppression_percent'],
                'calm_state_duration_seconds': mrow['calm_state_duration_seconds'],
                'deep_meditation_duration_seconds': mrow['deep_meditation_duration_seconds'],
                'time_to_calm_seconds': mrow['time_to_calm_seconds'],
                'overall_quality_score': mrow['overall_quality_score'],
                'wandering_count': mrow['wandering_count'] if 'wandering_count' in mrow.keys() else 0,
                'prominent_brain_state': mrow['prominent_brain_state'] if 'prominent_brain_state' in mrow.keys() else None,
                'state_duration_percent': uf.get('state_duration_percent'),
            }

        return {
            'session_id': session_id,
            'user_id': srow['user_id'] if srow else None,
            'duration_seconds': srow['duration_seconds'] if srow else None,
            'meditation_mode': srow['meditation_mode'] if srow else None,
            'started_at': srow['started_at'] if srow else None,
            'ended_at': srow['ended_at'] if srow else None,
            'metrics': metrics_out,
            'brain_activity': brain_activity,
            'emotion_state_timeline': emotion_timeline,
        }

