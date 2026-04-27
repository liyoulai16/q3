import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, BLUE, 
                    BUTTON_COLOR, BUTTON_HOVER_COLOR, BG_TOP_COLOR, BG_BOTTOM_COLOR,
                    ACCENT_COLOR)
from ui_components import Button, Label
from resource_manager import resource_manager
from game_engine import game_engine

class MainMenu(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self._init_ui()
    
    def _init_ui(self):
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=80, width=600, height=80,
            text="益智游戏平台", font_size=48
        )
        self.ui_elements.append(title_label)
        
        subtitle_label = Label(
            x=SCREEN_WIDTH // 2 - 200, y=150, width=400, height=40,
            text="多种益智玩法，自定义关卡", font_size=24
        )
        self.ui_elements.append(subtitle_label)
        
        button_width = 200
        button_height = 60
        button_x = SCREEN_WIDTH // 2 - button_width // 2
        button_start_y = 250
        button_spacing = 80
        
        play_button = Button(
            x=button_x, y=button_start_y, width=button_width, height=button_height,
            text="开始游戏", on_click=self._on_play_click, font_size=28
        )
        self.ui_elements.append(play_button)
        
        editor_button = Button(
            x=button_x, y=button_start_y + button_spacing, width=button_width, height=button_height,
            text="关卡编辑", on_click=self._on_editor_click, font_size=28
        )
        self.ui_elements.append(editor_button)
        
        stats_button = Button(
            x=button_x, y=button_start_y + 2 * button_spacing, width=button_width, height=button_height,
            text="游戏统计", on_click=self._on_stats_click, font_size=28
        )
        self.ui_elements.append(stats_button)
        
        quit_button = Button(
            x=button_x, y=button_start_y + 3 * button_spacing, width=button_width, height=button_height,
            text="退出游戏", on_click=self._on_quit_click, font_size=28
        )
        self.ui_elements.append(quit_button)
    
    def _on_play_click(self):
        self.game_engine.change_state('game_select')
    
    def _on_editor_click(self):
        self.game_engine.change_state('level_editor')
    
    def _on_stats_click(self):
        self.game_engine.change_state('stats')
    
    def _on_quit_click(self):
        self.game_engine.quit()
    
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
        
        version_text = resource_manager.render_text("v1.0.0", 16, GRAY)
        if version_text:
            self.screen.blit(version_text, (SCREEN_WIDTH - 80, SCREEN_HEIGHT - 30))
    
    def _draw_decorative_elements(self):
        import random
        random.seed(42)
        
        for _ in range(15):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(20, 60)
            alpha = random.randint(10, 40)
            
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            color_variation = random.choice([BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR])
            pygame.draw.circle(surface, (*color_variation, alpha), (size // 2, size // 2), size // 2)
            self.screen.blit(surface, (x, y))
        
        border_rect = pygame.Rect(20, 20, SCREEN_WIDTH - 40, SCREEN_HEIGHT - 40)
        pygame.draw.rect(self.screen, (*ACCENT_COLOR, 50), border_rect, 3, border_radius=15)
    
    def on_enter(self, previous_state: GameState = None):
        pass
    
    def on_exit(self):
        pass
