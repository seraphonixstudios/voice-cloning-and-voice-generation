from PyQt6.QtWidgets import QToolTip
from PyQt6.QtGui import QFont


TOOLTIPS = {
    # File menu
    'new_project': 'Create a new project (Ctrl+N)\n\nStarts fresh with empty workspace',
    'open_project': 'Open existing project (Ctrl+O)\n\nSupports .vforge format',
    'save_project': 'Save current project (Ctrl+S)\n\nPreserves all settings and audio',
    'import_audio': 'Import audio file (Ctrl+I)\n\nSupports WAV, MP3, FLAC, OGG',
    'export_audio': 'Export audio (Ctrl+E)\n\nChoose format: WAV, MP3, FLAC',
    'exit': 'Exit application (Alt+F4)\n\nDon\'t forget to save!',
    
    # Edit menu
    'undo': 'Undo last action (Ctrl+Z)\n\nRevert changes step by step',
    'redo': 'Redo undone action (Ctrl+Y)\n\nRestore previously undone action',
    'cut': 'Cut selection (Ctrl+X)\n\nRemove and copy to clipboard',
    'copy': 'Copy selection (Ctrl+C)\n\nCopy to clipboard without removing',
    'paste': 'Paste from clipboard (Ctrl+V)\n\nInsert clipboard content',
    'delete': 'Delete selection (Del)\n\nRemove selected items permanently',
    'select_all': 'Select all (Ctrl+A)\n\nMark everything for editing',
    
    # Voice controls
    'voice_clone': 'Clone a new voice\n\nUpload audio sample to create custom voice',
    'voice_refresh': 'Refresh voice library\n\nScan for new voices',
    'voice_select': 'Select voice for TTS\n\nChoose from neural voices',
    'preset_select': 'Load preset settings\n\nApply saved parameter combinations',
    'preset_save': 'Save current settings\n\nStore as reusable preset',
    'preset_delete': 'Delete selected preset\n\nRemove permanently',
    
    # Parameters
    'pitch': 'Adjust pitch (-12 to +12 semitones)\n\nLower = deeper, Higher = higher',
    'speed': 'Adjust speed (0.5x to 2.0x)\n\n0.5 = half speed, 2.0 = double speed',
    'volume': 'Adjust volume (-20dB to +6dB)\n\nControl output loudness',
    
    # Playback
    'play': 'Play audio (Space)\n\nStart playback from beginning',
    'stop': 'Stop playback (Space)\n\nHalt and reset to start',
    'pause': 'Pause/Resume (P)\n\nToggle playback state',
    
    # Generation
    'generate': 'Generate speech (Ctrl+G)\n\nConvert text to audio',
    
    # Effects
    'eq': '5-band parametric equalizer\n\nShape frequency response',
    'compressor': 'Dynamic range compression\n\nReduce loud peaks',
    'reverb': 'Add spatial depth\n\nSimulate room acoustics',
    'delay': 'Add echo effect\n\nCreate depth and space',
    'normalize': 'Normalize audio levels\n\nMatch peak to target',
    
    # Navigation
    'voice_tab': 'Voice selection & cloning\n\nManage voices and presets',
    'effects_tab': 'Audio effects processing\n\nApply EQ, compression, reverb',
    'output_tab': 'Export settings\n\nConfigure output format',
    'history_tab': 'Edit history\n\nReview and restore changes',
    
    # Status
    'engine_select': 'Select TTS engine\n\nEdge: Fast, GTTS: Reliable, Coqui: High quality',
    'language_select': 'Choose output language\n\nAffects voice selection',
}


def get_tooltip(key: str, default: str = '') -> str:
    return TOOLTIPS.get(key, default)


class HintManager:
    def __init__(self):
        self._hints_enabled = True
        self._hint_font = QFont('Consolas', 9)
        
    def set_enabled(self, enabled: bool):
        self._hint_enabled = enabled
        
    def show_hint(self, key: str, widget=None):
        if not self._hints_enabled:
            return
            
        tooltip = get_tooltip(key)
        if tooltip and widget:
            QToolTip.setFont(self._hint_font)
            widget.setToolTip(tooltip)
            
    def install_hints(self, widget, key: str):
        self.show_hint(key, widget)


hint_manager = HintManager()
