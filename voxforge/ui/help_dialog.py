from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextBrowser, QPushButton
from PyQt6.QtGui import QFont


class HelpDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('VOXFORGE // HELP')
        self.setMinimumSize(800, 600)
        self.setStyleSheet('''
            QDialog {
                background-color: #0a0a0f;
                color: #00ff41;
            }
            QTextBrowser {
                background-color: #0d0d14;
                color: #00ff41;
                border: 2px solid #00ff41;
                padding: 10px;
                font-family: Consolas;
            }
            QPushButton {
                background-color: #00ff41;
                color: #0a0a0f;
                border: 2px solid #00ff41;
                padding: 10px 20px;
                font-family: Consolas;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0a0a0f;
                color: #00ff41;
            }
        ''')
        
        layout = QVBoxLayout(self)
        
        text_browser = QTextBrowser()
        
        help_text = '''
<h2 style="color: #00ff41;">═══════════════════════════════════════</h2>
<h2 style="color: #00ff41;">   VOXFORGE PRO - QUICK HELP</h2>
<h2 style="color: #00ff41;">═══════════════════════════════════════</h2>

<h3 style="color: #00ff41;">🚀 GETTING STARTED</h3>
<ol style="color: #00cc33;">
<li>Enter text in the Text Input tab</li>
<li>Select a voice from the Voice Library</li>
<li>Adjust pitch, speed, and volume if needed</li>
<li>Click Generate to create audio</li>
<li>Preview and export when satisfied</li>
</ol>

<h3 style="color: #00ff41;">⌨️ KEYBOARD SHORTCUTS</h3>
<table style="color: #00cc33;">
<tr><td><b>Ctrl+N</b></td><td>New Project</td></tr>
<tr><td><b>Ctrl+O</b></td><td>Open Project</td></tr>
<tr><td><b>Ctrl+S</b></td><td>Save Project</td></tr>
<tr><td><b>Ctrl+G</b></td><td>Generate Speech</td></tr>
<tr><td><b>Ctrl+Z</b></td><td>Undo</td></tr>
<tr><td><b>Ctrl+Y</b></td><td>Redo</td></tr>
<tr><td><b>Space</b></td><td>Play/Stop</td></tr>
<tr><td><b>P</b></td><td>Pause/Resume</td></tr>
<tr><td><b>F1</b></td><td>Show Help</td></tr>
<tr><td><b>Ctrl+,</b></td><td>Settings</td></tr>
</table>

<h3 style="color: #00ff41;">🎤 VOICE CLONING</h3>
<p style="color: #00cc33;">
1. Drag and drop an audio file onto the Voice Cloning area<br>
2. Or click [CLONE] and select a reference file<br>
3. The system will analyze pitch, timbre, and characteristics<br>
4. Your cloned voice will appear in the Voice Library
</p>

<h3 style="color: #00ff41;">🎛️ AUDIO EFFECTS</h3>
<p style="color: #00cc33;">
• <b>EQ:</b> Shape frequencies with 5-band parametric EQ<br>
• <b>Compressor:</b> Control dynamic range<br>
• <b>Reverb:</b> Add spatial depth and room ambience<br>
• <b>Delay:</b> Create echo and time-based effects
</p>

<h3 style="color: #00ff41;">💡 TIPS & TRICKS</h3>
<ul style="color: #00cc33;">
<li>Right-click on lists for context menus</li>
<li>Use tabs for different workflows</li>
<li>Watch the terminal for system messages</li>
<li>The audio meter shows real-time levels</li>
<li>Drag & drop works throughout the app</li>
</ul>

<h3 style="color: #00ff41;">═══════════════════════════════════════</h3>
<p style="color: #006622; font-size: 10px;">For detailed documentation, visit: docs.voxforge.ai</p>
'''
        
        text_browser.setHtml(help_text)
        layout.addWidget(text_browser)
        
        close_btn = QPushButton('[ CLOSE ]')
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
