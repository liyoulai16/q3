import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, ACCENT_COLOR)
from resource_manager import resource_manager
from game_engine import game_engine

class SlidingGame(GameBase):
    ANIMATION_DURATION = 150
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.tiles = []
        self.size = 4
        self.empty_pos = 0
        self.cell_size = 80
        self.board_offset_x = 0
        self.board_offset_y = 0
        self.move_count = 0
        
        self.animating = False
        self.animation_start_time = 0
        self.animation_tile = None
        self.animation_start_pos = (0, 0)
        self.animation_end_pos = (0, 0)
        self.pending_move = None
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.tiles = level_data.get('tiles', list(range(1, 16)) + [0])
            self.size = level_data.get('size', 4)
            self.empty_pos = level_data.get('empty_pos', self.size * self.size - 1)
        else:
            self.size = 4
            self.tiles = list(range(1, self.size * self.size)) + [0]
            self.empty_pos = self.size * self.size - 1
        
        self.board_offset_x = (SCREEN_WIDTH - self.size * self.cell_size) // 2
        self.board_offset_y = (SCREEN_HEIGHT - self.size * self.cell_size) // 2
        self.move_count = 0
        
        self.animating = False
        self.animation_tile = None
        self.pending_move = None
    
    def _handle_game_event(self, event):
        if self.animating:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            col = (mouse_pos[0] - self.board_offset_x) // self.cell_size
            row = (mouse_pos[1] - self.board_offset_y) // self.cell_size
            
            if 0 <= row < self.size and 0 <= col < self.size:
                clicked_pos = row * self.size + col
                self._try_move(clicked_pos)
        
        elif event.type == pygame.KEYDOWN:
            empty_row = self.empty_pos // self.size
            empty_col = self.empty_pos % self.size
            
            if event.key == pygame.K_UP and empty_row < self.size - 1:
                self._try_move(self.empty_pos + self.size)
            elif event.key == pygame.K_DOWN and empty_row > 0:
                self._try_move(self.empty_pos - self.size)
            elif event.key == pygame.K_LEFT and empty_col < self.size - 1:
                self._try_move(self.empty_pos + 1)
            elif event.key == pygame.K_RIGHT and empty_col > 0:
                self._try_move(self.empty_pos - 1)
    
    def _try_move(self, clicked_pos):
        clicked_row = clicked_pos // self.size
        clicked_col = clicked_pos % self.size
        empty_row = self.empty_pos // self.size
        empty_col = self.empty_pos % self.size
        
        is_adjacent = (
            (abs(clicked_row - empty_row) == 1 and clicked_col == empty_col) or
            (abs(clicked_col - empty_col) == 1 and clicked_row == empty_row)
        )
        
        if is_adjacent and self.tiles[clicked_pos] != 0:
            self._start_animation(clicked_pos, self.empty_pos)
            
            self.tiles[self.empty_pos], self.tiles[clicked_pos] = self.tiles[clicked_pos], self.tiles[self.empty_pos]
            self.empty_pos = clicked_pos
            self.move_count += 1
            self.score += 10
    
    def _start_animation(self, from_pos, to_pos):
        from_row = from_pos // self.size
        from_col = from_pos % self.size
        to_row = to_pos // self.size
        to_col = to_pos % self.size
        
        self.animating = True
        self.animation_start_time = pygame.time.get_ticks()
        self.animation_tile = self.tiles[from_pos]
        
        self.animation_start_pos = (
            self.board_offset_x + from_col * self.cell_size,
            self.board_offset_y + from_row * self.cell_size
        )
        self.animation_end_pos = (
            self.board_offset_x + to_col * self.cell_size,
            self.board_offset_y + to_row * self.cell_size
        )
    
    def update(self, dt):
        if self.animating:
            current_time = pygame.time.get_ticks()
            elapsed = current_time - self.animation_start_time
            
            if elapsed >= self.ANIMATION_DURATION:
                self.animating = False
                self.animation_tile = None
        
        super().update(dt)
    
    def _check_win(self) -> bool:
        for i in range(len(self.tiles) - 1):
            if self.tiles[i] != i + 1:
                return False
        return self.tiles[-1] == 0
    
    def _get_hint(self):
        empty_row = self.empty_pos // self.size
        empty_col = self.empty_pos % self.size
        
        adjacent_positions = []
        
        if empty_row > 0:
            adjacent_positions.append((empty_row - 1, empty_col, self.empty_pos - self.size))
        if empty_row < self.size - 1:
            adjacent_positions.append((empty_row + 1, empty_col, self.empty_pos + self.size))
        if empty_col > 0:
            adjacent_positions.append((empty_row, empty_col - 1, self.empty_pos - 1))
        if empty_col < self.size - 1:
            adjacent_positions.append((empty_row, empty_col + 1, self.empty_pos + 1))
        
        best_move = None
        for row, col, pos in adjacent_positions:
            tile = self.tiles[pos]
            if tile == 0:
                continue
            
            target_pos = tile - 1
            if (target_pos // self.size, target_pos % self.size) == (empty_row, empty_col):
                best_move = (row, col, pos, tile)
                break
        
        if best_move:
            return {
                'type': 'sliding_hint',
                'row': best_move[0],
                'col': best_move[1],
                'pos': best_move[2],
                'tile': best_move[3]
            }
        
        for row, col, pos in adjacent_positions:
            tile = self.tiles[pos]
            if tile != 0:
                return {
                    'type': 'sliding_hint',
                    'row': row,
                    'col': col,
                    'pos': pos,
                    'tile': tile
                }
        
        return None
    
    def _render_board(self):
        hint_row = -1
        hint_col = -1
        hint_pos = -1
        
        if self.hint_active and self.hint_data:
            hint_row = self.hint_data.get('row', -1)
            hint_col = self.hint_data.get('col', -1)
            hint_pos = self.hint_data.get('pos', -1)
        
        for row in range(self.size):
            for col in range(self.size):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                pos = row * self.size + col
                tile = self.tiles[pos]
                is_hint = row == hint_row and col == hint_col
                
                if tile == 0:
                    pygame.draw.rect(self.screen, LIGHT_GRAY, (x, y, self.cell_size, self.cell_size))
                elif self.animating and tile == self.animation_tile:
                    pass
                else:
                    is_correct = (tile == pos + 1)
                    color = BLUE if is_correct else GRAY
                    
                    self._draw_tile(x, y, tile, color)
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x, y, self.cell_size, self.cell_size), 1)
                
                if is_hint and tile != 0:
                    hint_border = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    pygame.draw.rect(hint_border, (255, 165, 0, 200), 
                                   (2, 2, self.cell_size - 4, self.cell_size - 4), 3, border_radius=8)
                    self.screen.blit(hint_border, (x, y))
        
        if self.animating and self.animation_tile is not None:
            self._draw_animating_tile()
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         self.size * self.cell_size, self.size * self.cell_size), 3)
        
        move_text = resource_manager.render_text(f"移动次数: {self.move_count}", 24, DARK_GRAY)
        if move_text:
            self.screen.blit(move_text, (self.board_offset_x, self.board_offset_y - 40))
    
    def _draw_tile(self, x, y, tile, color):
        pygame.draw.rect(self.screen, color, (x + 2, y + 2, self.cell_size - 4, self.cell_size - 4), border_radius=8)
        pygame.draw.rect(self.screen, DARK_GRAY, (x + 2, y + 2, self.cell_size - 4, self.cell_size - 4), 2, border_radius=8)
        
        highlight_surface = pygame.Surface((self.cell_size - 4, (self.cell_size - 4) // 3), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (255, 255, 255, 40), 
                        (0, 0, self.cell_size - 4, (self.cell_size - 4) // 3), 
                        border_top_left_radius=8, border_top_right_radius=8)
        self.screen.blit(highlight_surface, (x + 2, y + 2))
        
        text = resource_manager.render_text(str(tile), 36, WHITE)
        if text:
            text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
            self.screen.blit(text, text_rect)
    
    def _draw_animating_tile(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.animation_start_time
        progress = min(1.0, elapsed / self.ANIMATION_DURATION)
        
        ease_progress = self._ease_out_quad(progress)
        
        x = self.animation_start_pos[0] + (self.animation_end_pos[0] - self.animation_start_pos[0]) * ease_progress
        y = self.animation_start_pos[1] + (self.animation_end_pos[1] - self.animation_start_pos[1]) * ease_progress
        
        scale = 1.0 + 0.05 * self._pulse(progress)
        scaled_size = int(self.cell_size * scale)
        offset_x = (scaled_size - self.cell_size) // 2
        offset_y = (scaled_size - self.cell_size) // 2
        
        draw_x = x - offset_x
        draw_y = y - offset_y
        
        glow_alpha = int(80 * (1 - progress))
        glow_surface = pygame.Surface((scaled_size + 10, scaled_size + 10), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*ACCENT_COLOR, glow_alpha), 
                        (5, 5, scaled_size, scaled_size), border_radius=10)
        self.screen.blit(glow_surface, (draw_x - 5, draw_y - 5))
        
        is_correct = (self.animation_tile == self.empty_pos + 1)
        color = BLUE if is_correct else GRAY
        
        temp_surface = pygame.Surface((scaled_size, scaled_size), pygame.SRCALPHA)
        
        pygame.draw.rect(temp_surface, color, (2, 2, scaled_size - 4, scaled_size - 4), border_radius=8)
        pygame.draw.rect(temp_surface, DARK_GRAY, (2, 2, scaled_size - 4, scaled_size - 4), 2, border_radius=8)
        
        highlight_surface = pygame.Surface((scaled_size - 4, (scaled_size - 4) // 3), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (255, 255, 255, 40), 
                        (0, 0, scaled_size - 4, (scaled_size - 4) // 3), 
                        border_top_left_radius=8, border_top_right_radius=8)
        temp_surface.blit(highlight_surface, (2, 2))
        
        font_size = int(36 * scale)
        text = resource_manager.render_text(str(self.animation_tile), font_size, WHITE)
        if text:
            text_rect = text.get_rect(center=(scaled_size // 2, scaled_size // 2))
            temp_surface.blit(text, text_rect)
        
        self.screen.blit(temp_surface, (draw_x, draw_y))
    
    def _ease_out_quad(self, t):
        return t * (2 - t)
    
    def _pulse(self, t):
        import math
        return math.sin(t * math.pi)
