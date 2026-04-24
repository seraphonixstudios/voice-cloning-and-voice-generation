import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
import tempfile
import subprocess
import os

logger = logging.getLogger('VoxForge.Export')


class AudioExporter:
    SUPPORTED_FORMATS = {
        'wav': {'extension': '.wav', 'mime': 'audio/wav'},
        'mp3': {'extension': '.mp3', 'mime': 'audio/mpeg'},
        'flac': {'extension': '.flac', 'mime': 'audio/flac'},
        'ogg': {'extension': '.ogg', 'mime': 'audio/ogg'},
        'aac': {'extension': '.aac', 'mime': 'audio/aac'},
        'm4a': {'extension': '.m4a', 'mime': 'audio/mp4'},
    }
    
    def __init__(self):
        self.temp_dir = Path(tempfile.gettempdir()) / 'voxforge_exports'
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
    def export_wav(
        self,
        input_path: Path,
        output_path: Path,
        sample_rate: int = 48000,
        bit_depth: int = 16,
        channels: int = 1
    ) -> bool:
        try:
            import soundfile as sf
            
            data, sr = sf.read(str(input_path))
            
            if sr != sample_rate:
                import scipy.signal as signal
                num_samples = int(len(data) * sample_rate / sr)
                data = signal.resample(data, num_samples)
            
            if channels == 1 and len(data.shape) > 1:
                data = data.mean(axis=1)
            
            subtype_map = {
                16: 'PCM_16',
                24: 'PCM_24',
                32: 'PCM_32',
            }
            
            sf.write(
                str(output_path),
                data,
                sample_rate,
                subtype=subtype_map.get(bit_depth, 'PCM_16')
            )
            
            logger.info(f'Exported WAV: {output_path}')
            return True
            
        except Exception as e:
            logger.error(f'Failed to export WAV: {e}')
            return False
    
    def export_mp3(
        self,
        input_path: Path,
        output_path: Path,
        bitrate: int = 192
    ) -> bool:
        try:
            try:
                import pydub
                audio = pydub.AudioSegment.from_wav(str(input_path))
                audio.export(str(output_path), format='mp3', bitrate=f'{bitrate}k')
                logger.info(f'Exported MP3: {output_path}')
                return True
            except Exception:
                pass
            
            if self._ffmpeg_available():
                cmd = [
                    'ffmpeg', '-i', str(input_path),
                    '-ab', f'{bitrate}k',
                    '-y', str(output_path)
                ]
                subprocess.run(cmd, check=True, capture_output=True)
                logger.info(f'Exported MP3 via ffmpeg: {output_path}')
                return True
            else:
                temp_wav = output_path.with_suffix('.wav')
                self.export_wav(input_path, temp_wav)
                logger.warning('MP3 export requires ffmpeg or pydun. Saved as WAV instead.')
                return False
                
        except Exception as e:
            logger.error(f'Failed to export MP3: {e}')
            return False
    
    def export_flac(
        self,
        input_path: Path,
        output_path: Path,
        compression_level: int = 5
    ) -> bool:
        try:
            import soundfile as sf
            
            data, sr = sf.read(str(input_path))
            sf.write(
                str(output_path),
                data,
                sr,
                format='FLAC',
                subtype=f'PCM_{16}'
            )
            
            logger.info(f'Exported FLAC: {output_path}')
            return True
            
        except Exception as e:
            logger.error(f'Failed to export FLAC: {e}')
            return False
    
    def export_ogg(
        self,
        input_path: Path,
        output_path: Path,
        quality: int = 5
    ) -> bool:
        try:
            try:
                import pydub
                audio = pydub.AudioSegment.from_wav(str(input_path))
                audio.export(str(output_path), format='ogg', bitrate=f'{quality * 64}k')
                logger.info(f'Exported OGG: {output_path}')
                return True
            except Exception:
                pass
            
            if self._ffmpeg_available():
                cmd = [
                    'ffmpeg', '-i', str(input_path),
                    '-q:a', str(quality),
                    '-y', str(output_path)
                ]
                subprocess.run(cmd, check=True, capture_output=True)
                logger.info(f'Exported OGG via ffmpeg: {output_path}')
                return True
            else:
                logger.warning('OGG export requires ffmpeg or pydub')
                return False
                
        except Exception as e:
            logger.error(f'Failed to export OGG: {e}')
            return False
    
    def export(
        self,
        input_path: Path,
        output_path: Path,
        format: str = 'wav',
        **kwargs
    ) -> bool:
        format = format.lower()
        
        if format == 'wav':
            return self.export_wav(input_path, output_path, **kwargs)
        elif format == 'mp3':
            return self.export_mp3(input_path, output_path, **kwargs)
        elif format == 'flac':
            return self.export_flac(input_path, output_path, **kwargs)
        elif format == 'ogg':
            return self.export_ogg(input_path, output_path, **kwargs)
        else:
            logger.error(f'Unsupported export format: {format}')
            return False
    
    def _ffmpeg_available(self) -> bool:
        try:
            subprocess.run(['ffmpeg', '-version'], check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def batch_export(
        self,
        input_files: List[Path],
        output_dir: Path,
        format: str = 'wav',
        **kwargs
    ) -> Dict[str, bool]:
        output_dir.mkdir(parents=True, exist_ok=True)
        
        results = {}
        
        for input_file in input_files:
            output_ext = self.SUPPORTED_FORMATS.get(format, {}).get('extension', '.wav')
            output_file = output_dir / f"{input_file.stem}{output_ext}"
            
            success = self.export(input_file, output_file, format, **kwargs)
            results[str(input_file)] = success
        
        return results


audio_exporter = AudioExporter()
