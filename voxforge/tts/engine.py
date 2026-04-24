import logging
from typing import Optional, Dict, List, Any, Callable
from pathlib import Path
import tempfile
import asyncio
from dataclasses import dataclass, field

logger = logging.getLogger('VoxForge.TTS')


@dataclass
class Voice:
    id: str
    name: str
    language: str
    gender: str
    engine: str
    preview_url: Optional[str] = None
    tags: List[str] = field(default_factory=list)


@dataclass
class GenerationOptions:
    text: str
    voice_id: str
    engine: str
    pitch: float = 0
    speed: float = 1.0
    volume: float = 0
    pitch_shift: int = 0
    emphasis: Optional[Dict] = None
    pauses: Optional[List[Dict]] = None


class TTSEngineBase:
    def __init__(self, name: str):
        self.name = name
        self.voices: List[Voice] = []
        
    async def generate(self, options: GenerationOptions, output_path: Path) -> bool:
        raise NotImplementedError
    
    def get_voices(self) -> List[Voice]:
        return self.voices
    
    def get_voice_by_id(self, voice_id: str) -> Optional[Voice]:
        for voice in self.voices:
            if voice.id == voice_id:
                return voice
        return None


class EdgeTTSEngine(TTSEngineBase):
    def __init__(self):
        super().__init__('edge')
        self._load_voices()
        
    def _load_voices(self):
        voices_data = [
            ('en-US-AriaNeural', 'Aria', 'en-US', 'Female', ['casual', 'energetic']),
            ('en-US-GuyNeural', 'Guy', 'en-US', 'Male', ['professional', 'casual']),
            ('en-US-JennyNeural', 'Jenny', 'en-US', 'Female', ['customer-service']),
            ('en-US-SaraNeural', 'Sara', 'en-US', 'Female', ['empathetic']),
            ('en-US-BrandonNeural', 'Brandon', 'en-US', 'Male', ['casual']),
            ('en-GB-SoniaNeural', 'Sonia', 'en-GB', 'Female', ['professional']),
            ('en-GB-RyanNeural', 'Ryan', 'en-GB', 'Male', ['professional']),
            ('en-AU-NatashaNeural', 'Natasha', 'en-AU', 'Female', ['casual']),
            ('en-AU-WilliamNeural', 'William', 'en-AU', 'Male', ['casual']),
            ('en-CA-ClaraNeural', 'Clara', 'en-CA', 'Female', ['friendly']),
            ('en-CA-LiamNeural', 'Liam', 'en-CA', 'Male', ['professional']),
            ('de-DE-KatjaNeural', 'Katja', 'de-DE', 'Female', ['professional']),
            ('de-DE-ConradNeural', 'Conrad', 'de-DE', 'Male', ['professional']),
            ('fr-FR-DeniseNeural', 'Denise', 'fr-FR', 'Female', ['professional']),
            ('fr-FR-HenriNeural', 'Henri', 'fr-FR', 'Male', ['professional']),
            ('es-ES-ElviraNeural', 'Elvira', 'es-ES', 'Female', ['professional']),
            ('es-MX-DaliaNeural', 'Dalia', 'es-MX', 'Female', ['friendly']),
            ('it-IT-ElsaNeural', 'Elsa', 'it-IT', 'Female', ['professional']),
            ('ja-JP-NanamiNeural', 'Nanami', 'ja-JP', 'Female', ['professional']),
            ('ko-KR-SunHiNeural', 'SunHi', 'ko-KR', 'Female', ['energetic']),
            ('pt-BR-FranciscaNeural', 'Francisca', 'pt-BR', 'Female', ['empathetic']),
            ('ru-RU-DariyaNeural', 'Dariya', 'ru-RU', 'Female', ['professional']),
            ('zh-CN-XiaoxiaoNeural', 'Xiaoxiao', 'zh-CN', 'Female', ['emotional']),
            ('zh-CN-YunxiNeural', 'Yunxi', 'zh-CN', 'Male', ['professional']),
            ('ar-SA-ZariyahNeural', 'Zariyah', 'ar-SA', 'Female', ['professional']),
            ('hi-IN-SwaraNeural', 'Swara', 'hi-IN', 'Female', ['professional']),
            ('nl-NL-ColetteNeural', 'Colette', 'nl-NL', 'Female', ['professional']),
            ('pl-PL-AgnieszkaNeural', 'Agnieszka', 'pl-PL', 'Female', ['empathetic']),
            ('sv-SE-SofieNeural', 'Sofie', 'sv-SE', 'Female', ['professional']),
            ('tr-TR-EmelNeural', 'Emel', 'tr-TR', 'Female', ['professional']),
        ]
        
        for voice_id, name, lang, gender, tags in voices_data:
            self.voices.append(Voice(voice_id, name, lang, gender, 'edge', tags=tags))
    
    async def generate(self, options: GenerationOptions, output_path: Path) -> bool:
        try:
            import edge_tts
            
            communicate = edge_tts.Communicate(
                options.text,
                options.voice_id,
                pitch=f'{options.pitch:+d}%',
                rate=f'{options.speed - 1.0:+.0%}',
                volume=f'{options.volume:+d}%'
            )
            
            await communicate.save(str(output_path))
            logger.info(f'Edge TTS generated: {output_path}')
            return True
            
        except Exception as e:
            logger.error(f'Edge TTS generation failed: {e}')
            return False
    
    async def generate_ssml(self, ssml: str, voice_id: str, output_path: Path) -> bool:
        try:
            import edge_tts
            communicate = edge_tts.Communicate(ssml, voice_id)
            await communicate.save(str(output_path))
            return True
        except Exception as e:
            logger.error(f'Edge TTS SSML generation failed: {e}')
            return False


class GTTSEngine(TTSEngineBase):
    def __init__(self):
        super().__init__('gtts')
        self._load_voices()
        
    def _load_voices(self):
        languages = ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'ar', 'hi', 'nl', 'pl', 'sv']
        for lang in languages:
            self.voices.append(Voice(f'gtts-{lang}', f'Google {lang.upper()}', lang, 'neutral', 'gtts'))
    
    async def generate(self, options: GenerationOptions, output_path: Path) -> bool:
        try:
            from gtts import gTTS
            
            lang = options.voice_id.replace('gtts-', '') if options.voice_id.startswith('gtts-') else 'en'
            
            tts = gTTS(text=options.text, lang=lang, slow=(options.speed < 0.8))
            tts.save(str(output_path))
            logger.info(f'gTTS generated: {output_path}')
            return True
            
        except Exception as e:
            logger.error(f'gTTS generation failed: {e}')
            return False


class CoquiTTSEngine(TTSEngineBase):
    def __init__(self):
        super().__init__('coqui')
        self._model_loaded = False
        self._model = None
        self._vocoder = None
        self._load_voices()
        
    def _load_voices(self):
        self.voices = [
            Voice('coqui-tts-multilingual', 'MultiSpeaker', 'multi', 'mixed', 'coqui'),
            Voice('coqui-tts-english', 'English Only', 'en', 'mixed', 'coqui'),
        ]
    
    def load_model(self, model_name: str = 'tts_models/multilingual/multi-dataset/xtts_v2'):
        try:
            from TTS.api import TTS
            
            self._model = TTS(model_name=model_name, gpu=True)
            self._model_loaded = True
            logger.info(f'Coqui TTS model loaded: {model_name}')
            return True
        except Exception as e:
            logger.warning(f'Failed to load Coqui model: {e}')
            self._model_loaded = False
            return False
    
    async def generate(self, options: GenerationOptions, output_path: Path) -> bool:
        if not self._model_loaded:
            self.load_model()
            
        if not self._model_loaded:
            logger.error('Coqui model not loaded')
            return False
            
        try:
            self._model.tts_to_file(
                text=options.text,
                file_path=str(output_path),
                speaker_wav=None if options.voice_id == 'coqui-tts-multilingual' else None,
                language='en'
            )
            logger.info(f'Coqui TTS generated: {output_path}')
            return True
        except Exception as e:
            logger.error(f'Coqui TTS generation failed: {e}')
            return False


class TTSManager:
    def __init__(self):
        self.engines: Dict[str, TTSEngineBase] = {}
        self._register_engines()
        self.current_engine = 'edge'
        
    def _register_engines(self):
        self.engines['edge'] = EdgeTTSEngine()
        self.engines['gtts'] = GTTSEngine()
        self.engines['coqui'] = CoquiTTSEngine()
        
    def get_voices(self, engine: Optional[str] = None) -> List[Voice]:
        eng = engine or self.current_engine
        if eng in self.engines:
            return self.engines[eng].get_voices()
        return []
    
    def get_all_voices(self) -> List[Voice]:
        voices = []
        for engine in self.engines.values():
            voices.extend(engine.get_voices())
        return voices
    
    def get_voice_by_id(self, voice_id: str) -> Optional[Voice]:
        for engine in self.engines.values():
            voice = engine.get_voice_by_id(voice_id)
            if voice:
                return voice
        return None
    
    async def generate(self, options: GenerationOptions, output_path: Path) -> bool:
        engine_name = options.engine or self.current_engine
        
        if engine_name not in self.engines:
            logger.error(f'Unknown engine: {engine_name}')
            return False
            
        engine = self.engines[engine_name]
        return await engine.generate(options, output_path)
    
    def set_engine(self, engine: str):
        if engine in self.engines:
            self.current_engine = engine
    
    def get_engines(self) -> List[str]:
        return list(self.engines.keys())


tts_manager = TTSManager()
