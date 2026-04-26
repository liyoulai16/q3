import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, RED, GAME_TYPES)
from resource_manager import resource_manager
from game_engine import game_engine

class SudokuGame(GameBase):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.board = []
        self.initial = []
        self.solution = []
        self.cell_size = 50
        self.board_offset_x = (SCREEN_WIDTH - 9 * 50) // 2
        self.board_offset_y = (SCREEN_HEIGHT - 9 * 50) // 2
        self.selected_row = -1
        self.selected_col = -1
        self.error_cells = set()
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.board = level_data.get('board', [[0] * 9 for _ in range(9)])
            self.initial = level_data.get('initial', [[0] * 9 for _ in range(9)])
            self.solution = level_data.get('solution', [[0] * 9 for _ in range(9)])
        else:
            self.board = [[0] * 9 for _ in range(9)]
            self.initial = [[0] * 9 for _ in range(9)]
            self.solution = [[0] * 9 for _ in range(9)]
        
        self.selected_row = -1
        self.selected_col = -1
        self.error_cells.clear()
    
    def _handle_game_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            col = (mouse_pos[0] - self.board_offset_x) // self.cell_size
            row = (mouse_pos[1] - self.board_offset_y) // self.cell_size
            
            if 0 <= row < 9 and 0 <= col < 9:
                self.selected_row = row
                self.selected_col = col
        
        elif event.type == pygame.KEYDOWN:
            if self.selected_row >= 0 and self.selected_col >= 0:
                if self.initial[self.selected_row][self.selected_col] == 0:
                    if pygame.K_1 <= event.key <= pygame.K_9:
                        num = event.key - pygame.K_0
                        self.board[self.selected_row][self.selected_col] = num
                        self._validate_cell(self.selected_row, self.selected_col)
                    elif event.key == pygame.K_0 or event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                        self.board[self.selected_row][self.selected_col] = 0
                        self.error_cells.discard((self.selected_row, self.selected_col))
    
    def _validate_cell(self, row, col):
        num = self.board[row][col]
        if num == 0:
            self.error_cells.discard((row, col))
            return
        
        has_error = False
        
        for c in range(9):
            if c != col and self.board[row][c] == num:
                has_error = True
                break
        
        if not has_error:
            for r in range(9):
                if r != row and self.board[r][col] == num:
                    has_error = True
                    break
        
        if not has_error:
            box_row = (row // 3) * 3
            box_col = (col // 3) * 3
            for r in range(box_row, box_row + 3):
                for c in range(box_col, box_col + 3):
                    if r != row or c != col:
                        if self.board[r][c] == num:
                            has_error = True
                            break
                if has_error:
                    break
        
        if has_error:
            self.error_cells.add((row, col))
        else:
            self.error_cells.discard((row, col))
    
    def _check_win(self) -> bool:
        for row in range(9):
            for col in range(9):
                if self.board[row][col] != self.solution[row][col]:
                    return False
        return True
    
    def _render_board(self):
        for row in range(9):
            for col in range(9):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                
                is_selected = row == self.selected_row and col == self.selected_col
                is_same_row = row == self.selected_row or col == self.selected_col
                is_same_box = (row // 3 == self.selected_row // 3 and 
                              col // 3 == self.selected_col // 3) if self.selected_row >= 0 else False
                is_error = (row, col) in self.error_cells
                
                if is_error:
                    fill_color = (255, 200, 200)
                elif is_selected:
                    fill_color = (200, 230, 255)
                elif is_same_row or is_same_box:
                    fill_color = (240, 248, 255)
                else:
                    fill_color = WHITE
                
                pygame.draw.rect(self.screen, fill_color, (x, y, self.cell_size, self.cell_size))
                
                line_width = 1
                if (row + 1) % 3 == 0:
                    line_width = 3
                if (col + 1) % 3 == 0:
                    pygame.draw.line(self.screen, DARK_GRAY, 
                                   (x + self.cell_size, y), 
                                   (x + self.cell_size, y + self.cell_size), 3)
                
                pygame.draw.rect(self.screen, DARK_GRAY, 
                               (x, y, self.cell_size, self.cell_size), line_width)
                
                num = self.board[row][col]
                if num != 0:
                    is_initial = self.initial[row][col] != 0
                    color = BLACK if is_initial else BLUE
                    
                    text = resource_manager.render_text(str(num), 32, color)
                    if text:
                        text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                        self.screen.blit(text, text_rect)
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         9 * self.cell_size, 9 * self.cell_size), 4)
