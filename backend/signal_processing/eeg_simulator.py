"""EEG signal simulator for MVP testing."""
import numpy as np
from dataclasses import dataclass
from typing import Tuple


@dataclass
class BrainWaveConfig:
    """Configuration for simulated brain wave activity"""
    delta_power: float = 0.15
    theta_power: float = 0.20
    alpha_power: float = 0.25
    beta_power: float = 0.30
    gamma_power: float = 0.10


class EEGSimulator:
    """Simulates frontal cortex EEG signals"""
    
    def __init__(self, sampling_rate: int = 256):
        """
        Args:
            sampling_rate: EEG sampling frequency in Hz (typically 128-256 Hz)
        """
        self.sampling_rate = sampling_rate
        self.noise_level = 0.05  # Noise in mV
    
    def generate_raw_signal(
        self, 
        duration_seconds: int = 10, 
        wave_config: BrainWaveConfig = None
    ) -> np.ndarray:
        """
        Generate raw EEG signal from frontal cortex (in millivolts)
        
        Args:
            duration_seconds: Length of signal to generate
            wave_config: Brain wave configuration preset
            
        Returns:
            1D numpy array of raw EEG signal in mV
        """
        if wave_config is None:
            wave_config = BrainWaveConfig()
        
        n_samples = duration_seconds * self.sampling_rate
        t = np.arange(n_samples) / self.sampling_rate
        
        delta_freq = 2.0      # 0-4 Hz
        theta_freq = 6.0      # 4-8 Hz
        alpha_freq = 10.0     # 8-12 Hz
        beta_freq = 20.0      # 12-30 Hz
        gamma_freq = 50.0     # 30-100 Hz

        delta = wave_config.delta_power * np.sin(2 * np.pi * delta_freq * t)
        theta = wave_config.theta_power * np.sin(2 * np.pi * theta_freq * t)
        alpha = wave_config.alpha_power * np.sin(2 * np.pi * alpha_freq * t)
        beta = wave_config.beta_power * np.sin(2 * np.pi * beta_freq * t)
        gamma = wave_config.gamma_power * np.sin(2 * np.pi * gamma_freq * t)
        
        signal = delta + theta + alpha + beta + gamma

        noise = np.random.normal(0, self.noise_level, n_samples)
        raw_signal = signal + noise

        raw_signal = raw_signal * 50  # Scale to ~50-100 microvolts (0.05-0.1 mV)
        
        return raw_signal
    
    def generate_session(
        self, 
        duration_seconds: int = 60,
        state_transitions: list = None
    ) -> np.ndarray:
        """
        Generate a full meditation session with state transitions
        
        Args:
            duration_seconds: Total session duration
            state_transitions: List of (state, duration_sec) tuples
                              states: 'baseline', 'active', 'calm', 'deep_meditation'
                              
        Returns:
            Raw EEG signal for entire session
        """
        if state_transitions is None:
            state_transitions = [
                ('baseline', 15),
                ('active', 15),
                ('calm', 15),
                ('deep_meditation', 15)
            ]
        
        session_signal = []
        state_configs = {
            'baseline': BrainWaveConfig(delta_power=0.1, theta_power=0.15, alpha_power=0.2, beta_power=0.4, gamma_power=0.15),
            'active': BrainWaveConfig(delta_power=0.05, theta_power=0.10, alpha_power=0.15, beta_power=0.60, gamma_power=0.10),
            'calm': BrainWaveConfig(delta_power=0.10, theta_power=0.30, alpha_power=0.40, beta_power=0.15, gamma_power=0.05),
            'deep_meditation': BrainWaveConfig(delta_power=0.20, theta_power=0.45, alpha_power=0.25, beta_power=0.05, gamma_power=0.05),
        }
        
        for state, duration in state_transitions:
            config = state_configs.get(state, BrainWaveConfig())
            signal = self.generate_raw_signal(duration, config)
            session_signal.extend(signal)
        
        return np.array(session_signal)

