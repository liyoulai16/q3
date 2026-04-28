import pygame
import os
import sys
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, GREEN, RED, YELLOW, BRIGHT_RED, PURE_RED)
from resource_manager import resource_manager
from game_engine import game_engine

class ConnectGame(GameBase):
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
        (75, 0, 130),
        (100, 149, 237),
        (255, 215, 0)
    ]
    
    FRUITS = [
        '🍎', '🍊', '🍋', '🍌', '🍉', '🍇',
        '🍓', '🍒', '🍑', '🍍', '🥝', '🥭'
    ]
    
    BREATHE_DURATION = 1500
    RIPPLE_COUNT = 3
    RIPPLE_INTERVAL = 300
    RIPPLE_MAX_RADIUS = 50
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.board = []
        self.rows = 6
        self.cols = 6
        self.selected = None
        self.selected_start_time = 0
        self.ripples = []
        self.removed = set()
        self.cell_size = 60
        self.board_offset_x = 0
        self.board_offset_y = 0
        self.pairs_remaining = 0
        self.hint_path = []
        self.hint_timer = 0
        self.hint_duration = 2000
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.board = level_data.get('board', [[0] * 6 for _ in range(6)])
            self.rows = level_data.get('rows', 6)
            self.cols = level_data.get('cols', 6)
        else:
            self.rows = 6
            self.cols = 6
            self.board = [[0] * self.cols for _ in range(self.rows)]
        
        self.board_offset_x = (SCREEN_WIDTH - self.cols * self.cell_size) // 2
        self.board_offset_y = (SCREEN_HEIGHT - self.rows * self.cell_size) // 2
        
        self.selected = None
        self.removed = set()
        self.hint_path = []
        self.hint_timer = 0
        
        self.pairs_remaining = 0
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] != 0:
                    self.pairs_remaining += 1
        self.pairs_remaining //= 2
    
    def _handle_game_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            col = (mouse_pos[0] - self.board_offset_x) // self.cell_size
            row = (mouse_pos[1] - self.board_offset_y) // self.cell_size
            
            if 0 <= row < self.rows and 0 <= col < self.cols:
                self._click_cell(row, col)
    
    def _click_cell(self, row, col):
        if (row, col) in self.removed:
            return
        
        if self.board[row][col] == 0:
            return
        
        if self.selected is None:
            self.selected = (row, col)
            self.selected_start_time = pygame.time.get_ticks()
            self._start_ripple_effect(row, col)
        else:
            if self.selected == (row, col):
                self.selected = None
                self.ripples = []
                return
            
            path = self._find_path(self.selected[0], self.selected[1], row, col)
            
            if path and self.board[self.selected[0]][self.selected[1]] == self.board[row][col]:
                self.removed.add(self.selected)
                self.removed.add((row, col))
                self.board[self.selected[0]][self.selected[1]] = 0
                self.board[row][col] = 0
                self.pairs_remaining -= 1
                self.score += 100
                
                self.hint_path = path
                self.hint_timer = pygame.time.get_ticks()
            
            self.selected = None
            self.ripples = []
    
    def _start_ripple_effect(self, row, col):
        self.ripples = []
        for i in range(self.RIPPLE_COUNT):
            self.ripples.append({
                'row': row,
                'col': col,
                'start_time': pygame.time.get_ticks() + i * self.RIPPLE_INTERVAL,
                'active': False
            })
    
    def _find_path(self, r1, c1, r2, c2):
        if self._can_connect_direct(r1, c1, r2, c2):
            return [(r1, c1), (r2, c2)]
        
        for r in range(-1, self.rows + 1):
            if (self._is_empty_or_outside(r, c1) and 
                self._can_connect_direct(r1, c1, r, c1) and
                self._can_connect_direct(r, c1, r2, c2)):
                return [(r1, c1), (r, c1), (r2, c2)]
        
        for c in range(-1, self.cols + 1):
            if (self._is_empty_or_outside(r1, c) and 
                self._can_connect_direct(r1, c1, r1, c) and
                self._can_connect_direct(r1, c, r2, c2)):
                return [(r1, c1), (r1, c), (r2, c2)]
        
        for r in range(-1, self.rows + 1):
            for c in range(-1, self.cols + 1):
                if (self._is_empty_or_outside(r, c) and
                    self._can_connect_direct(r1, c1, r, c1) and
                    self._can_connect_direct(r, c1, r, c) and
                    self._can_connect_direct(r, c, r2, c2)):
                    return [(r1, c1), (r, c1), (r, c), (r2, c2)]
                
                if (self._is_empty_or_outside(r, c) and
                    self._can_connect_direct(r1, c1, r1, c) and
                    self._can_connect_direct(r1, c, r, c) and
                    self._can_connect_direct(r, c, r2, c2)):
                    return [(r1, c1), (r1, c), (r, c), (r2, c2)]
        
        return None
    
    def _is_empty_or_outside(self, r, c):
        if r < 0 or r >= self.rows or c < 0 or c >= self.cols:
            return True
        return self.board[r][c] == 0
    
    def _can_connect_direct(self, r1, c1, r2, c2):
        if r1 == r2:
            min_c, max_c = min(c1, c2), max(c1, c2)
            for c in range(min_c + 1, max_c):
                if not self._is_empty_or_outside(r1, c):
                    return False
            return True
        
        if c1 == c2:
            min_r, max_r = min(r1, r2), max(r1, r2)
            for r in range(min_r + 1, max_r):
                if not self._is_empty_or_outside(r, c1):
                    return False
            return True
        
        return False
    
    def update(self, dt):
        if self.hint_path and pygame.time.get_ticks() - self.hint_timer >= self.hint_duration:
            self.hint_path = []
        
        current_time = pygame.time.get_ticks()
        for ripple in self.ripples:
            if not ripple['active'] and current_time >= ripple['start_time']:
                ripple['active'] = True
        
        super().update(dt)
    
    def _check_win(self) -> bool:
        return self.pairs_remaining == 0
    
    def _get_hint(self):
        available_cells = []
        
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] != 0:
                    available_cells.append((row, col, self.board[row][col]))
        
        if len(available_cells) < 2:
            return None
        
        for i in range(len(available_cells)):
            r1, c1, val1 = available_cells[i]
            for j in range(i + 1, len(available_cells)):
                r2, c2, val2 = available_cells[j]
                
                if val1 == val2:
                    path = self._find_path(r1, c1, r2, c2)
                    if path:
                        return {
                            'type': 'connect_hint',
                            'positions': [(r1, c1), (r2, c2)],
                            'values': [val1, val2],
                            'path': path
                        }
        
        return None
    
    def _render_board(self):
        current_time = pygame.time.get_ticks()
        
        hint_positions = []
        hint_path = []
        
        if self.hint_active and self.hint_data:
            hint_positions = self.hint_data.get('positions', [])
            hint_path = self.hint_data.get('path', [])
        
        for row in range(self.rows):
            for col in range(self.cols):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                value = self.board[row][col]
                is_hint = (row, col) in hint_positions
                
                if value == 0:
                    pygame.draw.rect(self.screen, LIGHT_GRAY, (x, y, self.cell_size, self.cell_size))
                else:
                    is_selected = self.selected == (row, col)
                    color_idx = (value - 1) % len(self.COLORS)
                    color = self.COLORS[color_idx]
                    
                    if is_hint:
                        hint_color = (255, 255, 150)
                        pygame.draw.rect(self.screen, hint_color, (x, y, self.cell_size, self.cell_size))
                    
                    pygame.draw.rect(self.screen, color, (x + 4, y + 4, self.cell_size - 8, self.cell_size - 8), border_radius=8)
                    
                    fruit_idx = (value - 1) % len(self.FRUITS)
                    fruit_symbol = self.FRUITS[fruit_idx]
                    
                    text = resource_manager.render_text(fruit_symbol, 32, WHITE)
                    if text:
                        text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                        self.screen.blit(text, text_rect)
                    
                    if is_selected:
                        self._draw_selected_effect(x, y, current_time)
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x, y, self.cell_size, self.cell_size), 1)
                
                if is_hint and value != 0:
                    hint_border = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    pygame.draw.rect(hint_border, (255, 165, 0, 200), 
                                   (0, 0, self.cell_size, self.cell_size), 3, border_radius=8)
                    self.screen.blit(hint_border, (x, y))
        
        if self.selected:
            self._draw_ripple_effect(current_time)
        
        display_path = self.hint_path if self.hint_path else hint_path
        if display_path and len(display_path) >= 2:
            points = []
            for r, c in display_path:
                x = self.board_offset_x + c * self.cell_size + self.cell_size // 2
                y = self.board_offset_y + r * self.cell_size + self.cell_size // 2
                points.append((x, y))
            
            if len(points) >= 2:
                path_color = GREEN if self.hint_path else (255, 165, 0)
                pygame.draw.lines(self.screen, path_color, False, points, 4)
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         self.cols * self.cell_size, self.rows * self.cell_size), 3)
        
        remaining_text = resource_manager.render_text(f"剩余配对: {self.pairs_remaining}", 24, DARK_GRAY)
        if remaining_text:
            self.screen.blit(remaining_text, (self.board_offset_x, self.board_offset_y - 40))
    
    def _draw_selected_effect(self, x, y, current_time):
        elapsed = current_time - self.selected_start_time
        breathe_phase = (elapsed % self.BREATHE_DURATION) / self.BREATHE_DURATION
        breathe_alpha = abs(math.sin(breathe_phase * math.pi))
        
        border_width_min = 3
        border_width_max = 7
        border_width = int(border_width_min + (border_width_max - border_width_min) * breathe_alpha)
        
        alpha_min = 100
        alpha_max = 255
        alpha = int(alpha_min + (alpha_max - alpha_min) * breathe_alpha)
        
        border_surface = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        pygame.draw.rect(border_surface, (*BRIGHT_RED, alpha), (0, 0, self.cell_size, self.cell_size), border_width, border_radius=8)
        self.screen.blit(border_surface, (x, y))
        
        inner_border_surface = pygame.Surface((self.cell_size - 8, self.cell_size - 8), pygame.SRCALPHA)
        inner_alpha = int(alpha * 0.6)
        pygame.draw.rect(inner_border_surface, (*PURE_RED, inner_alpha), (0, 0, self.cell_size - 8, self.cell_size - 8), border_width // 2 + 1, border_radius=6)
        self.screen.blit(inner_border_surface, (x + 4, y + 4))
    
    def _draw_ripple_effect(self, current_time):
        if not self.selected:
            return
        
        row, col = self.selected
        center_x = self.board_offset_x + col * self.cell_size + self.cell_size // 2
        center_y = self.board_offset_y + row * self.cell_size + self.cell_size // 2
        
        for ripple in self.ripples:
            if not ripple['active']:
                continue
            
            elapsed = current_time - ripple['start_time']
            progress = elapsed / (self.RIPPLE_INTERVAL * self.RIPPLE_COUNT * 1.5)
            
            if progress > 1.0:
                continue
            
            radius = int(self.cell_size // 2 + progress * self.RIPPLE_MAX_RADIUS)
            alpha = int(200 * (1 - progress))
            
            ripple_surface = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ripple_surface, (*BRIGHT_RED, alpha), (radius + 2, radius + 2), radius, 3)
            self.screen.blit(ripple_surface, (center_x - radius - 2, center_y - radius - 2))
