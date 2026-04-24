import logging
import numpy as np
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field

logger = logging.getLogger('VoxForge.Effects')


@dataclass
class EQSettings:
    bands: List[float] = field(default_factory=lambda: [60, 230, 910, 3600, 14000])
    gains: List[float] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    q: List[float] = field(default_factory=lambda: [1.0, 1.0, 1.0, 1.0, 1.0])


@dataclass
class CompressorSettings:
    threshold: float = -20
    ratio: float = 4
    attack: float = 10
    release: float = 100
    makeup_gain: float = 0


@dataclass
class ReverbSettings:
    room_size: float = 0.5
    damping: float = 0.5
    wet_dry: float = 0.3


@dataclass
class DelaySettings:
    time: float = 0.5
    feedback: float = 0.3
    wet_dry: float = 0.3


@dataclass
class ChorusSettings:
    rate: float = 1.5
    depth: float = 0.5
    wet_dry: float = 0.25


class AudioEffects:
    def __init__(self):
        self.sample_rate = 48000
        
    def set_sample_rate(self, sr: int):
        self.sample_rate = sr
    
    def apply_eq(self, audio_data: np.ndarray, settings: EQSettings) -> np.ndarray:
        from scipy import signal
        
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        for i, (freq, gain, q) in enumerate(zip(settings.bands, settings.gains, settings.q)):
            if gain == 0:
                continue
                
            sos = signal.biquad(
                [10**(gain/20), 0, 0, 1, 0, 0],
                [1, 2*np.cos(2*np.pi*freq/self.sample_rate), 1],
                [1, 2*np.cos(2*np.pi*freq/self.sample_rate), 1]
            )
            output = signal.sosfilt(sos, output)
        
        return output
    
    def apply_compressor(self, audio_data: np.ndarray, settings: CompressorSettings) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        threshold = 10 ** (settings.threshold / 20)
        attack_coeff = np.exp(-1 / (settings.attack * self.sample_rate / 1000))
        release_coeff = np.exp(-1 / (settings.release * self.sample_rate / 1000))
        
        gain = 1.0
        
        for i in range(len(output)):
            input_level = abs(output[i])
            
            if input_level > threshold:
                gain = 1.0 - attack_coeff * (1.0 - 1.0 / settings.ratio)
            else:
                gain = 1.0 + release_coeff * (1.0 - settings.ratio) * (input_level / threshold)
            
            gain = max(1.0 / settings.ratio, min(1.0, gain))
            output[i] *= gain
        
        makeup = 10 ** (settings.makeup_gain / 20)
        output *= makeup
        
        return output
    
    def apply_reverb(self, audio_data: np.ndarray, settings: ReverbSettings) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        impulse_length = int(self.sample_rate * 2 * settings.room_size)
        impulse = np.random.randn(impulse_length) * np.exp(-np.arange(impulse_length) / (impulse_length * settings.damping))
        impulse[0] = 1
        
        wet = np.convolve(audio_data, impulse, mode='full')[:len(audio_data)]
        
        output = audio_data * (1 - settings.wet_dry) + wet * settings.wet_dry
        
        return output
    
    def apply_delay(self, audio_data: np.ndarray, settings: DelaySettings) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        delay_samples = int(settings.time * self.sample_rate)
        
        for i in range(len(output)):
            if i >= delay_samples:
                output[i] += output[i - delay_samples] * settings.feedback
        
        wet = np.zeros_like(output)
        wet[delay_samples:] = audio_data[:-delay_samples] * settings.wet_dry
        
        output = audio_data * (1 - settings.wet_dry) + wet
        
        return output
    
    def apply_chorus(self, audio_data: np.ndarray, settings: ChorusSettings) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        length = len(audio_data)
        lfo = np.sin(2 * np.pi * np.arange(length) * settings.rate / self.sample_rate)
        delay_modulation = (lfo * settings.depth * self.sample_rate / 2).astype(int)
        
        max_delay = int(self.sample_rate * 0.05)
        
        wet = np.zeros_like(output)
        
        for i in range(length):
            delay = max(0, min(max_delay, delay_modulation[i]))
            if i >= delay:
                wet[i] = audio_data[i - delay]
        
        output = audio_data * (1 - settings.wet_dry) + wet * settings.wet_dry
        
        return output
    
    def apply_noise_gate(self, audio_data: np.ndarray, threshold_db: float = -40, attack: float = 1, release: float = 50) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        threshold = 10 ** (threshold_db / 20)
        
        attack_coeff = np.exp(-1 / (attack * self.sample_rate / 1000))
        release_coeff = np.exp(-1 / (release * self.sample_rate / 1000))
        
        envelope = 0
        
        for i in range(len(output)):
            input_level = abs(output[i])
            
            if input_level > threshold:
                envelope = attack_coeff * envelope + (1 - attack_coeff) * input_level
            else:
                envelope = release_coeff * envelope
            
            if envelope < threshold:
                output[i] = 0
        
        return output
    
    def normalize(self, audio_data: np.ndarray, target_db: float = -0.1) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        peak = np.abs(audio_data).max()
        if peak > 0:
            current_db = 20 * np.log10(peak)
            gain_db = target_db - current_db
            gain_linear = 10 ** (gain_db / 20)
            return audio_data * gain_linear
        
        return audio_data
    
    def fade(self, audio_data: np.ndarray, fade_in_duration: float = 0, fade_out_duration: float = 0) -> np.ndarray:
        if len(audio_data.shape) > 1:
            audio_data = audio_data.mean(axis=1)
        
        output = audio_data.copy()
        
        if fade_in_duration > 0:
            samples = int(fade_in_duration * self.sample_rate)
            samples = min(samples, len(output))
            fade_curve = np.linspace(0, 1, samples)
            output[:samples] *= fade_curve
        
        if fade_out_duration > 0:
            samples = int(fade_out_duration * self.sample_rate)
            samples = min(samples, len(output))
            fade_curve = np.linspace(1, 0, samples)
            output[-samples:] *= fade_curve
        
        return output


class EffectsChain:
    def __init__(self):
        self.effects = AudioEffects()
        self.effect_order = ['noise_gate', 'eq', 'compressor', 'delay', 'chorus', 'reverb', 'normalize']
        self.enabled_effects = {name: False for name in self.effect_order}
        
        self.settings = {
            'eq': EQSettings(),
            'compressor': CompressorSettings(),
            'reverb': ReverbSettings(),
            'delay': DelaySettings(),
            'chorus': ChorusSettings()
        }
    
    def set_enabled(self, effect: str, enabled: bool):
        if effect in self.enabled_effects:
            self.enabled_effects[effect] = enabled
    
    def is_enabled(self, effect: str) -> bool:
        return self.enabled_effects.get(effect, False)
    
    def set_settings(self, effect: str, settings: Any):
        self.settings[effect] = settings
    
    def get_settings(self, effect: str) -> Any:
        return self.settings.get(effect)
    
    def process(self, audio_data: np.ndarray, sample_rate: int = 48000) -> np.ndarray:
        self.effects.set_sample_rate(sample_rate)
        output = audio_data.copy()
        
        for effect_name in self.effect_order:
            if not self.enabled_effects.get(effect_name, False):
                continue
                
            if effect_name == 'eq':
                output = self.effects.apply_eq(output, self.settings['eq'])
            elif effect_name == 'compressor':
                output = self.effects.apply_compressor(output, self.settings['compressor'])
            elif effect_name == 'reverb':
                output = self.effects.apply_reverb(output, self.settings['reverb'])
            elif effect_name == 'delay':
                output = self.effects.apply_delay(output, self.settings['delay'])
            elif effect_name == 'chorus':
                output = self.effects.apply_chorus(output, self.settings['chorus'])
            elif effect_name == 'noise_gate':
                output = self.effects.apply_noise_gate(output)
            elif effect_name == 'normalize':
                output = self.effects.normalize(output)
        
        return output


effects_chain = EffectsChain()
