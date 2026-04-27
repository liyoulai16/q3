import pygame
import os
import glob
import sys
from typing import Dict, Any, Optional, List, Tuple
from config import ASSETS_DIR, FONT_CONFIG, SCREEN_WIDTH, SCREEN_HEIGHT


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
        self._debug_mode = FONT_CONFIG.get('debug', False)
        self._chinese_font_cached = None
        self._ensure_assets_dir()
    
    def _ensure_assets_dir(self):
        os.makedirs(ASSETS_DIR, exist_ok=True)
        for subdir in ['images', 'sounds', 'fonts']:
            os.makedirs(os.path.join(ASSETS_DIR, subdir), exist_ok=True)
    
    def _log(self, message: str):
        if self._debug_mode:
            print(f"[ResourceManager] {message}")
    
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
    
    def get_font(self, name: str, size: int) -> Optional[pygame.font.Font]:
        font_key = f"{name}_{size}"
        return self.fonts.get(font_key)
    
    def _get_windows_font_dir(self) -> List[str]:
        font_dirs = []
        
        if sys.platform == 'win32':
            windir = os.environ.get('WINDIR', 'C:\\Windows')
            font_dirs.append(os.path.join(windir, 'Fonts'))
            
            local_appdata = os.environ.get('LOCALAPPDATA', '')
            if local_appdata:
                font_dirs.append(os.path.join(local_appdata, 'Microsoft', 'Windows', 'Fonts'))
        
        elif sys.platform == 'darwin':
            font_dirs.extend([
                '/Library/Fonts',
                '/System/Library/Fonts',
                os.path.expanduser('~/Library/Fonts')
            ])
        
        elif sys.platform.startswith('linux'):
            font_dirs.extend([
                '/usr/share/fonts',
                '/usr/local/share/fonts',
                os.path.expanduser('~/.fonts')
            ])
        
        return font_dirs
    
    def _test_font_supports_chinese(self, font: pygame.font.Font) -> bool:
        if font is None:
            return False
        
        test_chars = ['中', '文', '测', '试', '数', '学', '游', '戏', 'A']
        
        try:
            ref_surface = font.render('A', True, (255, 255, 255), (0, 0, 0))
            ref_width = ref_surface.get_width() if ref_surface else 0
        except:
            ref_width = 0
        
        for char in test_chars[:-1]:
            try:
                surface = font.render(char, True, (255, 255, 255), (0, 0, 0))
                if not surface:
                    continue
                
                width, height = surface.get_size()
                if width <= 0 or height <= 0:
                    continue
                
                if ref_width > 0 and width <= ref_width:
                    expected_min_width = ref_width * 1.2
                    if width < expected_min_width:
                        continue
                
                non_black_pixels = 0
                total_pixels = width * height
                
                for x in range(width):
                    for y in range(height):
                        pixel = surface.get_at((x, y))
                        if pixel != (0, 0, 0, 255) and pixel != (0, 0, 0, 0):
                            non_black_pixels += 1
                
                coverage_ratio = non_black_pixels / total_pixels if total_pixels > 0 else 0
                
                if coverage_ratio < 0.01 or coverage_ratio > 0.95:
                    continue
                
                return True
                
            except Exception as e:
                self._log(f"字体测试失败 '{char}': {e}")
                continue
        
        return False
    
    def _load_chinese_font_from_file(self, font_path: str, size: int) -> Optional[pygame.font.Font]:
        if not font_path or not os.path.exists(font_path):
            return None
        
        try:
            font = pygame.font.Font(font_path, size)
            if font and self._test_font_supports_chinese(font):
                return font
        except Exception as e:
            self._log(f"加载字体失败 {font_path}: {e}")
        
        return None
    
    def _find_chinese_font_in_directory(self, directory: str, size: int) -> Optional[pygame.font.Font]:
        if not directory or not os.path.exists(directory):
            return None
        
        self._log(f"在目录中查找中文字体: {directory}")
        
        chinese_font_files = [
            'msyh.ttc', 'msyhbd.ttc', 'msyhl.ttc',
            'simhei.ttf', 'simsun.ttc', 'simkai.ttf', 
            'simfang.ttf', 'simyou.ttf',
            'STHeiti.ttc', 'STKaiti.ttc', 'STSong.ttc', 'STFangsong.ttc',
            'notosanscjksc-regular.otf', 'notosanscjktc-regular.otf',
            'NotoSansCJKsc-Regular.otf', 'NotoSansCJKsc-Bold.otf',
            'wqy-microhei.ttc', 'wqy-zenhei.ttc',
            'ukai.ttc', 'uming.ttc'
        ]
        
        for font_file in chinese_font_files:
            font_path = os.path.join(directory, font_file)
            if os.path.exists(font_path):
                font = self._load_chinese_font_from_file(font_path, size)
                if font:
                    self._log(f"找到中文字体: {font_file}")
                    return font
        
        font_extensions = ['*.ttf', '*.ttc', '*.otf']
        for ext in font_extensions:
            pattern = os.path.join(directory, ext)
            try:
                font_files = glob.glob(pattern)
                for font_file in font_files:
                    font_basename = os.path.basename(font_file).lower()
                    
                    keywords = ['chinese', 'cjk', 'sc', 'tc', 'cn',
                               'yahei', 'yh', 'hei', 'kai', 'ming', 'song', 'fang', 'yuan',
                               'noto', 'wqy', 'simsun', 'simhei', 'msyh']
                    
                    if any(kw in font_basename for kw in keywords):
                        font = self._load_chinese_font_from_file(font_file, size)
                        if font:
                            self._log(f"找到中文字体 (关键字匹配): {font_file}")
                            return font
            except Exception as e:
                self._log(f"搜索字体失败 {pattern}: {e}")
        
        return None
    
    def _get_chinese_font(self, size: int) -> Optional[pygame.font.Font]:
        self._log(f"正在查找 {size}px 的中文字体...")
        
        custom_font_path = FONT_CONFIG.get('custom_font_path', '')
        if custom_font_path:
            if os.path.isabs(custom_font_path):
                font_path = custom_font_path
            else:
                font_path = os.path.join(ASSETS_DIR, 'fonts', custom_font_path)
            
            if os.path.exists(font_path):
                font = self._load_chinese_font_from_file(font_path, size)
                if font:
                    self._log(f"成功从自定义路径加载字体: {font_path}")
                    return font
            else:
                self._log(f"自定义字体路径不存在: {font_path}")
        
        fonts_dir = os.path.join(ASSETS_DIR, 'fonts')
        font = self._find_chinese_font_in_directory(fonts_dir, size)
        if font:
            self._log(f"从 assets/fonts 加载字体成功")
            return font
        
        font_dirs = self._get_windows_font_dir()
        for font_dir in font_dirs:
            font = self._find_chinese_font_in_directory(font_dir, size)
            if font:
                self._log(f"从系统字体目录加载成功: {font_dir}")
                return font
        
        self._log("警告: 未找到支持中文的字体，将使用默认字体")
        return None
    
    def render_text(self, text: str, size: int, color: tuple, 
                    font_name: str = None, antialias: bool = True) -> Optional[pygame.Surface]:
        if not text:
            return None
        
        font = None
        font_key = None
        
        if font_name:
            font_key = f"{font_name}_{size}"
            font = self.fonts.get(font_key)
            
            if font is None:
                try:
                    if os.path.exists(font_name):
                        font = pygame.font.Font(font_name, size)
                    else:
                        font = pygame.font.SysFont(font_name, size)
                except:
                    font = None
        
        if font is None:
            font_key = f"chinese_{size}"
            font = self.fonts.get(font_key)
            
            if font is None:
                font = self._get_chinese_font(size)
                
                if font:
                    self.fonts[font_key] = font
        
        if font is None:
            font_key = f"default_{size}"
            font = self.fonts.get(font_key)
            
            if font is None:
                try:
                    font = pygame.font.Font(None, size)
                    self.fonts[font_key] = font
                    self._log(f"使用默认字体 (可能不支持中文)")
                except Exception as e:
                    print(f"无法加载默认字体: {e}")
                    return None
        
        if font:
            try:
                return self._render_text_high_quality(font, text, size, color, antialias)
            except Exception as e:
                print(f"渲染文本 '{text}' 失败: {e}")
                return None
        
        return None
    
    def _render_text_high_quality(self, font, text: str, size: int, color: tuple, antialias: bool) -> Optional[pygame.Surface]:
        scale_factor = 2
        large_size = size * scale_factor
        
        large_font = None
        if hasattr(font, 'render'):
            try:
                large_font = pygame.font.Font(font.__dict__.get('_font_file', None), large_size)
            except:
                large_font = None
        
        if large_font is None:
            try:
                temp_size = large_size
                if hasattr(font, 'get_height'):
                    pass
                large_font = pygame.font.Font(None, temp_size)
            except:
                pass
        
        render_font = large_font if large_font else font
        render_scale = scale_factor if large_font else 1
        
        try:
            alpha_color = (*color, 255) if len(color) == 3 else color
            
            text_surface = render_font.render(text, antialias, alpha_color)
            if text_surface is None:
                return None
            
            if render_scale > 1:
                original_rect = text_surface.get_rect()
                new_width = original_rect.width // render_scale
                new_height = original_rect.height // render_scale
                
                if new_width > 0 and new_height > 0:
                    text_surface = pygame.transform.smoothscale(text_surface, (new_width, new_height))
            
            return text_surface
                
        except Exception as e:
            self._log(f"高质量渲染失败，使用备用方式: {e}")
            try:
                return font.render(text, antialias, color)
            except:
                return None
    
    def load_font(self, name: str, size: int) -> Optional[pygame.font.Font]:
        font_key = f"{name}_{size}" if name else f"default_{size}"
        
        if font_key in self.fonts:
            return self.fonts[font_key]
        
        try:
            if name:
                if os.path.exists(name):
                    font = pygame.font.Font(name, size)
                else:
                    font = pygame.font.SysFont(name, size)
            else:
                font = pygame.font.Font(None, size)
            self.fonts[font_key] = font
            return font
        except:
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
    
    def draw_gradient_background(self, screen: pygame.Surface, 
                                   top_color: Tuple[int, int, int],
                                   bottom_color: Tuple[int, int, int]):
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
            g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
            b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
    
    def draw_gradient_rect(self, screen: pygame.Surface, rect: pygame.Rect,
                           top_color: Tuple[int, int, int],
                           bottom_color: Tuple[int, int, int],
                           border_radius: int = 0):
        if border_radius > 0:
            temp_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            for y in range(rect.height):
                ratio = y / rect.height
                r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
                g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
                b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
                pygame.draw.line(temp_surface, (r, g, b), (0, y), (rect.width, y))
            
            mask = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, rect.width, rect.height), border_radius=border_radius)
            temp_surface.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            screen.blit(temp_surface, rect.topleft)
        else:
            for y in range(rect.top, rect.bottom):
                ratio = (y - rect.top) / rect.height
                r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
                g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
                b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
                pygame.draw.line(screen, (r, g, b), (rect.left, y), (rect.right, y))
    
    def draw_shadow(self, screen: pygame.Surface, rect: pygame.Rect, 
                    shadow_offset: Tuple[int, int] = (4, 4),
                    shadow_color: Tuple[int, int, int, int] = (0, 0, 0, 30)):
        shadow_rect = pygame.Rect(
            rect.left + shadow_offset[0],
            rect.top + shadow_offset[1],
            rect.width,
            rect.height
        )
        shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        shadow_surface.fill(shadow_color)
        screen.blit(shadow_surface, shadow_rect.topleft)


resource_manager = ResourceManager()
