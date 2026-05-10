"""Audio modulation utilities for meditation sessions."""
import numpy as np
from dataclasses import dataclass
from typing import Optional, List
from enum import Enum


class AmbienceType(Enum):
    """Types of ambient sounds/music"""
    NATURE = "nature"
    ENERGETIC = "energetic"
    MINIMAL = "minimal"
    MEDITATIVE = "meditative"
    DEEP_MEDITATION = "deep_meditation"


@dataclass
class AudioState:
    """Current audio engine state"""
    volume: float
    binaural_hz: float
    ambience: AmbienceType
    is_playing: bool = True


class BinauralBeatGenerator:
    """Generates binaural beats for audio engine"""
    
    def __init__(self, sampling_rate: int = 44100):
        """
        Args:
            sampling_rate: Audio sampling rate in Hz (typically 44100 or 48000)
        """
        self.sampling_rate = sampling_rate
    
    def generate_binaural_beat(
        self,
        carrier_freq: float = 200.0,
        beat_freq: float = 10.0,
        duration: float = 1.0,
        amplitude: float = 0.5
    ) -> np.ndarray:
        """
        Generate binaural beat signal
        Left ear: carrier_freq, Right ear: carrier_freq + beat_freq
        Brain perceives the beat frequency (carrier_freq - (carrier_freq + beat_freq))
        
        Args:
            carrier_freq: Base frequency for both ears
            beat_freq: Difference frequency (perceived beat)
            duration: Length of audio in seconds
            amplitude: Volume amplitude (0-1)
            
        Returns:
            Stereo audio signal (n_samples, 2)
        """
        n_samples = int(duration * self.sampling_rate)
        t = np.arange(n_samples) / self.sampling_rate
        
        left_ear = amplitude * np.sin(2 * np.pi * carrier_freq * t)
        right_ear = amplitude * np.sin(2 * np.pi * (carrier_freq + beat_freq) * t)
        stereo = np.column_stack([left_ear, right_ear])
        
        return stereo
    
    def generate_isochronic_tones(
        self,
        frequency: float = 10.0,
        duration: float = 1.0,
        amplitude: float = 0.5,
        pulse_width: float = 0.1
    ) -> np.ndarray:
        """
        Generate isochronic tones (alternative to binaural beats)
        Pulsed tones at target frequency
        
        Args:
            frequency: Target frequency to entrain
            duration: Total duration in seconds
            amplitude: Volume amplitude
            pulse_width: Duration of each pulse (seconds)
            
        Returns:
            Mono audio signal
        """
        n_samples = int(duration * self.sampling_rate)
        t = np.arange(n_samples) / self.sampling_rate
        
        signal = amplitude * np.sin(2 * np.pi * frequency * t)
        pulse_period = 1.0 / frequency
        pulse_phase = (t % pulse_period) / pulse_period
        envelope = np.where(pulse_phase < (pulse_width / pulse_period), 1.0, 0.0)
        
        return signal * envelope


class AudioEngine:
    """Intelligent audio engine for meditation sessions"""
    
    def __init__(self, sampling_rate: int = 44100):
        """
        Args:
            sampling_rate: Audio output sampling rate
        """
        self.sampling_rate = sampling_rate
        self.beat_gen = BinauralBeatGenerator(sampling_rate)
        self.current_state = AudioState(volume=40, binaural_hz=8.0, ambience=AmbienceType.MEDITATIVE)
        self.state_history: List[AudioState] = []
    
    def update_settings(
        self,
        volume: Optional[float] = None,
        binaural_hz: Optional[float] = None,
        ambience: Optional[AmbienceType] = None,
        smooth_transition: bool = True
    ) -> AudioState:
        """
        Update audio engine settings (usually from emotion classifier)
        
        Args:
            volume: New volume (0-100)
            binaural_hz: New binaural frequency (Hz)
            ambience: New ambience type
            smooth_transition: Smooth transition vs immediate change
            
        Returns:
            Updated AudioState
        """
        new_state = AudioState(
            volume=volume if volume is not None else self.current_state.volume,
            binaural_hz=binaural_hz if binaural_hz is not None else self.current_state.binaural_hz,
            ambience=ambience if ambience is not None else self.current_state.ambience,
        )
        
        if smooth_transition:
            self.state_history.append(new_state)
        
        self.current_state = new_state
        return new_state
    
    def get_volume_adjustment(self, emotion_state: str) -> float:
        """
        Get volume multiplier for current emotion state
        Transitions smoothly between states over time
        
        Args:
            emotion_state: Current emotion state name
            
        Returns:
            Volume multiplier (0.0 - 1.0) based on normalized current_state.volume
        """
        return self.current_state.volume / 100.0
    
    def generate_audio_chunk(
        self,
        duration: float = 1.0,
        include_binaural: bool = True,
        include_isochronic: bool = False
    ) -> np.ndarray:
        """
        Generate audio chunk with current settings
        
        Args:
            duration: Duration of audio to generate (seconds)
            include_binaural: Include binaural beats
            include_isochronic: Include isochronic tones
            
        Returns:
            Audio signal (mono or stereo depending on binaural setting)
        """
        volume = self.get_volume_adjustment(self.current_state.ambience.value)
        beat_freq = self.current_state.binaural_hz
        
        if include_binaural:
            audio = self.beat_gen.generate_binaural_beat(
                carrier_freq=200.0,
                beat_freq=beat_freq,
                duration=duration,
                amplitude=volume
            )
        elif include_isochronic:
            audio = self.beat_gen.generate_isochronic_tones(
                frequency=beat_freq,
                duration=duration,
                amplitude=volume
            )
        else:
            n_samples = int(duration * self.sampling_rate)
            audio = np.zeros((n_samples, 2))
        
        return audio
    
    def get_progression_settings(
        self,
        time_in_state: float,
        target_state: str = 'calm'
    ) -> dict:
        """
        Get audio settings for meditation progression
        Transitions through states over time
        
        Args:
            time_in_state: Time spent in current state (seconds)
            target_state: Target meditation state
            
        Returns:
            Updated audio settings
        """
        progressions = {
            'stressed_to_calm': [
                {'time': 0, 'volume': 30, 'binaural_hz': 14.0, 'duration': 300},
                {'time': 300, 'volume': 35, 'binaural_hz': 12.0, 'duration': 300},
                {'time': 600, 'volume': 38, 'binaural_hz': 10.0, 'duration': 300},
                {'time': 900, 'volume': 40, 'binaural_hz': 8.0, 'duration': 600},
            ],
            'active_to_focused': [
                {'time': 0, 'volume': 50, 'binaural_hz': 20.0, 'duration': 300},
                {'time': 300, 'volume': 45, 'binaural_hz': 18.0, 'duration': 300},
                {'time': 600, 'volume': 42, 'binaural_hz': 16.0, 'duration': 600},
            ],
            'calm_to_meditation': [
                {'time': 0, 'volume': 40, 'binaural_hz': 8.0, 'duration': 300},
                {'time': 300, 'volume': 35, 'binaural_hz': 7.0, 'duration': 300},
                {'time': 600, 'volume': 30, 'binaural_hz': 6.0, 'duration': 600},
            ],
        }
        
        progression_key = f"{target_state}_progression" if f"{target_state}_progression" in progressions else target_state
        progression = progressions.get(progression_key, [])

        current_step = None
        for step in progression:
            if time_in_state >= step['time']:
                current_step = step
        
        if current_step is None:
            return {'volume': 40, 'binaural_hz': 8.0}
        
        return {
            'volume': current_step['volume'],
            'binaural_hz': current_step['binaural_hz'],
            'next_transition_in': current_step['time'] + current_step['duration'] - time_in_state
        }

