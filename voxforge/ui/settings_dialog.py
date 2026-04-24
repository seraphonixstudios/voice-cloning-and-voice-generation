import sys
from PyQt6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit,
    QPushButton, QLabel, QGroupBox, QSlider, QScrollArea,
    QFrame, QListWidget, QGridLayout, QFileDialog
)
from PyQt6.QtCore import Qt, QSettings, pyqtSignal
from PyQt6.QtGui import QFont


class SettingsDialog(QDialog):
    settings_applied = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('VOXFORGE // SETTINGS')
        self.setMinimumSize(700, 600)
        self.setStyleSheet('''
            QDialog {
                background-color: #0a0a0f;
                color: #00ff41;
            }
            QLabel {
                color: #00ff41;
                font-family: Consolas;
            }
            QGroupBox {
                color: #00ff41;
                border: 2px solid #00ff41;
                margin-top: 12px;
                padding-top: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 4px 10px;
            }
        ''')
        
        self.settings = QSettings('VoxForge', 'Pro')
        self._init_ui()
        self._load_settings()
        
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet('''
            QTabWidget::pane {
                border: 2px solid #00ff41;
                background-color: #0d0d14;
            }
            QTabBar::tab {
                background-color: #0a0a0f;
                color: #00ff41;
                padding: 10px 20px;
                border: 2px solid #00ff41;
                border-bottom: none;
            }
            QTabBar::tab:selected {
                background-color: #00ff41;
                color: #0a0a0f;
            }
        ''')
        
        self.tabs.addTab(self._create_appearance_tab(), '// APPEARANCE')
        self.tabs.addTab(self._create_audio_tab(), '// AUDIO')
        self.tabs.addTab(self._create_interface_tab(), '// INTERFACE')
        self.tabs.addTab(self._create_shortcuts_tab(), '// SHORTCUTS')
        self.tabs.addTab(self._create_accessibility_tab(), '// ACCESSIBILITY')
        
        layout.addWidget(self.tabs)
        
        buttons = QHBoxLayout()
        self.btn_apply = QPushButton('[ APPLY ]')
        self.btn_apply.setStyleSheet('''
            QPushButton {
                background-color: #00ff41;
                color: #0a0a0f;
                border: 2px solid #00ff41;
                padding: 10px 20px;
                font-family: Consolas;
                font-weight: bold;
            }
        ''')
        self.btn_apply.clicked.connect(self._apply_settings)
        
        self.btn_ok = QPushButton('[ OK ]')
        self.btn_ok.setStyleSheet('''
            QPushButton {
                background-color: #0a0a0f;
                color: #00ff41;
                border: 2px solid #00ff41;
                padding: 10px 20px;
                font-family: Consolas;
                font-weight: bold;
            }
        ''')
        self.btn_ok.clicked.connect(self._ok_settings)
        
        self.btn_cancel = QPushButton('[ CANCEL ]')
        self.btn_cancel.setStyleSheet('''
            QPushButton {
                background-color: #0a0a0f;
                color: #00ff41;
                border: 2px solid #00ff41;
                padding: 10px 20px;
                font-family: Consolas;
                font-weight: bold;
            }
        ''')
        self.btn_cancel.clicked.connect(self.reject)
        
        buttons.addStretch()
        buttons.addWidget(self.btn_apply)
        buttons.addWidget(self.btn_ok)
        buttons.addWidget(self.btn_cancel)
        
        layout.addLayout(buttons)
        
    def _create_appearance_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        theme_group = QGroupBox('THEME SELECTION')
        theme_layout = QVBoxLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(['CYBERPUNK', 'MATRIX', 'MAX HEADROOM'])
        self.theme_combo.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 8px;
                font-family: Consolas;
            }
        ''')
        theme_layout.addWidget(QLabel('Active Theme:'))
        theme_layout.addWidget(self.theme_combo)
        theme_group.setLayout(theme_layout)
        layout.addWidget(theme_group)
        
        visual_group = QGroupBox('VISUAL OPTIONS')
        visual_layout = QVBoxLayout()
        
        self.check_animations = QCheckBox('Enable UI Animations')
        self.check_animations.setStyleSheet('color: #00ff41;')
        self.check_animations.setChecked(True)
        
        self.check_glow = QCheckBox('Enable Neon Glow Effects')
        self.check_glow.setStyleSheet('color: #00ff41;')
        self.check_glow.setChecked(True)
        
        self.check_waveform = QCheckBox('Show Waveform Visualization')
        self.check_waveform.setStyleSheet('color: #00ff41;')
        self.check_waveform.setChecked(True)
        
        visual_layout.addWidget(self.check_animations)
        visual_layout.addWidget(self.check_glow)
        visual_layout.addWidget(self.check_waveform)
        visual_group.setLayout(visual_layout)
        layout.addWidget(visual_group)
        
        layout.addStretch()
        return widget
    
    def _create_audio_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        output_group = QGroupBox('DEFAULT OUTPUT SETTINGS')
        output_layout = QGridLayout()
        
        output_layout.addWidget(QLabel('Default Format:'), 0, 0)
        self.default_format = QComboBox()
        self.default_format.addItems(['WAV', 'MP3', 'FLAC', 'OGG'])
        self.default_format.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        output_layout.addWidget(self.default_format, 0, 1)
        
        output_layout.addWidget(QLabel('Sample Rate:'), 1, 0)
        self.sample_rate = QComboBox()
        self.sample_rate.addItems(['44100 Hz', '48000 Hz', '96000 Hz'])
        self.sample_rate.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        output_layout.addWidget(self.sample_rate, 1, 1)
        
        output_layout.addWidget(QLabel('Bit Depth:'), 2, 0)
        self.bit_depth = QComboBox()
        self.bit_depth.addItems(['16-bit', '24-bit', '32-bit'])
        self.bit_depth.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        output_layout.addWidget(self.bit_depth, 2, 1)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        tts_group = QGroupBox('TTS DEFAULTS')
        tts_layout = QGridLayout()
        
        tts_layout.addWidget(QLabel('Default Engine:'), 0, 0)
        self.default_engine = QComboBox()
        self.default_engine.addItems(['EDGE_TTS', 'GTTS', 'COQUI'])
        self.default_engine.setStyleSheet('''
            QComboBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        tts_layout.addWidget(self.default_engine, 0, 1)
        
        tts_layout.addWidget(QLabel('Default Voice:'), 1, 0)
        self.default_voice = QLineEdit('en-US-AriaNeural')
        self.default_voice.setStyleSheet('''
            QLineEdit {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        tts_layout.addWidget(self.default_voice, 1, 1)
        
        tts_group.setLayout(tts_layout)
        layout.addWidget(tts_group)
        
        layout.addStretch()
        return widget
    
    def _create_interface_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        behavior_group = QGroupBox('INTERFACE BEHAVIOR')
        behavior_layout = QVBoxLayout()
        
        self.check_autosave = QCheckBox('Auto-save projects')
        self.check_autosave.setStyleSheet('color: #00ff41;')
        self.check_autosave.setChecked(True)
        
        self.check_confirm = QCheckBox('Show confirmation dialogs')
        self.check_confirm.setStyleSheet('color: #00ff41;')
        self.check_confirm.setChecked(True)
        
        self.check_tooltips = QCheckBox('Enable tooltips')
        self.check_tooltips.setStyleSheet('color: #00ff41;')
        self.check_tooltips.setChecked(True)
        
        self.check_startup = QCheckBox('Show welcome screen on startup')
        self.check_startup.setStyleSheet('color: #00ff41;')
        self.check_startup.setChecked(True)
        
        behavior_layout.addWidget(self.check_autosave)
        behavior_layout.addWidget(self.check_confirm)
        behavior_layout.addWidget(self.check_tooltips)
        behavior_layout.addWidget(self.check_startup)
        behavior_group.setLayout(behavior_layout)
        layout.addWidget(behavior_group)
        
        paths_group = QGroupBox('DEFAULT PATHS')
        paths_layout = QVBoxLayout()
        
        export_row = QHBoxLayout()
        self.export_path = QLineEdit()
        self.export_path.setStyleSheet('''
            QLineEdit {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        btn_export = QPushButton('[ BROWSE ]')
        btn_export.clicked.connect(self._browse_export)
        btn_export.setStyleSheet('''
            QPushButton {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px 12px;
            }
        ''')
        export_row.addWidget(QLabel('Export:'))
        export_row.addWidget(self.export_path)
        export_row.addWidget(btn_export)
        paths_layout.addLayout(export_row)
        
        paths_group.setLayout(paths_layout)
        layout.addWidget(paths_group)
        
        layout.addStretch()
        return widget
    
    def _create_shortcuts_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        shortcuts = [
            ('FILE OPERATIONS', [
                ('Ctrl+N', 'New Project'),
                ('Ctrl+O', 'Open Project'),
                ('Ctrl+S', 'Save Project'),
                ('Ctrl+I', 'Import Audio'),
                ('Ctrl+E', 'Export Audio'),
            ]),
            ('EDIT', [
                ('Ctrl+Z', 'Undo'),
                ('Ctrl+Y', 'Redo'),
                ('Ctrl+X', 'Cut'),
                ('Ctrl+C', 'Copy'),
                ('Ctrl+V', 'Paste'),
                ('Del', 'Delete'),
                ('Ctrl+A', 'Select All'),
            ]),
            ('PLAYBACK', [
                ('Space', 'Play/Stop'),
                ('P', 'Pause/Resume'),
                ('Ctrl+G', 'Generate Speech'),
            ]),
            ('NAVIGATION', [
                ('F11', 'Toggle Fullscreen'),
                ('F1', 'Help'),
                ('Esc', 'Close Dialog'),
            ]),
        ]
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        
        for category, items in shortcuts:
            group = QGroupBox(category)
            group_layout = QGridLayout()
            
            for i, (key, action) in enumerate(items):
                key_label = QLabel(f'[{key}]')
                key_label.setStyleSheet('color: #00ff41; font-weight: bold;')
                action_label = QLabel(action)
                action_label.setStyleSheet('color: #00cc33;')
                group_layout.addWidget(key_label, i, 0)
                group_layout.addWidget(action_label, i, 1)
            
            group.setLayout(group_layout)
            scroll_layout.addWidget(group)
        
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)
        
        return widget
    
    def _create_accessibility_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        vision_group = QGroupBox('VISION')
        vision_layout = QVBoxLayout()
        
        self.check_high_contrast = QCheckBox('High Contrast Mode')
        self.check_high_contrast.setStyleSheet('color: #00ff41;')
        
        vision_layout.addWidget(QLabel('Text Scale:'))
        self.text_scale = QSlider(Qt.Orientation.Horizontal)
        self.text_scale.setMinimum(80)
        self.text_scale.setMaximum(150)
        self.text_scale.setValue(100)
        self.text_scale.setStyleSheet('''
            QSlider::groove:horizontal {
                border: 1px solid #00ff41;
                background: #0a0a0f;
                height: 6px;
            }
            QSlider::handle:horizontal {
                background: #00ff41;
                width: 16px;
                height: 16px;
                margin: -5px 0;
            }
        ''')
        
        self.check_colorblind = QCheckBox('Color Blind Friendly Mode')
        self.check_colorblind.setStyleSheet('color: #00ff41;')
        
        vision_layout.addWidget(self.check_high_contrast)
        vision_layout.addWidget(self.text_scale)
        vision_layout.addWidget(self.check_colorblind)
        vision_group.setLayout(vision_layout)
        layout.addWidget(vision_group)
        
        motor_group = QGroupBox('MOTOR & INPUT')
        motor_layout = QVBoxLayout()
        
        self.check_keyboard_nav = QCheckBox('Enhanced Keyboard Navigation')
        self.check_keyboard_nav.setStyleSheet('color: #00ff41;')
        self.check_keyboard_nav.setChecked(True)
        
        motor_layout.addWidget(QLabel('UI Delay (ms):'))
        self.ui_delay = QSpinBox()
        self.ui_delay.setRange(0, 1000)
        self.ui_delay.setValue(0)
        self.ui_delay.setStyleSheet('''
            QSpinBox {
                background-color: #0a0a0f;
                border: 2px solid #00ff41;
                color: #00ff41;
                padding: 6px;
            }
        ''')
        
        motor_layout.addWidget(self.check_keyboard_nav)
        motor_layout.addWidget(self.ui_delay)
        motor_group.setLayout(motor_layout)
        layout.addWidget(motor_group)
        
        layout.addStretch()
        return widget
    
    def _load_settings(self):
        theme = self.settings.value('theme', 'CYBERPUNK')
        self.theme_combo.setCurrentText(theme)
        
    def _apply_settings(self):
        self.settings.setValue('theme', self.theme_combo.currentText())
        self.settings.setValue('animations', self.check_animations.isChecked())
        self.settings.setValue('glow', self.check_glow.isChecked())
        self.settings.setValue('waveform', self.check_waveform.isChecked())
        self.settings.setValue('autosave', self.check_autosave.isChecked())
        self.settings.setValue('confirm', self.check_confirm.isChecked())
        self.settings.setValue('tooltips', self.check_tooltips.isChecked())
        self.settings_applied.emit()
        
    def _ok_settings(self):
        self._apply_settings()
        self.accept()
        
    def _browse_export(self):
        path = QFileDialog.getExistingDirectory(self, 'Select Export Directory')
        if path:
            self.export_path.setText(path)
