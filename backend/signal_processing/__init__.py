"""
Signal Processing Module
EEG signal analysis, FFT extraction, and emotion state detection
"""

from .eeg_simulator import EEGSimulator, BrainWaveConfig
from .eeg_processor import EEGProcessor, BrainWaveBands
from .emotion_classifier import EmotionClassifier, EmotionState, EmotionResult

__all__ = [
    'EEGSimulator',
    'BrainWaveConfig',
    'EEGProcessor',
    'BrainWaveBands',
    'EmotionClassifier',
    'EmotionState',
    'EmotionResult',
]
