import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, BLUE, 
                    GAME_TYPES, DIFFICULTY_LEVELS, BG_TOP_COLOR, BG_BOTTOM_COLOR,
                    ACCENT_COLOR)
from ui_components import Button, Label, Dropdown
from resource_manager import resource_manager
from game_engine import game_engine
from level_manager import level_manager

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
            text="选择游戏类型", font_size=36
        )
        self.ui_elements.append(title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        difficulty_label = Label(
            x=SCREEN_WIDTH - 250, y=20, width=100, height=40,
            text="难度:", font_size=20, center=False
        )
        self.ui_elements.append(difficulty_label)
        
        self.difficulty_dropdown = Dropdown(
            x=SCREEN_WIDTH - 140, y=20, width=120, height=40,
            options=list(DIFFICULTY_LEVELS.values()),
            font_size=20
        )
        self.ui_elements.append(self.difficulty_dropdown)
        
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
        
        difficulty_keys = list(DIFFICULTY_LEVELS.keys())
        selected_idx = self.difficulty_dropdown.selected_index
        if 0 <= selected_idx < len(difficulty_keys):
            difficulty = difficulty_keys[selected_idx]
        else:
            difficulty = 'medium'
        
        levels = level_manager.get_levels(game_type, difficulty, is_custom=False)
        
        if not levels:
            level_manager.generate_level(game_type, difficulty)
            levels = level_manager.get_levels(game_type, difficulty, is_custom=False)
        
        if levels:
            game_engine.set_level(levels[0])
            
            game_state_map = {
                'sudoku': 'sudoku',
                'sliding': 'sliding',
                'memory': 'memory',
                'connect': 'connect'
            }
            
            state_name = game_state_map.get(game_type)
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
            if button.text == GAME_TYPES['sudoku']:
                desc = "经典数独游戏"
            elif button.text == GAME_TYPES['sliding']:
                desc = "滑动数字拼图"
            elif button.text == GAME_TYPES['memory']:
                desc = "记忆翻牌配对"
            elif button.text == GAME_TYPES['connect']:
                desc = "连连看消除"
            
            if desc:
                desc_text = resource_manager.render_text(desc, 16, GRAY)
                if desc_text:
                    text_rect = desc_text.get_rect(centerx=button.rect.centerx, 
                                                   y=button.rect.bottom + 5)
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
    
    def on_exit(self):
        pass
