import numpy as np
import logging
from pathlib import Path
from typing import Optional, Callable, List, Tuple
from dataclasses import dataclass, field
from PyQt6.QtCore import QObject, pyqtSignal, QThread, QTimer
import sounddevice as sd
import queue
import threading
import time

logger = logging.getLogger('VoxForge.Audio.Player')


@dataclass
class PlaybackState:
    position: float = 0.0
    duration: float = 0.0
    is_playing: bool = False
    is_paused: bool = False
    sample_rate: int = 48000
    current_time: float = 0.0


class AudioPlayer(QObject):
    position_changed = pyqtSignal(float)
    state_changed = pyqtSignal(str)
    playback_finished = pyqtSignal()
    level_changed = pyqtSignal(float, float)
    
    def __init__(self):
        super().__init__()
        self._audio_data: Optional[np.ndarray] = None
        self._sample_rate: int = 48000
        self._position: int = 0
        self._is_playing: bool = False
        self._is_paused: bool = False
        self._stream = None
        self._queue = queue.Queue(maxsize=10)
        self._lock = threading.Lock()
        
        self._loop_enabled: bool = False
        self._loop_start: float = 0.0
        self._loop_end: float = 0.0
        
        self._effects_chain: List[Callable] = []
        self._volume: float = 1.0
        self._speed: float = 1.0
        
        self._timer = QTimer()
        self._timer.timeout.connect(self._update_position)
        self._timer.start(50)
        
    def load_audio(self, file_path: Path) -> bool:
        try:
            import soundfile as sf
            
            self._audio_data, self._sample_rate = sf.read(str(file_path), dtype='float32')
            
            if len(self._audio_data.shape) > 1:
                self._audio_data = self._audio_data.mean(axis=1)
                
            self._position = 0
            self._is_playing = False
            self._is_paused = False
            
            logger.info(f'Loaded audio: {file_path}, duration: {len(self._audio_data) / self._sample_rate:.2f}s')
            return True
            
        except Exception as e:
            logger.error(f'Failed to load audio: {e}')
            return False
    
    def load_data(self, data: np.ndarray, sample_rate: int = 48000):
        self._audio_data = data.copy()
        self._sample_rate = sample_rate
        self._position = 0
        self._is_playing = False
        self._is_paused = False
        
    def play(self, from_position: Optional[float] = None):
        if self._audio_data is None:
            logger.warning('No audio loaded')
            return
            
        if from_position is not None:
            self._position = int(from_position * self._sample_rate)
            
        if self._is_paused:
            self._is_paused = False
            self._is_playing = True
            self.state_changed.emit('playing')
            return
            
        if self._stream is not None:
            self.stop()
            
        try:
            self._stream = sd.OutputStream(
                samplerate=self._sample_rate,
                channels=1,
                dtype='float32',
                callback=self._audio_callback,
                blocksize=2048
            )
            
            self._stream.start()
            self._is_playing = True
            self.state_changed.emit('playing')
            logger.info('Playback started')
            
        except Exception as e:
            logger.error(f'Failed to start playback: {e}')
    
    def pause(self):
        if self._is_playing:
            self._is_paused = True
            self._is_playing = False
            self.state_changed.emit('paused')
            logger.info('Playback paused')
    
    def stop(self):
        self._is_playing = False
        self._is_paused = False
        self._position = 0
        
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception as e:
                logger.error(f'Error stopping stream: {e}')
            finally:
                self._stream = None
                
        self.state_changed.emit('stopped')
        self.position_changed.emit(0.0)
        logger.info('Playback stopped')
    
    def seek(self, position: float):
        if self._audio_data is None:
            return
            
        new_pos = int(position * self._sample_rate)
        new_pos = max(0, min(new_pos, len(self._audio_data)))
        
        with self._lock:
            self._position = new_pos
            
        self.position_changed.emit(position)
    
    def _audio_callback(self, outdata, frames, time_info, status):
        if status:
            logger.warning(f'Audio callback status: {status}')
            
        if not self._is_playing or self._audio_data is None:
            outdata.fill(0)
            return
            
        with self._lock:
            start = self._position
            end = min(start + int(frames * self._speed), len(self._audio_data))
            
            if start >= len(self._audio_data):
                if self._loop_enabled and self._loop_end > self._loop_start:
                    self._position = int(self._loop_start * self._sample_rate)
                    start = self._position
                    end = min(start + int(frames * self._speed), len(self._audio_data))
                else:
                    outdata.fill(0)
                    self.playback_finished.emit()
                    self.stop()
                    return
            
            chunk = self._audio_data[start:end]
            
            if len(chunk) < frames:
                chunk = np.pad(chunk, (0, frames - len(chunk)))
                
            if self._speed != 1.0:
                indices = np.linspace(0, len(chunk) - 1, frames)
                chunk = np.interp(indices, np.arange(len(chunk)), chunk)
            
            for effect in self._effects_chain:
                chunk = effect(chunk)
                
            chunk = chunk * self._volume
            chunk = np.clip(chunk, -1.0, 1.0)
            
            outdata[:, 0] = chunk
            
            self._position = end
            
            rms = np.sqrt(np.mean(chunk**2))
            self.level_changed.emit(rms, rms)
    
    def _update_position(self):
        if self._is_playing and self._audio_data is not None:
            position = self._position / self._sample_rate
            self.position_changed.emit(position)
    
    def set_volume(self, volume: float):
        self._volume = max(0.0, min(2.0, volume))
    
    def set_speed(self, speed: float):
        self._speed = max(0.25, min(4.0, speed))
    
    def set_loop(self, enabled: bool, start: float = 0.0, end: float = 0.0):
        self._loop_enabled = enabled
        self._loop_start = start
        self._loop_end = end if end > start else self.get_duration()
    
    def add_effect(self, effect: Callable):
        self._effects_chain.append(effect)
    
    def remove_effect(self, effect: Callable):
        if effect in self._effects_chain:
            self._effects_chain.remove(effect)
    
    def clear_effects(self):
        self._effects_chain.clear()
    
    def get_duration(self) -> float:
        if self._audio_data is None:
            return 0.0
        return len(self._audio_data) / self._sample_rate
    
    def get_position(self) -> float:
        if self._audio_data is None:
            return 0.0
        return self._position / self._sample_rate
    
    def is_playing(self) -> bool:
        return self._is_playing
    
    def is_paused(self) -> bool:
        return self._is_paused
    
    def get_state(self) -> PlaybackState:
        return PlaybackState(
            position=self.get_position(),
            duration=self.get_duration(),
            is_playing=self._is_playing,
            is_paused=self._is_paused,
            sample_rate=self._sample_rate,
            current_time=self.get_position()
        )
    
    def export_segment(self, start_time: float, end_time: float) -> Optional[np.ndarray]:
        if self._audio_data is None:
            return None
            
        start_sample = int(start_time * self._sample_rate)
        end_sample = int(end_time * self._sample_rate)
        
        start_sample = max(0, min(start_sample, len(self._audio_data)))
        end_sample = max(0, min(end_sample, len(self._audio_data)))
        
        if start_sample >= end_sample:
            return None
            
        return self._audio_data[start_sample:end_sample].copy()


audio_player = AudioPlayer()
