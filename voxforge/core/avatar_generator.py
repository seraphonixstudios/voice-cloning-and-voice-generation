import logging
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, List
from dataclasses import dataclass
from PyQt6.QtCore import QObject, pyqtSignal, QThread
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import io
import base64

logger = logging.getLogger('VoxForge.Avatar')


@dataclass
class AvatarConfig:
    width: int = 512
    height: int = 512
    style: str = "cyberpunk"  # cyberpunk, minimalist, neon, retro
    background_color: Tuple[int, int, int] = (10, 10, 15)
    primary_color: Tuple[int, int, int] = (0, 255, 65)
    secondary_color: Tuple[int, int, int] = (255, 0, 64)
    accent_color: Tuple[int, int, int] = (255, 170, 0)


class AvatarGenerator(QObject):
    avatar_generated = pyqtSignal(str)  # base64 encoded image
    generation_failed = pyqtSignal(str)
    progress_updated = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.config = AvatarConfig()
        
    def generate_avatar(self, seed_text: str, config: Optional[AvatarConfig] = None) -> Optional[Path]:
        """Generate an avatar based on text seed"""
        if config:
            self.config = config
            
        try:
            self.progress_updated.emit(10)
            
            # Create base image
            img = Image.new('RGB', (self.config.width, self.config.height), 
                          self.config.background_color)
            draw = ImageDraw.Draw(img)
            
            self.progress_updated.emit(30)
            
            # Generate pattern based on seed
            seed_hash = hash(seed_text) % (2**32)
            np.random.seed(seed_hash)
            
            if self.config.style == "cyberpunk":
                self._draw_cyberpunk_style(draw, img)
            elif self.config.style == "minimalist":
                self._draw_minimalist_style(draw, img)
            elif self.config.style == "neon":
                self._draw_neon_style(draw, img)
            else:
                self._draw_cyberpunk_style(draw, img)
            
            self.progress_updated.emit(70)
            
            # Add effects
            img = self._apply_effects(img)
            
            self.progress_updated.emit(90)
            
            # Save and emit
            output_path = Path(tempfile.gettempdir()) / f"avatar_{seed_hash}.png"
            img.save(output_path)
            
            # Convert to base64 for UI
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            
            self.progress_updated.emit(100)
            self.avatar_generated.emit(img_str)
            
            logger.info(f"Avatar generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.exception("Avatar generation failed")
            self.generation_failed.emit(str(e))
            return None
    
    def _draw_cyberpunk_style(self, draw: ImageDraw.Draw, img: Image.Image):
        """Draw cyberpunk-style avatar with geometric patterns"""
        w, h = self.config.width, self.config.height
        
        # Draw grid background
        grid_spacing = 32
        for x in range(0, w, grid_spacing):
            line_color = (*self.config.primary_color, 30)
            draw.line([(x, 0), (x, h)], fill=self._rgb_to_hex(line_color), width=1)
        for y in range(0, h, grid_spacing):
            draw.line([(0, y), (w, y)], fill=self._rgb_to_hex((*self.config.primary_color, 30)), width=1)
        
        # Draw geometric shapes
        num_shapes = np.random.randint(5, 15)
        for i in range(num_shapes):
            shape_type = np.random.choice(['circle', 'rect', 'line', 'polygon'])
            
            if shape_type == 'circle':
                x = np.random.randint(0, w)
                y = np.random.randint(0, h)
                r = np.random.randint(20, 100)
                color = self._random_color()
                draw.ellipse([x-r, y-r, x+r, y+r], outline=color, width=2)
                
            elif shape_type == 'rect':
                x1 = np.random.randint(0, w)
                y1 = np.random.randint(0, h)
                x2 = x1 + np.random.randint(50, 200)
                y2 = y1 + np.random.randint(50, 200)
                color = self._random_color()
                draw.rectangle([x1, y1, x2, y2], outline=color, width=2)
                
            elif shape_type == 'line':
                x1 = np.random.randint(0, w)
                y1 = np.random.randint(0, h)
                x2 = np.random.randint(0, w)
                y2 = np.random.randint(0, h)
                color = self._random_color()
                draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
                
            elif shape_type == 'polygon':
                num_points = np.random.randint(3, 8)
                points = []
                for _ in range(num_points):
                    points.append((np.random.randint(0, w), np.random.randint(0, h)))
                color = self._random_color()
                draw.polygon(points, outline=color)
        
        # Draw center element (abstract face representation)
        center_x, center_y = w // 2, h // 2
        
        # Outer ring
        draw.ellipse([center_x-150, center_y-150, center_x+150, center_y+150],
                    outline=self._rgb_to_hex(self.config.primary_color), width=3)
        
        # Inner details
        draw.ellipse([center_x-100, center_y-100, center_x+100, center_y+100],
                    outline=self._rgb_to_hex(self.config.secondary_color), width=2)
        
        # Center point
        draw.ellipse([center_x-20, center_y-20, center_x+20, center_y+20],
                    fill=self._rgb_to_hex(self.config.accent_color))
        
        # Draw "eyes"
        eye_offset = 60
        eye_size = 15
        draw.ellipse([center_x-eye_offset-eye_size, center_y-eye_offset-eye_size,
                     center_x-eye_offset+eye_size, center_y-eye_offset+eye_size],
                    fill=self._rgb_to_hex(self.config.primary_color))
        draw.ellipse([center_x+eye_offset-eye_size, center_y-eye_offset-eye_size,
                     center_x+eye_offset+eye_size, center_y-eye_offset+eye_size],
                    fill=self._rgb_to_hex(self.config.primary_color))
    
    def _draw_minimalist_style(self, draw: ImageDraw.Draw, img: Image.Image):
        """Draw minimalist avatar"""
        w, h = self.config.width, self.config.height
        center_x, center_y = w // 2, h // 2
        
        # Simple geometric shapes
        # Large circle
        draw.ellipse([center_x-180, center_y-180, center_x+180, center_y+180],
                    outline=self._rgb_to_hex(self.config.primary_color), width=4)
        
        # Inner circle
        draw.ellipse([center_x-100, center_y-100, center_x+100, center_y+100],
                    outline=self._rgb_to_hex(self.config.secondary_color), width=3)
        
        # Center dot
        draw.ellipse([center_x-30, center_y-30, center_x+30, center_y+30],
                    fill=self._rgb_to_hex(self.config.accent_color))
        
        # Lines
        draw.line([(center_x, 50), (center_x, h-50)], 
                 fill=self._rgb_to_hex(self.config.primary_color), width=2)
        draw.line([(50, center_y), (w-50, center_y)], 
                 fill=self._rgb_to_hex(self.config.primary_color), width=2)
    
    def _draw_neon_style(self, draw: ImageDraw.Draw, img: Image.Image):
        """Draw neon-style avatar with glow effects"""
        w, h = self.config.width, self.config.height
        center_x, center_y = w // 2, h // 2
        
        # Radial gradient simulation with circles
        for r in range(200, 0, -10):
            alpha = int(255 * (r / 200))
            color = (*self.config.primary_color, alpha)
            draw.ellipse([center_x-r, center_y-r, center_x+r, center_y+r],
                        outline=self._rgb_to_hex(color))
        
        # Neon lines
        for angle in range(0, 360, 30):
            rad = np.radians(angle)
            x1 = center_x + int(50 * np.cos(rad))
            y1 = center_y + int(50 * np.sin(rad))
            x2 = center_x + int(180 * np.cos(rad))
            y2 = center_y + int(180 * np.sin(rad))
            draw.line([(x1, y1), (x2, y2)], 
                     fill=self._rgb_to_hex(self.config.secondary_color), width=3)
    
    def _apply_effects(self, img: Image.Image) -> Image.Image:
        """Apply visual effects to avatar"""
        # Slight blur for glow effect
        img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        # Enhance color
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.1)
        
        return img
    
    def _random_color(self) -> str:
        """Generate random color from palette"""
        colors = [
            self.config.primary_color,
            self.config.secondary_color,
            self.config.accent_color
        ]
        return self._rgb_to_hex(colors[np.random.randint(len(colors))])
    
    def _rgb_to_hex(self, rgb: Tuple[int, ...]) -> str:
        """Convert RGB tuple to hex string"""
        if len(rgb) == 4:  # RGBA
            return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
        return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
    
    def generate_variations(self, base_seed: str, count: int = 4) -> List[Path]:
        """Generate multiple avatar variations"""
        paths = []
        for i in range(count):
            seed = f"{base_seed}_{i}"
            path = self.generate_avatar(seed)
            if path:
                paths.append(path)
        return paths


import tempfile

avatar_generator = AvatarGenerator()
