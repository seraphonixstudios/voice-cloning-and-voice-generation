def get_cyberpunk_stylesheet() -> str:
    return """
QMainWindow {
    background-color: #0a0a0f;
    color: #00ff41;
    font-family: 'Consolas', 'Courier New', monospace;
}

QWidget {
    background-color: transparent;
    color: #00ff41;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 13px;
}

QMenuBar {
    background-color: #0d0d14;
    border-bottom: 1px solid #00ff41;
    padding: 4px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 8px 16px;
    border: 1px solid transparent;
}

QMenuBar::item:selected {
    background-color: #00ff41;
    color: #0a0a0f;
    border: 1px solid #00ff41;
}

QMenu {
    background-color: #0d0d14;
    border: 1px solid #00ff41;
    padding: 4px;
}

QMenu::item {
    padding: 8px 32px 8px 16px;
    border: 1px solid transparent;
}

QMenu::item:selected {
    background-color: #003300;
    border: 1px solid #00ff41;
    color: #00ff41;
}

QToolBar {
    background-color: #0d0d14;
    border: none;
    border-bottom: 1px solid #00ff41;
    spacing: 8px;
    padding: 8px;
}

QStatusBar {
    background-color: #0d0d14;
    border-top: 1px solid #00ff41;
    color: #00ff41;
    padding: 4px;
}

QPushButton {
    background-color: #0d0d14;
    color: #00ff41;
    border: 2px solid #00ff41;
    border-radius: 0px;
    padding: 10px 20px;
    font-weight: bold;
    font-family: 'Consolas', monospace;
    text-transform: uppercase;
    letter-spacing: 2px;
}

QPushButton:hover {
    background-color: #00ff41;
    color: #0a0a0f;
    box-shadow: 0 0 20px #00ff41, 0 0 40px #00ff41;
}

QPushButton:pressed {
    background-color: #00cc33;
    color: #0a0a0f;
}

QPushButton:disabled {
    background-color: #1a1a1a;
    color: #333333;
    border-color: #333333;
    box-shadow: none;
}

QPushButton[primary="true"] {
    background-color: #00ff41;
    color: #0a0a0f;
    border: 2px solid #00ff41;
}

QPushButton[primary="true"]:hover {
    background-color: #0a0a0f;
    color: #00ff41;
    border: 2px solid #00ff41;
    box-shadow: 0 0 30px #00ff41;
}

QPushButton[danger="true"] {
    border-color: #ff0040;
    color: #ff0040;
}

QPushButton[danger="true"]:hover {
    background-color: #ff0040;
    color: #0a0a0f;
    box-shadow: 0 0 20px #ff0040;
}

QPushButton[icon_only="true"] {
    background-color: transparent;
    border: 1px solid #00ff41;
    padding: 6px;
    min-width: 36px;
    min-height: 36px;
}

QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    border-radius: 0px;
    padding: 10px 14px;
    color: #00ff41;
    selection-background-color: #00ff41;
    selection-color: #0a0a0f;
    font-family: 'Consolas', monospace;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border-color: #00ff41;
    box-shadow: 0 0 15px #00ff41;
}

QLineEdit:placeholder-text {
    color: #006622;
}

QComboBox {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    border-radius: 0px;
    padding: 8px 12px;
    color: #00ff41;
    font-family: 'Consolas', monospace;
}

QComboBox:hover {
    box-shadow: 0 0 15px #00ff41;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 6px solid #00ff41;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
    selection-background-color: #00ff41;
    selection-color: #0a0a0f;
    padding: 4px;
}

QSlider::groove:horizontal {
    background-color: #1a1a1a;
    height: 6px;
    border: 1px solid #00ff41;
}

QSlider::handle:horizontal {
    background-color: #00ff41;
    width: 18px;
    height: 18px;
    margin: -7px 0;
    border: 2px solid #00ff41;
}

QSlider::handle:horizontal:hover {
    background-color: #0a0a0f;
    box-shadow: 0 0 15px #00ff41;
}

QSlider::sub-page:horizontal {
    background-color: #00ff41;
}

QSlider::add-page:horizontal {
    background-color: #1a1a1a;
    border: 1px solid #00ff41;
}

QCheckBox {
    spacing: 12px;
    color: #00ff41;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #00ff41;
    background-color: #0a0a0f;
}

QCheckBox::indicator:checked {
    background-color: #00ff41;
    border-color: #00ff41;
}

QCheckBox::indicator:checked:hover {
    box-shadow: 0 0 15px #00ff41;
}

QCheckBox:disabled {
    color: #333333;
    border-color: #333333;
}

QRadioButton {
    spacing: 12px;
    color: #00ff41;
}

QRadioButton::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #00ff41;
    border-radius: 10px;
    background-color: #0a0a0f;
}

QRadioButton::indicator:checked {
    background-color: #0a0a0f;
    border-color: #00ff41;
}

QRadioButton::indicator:checked:after {
    width: 10px;
    height: 10px;
    border-radius: 5px;
    background-color: #00ff41;
    margin: 3px;
}

QProgressBar {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    border-radius: 0px;
    height: 20px;
    text-align: center;
    color: #00ff41;
}

QProgressBar::chunk {
    background-color: #00ff41;
    border-right: 1px solid #0a0a0f;
}

QScrollBar:vertical {
    background-color: #0a0a0f;
    width: 12px;
    margin: 0;
    border: 1px solid #00ff41;
}

QScrollBar::handle:vertical {
    background-color: #00ff41;
    min-height: 30px;
    border: 1px solid #00ff41;
}

QScrollBar::handle:vertical:hover {
    background-color: #0a0a0f;
    box-shadow: 0 0 10px #00ff41;
}

QScrollBar:horizontal {
    background-color: #0a0a0f;
    height: 12px;
    margin: 0;
    border: 1px solid #00ff41;
}

QScrollBar::handle:horizontal {
    background-color: #00ff41;
    min-width: 30px;
    border: 1px solid #00ff41;
}

QTabWidget::pane {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
}

QTabBar::tab {
    background-color: #0a0a0f;
    color: #00ff41;
    padding: 12px 24px;
    border: 2px solid #00ff41;
    border-bottom: none;
    margin-right: 4px;
    font-family: 'Consolas', monospace;
    font-weight: bold;
}

QTabBar::tab:selected {
    background-color: #00ff41;
    color: #0a0a0f;
}

QTabBar::tab:hover {
    background-color: #003300;
}

QGroupBox {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
    margin-top: 16px;
    padding-top: 16px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    color: #00ff41;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 2px;
    background-color: #0d0d14;
    border: 1px solid #00ff41;
}

QListWidget {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    padding: 4px;
}

QListWidget::item {
    padding: 10px 14px;
    border: 1px solid transparent;
    margin: 2px 0;
}

QListWidget::item:selected {
    background-color: #00ff41;
    color: #0a0a0f;
    border: 1px solid #00ff41;
}

QListWidget::item:hover {
    background-color: #003300;
    border: 1px solid #00ff41;
}

QTreeWidget {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    padding: 4px;
}

QTreeWidget::item {
    padding: 8px;
    border: 1px solid transparent;
}

QTreeWidget::item:selected {
    background-color: #00ff41;
    color: #0a0a0f;
}

QDockWidget {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
    titlebar-close-icon: url(none);
    titlebar-normal-icon: url(none);
}

QDockWidget::title {
    background-color: #0d0d14;
    padding: 8px;
    border-bottom: 1px solid #00ff41;
    text-align: center;
    color: #00ff41;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 3px;
}

QToolTip {
    background-color: #0d0d14;
    color: #00ff41;
    border: 1px solid #00ff41;
    padding: 6px 10px;
    font-family: 'Consolas', monospace;
}

QDialog {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
}

QSpinBox, QDoubleSpinBox {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
    border-radius: 0px;
    padding: 8px 10px;
    color: #00ff41;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    box-shadow: 0 0 15px #00ff41;
}

QSpinBox::up-button, QDoubleSpinBox::up-button {
    border: 1px solid #00ff41;
    background-color: #0a0a0f;
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    border: 1px solid #00ff41;
    background-color: #0a0a0f;
}

QLabel {
    color: #00ff41;
    font-family: 'Consolas', monospace;
}

QLabel[heading="true"] {
    font-size: 20px;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 4px;
    color: #00ff41;
    text-shadow: 0 0 10px #00ff41;
}

QLabel[subheading="true"] {
    font-size: 14px;
    color: #00cc33;
}

QLabel[warning="true"] {
    color: #ffaa00;
}

QLabel[danger="true"] {
    color: #ff0040;
}

QSeparator {
    background-color: #00ff41;
    height: 2px;
}

QFrame[frameShape="4"], QFrame[frameShape="5"] {
    border: none;
    background-color: #00ff41;
}

QFrame[neon="true"] {
    border: 2px solid #00ff41;
    background-color: transparent;
}

QLineEdit[error="true"] {
    border-color: #ff0040;
    box-shadow: 0 0 10px #ff0040;
}

QScrollArea {
    border: 2px solid #00ff41;
    background-color: #0a0a0f;
}

QWidget[cyberpanel="true"] {
    background-color: #0d0d14;
    border: 2px solid #00ff41;
}

QWidget[glitch="true"] {
    border: 1px solid #00ff41;
    background-color: rgba(0, 255, 65, 0.05);
}

QToolButton {
    background-color: transparent;
    border: 1px solid #00ff41;
    color: #00ff41;
    padding: 6px;
}

QToolButton:hover {
    background-color: #00ff41;
    color: #0a0a0f;
}

QToolButton:pressed {
    background-color: #00cc33;
}

QDial {
    background-color: #0a0a0f;
    border: 2px solid #00ff41;
}

QDial::groove:horizontal {
    background-color: #1a1a1a;
    height: 8px;
    border: 1px solid #00ff41;
}

QDial::handle:horizontal {
    background-color: #00ff41;
    border: 2px solid #00ff41;
}

QMainWindow::separator {
    background-color: #00ff41;
    width: 2px;
    height: 2px;
}

QMainWindow::separator:hover {
    background-color: #00ff41;
    box-shadow: 0 0 10px #00ff41;
}
"""


def get_matrix_rain_stylesheet() -> str:
    return """
QMainWindow {
    background-color: #000000;
    color: #00FF00;
    font-family: 'Courier New', monospace;
}

QWidget {
    background-color: transparent;
    color: #00FF00;
    font-family: 'Courier New', monospace;
}

QMenuBar {
    background-color: #001100;
    border-bottom: 2px solid #00FF00;
    padding: 4px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 6px 12px;
    border: 1px solid transparent;
}

QMenuBar::item:selected {
    background-color: #00FF00;
    color: #000000;
}

QMenu {
    background-color: #001100;
    border: 2px solid #00FF00;
}

QMenu::item:selected {
    background-color: #003300;
    border: 1px solid #00FF00;
}

QToolBar {
    background-color: #001100;
    border-bottom: 2px solid #00FF00;
    spacing: 4px;
}

QStatusBar {
    background-color: #001100;
    border-top: 2px solid #00FF00;
    color: #00FF00;
}

QPushButton {
    background-color: #001100;
    color: #00FF00;
    border: 2px solid #00FF00;
    padding: 8px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #00FF00;
    color: #000000;
    box-shadow: 0 0 15px #00FF00;
}

QPushButton[primary="true"] {
    background-color: #00FF00;
    color: #000000;
}

QLineEdit, QTextEdit {
    background-color: #000000;
    border: 2px solid #00FF00;
    color: #00FF00;
}

QLineEdit:focus, QTextEdit:focus {
    box-shadow: 0 0 20px #00FF00;
}

QSlider::groove:horizontal {
    background-color: #001100;
    border: 1px solid #00FF00;
    height: 4px;
}

QSlider::handle:horizontal {
    background-color: #00FF00;
    width: 16px;
    height: 16px;
    margin: -6px 0;
}

QSlider::sub-page:horizontal {
    background-color: #00FF00;
}

QProgressBar {
    background-color: #000000;
    border: 2px solid #00FF00;
    text-align: center;
    color: #00FF00;
}

QProgressBar::chunk {
    background-color: #00FF00;
}

QGroupBox {
    background-color: #001100;
    border: 2px solid #00FF00;
    margin-top: 12px;
    padding-top: 12px;
}

QGroupBox::title {
    color: #00FF00;
    font-weight: bold;
    background-color: #001100;
    border: 1px solid #00FF00;
    padding: 4px 8px;
}

QListWidget {
    background-color: #000000;
    border: 2px solid #00FF00;
}

QListWidget::item:selected {
    background-color: #00FF00;
    color: #000000;
}

QTabWidget::pane {
    background-color: #001100;
    border: 2px solid #00FF00;
}

QTabBar::tab {
    background-color: #000000;
    color: #00FF00;
    padding: 8px 16px;
    border: 2px solid #00FF00;
    border-bottom: none;
}

QTabBar::tab:selected {
    background-color: #00FF00;
    color: #000000;
}

QScrollBar:vertical {
    background-color: #000000;
    width: 14px;
    border: 1px solid #00FF00;
}

QScrollBar::handle:vertical {
    background-color: #00FF00;
    min-height: 30px;
}

QScrollBar:horizontal {
    background-color: #000000;
    height: 14px;
    border: 1px solid #00FF00;
}

QScrollBar::handle:horizontal {
    background-color: #00FF00;
    min-width: 30px;
}

QComboBox {
    background-color: #000000;
    border: 2px solid #00FF00;
    color: #00FF00;
}

QComboBox::down-arrow {
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #00FF00;
}

QComboBox QAbstractItemView {
    background-color: #001100;
    border: 1px solid #00FF00;
    selection-background-color: #00FF00;
    selection-color: #000000;
}

QCheckBox {
    color: #00FF00;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 2px solid #00FF00;
    background-color: #000000;
}

QCheckBox::indicator:checked {
    background-color: #00FF00;
}

QSpinBox, QDoubleSpinBox {
    background-color: #000000;
    border: 2px solid #00FF00;
    color: #00FF00;
}

QLabel {
    color: #00FF00;
}

QToolTip {
    background-color: #001100;
    color: #00FF00;
    border: 1px solid #00FF00;
}

QDialog {
    background-color: #001100;
}

QMainWindow::separator {
    background-color: #00FF00;
    width: 2px;
}
"""


def get_max_headroom_stylesheet() -> str:
    return """
QMainWindow {
    background-color: #1a1a2e;
    color: #e94560;
    font-family: 'Arial Black', 'Impact', sans-serif;
}

QWidget {
    background-color: transparent;
    color: #e94560;
    font-family: 'Arial Black', 'Impact', sans-serif;
}

QMenuBar {
    background-color: #16213e;
    border-bottom: 3px solid #e94560;
    padding: 6px;
}

QMenuBar::item:selected {
    background-color: #e94560;
    color: #1a1a2e;
}

QMenu {
    background-color: #16213e;
    border: 3px solid #e94560;
}

QMenu::item:selected {
    background-color: #e94560;
    color: #1a1a2e;
}

QToolBar {
    background-color: #16213e;
    border-bottom: 3px solid #e94560;
    spacing: 6px;
}

QStatusBar {
    background-color: #16213e;
    border-top: 3px solid #e94560;
    color: #e94560;
}

QPushButton {
    background-color: #1a1a2e;
    color: #e94560;
    border: 3px solid #e94560;
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: bold;
    font-size: 14px;
}

QPushButton:hover {
    background-color: #e94560;
    color: #1a1a2e;
    box-shadow: 0 0 25px #e94560;
}

QPushButton[primary="true"] {
    background-color: #e94560;
    color: #1a1a2e;
}

QPushButton[primary="true"]:hover {
    background-color: #1a1a2e;
    color: #e94560;
    box-shadow: 0 0 30px #e94560;
}

QLineEdit, QTextEdit {
    background-color: #0f0f23;
    border: 3px solid #e94560;
    border-radius: 4px;
    color: #e94560;
    padding: 10px;
}

QLineEdit:focus, QTextEdit:focus {
    box-shadow: 0 0 20px #e94560;
}

QSlider::groove:horizontal {
    background-color: #16213e;
    height: 8px;
    border: 2px solid #e94560;
}

QSlider::handle:horizontal {
    background-color: #e94560;
    width: 20px;
    height: 20px;
    margin: -7px 0;
    border-radius: 10px;
}

QSlider::sub-page:horizontal {
    background-color: #e94560;
}

QProgressBar {
    background-color: #0f0f23;
    border: 3px solid #e94560;
    border-radius: 4px;
    text-align: center;
    color: #e94560;
}

QProgressBar::chunk {
    background-color: #e94560;
}

QGroupBox {
    background-color: #16213e;
    border: 3px solid #e94560;
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 16px;
}

QGroupBox::title {
    color: #e94560;
    font-weight: bold;
    background-color: #16213e;
    border: 2px solid #e94560;
    padding: 6px 12px;
}

QListWidget {
    background-color: #0f0f23;
    border: 3px solid #e94560;
    border-radius: 4px;
}

QListWidget::item:selected {
    background-color: #e94560;
    color: #1a1a2e;
}

QTabWidget::pane {
    background-color: #16213e;
    border: 3px solid #e94560;
}

QTabBar::tab {
    background-color: #0f0f23;
    color: #e94560;
    padding: 10px 20px;
    border: 3px solid #e94560;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabBar::tab:selected {
    background-color: #e94560;
    color: #1a1a2e;
}

QScrollBar:vertical {
    background-color: #0f0f23;
    width: 16px;
    border: 2px solid #e94560;
}

QScrollBar::handle:vertical {
    background-color: #e94560;
    min-height: 40px;
    border-radius: 8px;
}

QScrollBar:horizontal {
    background-color: #0f0f23;
    height: 16px;
    border: 2px solid #e94560;
}

QScrollBar::handle:horizontal {
    background-color: #e94560;
    min-width: 40px;
    border-radius: 8px;
}

QComboBox {
    background-color: #0f0f23;
    border: 3px solid #e94560;
    border-radius: 4px;
    color: #e94560;
    padding: 8px;
}

QComboBox::down-arrow {
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 6px solid #e94560;
}

QComboBox QAbstractItemView {
    background-color: #16213e;
    border: 2px solid #e94560;
    selection-background-color: #e94560;
    selection-color: #1a1a2e;
}

QCheckBox {
    color: #e94560;
}

QCheckBox::indicator {
    width: 22px;
    height: 22px;
    border: 3px solid #e94560;
    background-color: #0f0f23;
    border-radius: 4px;
}

QCheckBox::indicator:checked {
    background-color: #e94560;
}

QSpinBox, QDoubleSpinBox {
    background-color: #0f0f23;
    border: 3px solid #e94560;
    border-radius: 4px;
    color: #e94560;
    padding: 8px;
}

QLabel {
    color: #e94560;
    font-weight: bold;
}

QLabel[heading="true"] {
    font-size: 24px;
    text-transform: uppercase;
    text-shadow: 0 0 15px #e94560;
}

QToolTip {
    background-color: #16213e;
    color: #e94560;
    border: 2px solid #e94560;
    padding: 8px;
}

QDialog {
    background-color: #16213e;
    border: 3px solid #e94560;
}

QMainWindow::separator {
    background-color: #e94560;
    width: 3px;
}

QMainWindow::separator:hover {
    background-color: #ff6b8a;
    box-shadow: 0 0 15px #e94560;
}
"""


def get_current_stylesheet(theme: str = 'cyberpunk') -> str:
    if theme == 'matrix':
        return get_matrix_rain_stylesheet()
    elif theme == 'headroom':
        return get_max_headroom_stylesheet()
    else:
        return get_cyberpunk_stylesheet()
