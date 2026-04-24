import sys
import logging
from pathlib import Path
from typing import Optional, List
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QMenuBar, QMenu, QToolBar, QStatusBar, QDockWidget, QTabWidget,
    QMessageBox, QFileDialog, QLabel, QComboBox, QSlider, QCheckBox,
    QDoubleSpinBox, QTextEdit, QListWidget, QFrame, QGridLayout, 
    QSizePolicy, QProgressBar, QApplication, QProgressDialog
)
from PyQt6.QtCore import Qt, QTimer, QSettings, pyqtSignal, QSize
from PyQt6.QtGui import QAction, QKeySequence, QFont, QDragEnterEvent, QDropEvent, QShortcut

logger = logging.getLogger('VoxForge.UI')

from .widgets import (
    NeonButton, GlowSlider, NeonFrame, CyberLabel,
    AudioMeter, WaveformWidget, TerminalWidget, StatusIndicator
)
from .settings_dialog import SettingsDialog
from .hints import hint_manager

# Import core functionality
from ..tts.worker import TTSWorker
from ..core.avatar_generator import AvatarGenerator, AvatarConfig
from ..audio.player import audio_player
from ..core.batch_processor import batch_processor, BatchTask


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle('VOXFORGE // PRO v2.0 [ENHANCED]')
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        self.settings = QSettings('VoxForge', 'Pro')
        self._undo_stack: List[dict] = []
        self._redo_stack: List[dict] = []
        self._max_undo = 50
        
        self.current_audio_path: Optional[Path] = None
        self.is_playing = False
        self.is_generating = False
        
        # Initialize core components
        self._tts_worker = TTSWorker()
        self._tts_worker.progress.connect(self._on_tts_progress)
        self._tts_worker.finished.connect(self._on_tts_finished)
        
        self._avatar_generator = AvatarGenerator()
        self._avatar_generator.avatar_generated.connect(self._on_avatar_generated)
        self._avatar_generator.generation_failed.connect(self._on_avatar_failed)
        self._avatar_generator.progress_updated.connect(self._on_avatar_progress)
        
        # Audio player connections
        audio_player.position_changed.connect(self._on_player_position_changed)
        audio_player.state_changed.connect(self._on_player_state_changed)
        audio_player.playback_finished.connect(self._on_player_finished)
        
        self.setAcceptDrops(True)
        
        self._init_ui()
        self._create_menu_bar()
        self._create_toolbars()
        self._create_dock_widgets()
        self._setup_keyboard_shortcuts()
        self._connect_signals()
        self._apply_tooltips()
        
        self.statusBar().showMessage('>> SYSTEM ONLINE // READY')
        
    def _init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(4)
        
        breadcrumb = QHBoxLayout()
        self.breadcrumb_label = QLabel('// MAIN > VOICE_MATRIX > READY')
        self.breadcrumb_label.setStyleSheet('color: #00cc33; font-family: Consolas; padding: 4px;')
        breadcrumb.addWidget(self.breadcrumb_label)
        breadcrumb.addStretch()
        
        main_layout.addLayout(breadcrumb)
        
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        left_panel = self._create_left_panel()
        center_panel = self._create_center_panel()
        
        self.main_splitter.addWidget(left_panel)
        self.main_splitter.addWidget(center_panel)
        self.main_splitter.setSizes([380, 1100])
        
        main_layout.addWidget(self.main_splitter)
        
    def _create_left_panel(self) -> QWidget:
        panel = NeonFrame()
        panel.setMinimumWidth(350)
        panel.setMaximumWidth(450)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        
        header = QLabel('// VOICE MATRIX')
        header.setFont(QFont('Consolas', 16, QFont.Weight.Bold))
        header.setStyleSheet('color: #00ff41; text-shadow: 0 0 10px #00ff41; letter-spacing: 3px; padding: 10px;')
        layout.addWidget(header)
        
        clone_section = NeonFrame()
        clone_layout = QVBoxLayout(clone_section)
        clone_layout.setContentsMargins(10, 10, 10, 10)
        
        clone_title = CyberLabel('>> VOICE CLONING')
        clone_title.setHeading()
        clone_layout.addWidget(clone_title)
        
        hint = QLabel('TIP: Drag & drop audio files here')
        hint.setStyleSheet('color: #006622; font-size: 10px;')
        clone_layout.addWidget(hint)
        
        clone_btns = QHBoxLayout()
        self.btn_clone = NeonButton('[ CLONE ]')
        self.btn_refresh = NeonButton('[ REFRESH ]')
        clone_btns.addWidget(self.btn_clone)
        clone_btns.addWidget(self.btn_refresh)
        clone_layout.addLayout(clone_btns)
        
        layout.addWidget(clone_section)
        
        voice_library = NeonFrame()
        voice_layout = QVBoxLayout(voice_library)
        voice_layout.setContentsMargins(10, 10, 10, 10)
        
        voice_header = CyberLabel('>> VOICE LIBRARY')
        voice_header.setHeading()
        voice_layout.addWidget(voice_header)
        
        voice_filter = QHBoxLayout()
        self.voice_filter_input = QComboBox()
        self.voice_filter_input.setEditable(True)
        self.voice_filter_input.setPlaceholderText('Filter voices...')
        self.voice_filter_input.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 1px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        voice_filter.addWidget(self.voice_filter_input)
        voice_layout.addLayout(voice_filter)
        
        self.voice_list = QListWidget()
        self.voice_list.setMinimumHeight(180)
        self.voice_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.voice_list.customContextMenuRequested.connect(self._show_voice_context_menu)
        
        voices = [
            '▸ ARIA_NEURAL [en-US] ★',
            '▸ GUY_NEURAL [en-US]',
            '▸ JENNY_NEURAL [en-US]',
            '▸ SONIA_GB [en-GB]',
            '▸ RYAN_GB [en-GB]',
            '▸ NATASHA_AU [en-AU]',
            '▸ DENISE_FR [fr-FR]',
            '▸ KATJA_DE [de-DE]',
            '▸ NANAMI_JP [ja-JP]',
            '▸ XIAOXIAO_CN [zh-CN]',
        ]
        self.voice_list.addItems(voices)
        voice_layout.addWidget(self.voice_list)
        
        layout.addWidget(voice_library)
        
        presets_frame = NeonFrame()
        presets_layout = QVBoxLayout(presets_frame)
        presets_layout.setContentsMargins(10, 10, 10, 10)
        
        presets_header = CyberLabel('>> PRESETS')
        presets_header.setHeading()
        presets_layout.addWidget(presets_header)
        
        self.presets_list = QListWidget()
        self.presets_list.setMinimumHeight(120)
        self.presets_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.presets_list.customContextMenuRequested.connect(self._show_preset_context_menu)
        
        presets = ['▸ DEFAULT', '▸ PODCAST_INTRO', '▸ NARRATION', '▸ CHARACTER_VOICE', '▸ ASMR_STYLE', '▸ BROADCAST']
        self.presets_list.addItems(presets)
        presets_layout.addWidget(self.presets_list)
        
        preset_btns = QHBoxLayout()
        self.btn_save_preset = NeonButton('[ SAVE ]')
        self.btn_delete_preset = NeonButton('[ DEL ]')
        preset_btns.addWidget(self.btn_save_preset)
        preset_btns.addWidget(self.btn_delete_preset)
        presets_layout.addLayout(preset_btns)
        
        layout.addWidget(presets_frame)
        
        params_frame = NeonFrame()
        params_layout = QVBoxLayout(params_frame)
        params_layout.setContentsMargins(10, 10, 10, 10)
        
        params_header = CyberLabel('>> PARAMETERS')
        params_header.setHeading()
        params_layout.addWidget(params_header)
        
        grid = QGridLayout()
        
        grid.addWidget(QLabel('PITCH'), 0, 0)
        self.pitch_slider = GlowSlider(Qt.Orientation.Horizontal)
        self.pitch_slider.setMinimum(-12)
        self.pitch_slider.setMaximum(12)
        self.pitch_slider.setValue(0)
        self.pitch_value = QLabel('0')
        self.pitch_value.setStyleSheet('color: #00ff41; font-weight: bold;')
        grid.addWidget(self.pitch_slider, 0, 1)
        grid.addWidget(self.pitch_value, 0, 2)
        
        grid.addWidget(QLabel('SPEED'), 1, 0)
        self.speed_slider = GlowSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(200)
        self.speed_slider.setValue(100)
        self.speed_value = QLabel('1.0x')
        self.speed_value.setStyleSheet('color: #00ff41; font-weight: bold;')
        grid.addWidget(self.speed_slider, 1, 1)
        grid.addWidget(self.speed_value, 1, 2)
        
        grid.addWidget(QLabel('VOLUME'), 2, 0)
        self.volume_slider = GlowSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setMinimum(-20)
        self.volume_slider.setMaximum(6)
        self.volume_slider.setValue(0)
        self.volume_value = QLabel('0 dB')
        self.volume_value.setStyleSheet('color: #00ff41; font-weight: bold;')
        grid.addWidget(self.volume_slider, 2, 1)
        grid.addWidget(self.volume_value, 2, 2)
        
        params_layout.addLayout(grid)
        
        layout.addWidget(params_frame)
        
        layout.addStretch()
        
        return panel
    
    def _create_center_panel(self) -> QWidget:
        panel = QWidget()
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        tabs = QTabWidget()
        tabs.setStyleSheet('''
            QTabWidget::pane {
                border: 2px solid #00ff41;
                background-color: #0d0d14;
            }
            QTabBar::tab {
                background-color: #0a0a0f;
                color: #00ff41;
                padding: 10px 24px;
                border: 2px solid #00ff41;
                border-bottom: none;
                font-family: Consolas;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #00ff41;
                color: #0a0a0f;
            }
            QTabBar::tab:hover:!selected {
                background-color: #003300;
            }
        ''')
        
        tabs.addTab(self._create_text_tab(), '// TEXT_INPUT')
        tabs.addTab(self._create_batch_tab(), '// BATCH_PROCESS')
        tabs.addTab(self._create_history_tab(), '// HISTORY')
        
        layout.addWidget(tabs)
        
        waveform_frame = NeonFrame()
        waveform_layout = QVBoxLayout(waveform_frame)
        waveform_layout.setContentsMargins(10, 10, 10, 10)
        
        wave_header = CyberLabel('>> WAVEFORM DISPLAY')
        wave_header.setHeading()
        waveform_layout.addWidget(wave_header)
        
        hint = QLabel('TIP: Click on waveform to set playhead')
        hint.setStyleSheet('color: #006622; font-size: 10px;')
        waveform_layout.addWidget(hint)
        
        self.waveform = WaveformWidget()
        self.waveform.setMinimumHeight(220)
        waveform_layout.addWidget(self.waveform)
        
        controls_layout = QHBoxLayout()
        
        play_btn = NeonButton('▶ PLAY')
        stop_btn = NeonButton('⏹ STOP')
        pause_btn = NeonButton('⏸ PAUSE')
        stop_btn.setEnabled(False)
        pause_btn.setEnabled(False)
        
        self.btn_play = play_btn
        self.btn_stop = stop_btn
        self.btn_pause = pause_btn
        
        controls_layout.addWidget(play_btn)
        controls_layout.addWidget(stop_btn)
        controls_layout.addWidget(pause_btn)
        
        controls_layout.addStretch()
        
        self.time_label = QLabel('00:00.000 / 00:00.000')
        self.time_label.setStyleSheet('color: #00ff41; font-family: Consolas; font-size: 14px; font-weight: bold; padding: 8px; border: 1px solid #00ff41;')
        controls_layout.addWidget(self.time_label)
        
        waveform_layout.addLayout(controls_layout)
        
        self.audio_meter = AudioMeter()
        self.audio_meter.setMinimumHeight(24)
        waveform_layout.addWidget(self.audio_meter)
        
        layout.addWidget(waveform_frame)
        
        output_frame = NeonFrame()
        output_layout = QVBoxLayout(output_frame)
        output_layout.setContentsMargins(10, 10, 10, 10)
        
        output_header = CyberLabel('>> OUTPUT CONTROL')
        output_header.setHeading()
        output_layout.addWidget(output_header)
        
        output_grid = QGridLayout()
        
        self.btn_generate = NeonButton('[ ⚡ GENERATE ]')
        self.btn_generate.setMinimumHeight(50)
        output_grid.addWidget(self.btn_generate, 0, 0, 1, 2)
        
        self.btn_export = NeonButton('[ 📤 EXPORT ]')
        self.btn_export.setMinimumHeight(50)
        output_grid.addWidget(self.btn_export, 0, 2, 1, 2)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(20)
        self.progress_bar.setStyleSheet('''
            QProgressBar {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                text-align: center;
                color: #00ff41;
                font-family: Consolas;
            }
            QProgressBar::chunk {
                background-color: #00ff41;
            }
        ''')
        self.progress_bar.setVisible(False)
        output_grid.addWidget(self.progress_bar, 1, 0, 1, 4)
        
        output_layout.addLayout(output_grid)
        
        layout.addWidget(output_frame)
        
        self.terminal = TerminalWidget()
        self.terminal.setMinimumHeight(120)
        self.terminal.append('>> VOXFORGE PRO v2.0 initialized', '#00ff41')
        self.terminal.append('>> Drag & drop audio files to clone voices', '#00cc33')
        self.terminal.append('>> Press F1 for help | Ctrl+, for settings', '#00cc33')
        
        layout.addWidget(self.terminal)
        
        return panel
    
    def _create_text_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        
        header = CyberLabel('>> ENTER TEXT FOR TTS')
        header.setHeading()
        layout.addWidget(header)
        
        hint = QLabel('HINT: Press Ctrl+G to generate | Max 10,000 characters')
        hint.setStyleSheet('color: #006622; font-size: 10px;')
        layout.addWidget(hint)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText('// ENTER TEXT TO GENERATE SPEECH...\n\nExample: Welcome to the future of voice synthesis.')
        self.text_input.setMinimumHeight(150)
        self.text_input.setAcceptRichText(False)
        
        self.char_count = QLabel('Characters: 0')
        self.char_count.setStyleSheet('color: #00ff41; font-size: 10px;')
        
        layout.addWidget(self.text_input)
        layout.addWidget(self.char_count)
        
        return widget
    
    def _create_batch_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        
        header = CyberLabel('>> BATCH PROCESSING')
        header.setHeading()
        layout.addWidget(header)
        
        hint = QLabel('HINT: Process multiple texts sequentially')
        hint.setStyleSheet('color: #006622; font-size: 10px;')
        layout.addWidget(hint)
        
        self.batch_list = QListWidget()
        self.batch_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.batch_list.addItem('[1] Welcome to our podcast...')
        self.batch_list.addItem('[2] Introducing today\'s topic...')
        self.batch_list.addItem('[3] Thank you for listening...')
        
        layout.addWidget(self.batch_list)
        
        batch_btns = QHBoxLayout()
        btn_add = NeonButton('[ ADD ]')
        btn_remove = NeonButton('[ REMOVE ]')
        btn_process = NeonButton('[ PROCESS ALL ]')
        batch_btns.addWidget(btn_add)
        batch_btns.addWidget(btn_remove)
        batch_btns.addWidget(btn_process)
        
        layout.addLayout(batch_btns)
        layout.addStretch()
        
        return widget
    
    def _create_history_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        
        header = CyberLabel('>> EDIT HISTORY')
        header.setHeading()
        layout.addWidget(header)
        
        hint = QLabel('HINT: Ctrl+Z to undo | Ctrl+Y to redo | Max 50 states')
        hint.setStyleSheet('color: #006622; font-size: 10px;')
        layout.addWidget(hint)
        
        self.history_list = QListWidget()
        self.history_list.addItems([
            '[CURRENT] Voice generation settings',
            '[1] Changed pitch to +2',
            '[2] Selected voice: ARIA',
            '[3] Text input added',
        ])
        
        layout.addWidget(self.history_list)
        layout.addStretch()
        
        return widget

    def _create_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu('&File')
        
        new_action = QAction('&New Project\tCtrl+N', self)
        new_action.triggered.connect(self._on_new_project)
        file_menu.addAction(new_action)
        
        open_action = QAction('&Open Project\tCtrl+O', self)
        open_action.triggered.connect(self._on_open_project)
        file_menu.addAction(open_action)
        
        save_action = QAction('&Save Project\tCtrl+S', self)
        save_action.triggered.connect(self._on_save_project)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        import_action = QAction('&Import Audio\tCtrl+I', self)
        import_action.triggered.connect(self._on_import_audio)
        file_menu.addAction(import_action)
        
        export_action = QAction('&Export Audio\tCtrl+E', self)
        export_action.triggered.connect(self._on_export)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        settings_action = QAction('Se&ttings\tCtrl+,', self)
        settings_action.triggered.connect(self._show_settings)
        file_menu.addAction(settings_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('E&xit\tAlt+F4', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu('&Edit')
        
        undo_action = QAction('&Undo\tCtrl+Z', self)
        undo_action.triggered.connect(self._undo)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction('&Redo\tCtrl+Y', self)
        redo_action.triggered.connect(self._redo)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        cut_action = QAction('Cu&t\tCtrl+X', self)
        cut_action.triggered.connect(self._cut)
        edit_menu.addAction(cut_action)
        
        copy_action = QAction('&Copy\tCtrl+C', self)
        copy_action.triggered.connect(self._copy)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction('&Paste\tCtrl+V', self)
        paste_action.triggered.connect(self._paste)
        edit_menu.addAction(paste_action)
        
        voice_menu = menubar.addMenu('&Voice')
        
        clone_action = QAction('&Clone Voice...\tCtrl+Shift+C', self)
        clone_action.triggered.connect(self._on_clone_voice)
        voice_menu.addAction(clone_action)
        
        effects_menu = menubar.addMenu('&Effects')
        
        eq_action = QAction('&Equalizer', self)
        eq_action.triggered.connect(self._show_eq)
        effects_menu.addAction(eq_action)
        
        comp_action = QAction('&Compressor', self)
        comp_action.triggered.connect(self._show_compressor)
        effects_menu.addAction(comp_action)
        
        reverb_action = QAction('&Reverb', self)
        reverb_action.triggered.connect(self._show_reverb)
        effects_menu.addAction(reverb_action)
        
        view_menu = menubar.addMenu('&View')
        
        full_action = QAction('&Fullscreen\tF11', self)
        full_action.triggered.connect(self._toggle_fullscreen)
        view_menu.addAction(full_action)
        
        help_menu = menubar.addMenu('&Help')
        
        help_action = QAction('&Help\tF1', self)
        help_action.triggered.connect(self._show_help)
        help_menu.addAction(help_action)
        
        help_menu.addSeparator()
        
        about_action = QAction('&About', self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _create_toolbars(self):
        main_toolbar = QToolBar('Main Toolbar')
        main_toolbar.setMovable(False)
        self.addToolBar(main_toolbar)
        
        self.status_indicator = StatusIndicator()
        self.status_indicator.setActive(True)
        main_toolbar.addWidget(self.status_indicator)
        
        main_toolbar.addWidget(QLabel(' VOXFORGE // PRO '))
        main_toolbar.addSeparator()
        
        self.btn_new = NeonButton('[NEW]')
        self.btn_new.setFixedSize(70, 32)
        main_toolbar.addWidget(self.btn_new)
        
        self.btn_open = NeonButton('[OPEN]')
        self.btn_open.setFixedSize(70, 32)
        main_toolbar.addWidget(self.btn_open)
        
        self.btn_save = NeonButton('[SAVE]')
        self.btn_save.setFixedSize(70, 32)
        main_toolbar.addWidget(self.btn_save)
        
        main_toolbar.addSeparator()
        
        self.btn_undo = NeonButton('[UNDO]')
        self.btn_undo.setFixedSize(70, 32)
        main_toolbar.addWidget(self.btn_undo)
        
        self.btn_redo = NeonButton('[REDO]')
        self.btn_redo.setFixedSize(70, 32)
        main_toolbar.addWidget(self.btn_redo)
        
        main_toolbar.addSeparator()
        
        main_toolbar.addWidget(QLabel('ENGINE: '))
        
        self.engine_combo = QComboBox()
        self.engine_combo.addItems(['EDGE_TTS', 'GTTS', 'COQUI'])
        self.engine_combo.setFixedWidth(130)
        main_toolbar.addWidget(self.engine_combo)
        
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        main_toolbar.addWidget(spacer)
    
    def _create_dock_widgets(self):
        self.effects_dock = QDockWidget('EFFECTS RACK', self)
        self.effects_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        
        effects_widget = self._create_effects_widget()
        self.effects_dock.setWidget(effects_widget)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.effects_dock)
    
    def _create_effects_widget(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.effects_tabs = QTabWidget()
        
        eq_tab = self._create_eq_tab()
        self.effects_tabs.addTab(eq_tab, 'EQ')
        
        dynamics_tab = self._create_dynamics_tab()
        self.effects_tabs.addTab(dynamics_tab, 'DYNAMICS')
        
        spatial_tab = self._create_spatial_tab()
        self.effects_tabs.addTab(spatial_tab, 'SPATIAL')
        
        layout.addWidget(self.effects_tabs)
        
        return widget
    
    def _create_eq_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.eq_enable = QCheckBox('ENABLE EQUALIZER')
        self.eq_enable.setStyleSheet('color: #00ff41;')
        layout.addWidget(self.eq_enable)
        
        bands = [('SUB (60Hz)', -12, 12), ('LOW (230Hz)', -12, 12), ('MID (910Hz)', -12, 12),
                 ('HIGH (3.6kHz)', -12, 12), ('AIR (14kHz)', -12, 12)]
        
        for label, min_val, max_val in bands:
            band_layout = QHBoxLayout()
            band_layout.addWidget(QLabel(label))
            slider = GlowSlider(Qt.Orientation.Horizontal)
            slider.setMinimum(min_val)
            slider.setMaximum(max_val)
            slider.setValue(0)
            val_label = QLabel('0 dB')
            val_label.setStyleSheet('color: #00ff41; font-weight: bold; min-width: 40px;')
            band_layout.addWidget(slider)
            band_layout.addWidget(val_label)
            layout.addLayout(band_layout)
        
        layout.addStretch()
        return widget
    
    def _create_dynamics_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.compressor_enable = QCheckBox('ENABLE COMPRESSOR')
        self.compressor_enable.setStyleSheet('color: #00ff41;')
        layout.addWidget(self.compressor_enable)
        
        layout.addWidget(QLabel('THRESHOLD'))
        self.comp_threshold = GlowSlider(Qt.Orientation.Horizontal)
        self.comp_threshold.setMinimum(-60)
        self.comp_threshold.setMaximum(0)
        self.comp_threshold.setValue(-20)
        layout.addWidget(self.comp_threshold)
        
        layout.addWidget(QLabel('RATIO'))
        self.comp_ratio = GlowSlider(Qt.Orientation.Horizontal)
        self.comp_ratio.setMinimum(1)
        self.comp_ratio.setMaximum(20)
        self.comp_ratio.setValue(4)
        layout.addWidget(self.comp_ratio)
        
        layout.addStretch()
        return widget
    
    def _create_spatial_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.reverb_enable = QCheckBox('ENABLE REVERB')
        self.reverb_enable.setStyleSheet('color: #00ff41;')
        layout.addWidget(self.reverb_enable)
        
        layout.addWidget(QLabel('ROOM SIZE'))
        self.reverb_size = GlowSlider(Qt.Orientation.Horizontal)
        self.reverb_size.setMinimum(0)
        self.reverb_size.setMaximum(100)
        self.reverb_size.setValue(50)
        layout.addWidget(self.reverb_size)
        
        layout.addWidget(QLabel('WET/DRY'))
        self.reverb_mix = GlowSlider(Qt.Orientation.Horizontal)
        self.reverb_mix.setMinimum(0)
        self.reverb_mix.setMaximum(100)
        self.reverb_mix.setValue(30)
        layout.addWidget(self.reverb_mix)
        
        layout.addStretch()
        return widget
    
    def _setup_keyboard_shortcuts(self):
        QShortcut(QKeySequence('Ctrl+G'), self, self._on_generate)
        QShortcut(QKeySequence('Space'), self, self._toggle_play)
        QShortcut(QKeySequence('P'), self, self._toggle_pause)
        QShortcut(QKeySequence('Ctrl+,'), self, self._show_settings)
        QShortcut(QKeySequence('F1'), self, self._show_help)
        QShortcut(QKeySequence('Ctrl+D'), self, self._on_import_audio)
        QShortcut(QKeySequence('Del'), self, self._delete_selection)
    
    def _connect_signals(self):
        self.btn_generate.clicked.connect(self._on_generate)
        self.btn_export.clicked.connect(self._on_export)
        self.btn_clone.clicked.connect(self._on_clone_voice)
        self.btn_play.clicked.connect(self._on_play)
        self.btn_stop.clicked.connect(self._on_stop)
        
        self.text_input.textChanged.connect(self._update_char_count)
        
        self.pitch_slider.valueChanged.connect(lambda v: self.pitch_value.setText(str(v)))
        self.speed_slider.valueChanged.connect(lambda v: self.speed_value.setText(f'{v/100:.1f}x'))
        self.volume_slider.valueChanged.connect(lambda v: self.volume_value.setText(f'{v} dB'))
    
    def _apply_tooltips(self):
        from .hints import TOOLTIPS
        
        self.btn_clone.setToolTip(TOOLTIPS.get('voice_clone', ''))
        self.btn_generate.setToolTip(TOOLTIPS.get('generate', ''))
        self.btn_play.setToolTip(TOOLTIPS.get('play', ''))
        self.btn_stop.setToolTip(TOOLTIPS.get('stop', ''))
        self.text_input.setToolTip(TOOLTIPS.get('text_input', '// Enter text for TTS generation'))
        
        self.pitch_slider.setToolTip(TOOLTIPS.get('pitch', ''))
        self.speed_slider.setToolTip(TOOLTIPS.get('speed', ''))
        self.volume_slider.setToolTip(TOOLTIPS.get('volume', ''))
        
        self.engine_combo.setToolTip(TOOLTIPS.get('engine_select', ''))
        self.voice_list.setToolTip(TOOLTIPS.get('voice_select', ''))
        self.presets_list.setToolTip(TOOLTIPS.get('preset_select', ''))
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            for url in urls:
                if url.toLocalFile().endswith(('.wav', '.mp3', '.flac', '.ogg')):
                    event.acceptProposedAction()
                    return
        event.ignore()
    
    def dropEvent(self, event: QDropEvent):
        files = []
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if file_path.endswith(('.wav', '.mp3', '.flac', '.ogg')):
                files.append(file_path)
        
        if files:
            self.terminal.append(f'>> Dropped {len(files)} audio file(s)', '#00ff41')
            for f in files:
                self.terminal.append(f'   → {Path(f).name}', '#00cc33')
            
            if len(files) == 1:
                self._process_clone_file(files[0])
    
    def _process_clone_file(self, file_path: str):
        reply = QMessageBox.question(
            self, 'Voice Cloning',
            f'Clone voice from:\n{Path(file_path).name}?\n\nThis will analyze the audio characteristics.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.terminal.append(f'>> Starting voice clone analysis...', '#00ff41')
            QTimer.singleShot(1500, lambda: self.terminal.append('>> Analysis complete! Voice ready.', '#00ff41'))
    
    def _show_voice_context_menu(self, position):
        menu = QMenu()
        menu.setStyleSheet('''
            QMenu {
                background-color: #0d0d14;
                border: 2px solid #00ff41;
                color: #00ff41;
            }
            QMenu::item {
                padding: 8px 24px;
            }
            QMenu::item:selected {
                background-color: #00ff41;
                color: #0a0a0f;
            }
        ''')
        
        preview_action = menu.addAction('▶ Preview Voice')
        select_action = menu.addAction('✓ Select Voice')
        menu.addSeparator()
        add_fav_action = menu.addAction('★ Add to Favorites')
        clone_action = menu.addAction('⊕ Clone Similar')
        
        action = menu.exec(self.voice_list.mapToGlobal(position))
        
        if action == preview_action:
            self.terminal.append('>> Previewing voice...', '#00ff41')
        elif action == select_action:
            self.terminal.append('>> Voice selected', '#00ff41')
        elif action == add_fav_action:
            self.terminal.append('>> Added to favorites', '#00ff41')
    
    def _show_preset_context_menu(self, position):
        menu = QMenu()
        menu.setStyleSheet('''
            QMenu {
                background-color: #0d0d14;
                border: 2px solid #00ff41;
                color: #00ff41;
            }
            QMenu::item {
                padding: 8px 24px;
            }
            QMenu::item:selected {
                background-color: #00ff41;
                color: #0a0a0f;
            }
        ''')
        
        load_action = menu.addAction('✓ Load Preset')
        rename_action = menu.addAction('✎ Rename')
        menu.addSeparator()
        delete_action = menu.addAction('✕ Delete')
        
        action = menu.exec(self.presets_list.mapToGlobal(position))
        
        if action == load_action:
            self.terminal.append('>> Preset loaded', '#00ff41')
        elif action == delete_action:
            self.terminal.append('>> Preset deleted', '#ff0040')
    
    def _update_char_count(self):
        count = len(self.text_input.toPlainText())
        self.char_count.setText(f'Characters: {count} / 10000')
        if count > 9000:
            self.char_count.setStyleSheet('color: #ffaa00; font-size: 10px;')
        elif count > 9999:
            self.char_count.setStyleSheet('color: #ff0040; font-size: 10px;')
        else:
            self.char_count.setStyleSheet('color: #00ff41; font-size: 10px;')
    
    def _save_state(self):
        if len(self._undo_stack) >= self._max_undo:
            self._undo_stack.pop(0)
        
        state = {
            'text': self.text_input.toPlainText(),
            'pitch': self.pitch_slider.value(),
            'speed': self.speed_slider.value(),
            'volume': self.volume_slider.value(),
            'voice': self.voice_list.currentRow(),
        }
        self._undo_stack.append(state)
    
    def _undo(self):
        if self._undo_stack:
            state = self._undo_stack.pop()
            self._redo_stack.append(state)
            self._restore_state(state)
            self.terminal.append('>> Undo performed', '#00ff41')
        else:
            self.terminal.append('>> Nothing to undo', '#00cc33')
    
    def _redo(self):
        if self._redo_stack:
            state = self._redo_stack.pop()
            self._undo_stack.append(state)
            self._restore_state(state)
            self.terminal.append('>> Redo performed', '#00ff41')
        else:
            self.terminal.append('>> Nothing to redo', '#00cc33')
    
    def _restore_state(self, state):
        self.text_input.setPlainText(state.get('text', ''))
        self.pitch_slider.setValue(state.get('pitch', 0))
        self.speed_slider.setValue(state.get('speed', 100))
        self.volume_slider.setValue(state.get('volume', 0))
    
    def _cut(self):
        self.text_input.cut()
        self.terminal.append('>> Cut to clipboard', '#00cc33')
    
    def _copy(self):
        self.text_input.copy()
        self.terminal.append('>> Copied to clipboard', '#00cc33')
    
    def _paste(self):
        self.text_input.paste()
        self.terminal.append('>> Pasted from clipboard', '#00cc33')
    
    def _delete_selection(self):
        self.text_input.textCursor().removeSelectedText()
    
    def _toggle_play(self):
        if self.is_playing:
            self._on_stop()
        else:
            self._on_play()
    
    def _toggle_pause(self):
        self.terminal.append('>> Pause/Resume toggled', '#00ff41')
    
    def _show_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec()
        self.terminal.append('>> Settings opened', '#00ff41')
    
    def _show_help(self):
        from .help_dialog import HelpDialog
        dialog = HelpDialog(self)
        dialog.exec()
    
    def _change_theme(self, theme: str):
        from voxforge.utils.stylesheet import get_current_stylesheet
        app = QApplication.instance()
        app.setStyleSheet(get_current_stylesheet(theme))
        self.terminal.append(f'>> Theme changed to: {theme.upper()}', '#00ff41')
    
    def _on_new_project(self):
        self._save_state()
        self.text_input.clear()
        self.terminal.append('>> New project created', '#00ff41')
        self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > NEW_PROJECT')
        self.statusBar().showMessage('>> NEW PROJECT')
    
    def _on_open_project(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Open Project', '', 'VoxForge Project (*.vforge);;All Files (*)')
        if path:
            self.terminal.append(f'>> Opened: {path}', '#00ff41')
            self.breadcrumb_label.setText(f'// MAIN > VOICE_MATRIX > {Path(path).stem}')
    
    def _on_save_project(self):
        self.terminal.append('>> Project saved', '#00ff41')
        self.statusBar().showMessage('>> PROJECT SAVED')
    
    def _on_import_audio(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Import Audio', '', 'Audio Files (*.wav *.mp3 *.flac *.ogg);;All Files (*)')
        if path:
            self.current_audio_path = Path(path)
            self.terminal.append(f'>> Imported: {path}', '#00ff41')
    
    def _on_export(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Export Audio', '', 'WAV File (*.wav);;MP3 File (*.mp3);;FLAC File (*.flac)')
        if path:
            self.terminal.append(f'>> Exported: {path}', '#00ff41')
    
    def _on_clone_voice(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Select Reference Audio', '', 'Audio Files (*.wav *.mp3 *.flac);;All Files (*)')
        if path:
            self._process_clone_file(path)
    
    def _on_generate(self):
        text = self.text_input.toPlainText().strip()
        if not text:
            self.terminal.append('>> ERROR: No text entered', '#ff0040')
            QMessageBox.warning(self, 'Error', 'Please enter text to generate speech.')
            return
        
        self._save_state()
        self.is_generating = True
        self.btn_generate.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.terminal.append('>> Generating speech...', '#00cc33')
        self.terminal.append(f'   Text: "{text[:50]}{"..." if len(text) > 50 else ""}"', '#00cc33')
        self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > GENERATING')
        
        # Get current settings
        voice_id = "en-US-AriaNeural"  # Default
        engine = self.engine_combo.currentText().lower()
        
        # Create output path
        import tempfile
        output_path = Path(tempfile.gettempdir()) / f"generated_{hash(text) % 10000}.wav"
        
        # Set up TTS worker
        self._tts_worker.set_params(
            text=text,
            voice_id=voice_id,
            engine="edge" if engine == "edge_tts" else "gtts" if engine == "gtts" else "mock",
            output_path=output_path,
            pitch=self.pitch_slider.value(),
            speed=self.speed_slider.value() / 100.0,
            volume=self.volume_slider.value()
        )
        
        # Run in thread
        from PyQt6.QtCore import QThread
        self._tts_thread = QThread()
        self._tts_worker.moveToThread(self._tts_thread)
        self._tts_thread.started.connect(self._tts_worker.run)
        self._tts_thread.start()
    
    def _on_tts_progress(self, progress: int):
        self.progress_bar.setValue(progress)
    
    def _on_tts_finished(self, success: bool, message: str, output_path: str):
        self._tts_thread.quit()
        self._tts_thread.wait()
        
        self.is_generating = False
        self.btn_generate.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        if success:
            self.terminal.append('>> Generation complete!', '#00ff41')
            self.terminal.append(f'   Saved: {output_path}', '#00cc33')
            self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > READY')
            self.statusBar().showMessage('>> GENERATION COMPLETE')
            
            # Load into player
            if output_path:
                self.current_audio_path = Path(output_path)
                audio_player.load_audio(self.current_audio_path)
                self.terminal.append('>> Audio loaded into player', '#00ff41')
        else:
            self.terminal.append(f'>> ERROR: {message}', '#ff0040')
            QMessageBox.warning(self, 'Generation Failed', message)
            self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > ERROR')
    
    def _update_progress(self):
        value = self.progress_bar.value() + 4
        if value >= 100:
            self._progress_timer.stop()
        self.progress_bar.setValue(min(value, 99))
    
    def _generate_complete(self):
        """Legacy method - now handled by _on_tts_finished"""
        pass
    
    def _on_play(self):
        self.is_playing = True
        self.btn_play.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_pause.setEnabled(True)
        self.terminal.append('>> Playing audio...', '#00ff41')
        self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > PLAYING')
    
    def _on_stop(self):
        self.is_playing = False
        self.btn_play.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_pause.setEnabled(False)
        self.terminal.append('>> Playback stopped', '#00cc33')
        self.breadcrumb_label.setText('// MAIN > VOICE_MATRIX > READY')
    
    def _show_eq(self):
        self.effects_tabs.setCurrentIndex(0)
        self.effects_dock.show()
        self.terminal.append('>> Equalizer opened', '#00ff41')
    
    def _show_compressor(self):
        self.effects_tabs.setCurrentIndex(1)
        self.effects_dock.show()
        self.terminal.append('>> Compressor opened', '#00ff41')
    
    def _show_reverb(self):
        self.effects_tabs.setCurrentIndex(2)
        self.effects_dock.show()
        self.terminal.append('>> Reverb opened', '#00ff41')
    
    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.terminal.append('>> Windowed mode', '#00ff41')
        else:
            self.showFullScreen()
            self.terminal.append('>> Fullscreen mode', '#00ff41')
    
    def _show_about(self):
        QMessageBox.about(self, 'VOXFORGE PRO',
            '<h2 style="color: #00ff41;">VOXFORGE // PRO v2.0</h2>'
            '<p style="color: #00ff41;">Enhanced Voice Generation System</p>'
            '<p style="color: #00cc33;">Featuring accessibility & usability upgrades</p>'
            '<p style="color: #00ff41;">© 2024 VoxForge AI</p>'
        )
    
    def _on_player_position_changed(self, position: float):
        """Update UI when player position changes"""
        duration = audio_player.get_duration()
        self.time_label.setText(f'{position:.3f} / {duration:.3f}')
        
    def _on_player_state_changed(self, state: str):
        """Update UI when player state changes"""
        if state == 'playing':
            self.btn_play.setText('⏹ STOP')
            self.btn_pause.setEnabled(True)
        elif state == 'paused':
            self.btn_play.setText('▶ PLAY')
        elif state == 'stopped':
            self.btn_play.setText('▶ PLAY')
            self.btn_pause.setEnabled(False)
            self.btn_stop.setEnabled(False)
            
    def _on_player_finished(self):
        """Handle playback finished"""
        self.terminal.append('>> Playback finished', '#00cc33')
        self.btn_play.setText('▶ PLAY')
        
    def _on_avatar_generated(self, base64_img: str):
        """Handle avatar generation completion"""
        self.terminal.append('>> Avatar generated successfully!', '#00ff41')
        
    def _on_avatar_failed(self, error: str):
        """Handle avatar generation failure"""
        self.terminal.append(f'>> Avatar generation failed: {error}', '#ff0040')
        
    def _on_avatar_progress(self, progress: int):
        """Update avatar generation progress"""
        self.terminal.append(f'>> Avatar generation: {progress}%', '#00cc33')
        
    def closeEvent(self, event):
        if self.is_generating:
            reply = QMessageBox.question(self, 'Confirm Exit', 'Generation in progress. Are you sure?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
        self.terminal.append('>> Shutting down VOXFORGE PRO...', '#ff0040')
        event.accept()
