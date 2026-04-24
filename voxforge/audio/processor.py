import logging
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, List
import scipy.signal as signal
from dataclasses import dataclass

logger = logging.getLogger('VoxForge.Audio')


@dataclass
class AudioSegment:
    data: np.ndarray
    sample_rate: int
    channels: int = 1
    
    @property
    def duration(self) -> float:
        return len(self.data) / self.sample_rate
    
    @property
    def shape(self) -> Tuple:
        return self.data.shape
    
    def copy(self) -> 'AudioSegment':
        return AudioSegment(
            data=self.data.copy(),
            sample_rate=self.sample_rate,
            channels=self.channels
        )
    
    def normalize(self, target_db: float = -3.0) -> 'AudioSegment':
        peak = np.abs(self.data).max()
        if peak > 0:
            current_db = 20 * np.log10(peak)
            gain_db = target_db - current_db
            gain_linear = 10 ** (gain_db / 20)
            return AudioSegment(
                data=self.data * gain_linear,
                sample_rate=self.sample_rate,
                channels=self.channels
            )
        return self


class AudioProcessor:
    def __init__(self):
        self.sample_rate = 48000
        self.current_audio: Optional[AudioSegment] = None
        
    def load_audio(self, path: Path) -> Optional[AudioSegment]:
        try:
            import soundfile as sf
            
            data, sr = sf.read(str(path), dtype='float32')
            
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            self.current_audio = AudioSegment(
                data=data,
                sample_rate=sr,
                channels=1
            )
            
            logger.info(f'Loaded audio: {path}, duration: {self.current_audio.duration:.2f}s')
            return self.current_audio
            
        except Exception as e:
            logger.error(f'Failed to load audio: {e}')
            return None
    
    def save_audio(self, path: Path, audio: Optional[AudioSegment] = None) -> bool:
        audio = audio or self.current_audio
        if audio is None:
            return False
            
        try:
            import soundfile as sf
            sf.write(str(path), audio.data, audio.sample_rate)
            logger.info(f'Saved audio: {path}')
            return True
        except Exception as e:
            logger.error(f'Failed to save audio: {e}')
            return False
    
    def resample(self, audio: AudioSegment, target_sr: int) -> AudioSegment:
        if audio.sample_rate == target_sr:
            return audio
            
        num_samples = int(len(audio.data) * target_sr / audio.sample_rate)
        resampled = signal.resample(audio.data, num_samples)
        
        return AudioSegment(
            data=resampled,
            sample_rate=target_sr,
            channels=audio.channels
        )
    
    def change_speed(self, audio: AudioSegment, speed: float) -> AudioSegment:
        if speed == 1.0:
            return audio
            
        indices = np.round(np.arange(0, len(audio.data), speed)).astype(int)
        indices = indices[indices < len(audio.data)]
        
        return AudioSegment(
            data=audio.data[indices],
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def change_pitch(self, audio: AudioSegment, semitones: float) -> AudioSegment:
        if semitones == 0:
            return audio
            
        speed = 2 ** (semitones / 12)
        
        indices = np.round(np.arange(0, len(audio.data), speed)).astype(int)
        indices = indices[indices < len(audio.data)]
        
        pitched = audio.data[indices]
        
        return AudioSegment(
            data=pitched,
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def change_volume(self, audio: AudioSegment, db: float) -> AudioSegment:
        if db == 0:
            return audio
            
        gain = 10 ** (db / 20)
        
        return AudioSegment(
            data=audio.data * gain,
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def fade_in(self, audio: AudioSegment, duration: float) -> AudioSegment:
        samples = int(duration * audio.sample_rate)
        samples = min(samples, len(audio.data))
        
        fade_curve = np.linspace(0, 1, samples)
        
        result = audio.data.copy()
        result[:samples] = result[:samples] * fade_curve
        
        return AudioSegment(
            data=result,
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def fade_out(self, audio: AudioSegment, duration: float) -> AudioSegment:
        samples = int(duration * audio.sample_rate)
        samples = min(samples, len(audio.data))
        
        fade_curve = np.linspace(1, 0, samples)
        
        result = audio.data.copy()
        result[-samples:] = result[-samples:] * fade_curve
        
        return AudioSegment(
            data=result,
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def trim(self, audio: AudioSegment, start: float, end: float) -> AudioSegment:
        start_sample = int(start * audio.sample_rate)
        end_sample = int(end * audio.sample_rate)
        
        start_sample = max(0, start_sample)
        end_sample = min(len(audio.data), end_sample)
        
        return AudioSegment(
            data=audio.data[start_sample:end_sample],
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def insert_silence(self, audio: AudioSegment, position: float, duration: float) -> AudioSegment:
        position_sample = int(position * audio.sample_rate)
        silence_samples = int(duration * audio.sample_rate)
        
        silence = np.zeros(silence_samples)
        
        before = audio.data[:position_sample]
        after = audio.data[position_sample:]
        
        return AudioSegment(
            data=np.concatenate([before, silence, after]),
            sample_rate=audio.sample_rate,
            channels=audio.channels
        )
    
    def concatenate(self, segments: List[AudioSegment]) -> AudioSegment:
        if not segments:
            raise ValueError('No segments to concatenate')
            
        data = np.concatenate([s.data for s in segments])
        
        return AudioSegment(
            data=data,
            sample_rate=segments[0].sample_rate,
            channels=segments[0].channels
        )
    
    def crossfade(self, audio1: AudioSegment, audio2: AudioSegment, duration: float) -> AudioSegment:
        samples = int(duration * audio1.sample_rate)
        samples = min(samples, len(audio1.data), len(audio2.data))
        
        fade_out = np.linspace(1, 0, samples)
        fade_in = np.linspace(0, 1, samples)
        
        overlap1 = audio1.data[-samples:] * fade_out
        overlap2 = audio2.data[:samples] * fade_in
        
        merged_overlap = overlap1 + overlap2
        
        result = np.concatenate([
            audio1.data[:-samples],
            merged_overlap,
            audio2.data[samples:]
        ])
        
        return AudioSegment(
            data=result,
            sample_rate=audio1.sample_rate,
            channels=audio1.channels
        )
    
    def get_waveform_data(self, audio: AudioSegment, num_samples: int = 1000) -> np.ndarray:
        if len(audio.data) <= num_samples:
            return audio.data
            
        chunk_size = len(audio.data) // num_samples
        chunks = audio.data[:chunk_size * num_samples].reshape(-1, chunk_size)
        
        return np.array([np.abs(c).max() for c in chunks])


audio_processor = AudioProcessor()
