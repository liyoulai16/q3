import pygame
import os
import sys
import copy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, GREEN, RED, YELLOW, ACCENT_COLOR, BROWN)
from resource_manager import resource_manager
from game_engine import game_engine

class SokobanGame(GameBase):
    EMPTY = 0
    WALL = 1
    PLAYER = 2
    BOX = 3
    TARGET = 4
    BOX_ON_TARGET = 5
    PLAYER_ON_TARGET = 6
    
    COLOR_WALL = (139, 69, 19)
    COLOR_FLOOR = (222, 184, 135)
    COLOR_TARGET = (255, 215, 0)
    COLOR_TARGET_FILLED = (50, 205, 50)
    COLOR_BOX = (160, 82, 45)
    COLOR_PLAYER = (70, 130, 180)
    COLOR_PLAYER_ON_TARGET = (30, 144, 255)
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        
        self.cell_size = 48
        self.board = []
        self.player_pos = (0, 0)
        self.boxes = []
        self.targets = []
        
        self.rows = 0
        self.cols = 0
        self.board_offset_x = 0
        self.board_offset_y = 0
        
        self.move_count = 0
        self.boxes_on_target = 0
        self.total_boxes = 0
        
        self.history = []
        self.history_limit = 100
        
        self.animating = False
        self.animation_start_time = 0
        self.ANIMATION_DURATION = 150
        
        self.selected_direction = None
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.board = level_data.get('board', [])
            self.player_pos = level_data.get('player_pos', (0, 0))
            self.boxes = level_data.get('boxes', [])
            self.targets = level_data.get('targets', [])
        else:
            self.board = self._create_default_level()
        
        self.rows = len(self.board)
        self.cols = len(self.board[0]) if self.rows > 0 else 0
        
        self._find_positions()
        self._init_board_position()
        
        self.move_count = 0
        self.boxes_on_target = 0
        self.total_boxes = len(self.boxes)
        
        self.history = []
        self.animating = False
        
        self._update_boxes_on_target_count()
    
    def _create_default_level(self):
        return [
            [1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 0, 0, 0, 1],
            [1, 0, 0, 3, 0, 0, 0, 1],
            [1, 0, 0, 0, 0, 3, 0, 1],
            [1, 0, 4, 2, 4, 0, 0, 1],
            [1, 0, 0, 0, 0, 4, 0, 1],
            [1, 0, 0, 0, 0, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1, 1]
        ]
    
    def _find_positions(self):
        self.boxes = []
        self.targets = []
        self.player_pos = (0, 0)
        
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                
                if cell == self.PLAYER:
                    self.player_pos = (row, col)
                elif cell == self.BOX:
                    self.boxes.append((row, col))
                elif cell == self.TARGET:
                    self.targets.append((row, col))
                elif cell == self.BOX_ON_TARGET:
                    self.boxes.append((row, col))
                    self.targets.append((row, col))
                elif cell == self.PLAYER_ON_TARGET:
                    self.player_pos = (row, col)
                    self.targets.append((row, col))
    
    def _init_board_position(self):
        board_pixel_width = self.cols * self.cell_size
        board_pixel_height = self.rows * self.cell_size
        
        self.board_offset_x = (SCREEN_WIDTH - board_pixel_width) // 2
        self.board_offset_y = (SCREEN_HEIGHT - board_pixel_height) // 2
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
        
        if self.menu_button.visible:
            self.menu_button.handle_event(event)
        
        if self.animating:
            return
        
        if event.type == pygame.KEYDOWN:
            direction = None
            
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                direction = (-1, 0)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                direction = (1, 0)
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                direction = (0, -1)
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                direction = (0, 1)
            elif event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                self._undo()
                return
            
            if direction:
                self._try_move(direction)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if not self.game_over and not self.is_paused:
                mouse_pos = pygame.mouse.get_pos()
                x = mouse_pos[0]
                y = mouse_pos[1]
                
                player_row, player_col = self.player_pos
                player_pixel_x = self.board_offset_x + player_col * self.cell_size + self.cell_size // 2
                player_pixel_y = self.board_offset_y + player_row * self.cell_size + self.cell_size // 2
                
                dx = x - player_pixel_x
                dy = y - player_pixel_y
                
                if abs(dx) > self.cell_size or abs(dy) > self.cell_size:
                    direction = None
                    if abs(dx) > abs(dy):
                        if dx > 0:
                            direction = (0, 1)
                        else:
                            direction = (0, -1)
                    else:
                        if dy > 0:
                            direction = (1, 0)
                        else:
                            direction = (-1, 0)
                    
                    if direction:
                        self._try_move(direction)
    
    def _handle_game_event(self, event):
        pass
    
    def _try_move(self, direction):
        d_row, d_col = direction
        
        player_row, player_col = self.player_pos
        new_row = player_row + d_row
        new_col = player_col + d_col
        
        if new_row < 0 or new_row >= self.rows or new_col < 0 or new_col >= self.cols:
            return
        
        if self.board[new_row][new_col] == self.WALL:
            return
        
        box_at_new_pos = (new_row, new_col) in self.boxes
        
        if box_at_new_pos:
            box_new_row = new_row + d_row
            box_new_col = new_col + d_col
            
            if box_new_row < 0 or box_new_row >= self.rows or box_new_col < 0 or box_new_col >= self.cols:
                return
            
            if self.board[box_new_row][box_new_col] == self.WALL:
                return
            
            if (box_new_row, box_new_col) in self.boxes:
                return
            
            self._save_history()
            
            box_index = self.boxes.index((new_row, new_col))
            self.boxes[box_index] = (box_new_row, box_new_col)
            
            self.player_pos = (new_row, new_col)
            self.move_count += 1
            self.score += 10
            
            self._update_boxes_on_target_count()
        
        else:
            self._save_history()
            self.player_pos = (new_row, new_col)
            self.move_count += 1
    
    def _save_history(self):
        history_entry = {
            'player_pos': copy.copy(self.player_pos),
            'boxes': copy.copy(self.boxes),
            'move_count': self.move_count,
            'score': self.score
        }
        
        self.history.append(history_entry)
        
        if len(self.history) > self.history_limit:
            self.history.pop(0)
    
    def _undo(self):
        if not self.history:
            return
        
        previous_state = self.history.pop()
        
        self.player_pos = previous_state['player_pos']
        self.boxes = previous_state['boxes']
        self.move_count = previous_state['move_count']
        self.score = previous_state['score']
        
        self._update_boxes_on_target_count()
    
    def _update_boxes_on_target_count(self):
        count = 0
        for box in self.boxes:
            if box in self.targets:
                count += 1
        self.boxes_on_target = count
    
    def update(self, dt):
        if self.animating:
            current_time = pygame.time.get_ticks()
            elapsed = current_time - self.animation_start_time
            
            if elapsed >= self.ANIMATION_DURATION:
                self.animating = False
        
        super().update(dt)
    
    def _check_win(self) -> bool:
        return self.boxes_on_target == self.total_boxes and self.total_boxes > 0
    
    def _get_hint(self):
        for target in self.targets:
            target_row, target_col = target
            
            if target in self.boxes:
                continue
            
            for box in self.boxes:
                if box in self.targets:
                    continue
                
                box_row, box_col = box
                
                if box_row == target_row or box_col == target_col:
                    direction = None
                    if box_row == target_row:
                        if box_col < target_col:
                            direction = (0, 1)
                        else:
                            direction = (0, -1)
                    else:
                        if box_row < target_row:
                            direction = (1, 0)
                        else:
                            direction = (-1, 0)
                    
                    return {
                        'type': 'sokoban_hint',
                        'box': box,
                        'target': target,
                        'direction': direction,
                        'player_pos': self.player_pos
                    }
        
        if self.boxes:
            box = self.boxes[0]
            player_row, player_col = self.player_pos
            box_row, box_col = box
            
            direction = None
            if abs(player_row - box_row) > abs(player_col - box_col):
                if player_row < box_row:
                    direction = (1, 0)
                elif player_row > box_row:
                    direction = (-1, 0)
            else:
                if player_col < box_col:
                    direction = (0, 1)
                elif player_col > box_col:
                    direction = (0, -1)
            
            if direction:
                return {
                    'type': 'sokoban_hint',
                    'box': box,
                    'target': None,
                    'direction': direction,
                    'player_pos': self.player_pos
                }
        
        return None
    
    def _render_board(self):
        self._draw_board_background()
        
        self._draw_targets()
        
        self._draw_walls()
        
        self._draw_boxes()
        
        self._draw_player()
        
        if self.hint_active and self.hint_data:
            self._draw_hint()
        
        self._draw_game_info()
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         self.cols * self.cell_size, 
                         self.rows * self.cell_size), 3)
    
    def _draw_board_background(self):
        for row in range(self.rows):
            for col in range(self.cols):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                
                pygame.draw.rect(self.screen, self.COLOR_FLOOR, 
                                (x, y, self.cell_size, self.cell_size))
                
                pygame.draw.rect(self.screen, GRAY, 
                                (x, y, self.cell_size, self.cell_size), 1)
    
    def _draw_walls(self):
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col] == self.WALL:
                    x = self.board_offset_x + col * self.cell_size
                    y = self.board_offset_y + row * self.cell_size
                    
                    pygame.draw.rect(self.screen, self.COLOR_WALL, 
                                    (x, y, self.cell_size, self.cell_size))
                    
                    brick_pattern = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
                    for i in range(2):
                        brick_y = y + i * (self.cell_size // 2)
                        offset = i * (self.cell_size // 4)
                        for j in range(2):
                            brick_x = x + offset + j * (self.cell_size // 2)
                            pygame.draw.rect(brick_pattern, (160, 82, 45), 
                                            (j * (self.cell_size // 2) + offset, i * (self.cell_size // 2), 
                                             self.cell_size // 2, self.cell_size // 2), 1)
                    self.screen.blit(brick_pattern, (x, y))
                    
                    pygame.draw.rect(self.screen, BLACK, 
                                    (x, y, self.cell_size, self.cell_size), 2)
    
    def _draw_targets(self):
        for row, col in self.targets:
            x = self.board_offset_x + col * self.cell_size
            y = self.board_offset_y + row * self.cell_size
            
            center_x = x + self.cell_size // 2
            center_y = y + self.cell_size // 2
            
            pygame.draw.circle(self.screen, self.COLOR_TARGET, 
                              (center_x, center_y), self.cell_size // 3)
            
            pygame.draw.circle(self.screen, (255, 165, 0), 
                              (center_x, center_y), self.cell_size // 4)
            
            pygame.draw.circle(self.screen, self.COLOR_TARGET, 
                              (center_x, center_y), self.cell_size // 6)
    
    def _draw_boxes(self):
        for row, col in self.boxes:
            x = self.board_offset_x + col * self.cell_size
            y = self.board_offset_y + row * self.cell_size
            
            is_on_target = (row, col) in self.targets
            
            padding = 4
            
            if is_on_target:
                box_color = self.COLOR_TARGET_FILLED
            else:
                box_color = self.COLOR_BOX
            
            pygame.draw.rect(self.screen, box_color, 
                            (x + padding, y + padding, 
                             self.cell_size - 2 * padding, 
                             self.cell_size - 2 * padding), 
                            border_radius=4)
            
            highlight_surface = pygame.Surface(
                (self.cell_size - 2 * padding, (self.cell_size - 2 * padding) // 3), 
                pygame.SRCALPHA
            )
            pygame.draw.rect(highlight_surface, (255, 255, 255, 40), 
                            (0, 0, 
                             self.cell_size - 2 * padding, 
                             (self.cell_size - 2 * padding) // 3), 
                            border_top_left_radius=4, border_top_right_radius=4)
            self.screen.blit(highlight_surface, (x + padding, y + padding))
            
            mid_x = x + self.cell_size // 2
            mid_y = y + self.cell_size // 2
            pygame.draw.line(self.screen, (101, 67, 33), 
                            (x + padding, mid_y), (x + self.cell_size - padding, mid_y), 2)
            pygame.draw.line(self.screen, (101, 67, 33), 
                            (mid_x, y + padding), (mid_x, y + self.cell_size - padding), 2)
            
            pygame.draw.rect(self.screen, (101, 67, 33), 
                            (x + padding, y + padding, 
                             self.cell_size - 2 * padding, 
                             self.cell_size - 2 * padding), 2, border_radius=4)
    
    def _draw_player(self):
        row, col = self.player_pos
        x = self.board_offset_x + col * self.cell_size
        y = self.board_offset_y + row * self.cell_size
        
        is_on_target = (row, col) in self.targets
        
        center_x = x + self.cell_size // 2
        center_y = y + self.cell_size // 2
        
        radius = self.cell_size // 2 - 6
        
        if is_on_target:
            player_color = self.COLOR_PLAYER_ON_TARGET
        else:
            player_color = self.COLOR_PLAYER
        
        pygame.draw.circle(self.screen, player_color, (center_x, center_y), radius)
        
        highlight_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surface, (255, 255, 255, 80), 
                           (radius // 2, radius // 3, radius, radius // 2))
        self.screen.blit(highlight_surface, (center_x - radius, center_y - radius))
        
        eye_size = radius // 4
        eye_offset = radius // 3
        
        eye1_x = center_x - eye_offset
        eye2_x = center_x + eye_offset
        eye_y = center_y - eye_offset // 2
        
        pygame.draw.circle(self.screen, WHITE, (eye1_x, eye_y), eye_size)
        pygame.draw.circle(self.screen, WHITE, (eye2_x, eye_y), eye_size)
        pygame.draw.circle(self.screen, BLACK, (eye1_x, eye_y), eye_size // 2)
        pygame.draw.circle(self.screen, BLACK, (eye2_x, eye_y), eye_size // 2)
        
        pygame.draw.arc(self.screen, BLACK, 
                       (center_x - eye_offset, center_y, 
                        eye_offset * 2, eye_offset), 
                       3.14, 0, 2)
        
        pygame.draw.circle(self.screen, (25, 25, 112), (center_x, center_y), radius, 2)
    
    def _draw_hint(self):
        if not self.hint_data:
            return
        
        hint_box = self.hint_data.get('box', None)
        direction = self.hint_data.get('direction', None)
        
        if hint_box and direction:
            box_row, box_col = hint_box
            box_pixel_x = self.board_offset_x + box_col * self.cell_size + self.cell_size // 2
            box_pixel_y = self.board_offset_y + box_row * self.cell_size + self.cell_size // 2
            
            hint_border = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
            pygame.draw.rect(hint_border, (255, 165, 0, 200), 
                           (2, 2, self.cell_size - 4, self.cell_size - 4), 3, border_radius=6)
            self.screen.blit(hint_border, 
                           (self.board_offset_x + box_col * self.cell_size, 
                            self.board_offset_y + box_row * self.cell_size))
            
            arrow_length = self.cell_size * 1.2
            end_x = box_pixel_x + direction[1] * arrow_length
            end_y = box_pixel_y + direction[0] * arrow_length
            
            pygame.draw.line(self.screen, (255, 165, 0), 
                           (box_pixel_x, box_pixel_y), (end_x, end_y), 4)
            
            arrow_head_size = 10
            if direction[0] != 0:
                pygame.draw.polygon(self.screen, (255, 165, 0), [
                    (end_x, end_y),
                    (end_x - arrow_head_size, end_y - direction[0] * arrow_head_size),
                    (end_x + arrow_head_size, end_y - direction[0] * arrow_head_size)
                ])
            else:
                pygame.draw.polygon(self.screen, (255, 165, 0), [
                    (end_x, end_y),
                    (end_x - direction[1] * arrow_head_size, end_y - arrow_head_size),
                    (end_x - direction[1] * arrow_head_size, end_y + arrow_head_size)
                ])
        
        target = self.hint_data.get('target', None)
        if target and target not in self.boxes:
            target_row, target_col = target
            target_border = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
            pygame.draw.rect(target_border, (50, 205, 50, 150), 
                           (2, 2, self.cell_size - 4, self.cell_size - 4), 2, border_radius=6)
            self.screen.blit(target_border, 
                           (self.board_offset_x + target_col * self.cell_size, 
                            self.board_offset_y + target_row * self.cell_size))
    
    def _draw_game_info(self):
        info_x = self.board_offset_x
        info_y = self.board_offset_y - 50
        
        moves_text = resource_manager.render_text(
            f"移动次数: {self.move_count}", 24, DARK_GRAY
        )
        if moves_text:
            self.screen.blit(moves_text, (info_x, info_y))
        
        boxes_text = resource_manager.render_text(
            f"箱子: {self.boxes_on_target}/{self.total_boxes}", 24, DARK_GRAY
        )
        if boxes_text:
            text_width = boxes_text.get_width()
            self.screen.blit(boxes_text, 
                           (self.board_offset_x + self.cols * self.cell_size - text_width, info_y))
    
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
            f"用时: {self._format_time(self.elapsed_time)} | 得分: {self.score} | 移动: {self.move_count}",
            28, WHITE
        )
        if score_text:
            text_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(score_text, text_rect)
        
        if self.menu_button.visible:
            self.menu_button.render(self.screen)
