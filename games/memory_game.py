import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, GREEN, RED, YELLOW)
from resource_manager import resource_manager
from game_engine import game_engine

class MemoryGame(GameBase):
    COLORS = [
        (255, 99, 71),
        (65, 105, 225),
        (50, 205, 50),
        (255, 215, 0),
        (138, 43, 226),
        (255, 165, 0),
        (0, 191, 255),
        (255, 105, 180),
        (0, 255, 127),
        (255, 69, 0),
        (75, 0, 130),
        (255, 127, 80)
    ]
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.cards = []
        self.revealed = []
        self.matched = []
        self.pairs = 8
        self.first_choice = None
        self.second_choice = None
        self.can_click = True
        self.match_timer = 0
        self.match_delay = 1000
        self.card_size = 60
        self.cols = 4
        self.rows = 4
        self.board_offset_x = 0
        self.board_offset_y = 0
        self.match_count = 0
        self.attempts = 0
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.cards = level_data.get('cards', [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8])
            self.revealed = [False] * len(self.cards)
            self.matched = [False] * len(self.cards)
            self.pairs = level_data.get('pairs', 8)
        else:
            self.pairs = 8
            self.cards = []
            for i in range(1, self.pairs + 1):
                self.cards.extend([i, i])
            self.revealed = [False] * len(self.cards)
            self.matched = [False] * len(self.cards)
        
        total_cards = len(self.cards)
        self.cols = 4
        self.rows = (total_cards + self.cols - 1) // self.cols
        
        self.board_offset_x = (SCREEN_WIDTH - self.cols * self.card_size) // 2
        self.board_offset_y = (SCREEN_HEIGHT - self.rows * self.card_size) // 2
        
        self.first_choice = None
        self.second_choice = None
        self.can_click = True
        self.match_timer = 0
        self.match_count = 0
        self.attempts = 0
    
    def _handle_game_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.can_click:
            mouse_pos = pygame.mouse.get_pos()
            col = (mouse_pos[0] - self.board_offset_x) // self.card_size
            row = (mouse_pos[1] - self.board_offset_y) // self.card_size
            
            if 0 <= row < self.rows and 0 <= col < self.cols:
                idx = row * self.cols + col
                
                if idx < len(self.cards) and not self.matched[idx] and not self.revealed[idx]:
                    self._flip_card(idx)
    
    def _flip_card(self, idx):
        self.revealed[idx] = True
        
        if self.first_choice is None:
            self.first_choice = idx
        else:
            self.second_choice = idx
            self.attempts += 1
            self.score += 5
            
            if self.cards[self.first_choice] == self.cards[self.second_choice]:
                self.matched[self.first_choice] = True
                self.matched[self.second_choice] = True
                self.match_count += 1
                self.score += 50
                self.first_choice = None
                self.second_choice = None
            else:
                self.can_click = False
                self.match_timer = pygame.time.get_ticks()
    
    def update(self, dt):
        if not self.can_click and self.second_choice is not None:
            current_time = pygame.time.get_ticks()
            if current_time - self.match_timer >= self.match_delay:
                self.revealed[self.first_choice] = False
                self.revealed[self.second_choice] = False
                self.first_choice = None
                self.second_choice = None
                self.can_click = True
        
        super().update(dt)
    
    def _check_win(self) -> bool:
        return all(self.matched)
    
    def _render_board(self):
        for row in range(self.rows):
            for col in range(self.cols):
                idx = row * self.cols + col
                
                if idx >= len(self.cards):
                    continue
                
                x = self.board_offset_x + col * self.card_size
                y = self.board_offset_y + row * self.card_size
                
                if self.matched[idx]:
                    pygame.draw.rect(self.screen, GREEN, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                elif self.revealed[idx]:
                    card_value = self.cards[idx]
                    color_idx = (card_value - 1) % len(self.COLORS)
                    color = self.COLORS[color_idx]
                    pygame.draw.rect(self.screen, color, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                    
                    text = resource_manager.render_text(str(card_value), 28, WHITE)
                    if text:
                        text_rect = text.get_rect(center=(x + self.card_size // 2, y + self.card_size // 2))
                        self.screen.blit(text, text_rect)
                else:
                    pygame.draw.rect(self.screen, GRAY, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), 2, border_radius=8)
        
        attempts_text = resource_manager.render_text(f"尝试次数: {self.attempts}", 24, DARK_GRAY)
        if attempts_text:
            self.screen.blit(attempts_text, (self.board_offset_x, self.board_offset_y - 40))
        
        matched_text = resource_manager.render_text(f"已配对: {self.match_count}/{self.pairs}", 24, DARK_GRAY)
        if matched_text:
            self.screen.blit(matched_text, (self.board_offset_x, self.board_offset_y - 70))
