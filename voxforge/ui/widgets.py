import sys
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QSlider, QFrame,
    QVBoxLayout, QHBoxLayout, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QTimer, pyqtSignal, QSize, QRect
from PyQt6.QtGui import QPainter, QColor, QBrush, QPen, QLinearGradient, QFont, QPainterPath


class NeonButton(QPushButton):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        self.setMinimumHeight(44)
        self._animation_value = 0
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        if self.isDown() or self.isChecked():
            glow_color = QColor(0, 255, 65)
            bg_color = QColor(0, 255, 65)
            text_color = QColor(10, 10, 15)
        elif self.isEnabled():
            glow_color = QColor(0, 255, 65)
            bg_color = QColor(13, 13, 20)
            text_color = QColor(0, 255, 65)
        else:
            glow_color = QColor(50, 50, 50)
            bg_color = QColor(26, 26, 26)
            text_color = QColor(80, 80, 80)
        
        painter.fillRect(rect, bg_color)
        
        if self.isEnabled():
            pen = QPen(glow_color, 2)
            painter.setPen(pen)
            painter.drawRect(rect.adjusted(1, 1, -1, -1))
            
            if self.isHovered() or self.hasFocus():
                for i in range(3, 0, -1):
                    glow_pen = QPen(QColor(0, 255, 65, 50 * (4 - i)), i)
                    painter.setPen(glow_pen)
                    painter.drawRect(rect.adjusted(i, i, -i, -i))
        
        painter.setPen(QPen(text_color))
        painter.setFont(self.font())
        
        text_rect = rect.adjusted(0, 0, 0, 0)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.text())


class GlowSlider(QSlider):
    def __init__(self, orientation=Qt.Orientation.Horizontal, parent=None):
        super().__init__(orientation, parent)
        self.setMinimumHeight(30)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        groove_rect = QRect(8, rect.height() // 2 - 3, rect.width() - 16, 6)
        
        groove_bg = QLinearGradient(groove_rect.topLeft(), groove_rect.topRight())
        groove_bg.setColorAt(0, QColor(26, 26, 26))
        groove_bg.setColorAt(0.5, QColor(40, 40, 40))
        groove_bg.setColorAt(1, QColor(26, 26, 26))
        
        painter.fillRect(groove_rect, groove_bg)
        
        pen = QPen(QColor(0, 255, 65), 1)
        painter.setPen(pen)
        painter.drawRect(groove_rect)
        
        if self.value() > self.minimum():
            fill_rect = QRect(8, rect.height() // 2 - 3, 
                            int((rect.width() - 16) * (self.value() - self.minimum()) / 
                                (self.maximum() - self.minimum())), 6)
            painter.fillRect(fill_rect, QColor(0, 255, 65))
        
        handle_rect = QRect(
            int(8 + (rect.width() - 16) * (self.value() - self.minimum()) / 
                max(1, self.maximum() - self.minimum())) - 10,
            rect.height() // 2 - 10,
            20, 20
        )
        
        for i in range(4, 0, -1):
            glow_pen = QPen(QColor(0, 255, 65, 30 * (5 - i)), i)
            painter.setPen(glow_pen)
            painter.drawEllipse(handle_rect.adjusted(-i, -i, i, i))
        
        painter.setPen(QPen(QColor(0, 255, 65), 2))
        painter.setBrush(QBrush(QColor(13, 13, 20)))
        painter.drawEllipse(handle_rect)


class NeonFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.Box)
        self.setLineWidth(2)
        self._glow = True
        
    def setGlow(self, enabled: bool):
        self._glow = enabled
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect().adjusted(1, 1, -1, -1)
        
        painter.fillRect(self.rect(), QColor(13, 13, 20))
        
        if self._glow:
            for i in range(3, 0, -1):
                pen = QPen(QColor(0, 255, 65, 40 * (4 - i)), i)
                painter.setPen(pen)
                painter.drawRect(rect.adjusted(i, i, -i, -i))
        
        pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(pen)
        painter.drawRect(rect)


class CyberLabel(QLabel):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        self.setStyleSheet("color: #00ff41;")
        
    def setHeading(self):
        self.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        self.setStyleSheet("""
            color: #00ff41;
            text-shadow: 0 0 10px #00ff41, 0 0 20px #00ff41;
            letter-spacing: 3px;
        """)
        
    def setSubheading(self):
        self.setFont(QFont("Consolas", 14, QFont.Weight.Medium))
        self.setStyleSheet("color: #00cc33;")


class MatrixLabel(QLabel):
    def __init__(self, text: str = "", parent=None):
        super().__init__(text, parent)
        self._char_index = 0
        self._target_text = text
        self._animation_timer = QTimer(self)
        self._animation_timer.timeout.connect(self._update_text)
        
    def startGlitch(self, text: str = ""):
        self._target_text = text or self.text()
        self._char_index = 0
        self._animation_timer.start(50)
        
    def _update_text(self):
        if self._char_index < len(self._target_text):
            glitch_chars = "!@#$%^&*()[]{}|;:',.<>?/\\"
            display = self._target_text[:self._char_index]
            for _ in range(min(3, len(self._target_text) - self._char_index)):
                if self._char_index < len(self._target_text):
                    display += glitch_chars[self._char_index % len(glitch_chars)]
                    self._char_index += 1
            self.setText(display)
        else:
            self._animation_timer.stop()
            self.setText(self._target_text)


class AudioMeter(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(20)
        self.setMinimumWidth(100)
        self._level = 0.0
        self._peak_level = 0.0
        self._peak_hold = 0
        
    def setLevel(self, level: float):
        self._level = max(0.0, min(1.0, level))
        if self._level > self._peak_level:
            self._peak_level = self._level
            self._peak_hold = 30
        else:
            if self._peak_hold > 0:
                self._peak_hold -= 1
            else:
                self._peak_level = max(0.0, self._peak_level - 0.02)
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        painter.fillRect(rect, QColor(10, 10, 15))
        
        border_pen = QPen(QColor(0, 255, 65), 1)
        painter.setPen(border_pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        meter_width = rect.width() - 4
        level_width = int(meter_width * self._level)
        
        for i in range(level_width):
            x = 2 + i
            ratio = i / meter_width
            
            if ratio > 0.85:
                color = QColor(255, 0, 64)
            elif ratio > 0.7:
                color = QColor(255, 170, 0)
            else:
                color = QColor(0, 255, 65)
            
            painter.fillRect(x, 2, 1, rect.height() - 4, color)
            
        if self._peak_level > 0:
            peak_x = 2 + int(meter_width * self._peak_level)
            painter.fillRect(peak_x, 2, 2, rect.height() - 4, QColor(255, 255, 255))


class WaveformWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self._waveform_data = []
        self._playhead_position = 0
        self._selection_start = -1
        self._selection_end = -1
        
    def setWaveform(self, data):
        self._waveform_data = data
        self.update()
        
    def setPlayhead(self, position: float):
        self._playhead_position = max(0.0, min(1.0, position))
        self.update()
        
    def setSelection(self, start: float, end: float):
        self._selection_start = max(0.0, min(1.0, start))
        self._selection_end = max(0.0, min(1.0, end))
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        gradient = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        gradient.setColorAt(0, QColor(10, 10, 15))
        gradient.setColorAt(0.5, QColor(15, 15, 25))
        gradient.setColorAt(1, QColor(10, 10, 15))
        painter.fillRect(rect, gradient)
        
        border_pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(border_pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        if self._selection_start >= 0 and self._selection_end >= 0:
            sel_rect = QRect(
                int(rect.width() * self._selection_start), 2,
                int(rect.width() * (self._selection_end - self._selection_start)), rect.height() - 4
            )
            painter.fillRect(sel_rect, QColor(0, 255, 65, 40))
        
        if self._waveform_data:
            center_y = rect.height() // 2
            max_amplitude = rect.height() // 2 - 10
            
            waveform_pen = QPen(QColor(0, 255, 65), 1)
            painter.setPen(waveform_pen)
            
            points = []
            for i, sample in enumerate(self._waveform_data):
                x = 2 + (i / len(self._waveform_data)) * (rect.width() - 4)
                y = center_y - int(sample * max_amplitude)
                points.append((x, y))
            
            for i in range(1, len(points)):
                painter.drawLine(int(points[i-1][0]), int(points[i-1][1]), 
                               int(points[i][0]), int(points[i][1]))
                
            for i, sample in enumerate(self._waveform_data):
                if abs(sample) > 0.8:
                    x = 2 + (i / len(self._waveform_data)) * (rect.width() - 4)
                    y = center_y - int(sample * max_amplitude)
                    painter.fillRect(int(x) - 1, int(y) - 1, 3, 3, QColor(0, 255, 65))
        else:
            center_y = rect.height() // 2
            
            grid_pen = QPen(QColor(0, 255, 65, 30))
            painter.setPen(grid_pen)
            
            for i in range(5):
                y = rect.height() // 5 * (i + 1)
                painter.drawLine(2, y, rect.width() - 2, y)
                
            for i in range(10):
                x = rect.width() // 10 * (i + 1)
                painter.drawLine(x, 2, x, rect.height() - 2)
            
            placeholder_pen = QPen(QColor(0, 255, 65, 100))
            painter.setPen(placeholder_pen)
            painter.setFont(QFont("Consolas", 12))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "[ NO AUDIO DATA ]")
        
        playhead_x = int(rect.width() * self._playhead_position)
        painter.setPen(QPen(QColor(255, 0, 64), 2))
        painter.drawLine(playhead_x, 2, playhead_x, rect.height() - 2)
        
        for i in range(3, 0, -1):
            glow_pen = QPen(QColor(255, 0, 64, 50 * (4 - i)), i)
            painter.setPen(glow_pen)
            painter.drawLine(playhead_x, 2, playhead_x, rect.height() - 2)


class TerminalWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(150)
        self._lines = []
        self._max_lines = 100
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self._terminal = QFrame()
        self._terminal.setStyleSheet("""
            background-color: #0a0a0f;
            border: 2px solid #00ff41;
        """)
        
        terminal_layout = QVBoxLayout(self._terminal)
        
        self._text_display = QLabel()
        self._text_display.setFont(QFont("Consolas", 10))
        self._text_display.setStyleSheet("color: #00ff41; background: transparent;")
        self._text_display.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._text_display.setWordWrap(True)
        
        terminal_layout.addWidget(self._text_display)
        
        layout.addWidget(self._terminal)
        
    def append(self, text: str, color: str = "#00ff41"):
        self._lines.append((text, color))
        if len(self._lines) > self._max_lines:
            self._lines.pop(0)
        self._update_display()
        
    def clear(self):
        self._lines = []
        self._update_display()
        
    def _update_display(self):
        html = '<pre style="font-family: Consolas, monospace; font-size: 10px;">'
        for text, color in self._lines:
            html += f'<span style="color: {color};">{text}</span><br>'
        html += '</pre>'
        self._text_display.setText(html)


class ParameterKnob(QWidget):
    valueChanged = pyqtSignal(float)
    
    def __init__(self, label: str = "", min_val: float = 0, max_val: float = 100, parent=None):
        super().__init__(parent)
        self._label = label
        self._value = (min_val + max_val) / 2
        self._min_val = min_val
        self._max_val = max_val
        self.setMinimumSize(80, 100)
        self._dragging = False
        
    def value(self) -> float:
        return self._value
    
    def setValue(self, val: float):
        self._value = max(self._min_val, min(self._max_val, val))
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        center = rect.center()
        radius = min(rect.width(), rect.height()) // 2 - 10
        
        painter.fillRect(rect, QColor(13, 13, 20))
        
        border_pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(border_pen)
        painter.drawEllipse(center, radius, radius)
        
        value_ratio = (self._value - self._min_val) / (self._max_val - self._min_val)
        angle = 135 + (270 * value_ratio)
        
        arc_rect = QRect(center.x() - radius + 5, center.y() - radius + 5, 
                        (radius - 5) * 2, (radius - 5) * 2)
        
        arc_pen = QPen(QColor(0, 255, 65), 4)
        painter.setPen(arc_pen)
        painter.drawArc(arc_rect, int(16 * 135), int(16 * 270))
        
        indicator_length = radius - 15
        import math
        rad = math.radians(angle)
        end_x = center.x() + int(indicator_length * math.cos(rad))
        end_y = center.y() + int(indicator_length * math.sin(rad))
        
        painter.setPen(QPen(QColor(0, 255, 65), 3))
        painter.drawLine(center.x(), center.y(), end_x, end_y)
        
        painter.setPen(QPen(QColor(0, 255, 65)))
        painter.setFont(QFont("Consolas", 8))
        painter.drawText(rect.adjusted(0, rect.height() - 20, 0, 0), 
                        Qt.AlignmentFlag.AlignCenter, f"{self._value:.1f}")
        
        painter.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        painter.drawText(rect.adjusted(0, 5, 0, -15), 
                        Qt.AlignmentFlag.AlignCenter, self._label)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._last_y = event.globalPosition().y()
            
    def mouseMoveEvent(self, event):
        if self._dragging:
            delta = self._last_y - event.globalPosition().y()
            self._value += delta * (self._max_val - self._min_val) / 200
            self._value = max(self._min_val, min(self._max_val, self._value))
            self._last_y = event.globalPosition().y()
            self.valueChanged.emit(self._value)
            self.update()
            
    def mouseReleaseEvent(self, event):
        self._dragging = False


class StatusIndicator(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(12, 12)
        self._active = False
        self._color = QColor(0, 255, 65)
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._toggle_blink)
        
    def setActive(self, active: bool):
        self._active = active
        if active:
            self._blink_timer.start(500)
        else:
            self._blink_timer.stop()
        self.update()
        
    def setColor(self, color: QColor):
        self._color = color
        self.update()
        
    def _toggle_blink(self):
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        center = rect.center()
        radius = min(rect.width(), rect.height()) // 2 - 1
        
        if self._active and self._blink_timer.isActive():
            current = QColor(self._color)
            current.setAlpha(100 + (155 * ((self._blink_timer.timerId() % 4) / 4)))
            painter.setBrush(QBrush(current))
        else:
            painter.setBrush(QBrush(self._color))
            
        painter.setPen(QPen(self._color, 2))
        painter.drawEllipse(center, radius, radius)
