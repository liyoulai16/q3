import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, BLUE, 
                    LIGHT_GRAY, DARK_GRAY, GAME_TYPES, DIFFICULTY_LEVELS,
                    BG_TOP_COLOR, BG_BOTTOM_COLOR)
from ui_components import Button, Label, Dropdown, TextBox
from resource_manager import resource_manager
from game_engine import game_engine
from level_manager import level_manager

class LevelEditor(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self.selected_game = None
        self.board = []
        self.cell_size = 50
        self.board_offset_x = 0
        self.board_offset_y = 0
        self._init_ui()
    
    def _init_ui(self):
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=30, width=600, height=50,
            text="关卡编辑器", font_size=32
        )
        self.ui_elements.append(title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        game_label = Label(
            x=50, y=80, width=80, height=40,
            text="游戏类型:", font_size=20, center=False
        )
        self.ui_elements.append(game_label)
        
        self.game_dropdown = Dropdown(
            x=150, y=80, width=150, height=40,
            options=list(GAME_TYPES.values()),
            font_size=20
        )
        self.ui_elements.append(self.game_dropdown)
        
        diff_label = Label(
            x=320, y=80, width=50, height=40,
            text="难度:", font_size=20, center=False
        )
        self.ui_elements.append(diff_label)
        
        self.diff_dropdown = Dropdown(
            x=390, y=80, width=120, height=40,
            options=list(DIFFICULTY_LEVELS.values()),
            font_size=20
        )
        self.ui_elements.append(self.diff_dropdown)
        
        name_label = Label(
            x=50, y=130, width=50, height=40,
            text="名称:", font_size=20, center=False
        )
        self.ui_elements.append(name_label)
        
        self.name_textbox = TextBox(
            x=120, y=130, width=200, height=40,
            placeholder="输入关卡名称"
        )
        self.ui_elements.append(self.name_textbox)
        
        clear_button = Button(
            x=550, y=80, width=100, height=40,
            text="清空", on_click=self._on_clear_click
        )
        self.ui_elements.append(clear_button)
        
        save_button = Button(
            x=670, y=80, width=100, height=40,
            text="保存", on_click=self._on_save_click
        )
        self.ui_elements.append(save_button)
        
        self.status_label = Label(
            x=50, y=170, width=500, height=30,
            text="选择游戏类型后点击编辑", font_size=18, center=False
        )
        self.ui_elements.append(self.status_label)
        
        edit_button = Button(
            x=350, y=125, width=100, height=50,
            text="创建", on_click=self._on_create_click,
            font_size=22
        )
        self.ui_elements.append(edit_button)
    
    def _on_back_click(self):
        self.game_engine.change_state('menu')
    
    def _on_create_click(self):
        game_keys = list(GAME_TYPES.keys())
        game_idx = self.game_dropdown.selected_index
        
        if 0 <= game_idx < len(game_keys):
            self.selected_game = game_keys[game_idx]
            self._init_board()
            self.status_label.text = f"正在编辑: {GAME_TYPES[self.selected_game]} 关卡"
    
    def _init_board(self):
        if self.selected_game == 'sudoku':
            self.board = [[0] * 9 for _ in range(9)]
            self.cell_size = 50
        elif self.selected_game == 'sliding':
            self.board = list(range(1, 16)) + [0]
            self.cell_size = 70
        elif self.selected_game == 'memory':
            self.board = []
            for i in range(1, 9):
                self.board.extend([i, i])
            import random
            random.shuffle(self.board)
            self.cell_size = 60
        elif self.selected_game == 'connect':
            self.board = []
            for i in range(1, 9):
                self.board.extend([i, i])
            self.board.extend([0] * 4)
            import random
            random.shuffle(self.board)
            self.board = [self.board[i * 5:(i + 1) * 5] for i in range(4)]
            self.cell_size = 60
        
        self.board_offset_x = (SCREEN_WIDTH - 9 * self.cell_size) // 2 if self.selected_game == 'sudoku' else \
                              (SCREEN_WIDTH - 4 * self.cell_size) // 2
        self.board_offset_y = 220
    
    def _on_clear_click(self):
        if self.selected_game:
            self._init_board()
            self.status_label.text = "已清空关卡"
    
    def _on_save_click(self):
        if not self.selected_game:
            self.status_label.text = "请先选择游戏类型并创建关卡"
            return
        
        name = self.name_textbox.get_text()
        if not name:
            name = f"自定义{GAME_TYPES[self.selected_game]}关卡"
        
        diff_keys = list(DIFFICULTY_LEVELS.keys())
        diff_idx = self.diff_dropdown.selected_index
        difficulty = diff_keys[diff_idx] if 0 <= diff_idx < len(diff_keys) else 'medium'
        
        try:
            if self.selected_game == 'sudoku':
                data = {
                    'board': [row[:] for row in self.board],
                    'solution': [row[:] for row in self.board],
                    'initial': [row[:] for row in self.board]
                }
            elif self.selected_game == 'sliding':
                empty_pos = self.board.index(0) if 0 in self.board else len(self.board) - 1
                data = {
                    'tiles': self.board[:],
                    'initial': list(range(1, len(self.board))) + [0],
                    'size': 4,
                    'empty_pos': empty_pos
                }
            elif self.selected_game == 'memory':
                data = {
                    'cards': self.board[:],
                    'revealed': [False] * len(self.board),
                    'matched': [False] * len(self.board),
                    'pairs': len(self.board) // 2
                }
            elif self.selected_game == 'connect':
                data = {
                    'board': [row[:] for row in self.board],
                    'rows': len(self.board),
                    'cols': len(self.board[0]) if self.board else 0
                }
            
            level_manager.create_custom_level(
                self.selected_game, name, data, difficulty,
                game_engine.current_player_id
            )
            
            self.status_label.text = f"关卡已保存: {name}"
        except Exception as e:
            self.status_label.text = f"保存失败: {str(e)}"
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
        
        if self.selected_game and event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_board_click(event.pos)
        
        if self.selected_game and event.type == pygame.KEYDOWN:
            self._handle_key_input(event)
    
    def _handle_board_click(self, pos):
        if self.selected_game == 'sudoku':
            col = (pos[0] - self.board_offset_x) // self.cell_size
            row = (pos[1] - self.board_offset_y) // self.cell_size
            if 0 <= row < 9 and 0 <= col < 9:
                self.selected_row = row
                self.selected_col = col
        elif self.selected_game == 'sliding':
            idx = (pos[0] - self.board_offset_x) // self.cell_size
            if 0 <= idx < 4:
                row = (pos[1] - self.board_offset_y) // self.cell_size
                if 0 <= row < 4:
                    idx = row * 4 + idx
                    if 0 <= idx < len(self.board):
                        self.selected_idx = idx
    
    def _handle_key_input(self, event):
        if self.selected_game == 'sudoku':
            if hasattr(self, 'selected_row') and hasattr(self, 'selected_col'):
                if 0 <= self.selected_row < 9 and 0 <= self.selected_col < 9:
                    if pygame.K_1 <= event.key <= pygame.K_9:
                        num = event.key - pygame.K_0
                        self.board[self.selected_row][self.selected_col] = num
                    elif event.key == pygame.K_0 or event.key == pygame.K_DELETE:
                        self.board[self.selected_row][self.selected_col] = 0
    
    def update(self, dt):
        for element in self.ui_elements:
            element.update(dt)
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        if self.selected_game:
            self._render_board()
    
    def _render_board(self):
        if self.selected_game == 'sudoku':
            for row in range(9):
                for col in range(9):
                    x = self.board_offset_x + col * self.cell_size
                    y = self.board_offset_y + row * self.cell_size
                    value = self.board[row][col]
                    
                    is_selected = hasattr(self, 'selected_row') and hasattr(self, 'selected_col') and \
                                   self.selected_row == row and self.selected_col == col
                    
                    if is_selected:
                        pygame.draw.rect(self.screen, (200, 230, 255), (x, y, self.cell_size, self.cell_size))
                    else:
                        pygame.draw.rect(self.screen, WHITE, (x, y, self.cell_size, self.cell_size))
                    
                    line_width = 1
                    if (row + 1) % 3 == 0:
                        line_width = 3
                    if (col + 1) % 3 == 0:
                        pygame.draw.line(self.screen, DARK_GRAY, 
                                       (x + self.cell_size, y), 
                                       (x + self.cell_size, y + self.cell_size), 3)
                    
                    pygame.draw.rect(self.screen, DARK_GRAY, 
                                   (x, y, self.cell_size, self.cell_size), line_width)
                    
                    if value != 0:
                        text = resource_manager.render_text(str(value), 28, BLACK)
                        if text:
                            text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                            self.screen.blit(text, text_rect)
            
            pygame.draw.rect(self.screen, DARK_GRAY, 
                            (self.board_offset_x, self.board_offset_y, 
                             9 * self.cell_size, 9 * self.cell_size), 4)
            
            hint_text = resource_manager.render_text(
                "点击格子后按数字键1-9输入，按0或Delete清空", 18, GRAY
            )
            if hint_text:
                self.screen.blit(hint_text, (self.board_offset_x, self.board_offset_y + 9 * self.cell_size + 10))
    
    def on_enter(self, previous_state: GameState = None):
        pass
    
    def on_exit(self):
        pass
