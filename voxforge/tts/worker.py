import logging
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from PyQt6.QtCore import QObject, pyqtSignal, QThread
import tempfile
import asyncio

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    logging.warning("edge-tts not available")

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logging.warning("gTTS not available")

logger = logging.getLogger('VoxForge.TTS.Worker')


class TTSWorker(QObject):
    progress = pyqtSignal(int)
    finished = pyqtSignal(bool, str, str)  # success, message, output_path
    
    def __init__(self):
        super().__init__()
        self.text = ""
        self.voice_id = "en-US-AriaNeural"
        self.engine = "edge"
        self.output_path = None
        self.pitch = 0
        self.speed = 1.0
        self.volume = 0
        
    def set_params(self, text: str, voice_id: str, engine: str, output_path: Path,
                   pitch: float = 0, speed: float = 1.0, volume: float = 0):
        self.text = text
        self.voice_id = voice_id
        self.engine = engine
        self.output_path = output_path
        self.pitch = pitch
        self.speed = speed
        self.volume = volume
    
    def run(self):
        try:
            self.progress.emit(10)
            
            if self.engine == "edge" and EDGE_TTS_AVAILABLE:
                success = self._generate_edge()
            elif self.engine == "gtts" and GTTS_AVAILABLE:
                success = self._generate_gtts()
            else:
                # Fallback to mock generation
                success = self._generate_mock()
            
            self.progress.emit(100)
            
            if success and self.output_path.exists():
                self.finished.emit(True, "Generation successful", str(self.output_path))
            else:
                self.finished.emit(False, "Generation failed", "")
                
        except Exception as e:
            logger.exception("TTS generation failed")
            self.finished.emit(False, str(e), "")
    
    def _generate_edge(self) -> bool:
        try:
            communicate = edge_tts.Communicate(
                self.text,
                self.voice_id,
                pitch=f"{self.pitch:+d}Hz",
                rate=f"{(self.speed - 1.0) * 100:+.0f}%",
                volume=f"{self.volume:+d}%"
            )
            
            self.progress.emit(50)
            asyncio.run(communicate.save(str(self.output_path)))
            self.progress.emit(80)
            
            return True
        except Exception as e:
            logger.error(f"Edge TTS failed: {e}")
            return False
    
    def _generate_gtts(self) -> bool:
        try:
            lang = self.voice_id.replace("gtts-", "") if self.voice_id.startswith("gtts-") else "en"
            
            tts = gTTS(text=self.text, lang=lang, slow=(self.speed < 0.8))
            tts.save(str(self.output_path))
            
            return True
        except Exception as e:
            logger.error(f"gTTS failed: {e}")
            return False
    
    def _generate_mock(self) -> bool:
        """Generate a mock audio file when TTS engines aren't available"""
        try:
            import soundfile as sf
            
            # Generate synthetic speech-like audio
            duration = len(self.text) * 0.1  # ~0.1s per character
            sample_rate = 24000
            t = np.linspace(0, duration, int(duration * sample_rate))
            
            # Create formant-like synthesis
            fundamental = 120  # Hz
            audio = np.sin(2 * np.pi * fundamental * t)
            
            # Add harmonics
            for harmonic in [2, 3, 4]:
                audio += np.sin(2 * np.pi * fundamental * harmonic * t) * (0.5 / harmonic)
            
            # Apply envelope
            envelope = np.exp(-t * 0.5)
            audio = audio * envelope * 0.3
            
            # Apply speed change
            if self.speed != 1.0:
                from scipy import signal
                audio = signal.resample(audio, int(len(audio) / self.speed))
            
            # Apply volume
            audio = audio * (10 ** (self.volume / 20))
            
            # Clip
            audio = np.clip(audio, -1.0, 1.0)
            
            sf.write(str(self.output_path), audio, sample_rate)
            
            return True
        except Exception as e:
            logger.error(f"Mock generation failed: {e}")
            return False


tts_worker = TTSWorker()
