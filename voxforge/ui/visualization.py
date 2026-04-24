import numpy as np
import logging
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QFont

logger = logging.getLogger('VoxForge.Visualization')


class SpectrogramWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(200)
        self._spectrogram_data = None
        self._sample_rate = 48000
        self._freq_range = (20, 20000)
        self._playhead_position = 0.0
        
        self._color_map = self._create_viridis_colormap()
        
    def _create_viridis_colormap(self):
        # Simplified viridis-like colormap
        colors = []
        for i in range(256):
            t = i / 255.0
            r = int(68 + 201 * t - 34 * t**2)
            g = int(1 + 158 * t + 37 * t**2)
            b = int(84 - 81 * t + 192 * t**2)
            colors.append(QColor(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
        return colors
    
    def set_audio_data(self, audio_data: np.ndarray, sample_rate: int = 48000):
        self._sample_rate = sample_rate
        self._compute_spectrogram(audio_data)
        self.update()
    
    def _compute_spectrogram(self, audio_data: np.ndarray, n_fft: int = 2048, hop_length: int = 512):
        try:
            # Compute STFT
            from scipy import signal
            
            f, t, Sxx = signal.spectrogram(
                audio_data, 
                fs=self._sample_rate,
                nperseg=n_fft,
                noverlap=n_fft - hop_length,
                scaling='spectrum'
            )
            
            # Convert to dB
            Sxx_db = 10 * np.log10(Sxx + 1e-10)
            
            # Normalize to 0-255
            Sxx_norm = (Sxx_db - Sxx_db.min()) / (Sxx_db.max() - Sxx_db.min()) * 255
            Sxx_norm = np.clip(Sxx_norm, 0, 255).astype(np.uint8)
            
            self._spectrogram_data = Sxx_norm
            self._freq_bins = f
            self._time_bins = t
            
        except Exception as e:
            logger.error(f'Failed to compute spectrogram: {e}')
    
    def set_playhead(self, position: float):
        self._playhead_position = position
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        # Background
        painter.fillRect(rect, QColor(10, 10, 15))
        
        # Border
        pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        if self._spectrogram_data is not None:
            # Draw spectrogram
            img_width = rect.width() - 4
            img_height = rect.height() - 4
            
            # Scale spectrogram to widget size
            from scipy.ndimage import zoom
            zoom_x = img_width / self._spectrogram_data.shape[1]
            zoom_y = img_height / self._spectrogram_data.shape[0]
            
            scaled_data = zoom(self._spectrogram_data.astype(float), (zoom_y, zoom_x), order=1)
            
            # Draw pixels
            for y in range(min(int(scaled_data.shape[0]), img_height)):
                for x in range(min(int(scaled_data.shape[1]), img_width)):
                    value = int(scaled_data[y, x])
                    color = self._color_map[value]
                    painter.setPen(color)
                    painter.drawPoint(x + 2, y + 2)
        else:
            # Placeholder
            painter.setPen(QPen(QColor(0, 255, 65, 100)))
            painter.setFont(QFont("Consolas", 12))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "[ NO SPECTROGRAM DATA ]")
        
        # Draw playhead
        if self._spectrogram_data is not None:
            x = 2 + int((rect.width() - 4) * self._playhead_position)
            painter.setPen(QPen(QColor(255, 0, 64), 2))
            painter.drawLine(x, 2, x, rect.height() - 2)


class FFTVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(150)
        self._fft_data = None
        self._sample_rate = 48000
        self._bars = 64
        
        self._timer = QTimer()
        self._timer.timeout.connect(self.update)
        self._timer.start(50)
    
    def set_audio_data(self, data: np.ndarray, sample_rate: int = 48000):
        self._fft_data = data
        self._sample_rate = sample_rate
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        # Background
        painter.fillRect(rect, QColor(10, 10, 15))
        
        # Border
        pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        if self._fft_data is not None and len(self._fft_data) > 0:
            # Compute FFT
            fft = np.abs(np.fft.rfft(self._fft_data))
            fft = fft[:self._bars]
            
            # Normalize
            if len(fft) > 0:
                fft = fft / (np.max(fft) + 1e-10)
            
            # Draw bars
            bar_width = (rect.width() - 4) / self._bars
            
            for i in range(min(len(fft), self._bars)):
                x = 2 + i * bar_width
                bar_height = fft[i] * (rect.height() - 20)
                
                # Color based on frequency
                intensity = fft[i]
                if intensity > 0.7:
                    color = QColor(255, 0, 64)
                elif intensity > 0.4:
                    color = QColor(255, 170, 0)
                else:
                    color = QColor(0, 255, 65)
                
                painter.fillRect(
                    int(x), 
                    int(rect.height() - 2 - bar_height),
                    int(bar_width - 1),
                    int(bar_height),
                    color
                )
        else:
            # Placeholder bars
            bar_width = (rect.width() - 4) / self._bars
            for i in range(self._bars):
                x = 2 + i * bar_width
                height = 5 + (i % 10) * 3
                painter.fillRect(
                    int(x),
                    int(rect.height() - 2 - height),
                    int(bar_width - 1),
                    int(height),
                    QColor(0, 255, 65, 50)
                )


class WaveformEditor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(250)
        self._audio_data = None
        self._sample_rate = 48000
        self._selection_start = 0.0
        self._selection_end = 0.0
        self._markers = []
        self._zoom_level = 1.0
        self._offset = 0.0
        
        self.setMouseTracking(True)
    
    def set_audio_data(self, data: np.ndarray, sample_rate: int = 48000):
        self._audio_data = data
        self._sample_rate = sample_rate
        self._selection_start = 0.0
        self._selection_end = 0.0
        self.update()
    
    def add_marker(self, position: float, label: str = "", color: QColor = QColor(255, 170, 0)):
        self._markers.append({'position': position, 'label': label, 'color': color})
        self.update()
    
    def clear_markers(self):
        self._markers.clear()
        self.update()
    
    def set_selection(self, start: float, end: float):
        self._selection_start = max(0.0, min(1.0, start))
        self._selection_end = max(0.0, min(1.0, end))
        self.update()
    
    def get_selection(self) -> tuple:
        return (self._selection_start, self._selection_end)
    
    def zoom_in(self):
        self._zoom_level = min(10.0, self._zoom_level * 1.5)
        self.update()
    
    def zoom_out(self):
        self._zoom_level = max(1.0, self._zoom_level / 1.5)
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        # Background
        gradient = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        gradient.setColorAt(0, QColor(10, 10, 15))
        gradient.setColorAt(0.5, QColor(15, 15, 25))
        gradient.setColorAt(1, QColor(10, 10, 15))
        painter.fillRect(rect, gradient)
        
        # Border
        pen = QPen(QColor(0, 255, 65), 2)
        painter.setPen(pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        if self._audio_data is not None and len(self._audio_data) > 0:
            center_y = rect.height() // 2
            max_amplitude = rect.height() // 2 - 20
            
            # Draw selection
            if self._selection_start != self._selection_end:
                sel_rect = self._time_to_rect(self._selection_start, self._selection_end, rect)
                painter.fillRect(sel_rect, QColor(0, 255, 65, 40))
                
                # Selection borders
                painter.setPen(QPen(QColor(0, 255, 65), 1, Qt.PenStyle.DashLine))
                painter.drawLine(int(sel_rect.left()), 2, int(sel_rect.left()), rect.height() - 2)
                painter.drawLine(int(sel_rect.right()), 2, int(sel_rect.right()), rect.height() - 2)
            
            # Draw waveform
            waveform_pen = QPen(QColor(0, 255, 65), 1)
            painter.setPen(waveform_pen)
            
            # Calculate visible range
            total_samples = len(self._audio_data)
            visible_samples = int(total_samples / self._zoom_level)
            start_sample = int(self._offset * total_samples)
            end_sample = min(start_sample + visible_samples, total_samples)
            
            # Downsample for display
            display_width = rect.width() - 4
            samples_per_pixel = max(1, (end_sample - start_sample) // display_width)
            
            points = []
            for x in range(display_width):
                sample_idx = start_sample + x * samples_per_pixel
                if sample_idx < total_samples:
                    end_idx = min(sample_idx + samples_per_pixel, total_samples)
                    chunk = self._audio_data[sample_idx:end_idx]
                    
                    if len(chunk) > 0:
                        max_val = np.max(np.abs(chunk))
                        y = center_y - int(max_val * max_amplitude)
                        points.append((x + 2, y))
            
            # Draw waveform line
            if len(points) > 1:
                for i in range(len(points) - 1):
                    painter.drawLine(points[i][0], points[i][1], points[i+1][0], points[i+1][1])
            
            # Draw center line
            painter.setPen(QPen(QColor(0, 255, 65, 50), 1))
            painter.drawLine(2, center_y, rect.width() - 2, center_y)
            
            # Draw markers
            for marker in self._markers:
                x = 2 + int((marker['position'] - self._offset) * self._zoom_level * (rect.width() - 4))
                if 2 <= x <= rect.width() - 2:
                    painter.setPen(QPen(marker['color'], 2))
                    painter.drawLine(x, 2, x, rect.height() - 2)
                    
                    if marker['label']:
                        painter.setPen(QPen(marker['color']))
                        painter.setFont(QFont("Consolas", 8))
                        painter.drawText(x + 2, 15, marker['label'])
            
            # Draw time ruler
            painter.setPen(QPen(QColor(0, 255, 65, 100)))
            for i in range(10):
                x = 2 + (rect.width() - 4) * i // 10
                painter.drawLine(x, rect.height() - 10, x, rect.height() - 2)
        else:
            # Placeholder
            painter.setPen(QPen(QColor(0, 255, 65, 100)))
            painter.setFont(QFont("Consolas", 12))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "[ NO AUDIO DATA ]\n\nLoad or generate audio to edit")
    
    def _time_to_rect(self, start_time: float, end_time: float, rect) -> object:
        from PyQt6.QtCore import QRect
        x1 = 2 + int((start_time - self._offset) * self._zoom_level * (rect.width() - 4))
        x2 = 2 + int((end_time - self._offset) * self._zoom_level * (rect.width() - 4))
        return QRect(min(x1, x2), 2, abs(x2 - x1), rect.height() - 4)
    
    def mousePressEvent(self, event):
        if self._audio_data is not None:
            click_time = self._x_to_time(event.x())
            self._selection_start = click_time
            self._selection_end = click_time
            self.update()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._audio_data is not None:
            self._selection_end = self._x_to_time(event.x())
            self.update()
    
    def _x_to_time(self, x: int) -> float:
        rect = self.rect()
        normalized = (x - 2) / (rect.width() - 4)
        return self._offset + normalized / self._zoom_level


class LevelMeter(QWidget):
    def __init__(self, orientation=Qt.Orientation.Vertical, parent=None):
        super().__init__(parent)
        self._orientation = orientation
        self._level = 0.0
        self._peak = 0.0
        self._peak_hold = 0
        
        if orientation == Qt.Orientation.Vertical:
            self.setMinimumSize(20, 150)
        else:
            self.setMinimumSize(150, 20)
    
    def set_level(self, level: float):
        self._level = max(0.0, min(1.0, level))
        
        if self._level > self._peak:
            self._peak = self._level
            self._peak_hold = 20
        else:
            if self._peak_hold > 0:
                self._peak_hold -= 1
            else:
                self._peak = max(0.0, self._peak - 0.02)
        
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect()
        
        # Background
        painter.fillRect(rect, QColor(10, 10, 15))
        
        # Border
        pen = QPen(QColor(0, 255, 65), 1)
        painter.setPen(pen)
        painter.drawRect(rect.adjusted(1, 1, -1, -1))
        
        if self._orientation == Qt.Orientation.Vertical:
            # Vertical meter
            meter_height = int((rect.height() - 4) * self._level)
            
            # Gradient fill
            for y in range(meter_height):
                ratio = y / (rect.height() - 4)
                if ratio > 0.8:
                    color = QColor(255, 0, 64)
                elif ratio > 0.5:
                    color = QColor(255, 170, 0)
                else:
                    color = QColor(0, 255, 65)
                
                painter.fillRect(2, rect.height() - 2 - y, rect.width() - 4, 1, color)
            
            # Peak indicator
            if self._peak > 0:
                peak_y = rect.height() - 2 - int((rect.height() - 4) * self._peak)
                painter.fillRect(2, peak_y, rect.width() - 4, 2, QColor(255, 255, 255))
        else:
            # Horizontal meter
            meter_width = int((rect.width() - 4) * self._level)
            
            for x in range(meter_width):
                ratio = x / (rect.width() - 4)
                if ratio > 0.8:
                    color = QColor(255, 0, 64)
                elif ratio > 0.5:
                    color = QColor(255, 170, 0)
                else:
                    color = QColor(0, 255, 65)
                
                painter.fillRect(2 + x, 2, 1, rect.height() - 4, color)
            
            # Peak indicator
            if self._peak > 0:
                peak_x = 2 + int((rect.width() - 4) * self._peak)
                painter.fillRect(peak_x, 2, 2, rect.height() - 4, QColor(255, 255, 255))
