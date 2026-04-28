import pygame
from typing import Callable, Optional, Tuple
from config import (BUTTON_COLOR, BUTTON_HOVER_COLOR, BUTTON_TEXT_COLOR, 
                    WHITE, BLACK, DARK_GRAY, BUTTON_BORDER_COLOR, ACCENT_COLOR)
from resource_manager import resource_manager

class UIElement:
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = True
        self.enabled = True
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self, screen: pygame.Surface):
        pass
    
    def is_hovered(self) -> bool:
        mouse_pos = pygame.mouse.get_pos()
        return self.rect.collidepoint(mouse_pos)

class Button(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 on_click: Callable = None,
                 color: Tuple[int, int, int] = BUTTON_COLOR,
                 hover_color: Tuple[int, int, int] = BUTTON_HOVER_COLOR,
                 text_color: Tuple[int, int, int] = BUTTON_TEXT_COLOR,
                 font_size: int = 24,
                 visible: bool = True):
        super().__init__(x, y, width, height)
        self.text = text
        self.on_click = on_click
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font_size = font_size
        self._is_hovered = False
        self.is_pressed = False
        self.visible = visible
        
        self._hover_progress = 0.0
        self._hover_speed = 8.0
        self._glow_pulse = 0.0
        self._pulse_speed = 3.0
    
    def handle_event(self, event):
        if not self.visible or not self.enabled:
            return
        
        if event.type == pygame.MOUSEMOTION:
            self._is_hovered = super().is_hovered()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if super().is_hovered():
                self.is_pressed = True
        elif event.type == pygame.MOUSEBUTTONUP:
            if self.is_pressed and super().is_hovered():
                if self.on_click:
                    self.on_click()
            self.is_pressed = False
    
    def update(self, dt):
        target_progress = 1.0 if self._is_hovered and not self.is_pressed else 0.0
        delta = (target_progress - self._hover_progress) * self._hover_speed * dt / 1000.0
        self._hover_progress += delta
        
        self._glow_pulse += self._pulse_speed * dt / 1000.0
        if self._glow_pulse > 6.283:
            self._glow_pulse = 0.0
    
    def _lerp_color(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
        t = max(0.0, min(1.0, t))
        return (
            int(color1[0] + (color2[0] - color1[0]) * t),
            int(color1[1] + (color2[1] - color1[1]) * t),
            int(color1[2] + (color2[2] - color1[2]) * t)
        )
    
    def render(self, screen: pygame.Surface):
        if not self.visible:
            return
        
        import math
        
        progress = self._hover_progress
        
        current_color = self._lerp_color(self.color, self.hover_color, progress)
        
        scale_factor = 1.0 + progress * 0.03
        scaled_width = int(self.rect.width * scale_factor)
        scaled_height = int(self.rect.height * scale_factor)
        offset_x = (scaled_width - self.rect.width) // 2
        offset_y = (scaled_height - self.rect.height) // 2
        
        draw_rect = pygame.Rect(
            self.rect.x - offset_x,
            self.rect.y - offset_y,
            scaled_width,
            scaled_height
        )
        
        if self.is_pressed:
            draw_rect.x += 2
            draw_rect.y += 2
        
        if not self.is_pressed:
            shadow_offset = (3 + int(progress * 2), 3 + int(progress * 2))
            shadow_alpha = int(40 + progress * 30)
            resource_manager.draw_shadow(screen, draw_rect, shadow_offset, (0, 0, 0, shadow_alpha))
        
        if progress > 0.01 and not self.is_pressed:
            pulse_intensity = (math.sin(self._glow_pulse) + 1) / 2
            glow_size = int(4 + progress * 6 + pulse_intensity * 3)
            glow_alpha = int(60 + progress * 60 + pulse_intensity * 30)
            
            glow_rect = draw_rect.inflate(glow_size * 2, glow_size * 2)
            glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            
            for i in range(glow_size, 0, -1):
                layer_alpha = int(glow_alpha * (i / glow_size) * 0.3)
                layer_rect = pygame.Rect(
                    glow_size - i,
                    glow_size - i,
                    glow_rect.width - 2 * (glow_size - i),
                    glow_rect.height - 2 * (glow_size - i)
                )
                pygame.draw.rect(glow_surface, (*ACCENT_COLOR, layer_alpha), layer_rect, border_radius=10 + i)
            
            screen.blit(glow_surface, glow_rect.topleft)
        
        pygame.draw.rect(screen, current_color, draw_rect, border_radius=8)
        
        if self.is_pressed:
            pressed_overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(pressed_overlay, (0, 0, 0, 50), (0, 0, draw_rect.width, draw_rect.height), border_radius=8)
            screen.blit(pressed_overlay, draw_rect.topleft)
        
        highlight_alpha = int(40 + progress * 20)
        highlight_rect = draw_rect.copy()
        highlight_rect.height = draw_rect.height // 3
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (255, 255, 255, highlight_alpha), (0, 0, highlight_rect.width, highlight_rect.height), 
                        border_top_left_radius=8, border_top_right_radius=8)
        screen.blit(highlight_surface, highlight_rect.topleft)
        
        text_scale = 1.0 + progress * 0.05
        text_font_size = int(self.font_size * text_scale)
        
        text_surface = resource_manager.render_text(
            self.text, text_font_size, self.text_color
        )
        if text_surface:
            text_rect = text_surface.get_rect(center=draw_rect.center)
            screen.blit(text_surface, text_rect)
        
        border_alpha = int(progress * 80)
        if border_alpha > 0:
            border_overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(border_overlay, (*ACCENT_COLOR, border_alpha), (0, 0, draw_rect.width, draw_rect.height), 2, border_radius=8)
            screen.blit(border_overlay, draw_rect.topleft)
        
        pygame.draw.rect(screen, BUTTON_BORDER_COLOR, draw_rect, 2, border_radius=8)

class TextBox(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int,
                 placeholder: str = "",
                 text_color: Tuple[int, int, int] = BLACK,
                 bg_color: Tuple[int, int, int] = WHITE,
                 font_size: int = 24):
        super().__init__(x, y, width, height)
        self.text = ""
        self.placeholder = placeholder
        self.text_color = text_color
        self.bg_color = bg_color
        self.font_size = font_size
        self.active = False
        self.cursor_pos = 0
        self.cursor_visible = True
        self.cursor_timer = 0
        self.cursor_blink_rate = 500
    
    def handle_event(self, event):
        if not self.visible or not self.enabled:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.is_hovered()
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.text = self.text[:self.cursor_pos-1] + self.text[self.cursor_pos:]
                    self.cursor_pos = max(0, self.cursor_pos - 1)
            elif event.key == pygame.K_DELETE:
                if self.cursor_pos < len(self.text):
                    self.text = self.text[:self.cursor_pos] + self.text[self.cursor_pos+1:]
            elif event.key == pygame.K_LEFT:
                self.cursor_pos = max(0, self.cursor_pos - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
            elif event.key == pygame.K_HOME:
                self.cursor_pos = 0
            elif event.key == pygame.K_END:
                self.cursor_pos = len(self.text)
            elif event.unicode and event.unicode.isprintable():
                self.text = self.text[:self.cursor_pos] + event.unicode + self.text[self.cursor_pos:]
                self.cursor_pos += 1
    
    def update(self, dt):
        if self.active:
            self.cursor_timer += dt
            if self.cursor_timer >= self.cursor_blink_rate:
                self.cursor_timer = 0
                self.cursor_visible = not self.cursor_visible
    
    def render(self, screen: pygame.Surface):
        if not self.visible:
            return
        
        pygame.draw.rect(screen, self.bg_color, self.rect)
        
        border_color = (0, 128, 255) if self.active else (128, 128, 128)
        pygame.draw.rect(screen, border_color, self.rect, 2)
        
        display_text = self.text if self.text else self.placeholder
        if display_text:
            text_surface = resource_manager.render_text(
                display_text, self.font_size, 
                self.text_color if self.text else (128, 128, 128)
            )
            if text_surface:
                screen.blit(text_surface, (self.rect.x + 5, self.rect.y + (self.rect.height - text_surface.get_height()) // 2))
        
        if self.active and self.cursor_visible:
            font = resource_manager.load_font(None, self.font_size)
            if font:
                cursor_x = self.rect.x + 5
                if self.cursor_pos > 0:
                    cursor_x += font.size(self.text[:self.cursor_pos])[0]
                pygame.draw.line(screen, self.text_color,
                               (cursor_x, self.rect.y + 5),
                               (cursor_x, self.rect.y + self.rect.height - 5), 2)
    
    def get_text(self) -> str:
        return self.text
    
    def set_text(self, text: str):
        self.text = text
        self.cursor_pos = len(text)

class Label(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int,
                 text: str = "",
                 text_color: Tuple[int, int, int] = BLACK,
                 font_size: int = 24,
                 center: bool = True):
        super().__init__(x, y, width, height)
        self.text = text
        self.text_color = text_color
        self.font_size = font_size
        self.center = center
    
    def render(self, screen: pygame.Surface):
        if not self.visible:
            return
        
        text_surface = resource_manager.render_text(
            self.text, self.font_size, self.text_color
        )
        if text_surface:
            if self.center:
                text_rect = text_surface.get_rect(center=self.rect.center)
            else:
                text_rect = text_surface.get_rect(topleft=(self.rect.x, self.rect.y))
            screen.blit(text_surface, text_rect)

class Dropdown(UIElement):
    def __init__(self, x: int, y: int, width: int, height: int,
                 options: list,
                 default_index: int = 0,
                 font_size: int = 24):
        super().__init__(x, y, width, height)
        self.options = options
        self.selected_index = default_index
        self.font_size = font_size
        self.is_open = False
        self.item_height = height
        self.total_height = height * len(options)
    
    def handle_event(self, event):
        if not self.visible or not self.enabled:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_open:
                for i in range(len(self.options)):
                    item_rect = pygame.Rect(
                        self.rect.x, self.rect.y + (i + 1) * self.item_height,
                        self.rect.width, self.item_height
                    )
                    if item_rect.collidepoint(event.pos):
                        self.selected_index = i
                        self.is_open = False
                        break
                if not pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.total_height).collidepoint(event.pos):
                    self.is_open = False
            elif self.is_hovered():
                self.is_open = True
    
    def render(self, screen: pygame.Surface):
        if not self.visible:
            return
        
        pygame.draw.rect(screen, WHITE, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        
        selected_text = self.options[self.selected_index] if self.options else ""
        text_surface = resource_manager.render_text(
            str(selected_text), self.font_size, BLACK
        )
        if text_surface:
            text_rect = text_surface.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
            screen.blit(text_surface, text_rect)
        
        arrow_points = [
            (self.rect.right - 20, self.rect.centery - 5),
            (self.rect.right - 10, self.rect.centery - 5),
            (self.rect.right - 15, self.rect.centery + 5)
        ]
        pygame.draw.polygon(screen, BLACK, arrow_points)
        
        if self.is_open:
            dropdown_rect = pygame.Rect(
                self.rect.x, self.rect.y + self.item_height,
                self.rect.width, self.total_height - self.item_height
            )
            pygame.draw.rect(screen, WHITE, dropdown_rect)
            pygame.draw.rect(screen, BLACK, dropdown_rect, 2)
            
            for i, option in enumerate(self.options):
                item_rect = pygame.Rect(
                    self.rect.x, self.rect.y + (i + 1) * self.item_height,
                    self.rect.width, self.item_height
                )
                
                if i == self.selected_index:
                    pygame.draw.rect(screen, (200, 200, 200), item_rect)
                
                text_surface = resource_manager.render_text(
                    str(option), self.font_size, BLACK
                )
                if text_surface:
                    text_rect = text_surface.get_rect(midleft=(item_rect.x + 10, item_rect.centery))
                    screen.blit(text_surface, text_rect)
                
                pygame.draw.line(screen, (128, 128, 128),
                               (item_rect.x, item_rect.bottom),
                               (item_rect.right, item_rect.bottom))
    
    def get_selected(self):
        if self.options and 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index]
        return None
