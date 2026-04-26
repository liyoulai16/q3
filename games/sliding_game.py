import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE)
from resource_manager import resource_manager
from game_engine import game_engine

class SlidingGame(GameBase):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.tiles = []
        self.size = 4
        self.empty_pos = 0
        self.cell_size = 80
        self.board_offset_x = 0
        self.board_offset_y = 0
        self.move_count = 0
    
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
    
    def _handle_game_event(self, event):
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
            self.tiles[self.empty_pos], self.tiles[clicked_pos] = self.tiles[clicked_pos], self.tiles[self.empty_pos]
            self.empty_pos = clicked_pos
            self.move_count += 1
            self.score += 10
    
    def _check_win(self) -> bool:
        for i in range(len(self.tiles) - 1):
            if self.tiles[i] != i + 1:
                return False
        return self.tiles[-1] == 0
    
    def _render_board(self):
        for row in range(self.size):
            for col in range(self.size):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                pos = row * self.size + col
                tile = self.tiles[pos]
                
                if tile == 0:
                    pygame.draw.rect(self.screen, LIGHT_GRAY, (x, y, self.cell_size, self.cell_size))
                else:
                    is_correct = (tile == pos + 1)
                    color = BLUE if is_correct else GRAY
                    
                    pygame.draw.rect(self.screen, color, (x + 2, y + 2, self.cell_size - 4, self.cell_size - 4), border_radius=8)
                    pygame.draw.rect(self.screen, DARK_GRAY, (x + 2, y + 2, self.cell_size - 4, self.cell_size - 4), 2, border_radius=8)
                    
                    text = resource_manager.render_text(str(tile), 36, WHITE)
                    if text:
                        text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                        self.screen.blit(text, text_rect)
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x, y, self.cell_size, self.cell_size), 1)
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         self.size * self.cell_size, self.size * self.cell_size), 3)
        
        move_text = resource_manager.render_text(f"移动次数: {self.move_count}", 24, DARK_GRAY)
        if move_text:
            self.screen.blit(move_text, (self.board_offset_x, self.board_offset_y - 40))
