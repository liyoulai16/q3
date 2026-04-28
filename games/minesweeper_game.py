import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARKER_GRAY, DARK_GRAY, BLUE, RED, GREEN, ACCENT_COLOR, BRIGHT_RED, PURE_RED,
                    BG_TOP_COLOR, BG_BOTTOM_COLOR)
from resource_manager import resource_manager
from game_engine import game_engine
from ui_components import Button, Label, TextBox

class MinesweeperGame(GameBase):
    CUSTOM_MIN_ROWS = 5
    CUSTOM_MAX_ROWS = 30
    CUSTOM_MIN_COLS = 5
    CUSTOM_MAX_COLS = 50
    CUSTOM_MIN_MINES = 1
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.board = []
        self.revealed = []
        self.flagged = []
        self.rows = 0
        self.cols = 0
        self.mine_count = 0
        self.flag_count = 0
        self.cell_size = 30
        self.board_offset_x = 0
        self.board_offset_y = 0
        self.game_lost = False
        self.first_click = True
        self.is_custom_mode = False
        self.custom_ui_initialized = False
        self.custom_rows_input = None
        self.custom_cols_input = None
        self.custom_mines_input = None
        self.custom_start_button = None
        self.custom_cancel_button = None
        self.custom_error_label = None
        self.custom_rows_label = None
        self.custom_cols_label = None
        self.custom_mines_label = None
    
    def _load_level_data(self):
        if game_engine.custom_config and game_engine.custom_config.get('is_custom', False):
            self.is_custom_mode = True
            self.game_lost = False
            self.first_click = True
            self._init_custom_ui()
            self._hide_game_controls()
            return
        
        self.is_custom_mode = False
        self._show_game_controls()
        
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.board = level_data.get('board', [])
            self.revealed = level_data.get('revealed', [])
            self.flagged = level_data.get('flagged', [])
            self.rows = level_data.get('rows', 9)
            self.cols = level_data.get('cols', 9)
            self.mine_count = level_data.get('mine_count', 10)
            self.flag_count = level_data.get('flag_count', 0)
        else:
            self.board = [[0] * 9 for _ in range(9)]
            self.revealed = [[False] * 9 for _ in range(9)]
            self.flagged = [[False] * 9 for _ in range(9)]
            self.rows = 9
            self.cols = 9
            self.mine_count = 10
            self.flag_count = 0
        
        self._calculate_cell_size()
        self.game_lost = False
        self.first_click = True
    
    def _init_custom_ui(self):
        if self.custom_ui_initialized:
            return
        
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        
        input_width = 80
        input_height = 40
        label_width = 120
        button_width = 100
        button_height = 50
        
        row_y = center_y - 80
        col_y = center_y - 20
        mines_y = center_y + 40
        
        self.custom_rows_label = Label(
            x=center_x - label_width - 10, y=row_y, width=label_width, height=input_height,
            text="行数:", font_size=24, center=False
        )
        self.ui_elements.append(self.custom_rows_label)
        
        self.custom_rows_input = TextBox(
            x=center_x, y=row_y, width=input_width, height=input_height,
            placeholder="10", font_size=24
        )
        self.custom_rows_input.set_text("10")
        self.ui_elements.append(self.custom_rows_input)
        
        self.custom_cols_label = Label(
            x=center_x - label_width - 10, y=col_y, width=label_width, height=input_height,
            text="列数:", font_size=24, center=False
        )
        self.ui_elements.append(self.custom_cols_label)
        
        self.custom_cols_input = TextBox(
            x=center_x, y=col_y, width=input_width, height=input_height,
            placeholder="10", font_size=24
        )
        self.custom_cols_input.set_text("10")
        self.ui_elements.append(self.custom_cols_input)
        
        self.custom_mines_label = Label(
            x=center_x - label_width - 10, y=mines_y, width=label_width, height=input_height,
            text="地雷数:", font_size=24, center=False
        )
        self.ui_elements.append(self.custom_mines_label)
        
        self.custom_mines_input = TextBox(
            x=center_x, y=mines_y, width=input_width, height=input_height,
            placeholder="15", font_size=24
        )
        self.custom_mines_input.set_text("15")
        self.ui_elements.append(self.custom_mines_input)
        
        self.custom_start_button = Button(
            x=center_x - button_width - 30, y=center_y + 100, width=button_width, height=button_height,
            text="开始游戏", on_click=self._on_custom_start_click,
            color=GREEN, hover_color=(80, 255, 80)
        )
        self.ui_elements.append(self.custom_start_button)
        
        self.custom_cancel_button = Button(
            x=center_x + 30, y=center_y + 100, width=button_width, height=button_height,
            text="取消", on_click=self._on_custom_cancel_click
        )
        self.ui_elements.append(self.custom_cancel_button)
        
        self.custom_error_label = Label(
            x=center_x - 200, y=center_y + 160, width=400, height=40,
            text="", font_size=20, text_color=PURE_RED
        )
        self.ui_elements.append(self.custom_error_label)
        
        self.custom_ui_initialized = True
    
    def _hide_game_controls(self):
        for element in self.ui_elements:
            if element in [self.back_button, self.hint_button, self.time_label, 
                           self.score_label, self.restart_button]:
                element.visible = False
    
    def _show_game_controls(self):
        self.back_button.visible = True
        self.hint_button.visible = True
        self.time_label.visible = True
        self.score_label.visible = True
        self.restart_button.visible = True
        
        custom_ui_elements = [
            self.custom_rows_input, self.custom_cols_input, 
            self.custom_mines_input, self.custom_start_button, 
            self.custom_cancel_button, self.custom_error_label,
            self.custom_rows_label, self.custom_cols_label, 
            self.custom_mines_label
        ]
        
        custom_ui_elements = [e for e in custom_ui_elements if e is not None]
        
        for element in self.ui_elements:
            if element in custom_ui_elements:
                element.visible = False
    
    def _on_custom_start_click(self):
        try:
            rows = int(self.custom_rows_input.get_text())
            cols = int(self.custom_cols_input.get_text())
            mines = int(self.custom_mines_input.get_text())
            
            if rows < self.CUSTOM_MIN_ROWS or rows > self.CUSTOM_MAX_ROWS:
                self.custom_error_label.text = f"行数必须在 {self.CUSTOM_MIN_ROWS}-{self.CUSTOM_MAX_ROWS} 之间"
                return
            
            if cols < self.CUSTOM_MIN_COLS or cols > self.CUSTOM_MAX_COLS:
                self.custom_error_label.text = f"列数必须在 {self.CUSTOM_MIN_COLS}-{self.CUSTOM_MAX_COLS} 之间"
                return
            
            max_mines = rows * cols - 9
            if mines < self.CUSTOM_MIN_MINES or mines > max_mines:
                self.custom_error_label.text = f"地雷数必须在 {self.CUSTOM_MIN_MINES}-{max_mines} 之间"
                return
            
            self.custom_error_label.text = ""
            self._create_custom_game(rows, cols, mines)
            
        except ValueError:
            self.custom_error_label.text = "请输入有效的数字"
    
    def _on_custom_cancel_click(self):
        game_engine.custom_config = None
        self.game_engine.change_state('level_select')
    
    def _create_custom_game(self, rows, cols, mine_count):
        import random
        
        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count
        
        self.board = [[0 for _ in range(cols)] for _ in range(rows)]
        self.revealed = [[False for _ in range(cols)] for _ in range(rows)]
        self.flagged = [[False for _ in range(cols)] for _ in range(rows)]
        self.flag_count = 0
        
        mine_positions = set()
        while len(mine_positions) < mine_count:
            r = random.randint(0, rows - 1)
            c = random.randint(0, cols - 1)
            mine_positions.add((r, c))
        
        for r, c in mine_positions:
            self.board[r][c] = -1
        
        for r in range(rows):
            for c in range(cols):
                if self.board[r][c] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols:
                            if self.board[nr][nc] == -1:
                                count += 1
                self.board[r][c] = count
        
        self._calculate_cell_size()
        self.game_lost = False
        self.first_click = True
        self.is_custom_mode = False
        
        self._show_game_controls()
        self.game_over = False
        self.is_paused = False
        self.score = 0
        self.start_time = pygame.time.get_ticks()
        self.elapsed_time = 0
        self.menu_button.visible = False
        self.hints_remaining = self.MAX_HINTS
        self.hint_active = False
        self.hint_data = None
        self.hint_timer = 0
        self.hint_button.enabled = True
        self._update_hint_button_text()
    
    def _calculate_cell_size(self):
        max_board_width = SCREEN_WIDTH - 100
        max_board_height = SCREEN_HEIGHT - 200
        
        cell_size_by_width = max_board_width // self.cols
        cell_size_by_height = max_board_height // self.rows
        
        self.cell_size = min(cell_size_by_width, cell_size_by_height, 40)
        self.cell_size = max(self.cell_size, 20)
        
        board_width = self.cols * self.cell_size
        board_height = self.rows * self.cell_size
        
        self.board_offset_x = (SCREEN_WIDTH - board_width) // 2
        self.board_offset_y = (SCREEN_HEIGHT - board_height) // 2 + 20
    
    def _handle_game_event(self, event):
        if self.is_custom_mode:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            col = (mouse_pos[0] - self.board_offset_x) // self.cell_size
            row = (mouse_pos[1] - self.board_offset_y) // self.cell_size
            
            if 0 <= row < self.rows and 0 <= col < self.cols:
                if event.button == 1:
                    if not self.flagged[row][col] and not self.revealed[row][col]:
                        if self.first_click:
                            self._ensure_safe_first_click(row, col)
                            self.first_click = False
                        self._reveal_cell(row, col)
                elif event.button == 3:
                    if not self.revealed[row][col]:
                        self._toggle_flag(row, col)
    
    def _ensure_safe_first_click(self, row, col):
        if self.board[row][col] == -1:
            self._move_mine(row, col)
        elif self.board[row][col] > 0:
            has_nearby_mine = False
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        if self.board[nr][nc] == -1:
                            has_nearby_mine = True
                            break
                if has_nearby_mine:
                    break
            
            if has_nearby_mine:
                self._move_nearby_mines(row, col)
    
    def _move_mine(self, row, col):
        import random
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] != -1:
                    self.board[r][c] = -1
                    self.board[row][col] = 0
                    self._recalculate_numbers()
                    return
    
    def _move_nearby_mines(self, row, col):
        import random
        nearby_positions = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.board[nr][nc] == -1:
                        nearby_positions.append((nr, nc))
        
        safe_positions = []
        for r in range(self.rows):
            for c in range(self.cols):
                is_nearby = False
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = row + dr, col + dc
                        if r == nr and c == nc:
                            is_nearby = True
                            break
                    if is_nearby:
                        break
                
                if not is_nearby and self.board[r][c] != -1:
                    safe_positions.append((r, c))
        
        for i, (mine_r, mine_c) in enumerate(nearby_positions):
            if i < len(safe_positions):
                safe_r, safe_c = safe_positions[i]
                self.board[mine_r][mine_c] = 0
                self.board[safe_r][safe_c] = -1
        
        self._recalculate_numbers()
    
    def _recalculate_numbers(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < self.rows and 0 <= nc < self.cols:
                            if self.board[nr][nc] == -1:
                                count += 1
                self.board[r][c] = count
    
    def _toggle_flag(self, row, col):
        if self.flagged[row][col]:
            self.flagged[row][col] = False
            self.flag_count -= 1
        else:
            if self.flag_count < self.mine_count:
                self.flagged[row][col] = True
                self.flag_count += 1
    
    def _reveal_cell(self, row, col):
        if self.revealed[row][col] or self.flagged[row][col]:
            return
        
        self.revealed[row][col] = True
        
        if self.board[row][col] == -1:
            self.game_lost = True
            self._reveal_all_mines()
            return
        
        self.score += 10
        
        if self.board[row][col] == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        self._reveal_cell(nr, nc)
    
    def _reveal_all_mines(self):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] == -1:
                    self.revealed[r][c] = True
    
    def _check_win(self) -> bool:
        if self.game_lost:
            return False
        
        for r in range(self.rows):
            for c in range(self.cols):
                if self.board[r][c] != -1 and not self.revealed[r][c]:
                    return False
        return True
    
    def _get_hint(self):
        safe_cells = []
        
        for row in range(self.rows):
            for col in range(self.cols):
                if not self.revealed[row][col] and not self.flagged[row][col]:
                    if self.board[row][col] != -1:
                        safe_cells.append((row, col))
        
        if not safe_cells:
            return None
        
        for row, col in safe_cells:
            revealed_neighbors = 0
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        if self.revealed[nr][nc]:
                            revealed_neighbors += 1
            
            if revealed_neighbors > 0:
                return {
                    'type': 'minesweeper_hint',
                    'row': row,
                    'col': col,
                    'is_safe': True
                }
        
        row, col = safe_cells[0]
        return {
            'type': 'minesweeper_hint',
            'row': row,
            'col': col,
            'is_safe': True
        }
    
    def _render_board(self):
        hint_row = -1
        hint_col = -1
        
        if self.hint_active and self.hint_data:
            hint_row = self.hint_data.get('row', -1)
            hint_col = self.hint_data.get('col', -1)
        
        for row in range(self.rows):
            for col in range(self.cols):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                
                is_revealed = self.revealed[row][col]
                is_flagged = self.flagged[row][col]
                cell_value = self.board[row][col]
                is_hint = row == hint_row and col == hint_col
                
                if is_revealed:
                    if cell_value == -1:
                        pygame.draw.rect(self.screen, (255, 100, 100), (x, y, self.cell_size, self.cell_size))
                    else:
                        pygame.draw.rect(self.screen, DARKER_GRAY, (x, y, self.cell_size, self.cell_size))
                else:
                    if is_hint:
                        hint_color = (255, 255, 150)
                        pygame.draw.rect(self.screen, hint_color, (x, y, self.cell_size, self.cell_size))
                    else:
                        pygame.draw.rect(self.screen, (180, 180, 180), (x, y, self.cell_size, self.cell_size))
                    
                    highlight_surface = pygame.Surface((self.cell_size, self.cell_size // 2), pygame.SRCALPHA)
                    pygame.draw.rect(highlight_surface, (255, 255, 255, 60), (0, 0, self.cell_size, self.cell_size // 2))
                    self.screen.blit(highlight_surface, (x, y))
                
                pygame.draw.rect(self.screen, DARK_GRAY, (x, y, self.cell_size, self.cell_size), 1)
                
                if is_hint and not is_revealed and not is_flagged:
                    hint_border = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    pygame.draw.rect(hint_border, (255, 165, 0, 200), 
                                   (0, 0, self.cell_size, self.cell_size), 3)
                    self.screen.blit(hint_border, (x, y))
                    
                    question_text = resource_manager.render_text("?", self.cell_size // 2, (255, 165, 0))
                    if question_text:
                        question_text.set_alpha(150)
                        text_rect = question_text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                        self.screen.blit(question_text, text_rect)
                
                if is_revealed:
                    if cell_value == -1:
                        mine_text = resource_manager.render_text("💣", self.cell_size // 2, BLACK)
                        if mine_text:
                            text_rect = mine_text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                            self.screen.blit(mine_text, text_rect)
                    elif cell_value > 0:
                        number_colors = {
                            1: BLUE,
                            2: GREEN,
                            3: PURE_RED,
                            4: (0, 0, 128),
                            5: (128, 0, 0),
                            6: (0, 128, 128),
                            7: BLACK,
                            8: GRAY
                        }
                        color = number_colors.get(cell_value, BLACK)
                        text = resource_manager.render_text(str(cell_value), self.cell_size // 2, color)
                        if text:
                            text_rect = text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                            self.screen.blit(text, text_rect)
                elif is_flagged:
                    flag_text = resource_manager.render_text("🚩", self.cell_size // 2, BRIGHT_RED)
                    if flag_text:
                        text_rect = flag_text.get_rect(center=(x + self.cell_size // 2, y + self.cell_size // 2))
                        self.screen.blit(flag_text, text_rect)
        
        border_rect = pygame.Rect(
            self.board_offset_x - 2, 
            self.board_offset_y - 2, 
            self.cols * self.cell_size + 4, 
            self.rows * self.cell_size + 4
        )
        pygame.draw.rect(self.screen, DARK_GRAY, border_rect, 2)
    
    def _render_custom_ui(self):
        title_text = resource_manager.render_text("自定义扫雷游戏", 36, ACCENT_COLOR)
        if title_text:
            text_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
            self.screen.blit(title_text, text_rect)
        
        hint_text = resource_manager.render_text(f"行数范围: {self.CUSTOM_MIN_ROWS}-{self.CUSTOM_MAX_ROWS} | 列数范围: {self.CUSTOM_MIN_COLS}-{self.CUSTOM_MAX_COLS}", 16, GRAY)
        if hint_text:
            text_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(hint_text, text_rect)
        
        for element in self.ui_elements:
            element.render(self.screen)
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        if self.is_custom_mode:
            self._draw_game_background_decoration()
            self._render_custom_ui()
            return
        
        self._draw_game_background_decoration()
        
        self._render_board()
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        self._render_mine_counter()
        
        if self.game_over:
            self._render_game_over()
    
    def _render_mine_counter(self):
        remaining = self.mine_count - self.flag_count
        counter_text = resource_manager.render_text(f"剩余地雷: {remaining}", 24, ACCENT_COLOR)
        if counter_text:
            text_rect = counter_text.get_rect(centerx=SCREEN_WIDTH // 2, y=80)
            self.screen.blit(counter_text, text_rect)
    
    def _render_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        if self.game_lost:
            result_text = resource_manager.render_text("游戏失败！", 48, BRIGHT_RED)
        else:
            result_text = resource_manager.render_text("恭喜通关！", 48, GREEN)
        
        if result_text:
            text_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(result_text, text_rect)
        
        score_text = resource_manager.render_text(
            f"用时: {self._format_time(self.elapsed_time)} | 得分: {self.score}",
            28, WHITE
        )
        if score_text:
            text_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(score_text, text_rect)
        
        if self.menu_button.visible:
            self.menu_button.render(self.screen)
    
    def _on_win(self):
        self.game_over = True
        self._save_progress(is_completed=True)
        self.menu_button.visible = True
    
    def update(self, dt):
        for element in self.ui_elements:
            element.update(dt)
        
        if self.menu_button.visible:
            self.menu_button.update(dt)
        
        if self.is_custom_mode:
            return
        
        self._update_time()
        
        if not self.game_over and not self.game_lost:
            if self._check_win():
                self._on_win()
        
        self.time_label.text = f"时间: {self._format_time(self.elapsed_time)}"
        self.score_label.text = f"得分: {self.score}"