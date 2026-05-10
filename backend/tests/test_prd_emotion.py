"""PRD classification sanity checks (M.Ex and gamma/beta, alpha/theta)."""
import numpy as np

from signal_processing.eeg_processor import EEGProcessor
from signal_processing.emotion_classifier import EmotionClassifier, EmotionState
from signal_processing.eeg_simulator import EEGSimulator, BrainWaveConfig


def test_classify_from_percentages_stressed():
    # M.Ex < 1 and gamma > beta -> stressed
    st, conf, m = EmotionClassifier.classify_from_band_percentages(
        alpha=20, theta=20, beta=25, gamma=35
    )
    assert m < 1.0
    assert st == EmotionState.STRESSED
    assert 0.5 <= conf <= 1.0


def test_classify_from_percentages_active():
    st, _, m = EmotionClassifier.classify_from_band_percentages(
        alpha=22, theta=18, beta=40, gamma=20
    )
    assert m < 1.0
    assert st == EmotionState.ACTIVE


def test_classify_from_percentages_calm():
    st, _, m = EmotionClassifier.classify_from_band_percentages(
        alpha=35, theta=25, beta=15, gamma=10
    )
    assert m >= 1.0
    assert st == EmotionState.CALM


def test_classify_from_percentages_deep():
    st, _, m = EmotionClassifier.classify_from_band_percentages(
        alpha=22, theta=38, beta=12, gamma=8
    )
    assert m >= 1.0
    assert st == EmotionState.DEEP_MEDITATION


def test_full_pipeline_deep_tendency():
    np.random.seed(42)
    proc = EEGProcessor(256)
    clf = EmotionClassifier(proc)
    cfg = BrainWaveConfig(0.22, 0.45, 0.25, 0.05, 0.03)
    sig = EEGSimulator(256).generate_raw_signal(10, cfg)
    r = clf.classify_state(np.asarray(sig))
    assert r.state == EmotionState.DEEP_MEDITATION
