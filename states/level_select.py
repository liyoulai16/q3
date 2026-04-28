import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, BLUE, 
                    GAME_TYPES, BG_TOP_COLOR, BG_BOTTOM_COLOR,
                    ACCENT_COLOR, GREEN, LEVELS_PER_GAME)
from ui_components import Button, Label
from resource_manager import resource_manager
from game_engine import game_engine
from level_manager import level_manager
from database import db

class LevelSelect(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self.level_buttons = []
        self.selected_game = None
        self.custom_minesweeper_button = None
        self._init_ui()
    
    def _init_ui(self):
        self.title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=50, width=600, height=60,
            text="选择关卡", font_size=36
        )
        self.ui_elements.append(self.title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        self.game_info_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=120, width=600, height=40,
            text="", font_size=24
        )
        self.ui_elements.append(self.game_info_label)
        
        self.desc_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=160, width=600, height=30,
            text="", font_size=18, text_color=GRAY
        )
        self.ui_elements.append(self.desc_label)
        
        self.custom_minesweeper_button = Button(
            x=SCREEN_WIDTH // 2 - 80, y=450, width=160, height=50,
            text="自定义地图", on_click=self._on_custom_minesweeper_click,
            color=(100, 150, 100),
            hover_color=(120, 180, 120),
            visible=False
        )
        self.ui_elements.append(self.custom_minesweeper_button)
    
    def _init_level_buttons(self):
        for btn in self.level_buttons:
            if btn in self.ui_elements:
                self.ui_elements.remove(btn)
        self.level_buttons.clear()
        
        if not self.selected_game:
            return
        
        if self.custom_minesweeper_button:
            self.custom_minesweeper_button.visible = (self.selected_game == 'minesweeper')
        
        levels = level_manager.get_levels(self.selected_game, is_custom=False)
        
        if len(levels) < LEVELS_PER_GAME:
            for i in range(len(levels), LEVELS_PER_GAME):
                level_name = f"{GAME_TYPES.get(self.selected_game, '')} - 第{i+1}关"
                level_manager.generate_level(self.selected_game, 'medium', level_name)
            levels = level_manager.get_levels(self.selected_game, is_custom=False)
        
        completed_levels = set()
        if game_engine.current_player_id:
            progress = db.get_player_progress(game_engine.current_player_id)
            for p in progress:
                if p['is_completed']:
                    completed_levels.add(p['level_id'])
        
        button_width = 100
        button_height = 80
        button_spacing = 20
        cols = 3
        start_x = (SCREEN_WIDTH - cols * button_width - (cols - 1) * button_spacing) // 2
        start_y = 220
        
        for i in range(LEVELS_PER_GAME):
            row = i // cols
            col = i % cols
            
            x = start_x + col * (button_width + button_spacing)
            y = start_y + row * (button_height + button_spacing)
            
            level = levels[i] if i < len(levels) else None
            level_id = level['id'] if level else None
            is_completed = level_id in completed_levels
            
            button = LevelButton(
                x=x, y=y, width=button_width, height=button_height,
                level_num=i + 1,
                is_completed=is_completed,
                is_locked=False,
                on_click=lambda idx=i: self._on_level_click(idx)
            )
            self.level_buttons.append(button)
            self.ui_elements.append(button)
    
    def _on_back_click(self):
        self.selected_game = None
        self.game_engine.change_state('game_select')
    
    def _on_level_click(self, level_index):
        if not self.selected_game:
            return
        
        levels = level_manager.get_levels(self.selected_game, is_custom=False)
        
        if level_index < len(levels):
            game_engine.set_level(levels[level_index])
            game_engine.custom_config = None
            
            game_state_map = {
                'sudoku': 'sudoku',
                'sliding': 'sliding',
                'memory': 'memory',
                'connect': 'connect',
                'minesweeper': 'minesweeper',
                'snake': 'snake',
                'sokoban': 'sokoban'
            }
            
            state_name = game_state_map.get(self.selected_game)
            if state_name:
                self.game_engine.change_state(state_name)
    
    def _on_custom_minesweeper_click(self):
        game_engine.current_level = None
        game_engine.custom_config = {'is_custom': True}
        self.game_engine.change_state('minesweeper')
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
    
    def update(self, dt):
        for element in self.ui_elements:
            element.update(dt)
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        self._draw_decorative_elements()
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        for button in self.level_buttons:
            button.render(self.screen)
    
    def _draw_decorative_elements(self):
        import random
        random.seed(42)
        
        for _ in range(12):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(18, 45)
            alpha = random.randint(10, 30)
            
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            color_variation = random.choice([BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR])
            pygame.draw.circle(surface, (*color_variation, alpha), (size // 2, size // 2), size // 2)
            self.screen.blit(surface, (x, y))
        
        border_rect = pygame.Rect(18, 18, SCREEN_WIDTH - 36, SCREEN_HEIGHT - 36)
        pygame.draw.rect(self.screen, (*ACCENT_COLOR, 45), border_rect, 2, border_radius=14)
    
    def on_enter(self, previous_state: GameState = None):
        if hasattr(previous_state, 'selected_game') and previous_state.selected_game:
            self.selected_game = previous_state.selected_game
            game_name = GAME_TYPES.get(self.selected_game, self.selected_game)
            self.title_label.text = f"{game_name} - 选择关卡"
            self.game_info_label.text = f"当前游戏: {game_name}"
            
            game_descriptions = {
                'sudoku': '点击格子后按数字键1-9输入，填满所有格子即可通关',
                'sliding': '点击数字或使用方向键移动，将数字按顺序排列',
                'memory': '点击卡片翻牌配对，找出所有相同的卡片',
                'connect': '点击相同图案连接消除，用最少的步数清除所有图案',
                'minesweeper': '左键点击揭开格子，右键标记地雷，找出所有地雷位置',
                'snake': '方向键或WASD控制蛇的移动，吃到目标数量的苹果即可通关',
                'sokoban': '方向键或WASD移动角色，将所有箱子推到目标位置'
            }
            self.desc_label.text = game_descriptions.get(self.selected_game, '')
            
            self._init_level_buttons()
        else:
            self.game_engine.change_state('game_select')
    
    def on_exit(self):
        pass


class LevelButton(Button):
    def __init__(self, x: int, y: int, width: int, height: int,
                 level_num: int,
                 is_completed: bool = False,
                 is_locked: bool = False,
                 on_click=None):
        super().__init__(x, y, width, height, "", on_click=on_click)
        self.level_num = level_num
        self.is_completed = is_completed
        self.is_locked = is_locked
        self.font_size = 32
    
    def render(self, screen: pygame.Surface):
        if not self.visible:
            return
        
        import math
        
        progress = self._hover_progress if not self.is_locked else 0.0
        
        if self.is_locked:
            base_color = GRAY
            hover_color = GRAY
        elif self.is_completed:
            base_color = GREEN
            hover_color = (80, 255, 80)
        else:
            base_color = self.color
            hover_color = self.hover_color
        
        current_color = self._lerp_color(base_color, hover_color, progress)
        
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
        
        if progress > 0.01 and not self.is_pressed and not self.is_locked:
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
        
        text_surface = resource_manager.render_text(str(self.level_num), text_font_size, self.text_color)
        if text_surface:
            text_rect = text_surface.get_rect(center=(draw_rect.centerx, draw_rect.centery - 10))
            screen.blit(text_surface, text_rect)
        
        if self.is_completed:
            star_text = resource_manager.render_text("★", 16, (255, 215, 0))
            if star_text:
                star_rect = star_text.get_rect(center=(draw_rect.centerx, draw_rect.bottom - 15))
                screen.blit(star_text, star_rect)
        elif self.is_locked:
            lock_text = resource_manager.render_text("🔒", 14, GRAY)
            if lock_text:
                lock_rect = lock_text.get_rect(center=(draw_rect.centerx, draw_rect.bottom - 15))
                screen.blit(lock_text, lock_rect)
        
        border_alpha = int(progress * 80)
        if border_alpha > 0 and not self.is_locked:
            border_overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(border_overlay, (*ACCENT_COLOR, border_alpha), (0, 0, draw_rect.width, draw_rect.height), 2, border_radius=8)
            screen.blit(border_overlay, draw_rect.topleft)
        
        pygame.draw.rect(screen, (50, 80, 120), draw_rect, 2, border_radius=8)