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
    
    POKER_SUITS = [
        {'name': 'spade', 'color': BLACK},
        {'name': 'heart', 'color': (200, 0, 0)},
        {'name': 'diamond', 'color': (200, 0, 0)},
        {'name': 'club', 'color': BLACK}
    ]
    
    POKER_VALUES = ['A', '2', '3', '4', '5', '6']
    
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
    
    def _get_hint(self):
        card_pairs = {}
        
        for idx in range(len(self.cards)):
            if not self.matched[idx]:
                card_value = self.cards[idx]
                if card_value not in card_pairs:
                    card_pairs[card_value] = []
                card_pairs[card_value].append(idx)
        
        for value, indices in card_pairs.items():
            if len(indices) >= 2:
                idx1, idx2 = indices[0], indices[1]
                row1 = idx1 // self.cols
                col1 = idx1 % self.cols
                row2 = idx2 // self.cols
                col2 = idx2 % self.cols
                
                return {
                    'type': 'memory_hint',
                    'indices': [idx1, idx2],
                    'positions': [(row1, col1), (row2, col2)],
                    'value': value
                }
        
        return None
    
    def _render_board(self):
        hint_indices = []
        
        if self.hint_active and self.hint_data:
            hint_indices = self.hint_data.get('indices', [])
        
        for row in range(self.rows):
            for col in range(self.cols):
                idx = row * self.cols + col
                
                if idx >= len(self.cards):
                    continue
                
                x = self.board_offset_x + col * self.card_size
                y = self.board_offset_y + row * self.card_size
                is_hint = idx in hint_indices
                
                if self.matched[idx]:
                    pygame.draw.rect(self.screen, GREEN, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                elif self.revealed[idx]:
                    card_value = self.cards[idx]
                    self._draw_poker_card(x, y, card_value, self.card_size)
                else:
                    if is_hint:
                        hint_color = (255, 255, 150)
                        pygame.draw.rect(self.screen, hint_color, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                    else:
                        pygame.draw.rect(self.screen, GRAY, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), border_radius=8)
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x + 2, y + 2, self.card_size - 4, self.card_size - 4), 2, border_radius=8)
                
                if is_hint and not self.matched[idx] and not self.revealed[idx]:
                    hint_border = pygame.Surface((self.card_size, self.card_size), pygame.SRCALPHA)
                    pygame.draw.rect(hint_border, (255, 165, 0, 200), 
                                   (2, 2, self.card_size - 4, self.card_size - 4), 3, border_radius=8)
                    self.screen.blit(hint_border, (x, y))
        
        attempts_text = resource_manager.render_text(f"尝试次数: {self.attempts}", 24, DARK_GRAY)
        if attempts_text:
            self.screen.blit(attempts_text, (self.board_offset_x, self.board_offset_y - 40))
        
        matched_text = resource_manager.render_text(f"已配对: {self.match_count}/{self.pairs}", 24, DARK_GRAY)
        if matched_text:
            self.screen.blit(matched_text, (self.board_offset_x, self.board_offset_y - 70))
    
    def _draw_poker_card(self, x, y, card_value, size):
        padding = 2
        card_x = x + padding
        card_y = y + padding
        card_w = size - padding * 2
        card_h = size - padding * 2
        
        color_idx = (card_value - 1) % len(self.COLORS)
        bg_color = self.COLORS[color_idx]
        
        pygame.draw.rect(self.screen, WHITE, (card_x, card_y, card_w, card_h), border_radius=8)
        pygame.draw.rect(self.screen, bg_color, (card_x + 2, card_y + 2, card_w - 4, card_h - 4), border_radius=6)
        pygame.draw.rect(self.screen, DARK_GRAY, (card_x, card_y, card_w, card_h), 2, border_radius=8)
        
        total_pokers = len(self.POKER_SUITS) * len(self.POKER_VALUES)
        poker_idx = (card_value - 1) % total_pokers
        suit_idx = poker_idx // len(self.POKER_VALUES)
        value_idx = poker_idx % len(self.POKER_VALUES)
        
        suit = self.POKER_SUITS[suit_idx]
        value = self.POKER_VALUES[value_idx]
        suit_color = suit['color']
        suit_name = suit['name']
        
        cx = card_x + card_w // 2
        cy = card_y + card_h // 2
        suit_radius = card_w // 5
        value_font_size = card_w // 5
        
        self._draw_suit_symbol(cx, cy, suit_name, suit_color, suit_radius)
        
        top_left_x = card_x + 6
        top_left_y = card_y + 6
        value_text = resource_manager.render_text(value, value_font_size, suit_color)
        if value_text:
            self.screen.blit(value_text, (top_left_x, top_left_y))
            small_suit_radius = suit_radius // 2
            small_suit_y = top_left_y + value_font_size + 2
            self._draw_suit_symbol(top_left_x + small_suit_radius, small_suit_y + small_suit_radius, suit_name, suit_color, small_suit_radius)
        
        bottom_right_x = card_x + card_w - 6
        bottom_right_y = card_y + card_h - 6
        if value_text:
            value_w = value_text.get_width()
            value_h = value_text.get_height()
            self.screen.blit(value_text, (bottom_right_x - value_w, bottom_right_y - value_h))
            small_suit_radius = suit_radius // 2
            small_suit_y = bottom_right_y - value_h - small_suit_radius * 2 - 2
            self._draw_suit_symbol(bottom_right_x - small_suit_radius, small_suit_y + small_suit_radius, suit_name, suit_color, small_suit_radius)
    
    def _draw_suit_symbol(self, cx, cy, suit_name, color, radius):
        if suit_name == 'spade':
            points = [
                (cx, cy - radius),
                (cx + radius, cy),
                (cx + radius // 2, cy + radius // 2),
                (cx, cy + radius),
                (cx - radius // 2, cy + radius // 2),
                (cx - radius, cy)
            ]
            pygame.draw.polygon(self.screen, color, points)
            pygame.draw.rect(self.screen, color, (cx - radius // 4, cy + radius // 3, radius // 2, radius // 2))
        
        elif suit_name == 'heart':
            left_x = cx - radius // 2
            right_x = cx + radius // 2
            top_y = cy - radius // 2
            bottom_y = cy + radius
            
            pygame.draw.circle(self.screen, color, (left_x, top_y), radius // 2)
            pygame.draw.circle(self.screen, color, (right_x, top_y), radius // 2)
            
            points = [
                (cx - radius, top_y),
                (cx, bottom_y),
                (cx + radius, top_y)
            ]
            pygame.draw.polygon(self.screen, color, points)
        
        elif suit_name == 'diamond':
            points = [
                (cx, cy - radius),
                (cx + radius, cy),
                (cx, cy + radius),
                (cx - radius, cy)
            ]
            pygame.draw.polygon(self.screen, color, points)
        
        elif suit_name == 'club':
            pygame.draw.circle(self.screen, color, (cx, cy - radius // 3), radius // 2)
            pygame.draw.circle(self.screen, color, (cx - radius // 2, cy + radius // 4), radius // 2)
            pygame.draw.circle(self.screen, color, (cx + radius // 2, cy + radius // 4), radius // 2)
            pygame.draw.rect(self.screen, color, (cx - radius // 6, cy, radius // 3, radius // 2))
