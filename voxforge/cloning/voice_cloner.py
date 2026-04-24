import logging
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List
import tempfile
import shutil
from dataclasses import dataclass, field

logger = logging.getLogger('VoxForge.Cloning')


@dataclass
class VoiceCloneProfile:
    name: str
    reference_files: List[Path]
    language: str
    created_at: float
    embedding: Optional[np.ndarray] = None
    model_path: Optional[Path] = None
    metadata: Dict = field(default_factory=dict)


class VoiceCloner:
    def __init__(self, models_dir: Optional[Path] = None):
        self.models_dir = models_dir or (Path(__file__).parent.parent / 'models' / 'cloning')
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        self.profiles: Dict[str, VoiceCloneProfile] = {}
        self._model_loaded = False
        self._encoder = None
        
    def load_encoder(self):
        try:
            import torch
            from speechbrain.pretrained import EncoderClassifier
            
            self._encoder = EncoderClassifier.from_hparams(
                source="speechbrain/spkrec-xvect-voxceleb",
                savedir=str(self.models_dir / "encoder")
            )
            self._model_loaded = True
            logger.info('Voice encoder loaded successfully')
            return True
        except Exception as e:
            logger.warning(f'Could not load voice encoder: {e}')
            self._model_loaded = False
            return False
    
    def _extract_audio_features(self, audio_path: Path) -> Optional[np.ndarray]:
        try:
            import librosa
            
            audio, sr = librosa.load(audio_path, sr=16000)
            
            if len(audio) < 16000 * 3:
                logger.warning(f'Audio too short: {audio_path}')
                return None
                
            if self._model_loaded and self._encoder:
                import torch
                signal = torch.tensor(audio).unsqueeze(0)
                with torch.no_grad():
                    embedding = self._encoder.encode_batch(signal)
                return embedding.squeeze().numpy()
            
            features = np.concatenate([
                librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=20).mean(axis=1),
                librosa.feature.spectral_centroid(y=audio, sr=sr),
                librosa.feature.pitch_tuning(y=audio, sr=sr),
            ])
            return features
            
        except Exception as e:
            logger.error(f'Failed to extract features: {e}')
            return None
    
    def _analyze_pitch_timbre(self, audio_path: Path) -> Dict:
        try:
            import librosa
            
            audio, sr = librosa.load(audio_path, sr=22050)
            
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C7'), sr=sr
            )
            
            mean_pitch = np.nanmean(f0) if len(f0) > 0 else 0
            pitch_std = np.nanstd(f0) if len(f0) > 0 else 0
            
            spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr).mean()
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr).mean()
            zero_crossing = librosa.feature.zero_crossing_rate(audio).mean()
            
            rms = librosa.feature.rms(y=audio).mean()
            
            return {
                'mean_pitch': float(mean_pitch),
                'pitch_variation': float(pitch_std),
                'spectral_centroid': float(spectral_centroid),
                'spectral_rolloff': float(spectral_rolloff),
                'zero_crossing_rate': float(zero_crossing),
                'rms_energy': float(rms),
                'duration': float(len(audio) / sr)
            }
        except Exception as e:
            logger.error(f'Failed to analyze audio: {e}')
            return {}
    
    async def create_profile(
        self,
        name: str,
        reference_files: List[Path],
        language: str = 'en'
    ) -> Optional[VoiceCloneProfile]:
        if name in self.profiles:
            logger.warning(f'Profile {name} already exists')
            return None
        
        profile_dir = self.models_dir / name
        profile_dir.mkdir(parents=True, exist_ok=True)
        
        copied_files = []
        for ref_file in reference_files:
            dest = profile_dir / ref_file.name
            shutil.copy2(ref_file, dest)
            copied_files.append(dest)
        
        analysis_results = []
        for ref_file in copied_files:
            analysis = self._analyze_pitch_timbre(ref_file)
            if analysis:
                analysis_results.append(analysis)
        
        metadata = {
            'num_samples': len(copied_files),
            'analysis': analysis_results if analysis_results else [],
            'engine': 'edge'
        }
        
        import time
        profile = VoiceCloneProfile(
            name=name,
            reference_files=copied_files,
            language=language,
            created_at=time.time(),
            metadata=metadata,
            model_path=profile_dir
        )
        
        self.profiles[name] = profile
        
        logger.info(f'Created voice clone profile: {name}')
        return profile
    
    def get_profile(self, name: str) -> Optional[VoiceCloneProfile]:
        return self.profiles.get(name)
    
    def list_profiles(self) -> List[str]:
        return list(self.profiles.keys())
    
    def delete_profile(self, name: str) -> bool:
        if name in self.profiles:
            profile = self.profiles[name]
            if profile.model_path and profile.model_path.exists():
                shutil.rmtree(profile.model_path)
            del self.profiles[name]
            return True
        return False
    
    def get_voice_id_for_profile(self, name: str) -> Optional[str]:
        profile = self.profiles.get(name)
        if profile:
            return f'clone-{name}'
        return None


voice_cloner = VoiceCloner()
