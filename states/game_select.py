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

class GameSelect(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self.game_buttons = []
        self.level_buttons = []
        self.selected_game = None
        self._init_ui()
    
    def _init_ui(self):
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=50, width=600, height=60,
            text="选择游戏", font_size=36
        )
        self.ui_elements.append(title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        self._init_game_buttons()
    
    def _init_game_buttons(self):
        for btn in self.game_buttons:
            if btn in self.ui_elements:
                self.ui_elements.remove(btn)
        self.game_buttons.clear()
        
        for btn in self.level_buttons:
            if btn in self.ui_elements:
                self.ui_elements.remove(btn)
        self.level_buttons.clear()
        
        button_width = 250
        button_height = 80
        button_spacing = 30
        start_x = (SCREEN_WIDTH - 2 * button_width - button_spacing) // 2
        start_y = 150
        
        game_list = list(GAME_TYPES.items())
        
        for i, (game_key, game_name) in enumerate(game_list):
            row = i // 2
            col = i % 2
            
            x = start_x + col * (button_width + button_spacing)
            y = start_y + row * (button_height + button_spacing)
            
            is_selected = self.selected_game == game_key
            
            if is_selected:
                button = Button(
                    x=x, y=y, width=button_width, height=button_height,
                    text=game_name, on_click=lambda g=game_key: self._on_game_click(g),
                    font_size=28,
                    color=ACCENT_COLOR,
                    hover_color=(120, 160, 255)
                )
            else:
                button = Button(
                    x=x, y=y, width=button_width, height=button_height,
                    text=game_name, on_click=lambda g=game_key: self._on_game_click(g),
                    font_size=28
                )
            
            self.game_buttons.append(button)
            self.ui_elements.append(button)
        
        if self.selected_game:
            self._init_level_buttons()
    
    def _init_level_buttons(self):
        for btn in self.level_buttons:
            if btn in self.ui_elements:
                self.ui_elements.remove(btn)
        self.level_buttons.clear()
        
        if not self.selected_game:
            return
        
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
        start_x = (SCREEN_WIDTH - LEVELS_PER_GAME * button_width - (LEVELS_PER_GAME - 1) * button_spacing) // 2
        start_y = 400
        
        for i in range(LEVELS_PER_GAME):
            x = start_x + i * (button_width + button_spacing)
            y = start_y
            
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
        if self.selected_game:
            self.selected_game = None
            self._init_game_buttons()
        else:
            self.game_engine.change_state('menu')
    
    def _on_game_click(self, game_type):
        if self.selected_game == game_type:
            return
        self.selected_game = game_type
        self._init_game_buttons()
    
    def _on_level_click(self, level_index):
        if not self.selected_game:
            return
        
        levels = level_manager.get_levels(self.selected_game, is_custom=False)
        
        if level_index < len(levels):
            game_engine.set_level(levels[level_index])
            
            game_state_map = {
                'sudoku': 'sudoku',
                'sliding': 'sliding',
                'memory': 'memory',
                'connect': 'connect'
            }
            
            state_name = game_state_map.get(self.selected_game)
            if state_name:
                self.game_engine.change_state(state_name)
    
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
        
        for button in self.game_buttons:
            desc = ""
            game_key = None
            for gk, gn in GAME_TYPES.items():
                if gn == button.text:
                    game_key = gk
                    break
            
            if game_key == 'sudoku':
                desc = "经典数独游戏"
            elif game_key == 'sliding':
                desc = "滑动数字拼图"
            elif game_key == 'memory':
                desc = "记忆翻牌配对"
            elif game_key == 'connect':
                desc = "连连看消除"
            
            if desc:
                desc_text = resource_manager.render_text(desc, 16, GRAY)
                if desc_text:
                    text_rect = desc_text.get_rect(centerx=button.rect.centerx, 
                                                   y=button.rect.bottom + 5)
                    self.screen.blit(desc_text, text_rect)
        
        if self.selected_game:
            self._render_level_hint()
    
    def _render_level_hint(self):
        hint_text = resource_manager.render_text(f"已选择: {GAME_TYPES.get(self.selected_game, '')} - 选择关卡开始游戏", 20, ACCENT_COLOR)
        if hint_text:
            text_rect = hint_text.get_rect(centerx=SCREEN_WIDTH // 2, y=350)
            self.screen.blit(hint_text, text_rect)
    
    def _draw_decorative_elements(self):
        import random
        random.seed(36)
        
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
        level_manager.ensure_default_levels()
        self.selected_game = None
        self._init_game_buttons()
    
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
        
        if self.is_locked:
            current_color = GRAY
        elif self.is_completed:
            current_color = GREEN if not self._is_hovered else (80, 255, 80)
        else:
            current_color = self.hover_color if self._is_hovered else self.color
        
        if not self.is_pressed:
            resource_manager.draw_shadow(screen, self.rect, (3, 3), (0, 0, 0, 40))
        
        if self._is_hovered and not self.is_pressed and not self.is_locked:
            glow_rect = self.rect.inflate(2, 2)
            glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*ACCENT_COLOR, 80), (0, 0, glow_rect.width, glow_rect.height), border_radius=10)
            screen.blit(glow_surface, glow_rect.topleft)
        
        draw_rect = self.rect.copy()
        if self.is_pressed:
            draw_rect.x += 2
            draw_rect.y += 2
        
        pygame.draw.rect(screen, current_color, draw_rect, border_radius=8)
        
        if self.is_pressed:
            pressed_overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(pressed_overlay, (0, 0, 0, 50), (0, 0, draw_rect.width, draw_rect.height), border_radius=8)
            screen.blit(pressed_overlay, draw_rect.topleft)
        
        highlight_rect = draw_rect.copy()
        highlight_rect.height = draw_rect.height // 3
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (255, 255, 255, 40), (0, 0, highlight_rect.width, highlight_rect.height), 
                        border_top_left_radius=8, border_top_right_radius=8)
        screen.blit(highlight_surface, highlight_rect.topleft)
        
        text_surface = resource_manager.render_text(str(self.level_num), self.font_size, self.text_color)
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
        
        pygame.draw.rect(screen, (50, 80, 120), draw_rect, 2, border_radius=8)
