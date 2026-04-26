import pygame
import os
from typing import Dict, Any, Optional
from config import ASSETS_DIR

class ResourceManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.images: Dict[str, pygame.Surface] = {}
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.fonts: Dict[str, pygame.font.Font] = {}
        self._ensure_assets_dir()
    
    def _ensure_assets_dir(self):
        os.makedirs(ASSETS_DIR, exist_ok=True)
        for subdir in ['images', 'sounds', 'fonts']:
            os.makedirs(os.path.join(ASSETS_DIR, subdir), exist_ok=True)
    
    def load_image(self, name: str, path: str = None, 
                   size: tuple = None, colorkey: int = None) -> Optional[pygame.Surface]:
        if name in self.images:
            return self.images[name]
        
        if path is None:
            path = os.path.join(ASSETS_DIR, 'images', name)
        
        try:
            image = pygame.image.load(path).convert()
            if size:
                image = pygame.transform.scale(image, size)
            if colorkey is not None:
                if colorkey == -1:
                    colorkey = image.get_at((0, 0))
                image.set_colorkey(colorkey, pygame.RLEACCEL)
            self.images[name] = image
            return image
        except pygame.error as e:
            print(f"无法加载图像 {name}: {e}")
            return None
    
    def get_image(self, name: str) -> Optional[pygame.Surface]:
        return self.images.get(name)
    
    def load_sound(self, name: str, path: str = None) -> Optional[pygame.mixer.Sound]:
        if name in self.sounds:
            return self.sounds[name]
        
        if path is None:
            path = os.path.join(ASSETS_DIR, 'sounds', name)
        
        try:
            sound = pygame.mixer.Sound(path)
            self.sounds[name] = sound
            return sound
        except pygame.error as e:
            print(f"无法加载音效 {name}: {e}")
            return None
    
    def get_sound(self, name: str) -> Optional[pygame.mixer.Sound]:
        return self.sounds.get(name)
    
    def play_sound(self, name: str, loops: int = 0, volume: float = 1.0):
        sound = self.get_sound(name)
        if sound:
            sound.set_volume(volume)
            sound.play(loops)
    
    def load_font(self, name: str, size: int, path: str = None) -> Optional[pygame.font.Font]:
        font_key = f"{name}_{size}"
        if font_key in self.fonts:
            return self.fonts[font_key]
        
        try:
            if path and os.path.exists(path):
                font = pygame.font.Font(path, size)
                self.fonts[font_key] = font
                return font
        except pygame.error:
            pass
        
        try:
            font = pygame.font.SysFont(name, size)
            if font:
                self.fonts[font_key] = font
                return font
        except pygame.error:
            pass
        
        try:
            default_font = pygame.font.get_default_font()
            font = pygame.font.SysFont(default_font, size)
            self.fonts[font_key] = font
            return font
        except pygame.error as e:
            print(f"无法加载字体 {name}: {e}")
            return None
    
    def get_font(self, name: str, size: int) -> Optional[pygame.font.Font]:
        font_key = f"{name}_{size}"
        return self.fonts.get(font_key)
    
    def render_text(self, text: str, size: int, color: tuple, 
                    font_name: str = None, antialias: bool = True) -> Optional[pygame.Surface]:
        font = None
        
        if font_name is not None:
            font = self.load_font(font_name, size)
        
        if font is None:
            chinese_fonts = [
                'microsoftyahei',
                'msyh',
                'simhei', 
                'simsun',
                'kaiti',
                'stkaiti',
                'mingliu',
                'pmingliu'
            ]
            
            for font_candidate in chinese_fonts:
                try:
                    font = pygame.font.SysFont(font_candidate, size)
                    if font:
                        test_surface = font.render('中', antialias, color)
                        if test_surface:
                            font_key = f"{font_candidate}_{size}"
                            self.fonts[font_key] = font
                            break
                except:
                    continue
        
        if font is None:
            try:
                default_font = pygame.font.get_default_font()
                font = pygame.font.SysFont(default_font, size)
            except:
                pass
        
        if font:
            try:
                return font.render(text, antialias, color)
            except Exception as e:
                print(f"渲染文本失败: {e}")
                return None
        
        return None
    
    def unload_image(self, name: str):
        if name in self.images:
            del self.images[name]
    
    def unload_sound(self, name: str):
        if name in self.sounds:
            del self.sounds[name]
    
    def unload_font(self, name: str, size: int):
        font_key = f"{name}_{size}"
        if font_key in self.fonts:
            del self.fonts[font_key]
    
    def clear_all(self):
        self.images.clear()
        self.sounds.clear()
        self.fonts.clear()

resource_manager = ResourceManager()
