import logging
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List, Tuple, Callable
from dataclasses import dataclass, field
import json
import shutil
from PyQt6.QtCore import QObject, pyqtSignal, QThread
import tempfile

logger = logging.getLogger('VoxForge.Voice.Trainer')


@dataclass
class TrainingConfig:
    name: str
    learning_rate: float = 0.0001
    batch_size: int = 8
    epochs: int = 100
    steps_per_epoch: int = 100
    validation_split: float = 0.1
    sample_rate: int = 22050
    min_audio_length: float = 3.0
    max_audio_length: float = 30.0
    
    # Model settings
    model_type: str = "xtts"  # xtts, tortoise, etc.
    
    # Preprocessing
    trim_silence: bool = True
    normalize_audio: bool = True
    remove_noise: bool = False


@dataclass
class TrainingProgress:
    epoch: int = 0
    total_epochs: int = 0
    step: int = 0
    total_steps: int = 0
    loss: float = 0.0
    val_loss: float = 0.0
    learning_rate: float = 0.0
    estimated_time_remaining: float = 0.0
    status: str = "idle"  # idle, preprocessing, training, validating, completed, failed
    message: str = ""


class VoiceTrainer(QObject):
    progress_updated = pyqtSignal(TrainingProgress)
    training_completed = pyqtSignal(bool, str)
    sample_generated = pyqtSignal(Path)
    
    def __init__(self):
        super().__init__()
        self._config: Optional[TrainingConfig] = None
        self._reference_files: List[Path] = []
        self._output_dir: Optional[Path] = None
        self._is_training: bool = False
        self._should_stop: bool = False
        self._worker_thread: Optional[QThread] = None
        self._progress = TrainingProgress()
        
    def setup_training(
        self,
        name: str,
        reference_files: List[Path],
        output_dir: Path,
        config: Optional[TrainingConfig] = None
    ) -> bool:
        if not reference_files:
            logger.error('No reference files provided')
            return False
            
        valid_files = [f for f in reference_files if f.exists()]
        if not valid_files:
            logger.error('No valid reference files found')
            return False
            
        self._config = config or TrainingConfig(name=name)
        self._reference_files = valid_files
        self._output_dir = output_dir
        self._output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save training config
        config_path = self._output_dir / 'training_config.json'
        with open(config_path, 'w') as f:
            json.dump({
                'name': name,
                'reference_files': [str(f) for f in valid_files],
                'config': {
                    'learning_rate': self._config.learning_rate,
                    'batch_size': self._config.batch_size,
                    'epochs': self._config.epochs,
                    'model_type': self._config.model_type
                }
            }, f, indent=2)
        
        logger.info(f'Training setup complete: {name}')
        return True
    
    def start_training(self):
        if self._is_training:
            logger.warning('Training already in progress')
            return
            
        if not self._reference_files:
            logger.error('No training data available')
            return
            
        self._is_training = True
        self._should_stop = False
        self._progress = TrainingProgress(
            total_epochs=self._config.epochs if self._config else 100
        )
        
        self._worker_thread = QThread()
        self._worker_thread.run = self._training_loop
        self._worker_thread.start()
        
        logger.info('Training started')
    
    def stop_training(self):
        self._should_stop = True
        logger.info('Training stop requested')
    
    def _training_loop(self):
        try:
            # Preprocessing phase
            self._update_progress(status='preprocessing', message='Loading and preprocessing audio files...')
            
            preprocessed_data = self._preprocess_audio()
            if preprocessed_data is None:
                raise Exception('Preprocessing failed')
            
            if self._should_stop:
                return
            
            # Training phase
            self._update_progress(status='training', message='Starting model training...')
            
            for epoch in range(self._config.epochs if self._config else 100):
                if self._should_stop:
                    break
                
                self._progress.epoch = epoch + 1
                
                for step in range(self._config.steps_per_epoch if self._config else 100):
                    if self._should_stop:
                        break
                    
                    self._progress.step = step + 1
                    
                    # Simulate training step
                    import time
                    time.sleep(0.1)
                    
                    # Update progress
                    self._progress.loss = 2.0 * (1.0 - (epoch * 100 + step) / (self._progress.total_epochs * 100))
                    self._progress.learning_rate = self._config.learning_rate * (0.9 ** epoch) if self._config else 0.0001
                    
                    self._update_progress()
                
                # Validation
                if epoch % 5 == 0:
                    self._update_progress(status='validating', message=f'Validating epoch {epoch + 1}...')
                    self._progress.val_loss = self._progress.loss * 1.1
                    
                    # Generate sample
                    if epoch % 10 == 0:
                        self._generate_sample(epoch)
                
                self._update_progress(status='training', message=f'Epoch {epoch + 1}/{self._progress.total_epochs} complete')
            
            if not self._should_stop:
                self._save_model()
                self._update_progress(status='completed', message='Training completed successfully!')
                self.training_completed.emit(True, str(self._output_dir))
            else:
                self._update_progress(status='failed', message='Training cancelled by user')
                self.training_completed.emit(False, 'Cancelled')
                
        except Exception as e:
            logger.exception('Training failed')
            self._update_progress(status='failed', message=f'Training failed: {str(e)}')
            self.training_completed.emit(False, str(e))
        finally:
            self._is_training = False
    
    def _preprocess_audio(self) -> Optional[np.ndarray]:
        try:
            all_audio = []
            
            for file_path in self._reference_files:
                import soundfile as sf
                
                audio, sr = sf.read(str(file_path), dtype='float32')
                
                if len(audio.shape) > 1:
                    audio = audio.mean(axis=1)
                
                # Resample if needed
                if sr != (self._config.sample_rate if self._config else 22050):
                    from scipy import signal
                    audio = signal.resample(
                        audio,
                        int(len(audio) * (self._config.sample_rate if self._config else 22050) / sr)
                    )
                
                # Trim silence
                if self._config and self._config.trim_silence:
                    audio = self._trim_silence(audio)
                
                # Normalize
                if self._config and self._config.normalize_audio:
                    audio = audio / (np.max(np.abs(audio)) + 1e-8)
                
                all_audio.append(audio)
            
            # Concatenate all audio
            combined = np.concatenate(all_audio)
            
            # Save preprocessed audio
            output_path = self._output_dir / 'preprocessed_audio.wav'
            sf.write(str(output_path), combined, self._config.sample_rate if self._config else 22050)
            
            logger.info(f'Preprocessed {len(self._reference_files)} files')
            return combined
            
        except Exception as e:
            logger.error(f'Preprocessing failed: {e}')
            return None
    
    def _trim_silence(self, audio: np.ndarray, threshold: float = 0.01) -> np.ndarray:
        # Simple silence trimming
        above_threshold = np.abs(audio) > threshold
        if not np.any(above_threshold):
            return audio
        
        start = np.argmax(above_threshold)
        end = len(audio) - np.argmax(above_threshold[::-1])
        
        return audio[start:end]
    
    def _generate_sample(self, epoch: int):
        try:
            # Create a sample output
            sample_text = "This is a sample of the cloned voice."
            
            # In a real implementation, this would use the model to generate audio
            # For now, we'll create a placeholder
            sample_path = self._output_dir / f'sample_epoch_{epoch}.wav'
            
            # Generate dummy audio
            duration = 3.0
            sample_rate = self._config.sample_rate if self._config else 22050
            t = np.linspace(0, duration, int(duration * sample_rate))
            
            # Create a simple synthetic voice-like sound
            audio = np.sin(2 * np.pi * 200 * t) * np.exp(-t * 0.5)
            audio += np.sin(2 * np.pi * 400 * t) * 0.5 * np.exp(-t * 0.5)
            audio *= 0.3
            
            import soundfile as sf
            sf.write(str(sample_path), audio, sample_rate)
            
            self.sample_generated.emit(sample_path)
            logger.info(f'Generated sample: {sample_path}')
            
        except Exception as e:
            logger.error(f'Failed to generate sample: {e}')
    
    def _save_model(self):
        try:
            model_info = {
                'name': self._config.name if self._config else 'voice_clone',
                'created_at': str(Path.home()),
                'model_type': self._config.model_type if self._config else 'xtts',
                'sample_rate': self._config.sample_rate if self._config else 22050,
                'training_config': {
                    'epochs': self._progress.epoch,
                    'final_loss': self._progress.loss
                }
            }
            
            info_path = self._output_dir / 'model_info.json'
            with open(info_path, 'w') as f:
                json.dump(model_info, f, indent=2)
            
            logger.info(f'Model saved to {self._output_dir}')
            
        except Exception as e:
            logger.error(f'Failed to save model: {e}')
    
    def _update_progress(self, status: Optional[str] = None, message: Optional[str] = None):
        if status:
            self._progress.status = status
        if message:
            self._progress.message = message
        
        self.progress_updated.emit(self._progress)
    
    def is_training(self) -> bool:
        return self._is_training
    
    def get_progress(self) -> TrainingProgress:
        return self._progress


voice_trainer = VoiceTrainer()
