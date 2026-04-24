# VoxForge - Professional Voice Generation System

__version__ = '1.0.0'
__author__ = 'VoxForge Team'

from .core.config import config
from .tts.engine import tts_manager
from .cloning.voice_cloner import voice_cloner
from .audio.processor import audio_processor
from .effects.processor import effects_chain
from .project.manager import project_manager

__all__ = [
    'config',
    'tts_manager',
    'voice_cloner',
    'audio_processor',
    'effects_chain',
    'project_manager',
]
