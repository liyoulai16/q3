import pygame
from abc import ABC, abstractmethod
from typing import Optional
from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, BLUE, GREEN, RED,
                    BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR)
from ui_components import Button, Label
from resource_manager import resource_manager
from game_engine import game_engine
from database import db

class GameBase(GameState, ABC):
    MAX_HINTS = 3
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.is_paused = False
        self.game_over = False
        self.score = 0
        self.start_time = 0
        self.elapsed_time = 0
        self.selected_cell = None
        self.ui_elements = []
        self.hints_remaining = self.MAX_HINTS
        self.hint_active = False
        self.hint_data = None
        self.hint_timer = 0
        self.hint_duration = 3000
        self._init_ui()
    
    def _init_ui(self):
        self.back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(self.back_button)
        
        self.hint_button = Button(
            x=20, y=70, width=100, height=40,
            text="提示 (3)", on_click=self._on_hint_click,
            color=ACCENT_COLOR,
            hover_color=(ACCENT_COLOR[0] + 30, ACCENT_COLOR[1] + 30, ACCENT_COLOR[2] + 30)
        )
        self.ui_elements.append(self.hint_button)
        
        self.time_label = Label(
            x=SCREEN_WIDTH - 200, y=20, width=180, height=40,
            text="时间: 00:00", font_size=24, center=False
        )
        self.ui_elements.append(self.time_label)
        
        self.score_label = Label(
            x=SCREEN_WIDTH - 200, y=60, width=180, height=40,
            text="得分: 0", font_size=24, center=False
        )
        self.ui_elements.append(self.score_label)
        
        self.restart_button = Button(
            x=SCREEN_WIDTH // 2 - 60, y=SCREEN_HEIGHT - 80, width=120, height=50,
            text="重新开始", on_click=self._on_restart_click
        )
        self.ui_elements.append(self.restart_button)
        
        self.menu_button = Button(
            x=SCREEN_WIDTH // 2 - 80, y=SCREEN_HEIGHT // 2 + 60, width=160, height=50,
            text="返回菜单", on_click=self._on_menu_click,
            visible=False
        )
    
    def _on_back_click(self):
        if self.elapsed_time > 0:
            self._save_progress(is_completed=False)
        self.game_engine.change_state('menu')
    
    def _on_restart_click(self):
        self.reset_game()
    
    def _on_hint_click(self):
        if self.hints_remaining > 0 and not self.game_over and not self.is_paused:
            hint_data = self._get_hint()
            if hint_data is not None:
                self.hints_remaining -= 1
                self.hint_active = True
                self.hint_data = hint_data
                self.hint_timer = pygame.time.get_ticks()
                self._update_hint_button_text()
    
    def _update_hint_button_text(self):
        if self.hint_button:
            self.hint_button.text = f"提示 ({self.hints_remaining})"
            if self.hints_remaining <= 0:
                self.hint_button.enabled = False
    
    @abstractmethod
    def _get_hint(self):
        pass
    
    def _on_menu_click(self):
        if self.elapsed_time > 0:
            self._save_progress(is_completed=True)
        self.game_engine.change_state('menu')
    
    def on_enter(self, previous_state: GameState = None):
        self.reset_game()
        self.start_time = pygame.time.get_ticks()
    
    def on_exit(self):
        pass
    
    def reset_game(self):
        self.game_over = False
        self.is_paused = False
        self.score = 0
        self.start_time = pygame.time.get_ticks()
        self.elapsed_time = 0
        self.selected_cell = None
        self.menu_button.visible = False
        self.hints_remaining = self.MAX_HINTS
        self.hint_active = False
        self.hint_data = None
        self.hint_timer = 0
        self.hint_button.enabled = True
        self._update_hint_button_text()
        self._load_level_data()
    
    @abstractmethod
    def _load_level_data(self):
        pass
    
    @abstractmethod
    def _check_win(self) -> bool:
        pass
    
    def _update_time(self):
        if not self.game_over and not self.is_paused:
            current_time = pygame.time.get_ticks()
            self.elapsed_time = current_time - self.start_time
    
    def _format_time(self, ms: int) -> str:
        seconds = ms // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes:02d}:{seconds:02d}"
    
    def _save_progress(self, is_completed: bool = False):
        if self.game_engine.current_player_id and self.game_engine.current_level:
            time_spent = self.elapsed_time // 1000 if is_completed else None
            db.save_progress(
                self.game_engine.current_player_id,
                self.game_engine.current_level['id'],
                time_spent,
                self.score if is_completed else None,
                is_completed
            )
    
    def _on_win(self):
        self.game_over = True
        self._save_progress(is_completed=True)
        self.menu_button.visible = True
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
        
        if self.menu_button.visible:
            self.menu_button.handle_event(event)
        
        if not self.game_over and not self.is_paused:
            self._handle_game_event(event)
    
    @abstractmethod
    def _handle_game_event(self, event):
        pass
    
    def update(self, dt):
        self._update_time()
        
        if self.hint_active:
            current_time = pygame.time.get_ticks()
            if current_time - self.hint_timer >= self.hint_duration:
                self.hint_active = False
                self.hint_data = None
        
        for element in self.ui_elements:
            element.update(dt)
        
        if self.menu_button.visible:
            self.menu_button.update(dt)
        
        if not self.game_over:
            if self._check_win():
                self._on_win()
        
        self.time_label.text = f"时间: {self._format_time(self.elapsed_time)}"
        self.score_label.text = f"得分: {self.score}"
    
    @abstractmethod
    def _render_board(self):
        pass
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        self._draw_game_background_decoration()
        
        self._render_board()
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        if self.game_over:
            self._render_game_over()
    
    def _draw_game_background_decoration(self):
        import random
        random.seed(24)
        
        for _ in range(10):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(15, 40)
            alpha = random.randint(8, 25)
            
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            color_variation = random.choice([BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR])
            pygame.draw.circle(surface, (*color_variation, alpha), (size // 2, size // 2), size // 2)
            self.screen.blit(surface, (x, y))
        
        border_rect = pygame.Rect(15, 15, SCREEN_WIDTH - 30, SCREEN_HEIGHT - 30)
        pygame.draw.rect(self.screen, (*ACCENT_COLOR, 40), border_rect, 2, border_radius=12)
    
    def _render_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        win_text = resource_manager.render_text(
            "恭喜通关！", 48, GREEN
        )
        if win_text:
            text_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(win_text, text_rect)
        
        score_text = resource_manager.render_text(
            f"用时: {self._format_time(self.elapsed_time)} | 得分: {self.score}",
            28, WHITE
        )
        if score_text:
            text_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(score_text, text_rect)
        
        if self.menu_button.visible:
            self.menu_button.render(self.screen)
