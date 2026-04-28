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
        
        button_width = 250
        button_height = 100
        button_spacing = 40
        cols = 2
        start_x = (SCREEN_WIDTH - cols * button_width - (cols - 1) * button_spacing) // 2
        start_y = 150
        
        game_list = list(GAME_TYPES.items())
        
        for i, (game_key, game_name) in enumerate(game_list):
            row = i // cols
            col = i % cols
            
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
    
    def _on_back_click(self):
        self.game_engine.change_state('menu')
    
    def _on_game_click(self, game_type):
        self.selected_game = game_type
        self._init_game_buttons()
        self.game_engine.change_state('level_select')
    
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
            self._render_game_description(button)
    
    def _render_game_description(self, button):
        game_descriptions = {
            'sudoku': '经典数独游戏',
            'sliding': '滑动数字拼图',
            'memory': '记忆翻牌配对',
            'connect': '连连看消除',
            'minesweeper': '经典扫雷游戏',
            'snake': '经典贪吃蛇游戏',
            'sokoban': '推箱子益智游戏'
        }
        
        game_key = None
        for gk, gn in GAME_TYPES.items():
            if gn == button.text:
                game_key = gk
                break
        
        if game_key and game_key in game_descriptions:
            desc = game_descriptions[game_key]
            desc_text = resource_manager.render_text(desc, 16, GRAY)
            if desc_text:
                text_rect = desc_text.get_rect(centerx=button.rect.centerx, 
                                               y=button.rect.bottom + 10)
                self.screen.blit(desc_text, text_rect)
    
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