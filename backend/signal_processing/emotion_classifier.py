"""Meditation state classification from EEG features (PRD Oum Headband rules)."""
import numpy as np
from enum import Enum
from dataclasses import dataclass
from typing import Tuple
from .eeg_processor import EEGProcessor, BrainWaveBands


class EmotionState(Enum):
    """PRD brain states (four-way split from M.Ex and band comparisons)."""
    STRESSED = "stressed"
    ACTIVE = "active"
    CALM = "calm"
    DEEP_MEDITATION = "deep_meditation"


@dataclass
class EmotionResult:
    """Result of emotion classification"""
    state: EmotionState
    confidence: float
    state_probabilities: dict
    brain_waves: BrainWaveBands
    audio_settings: dict
    m_excitation_ratio: float


class EmotionClassifier:
    """Classifies meditation state using PRD M.Ex and gamma/beta, alpha/theta rules."""

    def __init__(self, processor: EEGProcessor = None):
        self.processor = processor or EEGProcessor()

    @staticmethod
    def classify_from_band_percentages(
        alpha: float,
        theta: float,
        beta: float,
        gamma: float,
    ) -> Tuple[EmotionState, float, float]:
        """
        PRD rules (band values are 0–100%):
        M.Ex = (alpha + theta) / (beta + gamma)
        - Stressed if M.Ex < 1 and gamma > beta
        - Active if M.Ex < 1 and gamma <= beta (PRD: gamma < beta; tie -> active)
        - Relaxed Calm (calm) if M.Ex >= 1 and theta < alpha
        - Deep Meditation if M.Ex >= 1 and alpha <= theta
        """
        denom = beta + gamma + 1e-6
        m_ex = (alpha + theta) / denom

        if m_ex < 1.0:
            if gamma > beta:
                state = EmotionState.STRESSED
            else:
                state = EmotionState.ACTIVE
        else:
            if theta < alpha:
                state = EmotionState.CALM
            elif alpha < theta:
                state = EmotionState.DEEP_MEDITATION
            else:
                state = EmotionState.CALM

        # Confidence: separation from decision boundaries
        sep = 0.0
        if m_ex < 1.0:
            sep = min(1.0, abs(1.0 - m_ex) / 2.0 + abs(gamma - beta) / 100.0)
        else:
            sep = min(1.0, abs(m_ex - 1.0) / 2.0 + abs(alpha - theta) / 100.0)
        confidence = float(np.clip(0.55 + 0.45 * sep, 0.55, 0.99))

        return state, confidence, m_ex

    def classify_state(self, signal: np.ndarray) -> EmotionResult:
        analysis = self.processor.analyze_signal(signal)
        brain_waves = analysis['brain_waves']
        a, t, b, g = (
            brain_waves.alpha,
            brain_waves.theta,
            brain_waves.beta,
            brain_waves.gamma,
        )
        detected_state, raw_confidence, m_ex = self.classify_from_band_percentages(a, t, b, g)
        audio_settings = self._get_audio_settings(detected_state)

        scores = {s: 0.02 for s in EmotionState}
        scores[detected_state] = max(raw_confidence, 0.6)
        total = sum(scores.values())
        probabilities = {state.value: scores[state] / total for state in EmotionState}

        return EmotionResult(
            state=detected_state,
            confidence=scores[detected_state] / total,
            state_probabilities=probabilities,
            brain_waves=brain_waves,
            audio_settings=audio_settings,
            m_excitation_ratio=m_ex,
        )

    def _get_audio_settings(self, state: EmotionState) -> dict:
        """PRD: volumes 100 / 80 / 60 and binaural 8 Hz / 6 Hz by state."""
        settings_map = {
            EmotionState.STRESSED: {
                'volume': 100,
                'binaural_hz': 8.0,
                'ambience': 'nature',
            },
            EmotionState.ACTIVE: {
                'volume': 80,
                'binaural_hz': 8.0,
                'ambience': 'energetic',
            },
            EmotionState.CALM: {
                'volume': 80,
                'binaural_hz': 8.0,
                'ambience': 'meditative',
            },
            EmotionState.DEEP_MEDITATION: {
                'volume': 60,
                'binaural_hz': 6.0,
                'ambience': 'deep_meditation',
            },
        }
        return settings_map[state]
