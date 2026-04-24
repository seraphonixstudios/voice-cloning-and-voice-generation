import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
import uuid

logger = logging.getLogger('VoxForge.Project')


@dataclass
class VoiceSettings:
    voice_id: str = 'en-US-AriaNeural'
    engine: str = 'edge'
    pitch: float = 0
    speed: float = 1.0
    volume: float = 0
    pitch_shift: int = 0


@dataclass
class EffectSettings:
    eq_enabled: bool = False
    eq_gains: List[float] = field(default_factory=lambda: [0, 0, 0, 0, 0])
    compressor_enabled: bool = False
    compressor_threshold: float = -20
    compressor_ratio: float = 4
    reverb_enabled: bool = False
    reverb_room_size: float = 0.5
    reverb_wet_dry: float = 0.3
    delay_enabled: bool = False
    delay_time: float = 0.5
    delay_feedback: float = 0.3
    chorus_enabled: bool = False
    chorus_rate: float = 1.5


@dataclass
class AudioSegment:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ''
    audio_path: Optional[str] = None
    start_time: float = 0
    end_time: float = 0
    voice_settings: VoiceSettings = field(default_factory=VoiceSettings)
    effects: EffectSettings = field(default_factory=EffectSettings)


@dataclass
class Project:
    name: str = 'Untitled Project'
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    sample_rate: int = 48000
    segments: List[AudioSegment] = field(default_factory=list)
    master_voice: VoiceSettings = field(default_factory=VoiceSettings)
    master_effects: EffectSettings = field(default_factory=EffectSettings)
    output_path: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_segment(self, segment: AudioSegment):
        self.segments.append(segment)
        self.modified_at = datetime.now().isoformat()
    
    def remove_segment(self, segment_id: str):
        self.segments = [s for s in self.segments if s.id != segment_id]
        self.modified_at = datetime.now().isoformat()
    
    def get_segment(self, segment_id: str) -> Optional[AudioSegment]:
        for segment in self.segments:
            if segment.id == segment_id:
                return segment
        return None
    
    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'id': self.id,
            'created_at': self.created_at,
            'modified_at': self.modified_at,
            'sample_rate': self.sample_rate,
            'segments': [asdict(s) for s in self.segments],
            'master_voice': asdict(self.master_voice),
            'master_effects': asdict(self.master_effects),
            'output_path': self.output_path,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Project':
        segments = [AudioSegment(**s) for s in data.get('segments', [])]
        
        project = cls(
            name=data.get('name', 'Untitled'),
            id=data.get('id', str(uuid.uuid4())),
            created_at=data.get('created_at', datetime.now().isoformat()),
            modified_at=data.get('modified_at', datetime.now().isoformat()),
            sample_rate=data.get('sample_rate', 48000),
            segments=segments,
            master_voice=VoiceSettings(**data.get('master_voice', {})),
            master_effects=EffectSettings(**data.get('master_effects', {})),
            output_path=data.get('output_path'),
            metadata=data.get('metadata', {})
        )
        
        return project


class ProjectManager:
    def __init__(self, projects_dir: Optional[Path] = None):
        self.projects_dir = projects_dir or (Path.home() / 'VoxForge' / 'projects')
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_project: Optional[Project] = None
        self.history: List[Project] = []
        self.history_index = -1
        self.max_history = 50
        
    def new_project(self, name: str = 'Untitled Project') -> Project:
        project = Project(name=name)
        self.current_project = project
        self._save_history()
        logger.info(f'Created new project: {name}')
        return project
    
    def load_project(self, path: Path) -> Optional[Project]:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            project = Project.from_dict(data)
            project.metadata['file_path'] = str(path)
            self.current_project = project
            self.history = [project]
            self.history_index = 0
            
            logger.info(f'Loaded project: {path}')
            return project
            
        except Exception as e:
            logger.error(f'Failed to load project: {e}')
            return None
    
    def save_project(self, path: Optional[Path] = None) -> bool:
        if self.current_project is None:
            return False
            
        save_path = path or Path(self.current_project.metadata.get('file_path', ''))
        
        if not save_path:
            save_path = self.projects_dir / f"{self.current_project.name}.vforge"
        
        try:
            self.current_project.modified_at = datetime.now().isoformat()
            
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(self.current_project.to_dict(), f, indent=4)
            
            self.current_project.metadata['file_path'] = str(save_path)
            
            logger.info(f'Saved project: {save_path}')
            return True
            
        except Exception as e:
            logger.error(f'Failed to save project: {e}')
            return False
    
    def _save_history(self):
        if self.current_project:
            if self.history_index < len(self.history) - 1:
                self.history = self.history[:self.history_index + 1]
            
            self.history.append(Project.from_dict(self.current_project.to_dict()))
            
            if len(self.history) > self.max_history:
                self.history.pop(0)
            else:
                self.history_index += 1
    
    def undo(self) -> bool:
        if self.history_index > 0:
            self.history_index -= 1
            self.current_project = Project.from_dict(
                self.history[self.history_index].to_dict()
            )
            return True
        return False
    
    def redo(self) -> bool:
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.current_project = Project.from_dict(
                self.history[self.history_index].to_dict()
            )
            return True
        return False
    
    def get_recent_projects(self) -> List[Path]:
        projects = sorted(self.projects_dir.glob('*.vforge'), key=lambda p: p.stat().st_mtime, reverse=True)
        return projects[:10]


project_manager = ProjectManager()
