"""EEG signal processing and band extraction."""
import numpy as np
from scipy.signal import welch
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class BrainWaveBands:
    """Extracted brain wave bands with their power percentages"""
    delta: float
    theta: float
    alpha: float
    beta: float
    gamma: float


class EEGProcessor:
    """Processes raw EEG signals using FFT analysis"""
    
    BANDS = {
        'delta': (0, 4),
        'theta': (4, 8),
        'alpha': (8, 12),
        'beta': (12, 30),
        'gamma': (30, 100),
    }
    
    def __init__(self, sampling_rate: int = 256):
        """
        Args:
            sampling_rate: Sampling frequency of EEG signal in Hz
        """
        self.sampling_rate = sampling_rate
    
    def compute_power_spectrum(
        self, 
        signal: np.ndarray,
        window: str = 'hann'
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute power spectral density using Welch method
        (More stable than simple FFT for non-stationary signals)
        
        Args:
            signal: Raw EEG signal
            window: Window function ('hann', 'hamming', 'blackman')
            
        Returns:
            frequencies (Hz), power spectral density
        """
        freqs, psd = welch(
            signal,
            fs=self.sampling_rate,
            window=window,
            nperseg=min(1024, len(signal))  # Window length
        )
        return freqs, psd
    
    def extract_band_powers(
        self, 
        signal: np.ndarray
    ) -> Tuple[BrainWaveBands, Dict]:
        """
        Extract power in each frequency band as percentages
        
        Args:
            signal: Raw EEG signal
            
        Returns:
            BrainWaveBands object with percentages,
            Dict with detailed power info
        """
        freqs, psd = self.compute_power_spectrum(signal)
        
        band_powers = {}
        total_power = 0
        
        for band_name, (low_freq, high_freq) in self.BANDS.items():
            mask = (freqs >= low_freq) & (freqs < high_freq)
            band_power = np.sum(psd[mask])
            band_powers[band_name] = band_power
            total_power += band_power
        
        band_percentages = {
            name: (power / total_power * 100) if total_power > 0 else 0
            for name, power in band_powers.items()
        }
        
        brain_waves = BrainWaveBands(
            delta=band_percentages['delta'],
            theta=band_percentages['theta'],
            alpha=band_percentages['alpha'],
            beta=band_percentages['beta'],
            gamma=band_percentages['gamma'],
        )
        
        return brain_waves, {
            'band_powers': band_powers,
            'band_percentages': band_percentages,
            'total_power': total_power,
            'frequencies': freqs,
            'psd': psd,
        }
    
    def get_dominant_frequency(self, signal: np.ndarray) -> Tuple[float, float]:
        """
        Find the dominant frequency in the signal
        
        Args:
            signal: Raw EEG signal
            
        Returns:
            dominant_frequency (Hz), its power
        """
        freqs, psd = self.compute_power_spectrum(signal)
        
        mask = (freqs >= 0.5) & (freqs <= 100)
        dominant_idx = np.argmax(psd[mask])
        actual_idx = np.where(mask)[0][dominant_idx]
        dominant_freq = freqs[actual_idx]
        dominant_power = psd[actual_idx]
        
        return dominant_freq, dominant_power
    
    def compute_band_ratios(self, brain_waves: BrainWaveBands) -> Dict[str, float]:
        """
        Compute useful brain wave ratios for emotion detection
        
        Args:
            brain_waves: Extracted brain wave percentages
            
        Returns:
            Dictionary of ratio values
        """
        ratios = {
            'alpha_theta_ratio': brain_waves.alpha / (brain_waves.theta + 0.001),  # Relaxation
            'beta_alpha_ratio': brain_waves.beta / (brain_waves.alpha + 0.001),    # Alertness
            'theta_beta_ratio': brain_waves.theta / (brain_waves.beta + 0.001),    # Calm index
            'gamma_beta_ratio': brain_waves.gamma / (brain_waves.beta + 0.001),    # Mental intensity
            'beta_suppression': max(0, 1 - brain_waves.beta / 50),                 # Inverse beta
        }
        return ratios
    
    def analyze_signal(self, signal: np.ndarray) -> Dict:
        """
        Complete analysis of EEG signal
        
        Args:
            signal: Raw EEG signal
            
        Returns:
            Dictionary with all analysis results
        """
        brain_waves, detailed_powers = self.extract_band_powers(signal)
        dominant_freq, dominant_power = self.get_dominant_frequency(signal)
        ratios = self.compute_band_ratios(brain_waves)
        
        return {
            'brain_waves': brain_waves,
            'brain_wave_percentages': {
                'delta': brain_waves.delta,
                'theta': brain_waves.theta,
                'alpha': brain_waves.alpha,
                'beta': brain_waves.beta,
                'gamma': brain_waves.gamma,
            },
            'band_ratios': ratios,
            'dominant_frequency': dominant_freq,
            'dominant_power': dominant_power,
            'detailed_powers': detailed_powers,
        }

