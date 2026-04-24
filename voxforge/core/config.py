import json
from pathlib import Path
from typing import Dict, Any, Optional


class Config:
    def __init__(self):
        self.config_path = Path(__file__).parent / 'config.json'
        self._config = self._load()
        
    def _load(self) -> Dict[str, Any]:
        default = {
            'theme': 'dark',
            'language': 'en-US',
            'default_engine': 'edge',
            'output_format': 'wav',
            'sample_rate': 48000,
            'bit_depth': 16,
            'channels': 1,
            'default_voice': 'en-US-AriaNeural',
            'recent_projects': [],
            'max_recent': 10,
            'cloned_voices': {},
            'presets': {},
            'auto_save': True,
            'auto_save_interval': 60,
            'audio_devices': {
                'input': None,
                'output': None
            },
            'ui': {
                'waveform_color': '#58A6FF',
                'waveform_background': '#0D1117',
                'grid_color': '#30363D',
                'playhead_color': '#F85149'
            },
            'effects': {
                'eq_bands': [60, 230, 910, 3600, 14000],
                'compressor': {
                    'threshold': -20,
                    'ratio': 4,
                    'attack': 10,
                    'release': 100
                },
                'reverb': {
                    'room_size': 0.5,
                    'damping': 0.5,
                    'wet_dry': 0.3
                }
            }
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default.update(user_config)
            except Exception:
                pass
                
        return default
    
    def save(self):
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4)
        except Exception as e:
            logging.error(f'Failed to save config: {e}')
    
    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    def add_recent_project(self, path: str):
        recent = self._config.get('recent_projects', [])
        if path in recent:
            recent.remove(path)
        recent.insert(0, path)
        max_recent = self._config.get('max_recent', 10)
        self._config['recent_projects'] = recent[:max_recent]
        self.save()
    
    def add_cloned_voice(self, name: str, data: Dict):
        self._config['cloned_voices'][name] = data
        self.save()
    
    def remove_cloned_voice(self, name: str):
        if name in self._config['cloned_voices']:
            del self._config['cloned_voices'][name]
            self.save()
    
    def add_preset(self, name: str, data: Dict):
        self._config['presets'][name] = data
        self.save()
    
    def remove_preset(self, name: str):
        if name in self._config['presets']:
            del self._config['presets'][name]
            self.save()


import logging

config = Config()
