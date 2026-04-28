import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_base import GameBase
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, LIGHT_GRAY, 
                    DARK_GRAY, BLUE, GREEN, RED, YELLOW, ACCENT_COLOR)
from resource_manager import resource_manager
from game_engine import game_engine

class SnakeGame(GameBase):
    SNAKE_SPEED_EASY = 150
    SNAKE_SPEED_MEDIUM = 120
    SNAKE_SPEED_HARD = 90
    
    COLOR_SNAKE_HEAD = (34, 139, 34)
    COLOR_SNAKE_BODY = (50, 205, 50)
    COLOR_FOOD = (220, 20, 60)
    COLOR_FOOD_GLOW = (255, 99, 71)
    
    def __init__(self, game_engine):
        super().__init__(game_engine)
        
        self.cell_size = 30
        self.board_width = 25
        self.board_height = 20
        
        self.board_offset_x = 0
        self.board_offset_y = 0
        
        self.snake = []
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        
        self.food = None
        self.food_timer = 0
        
        self.snake_move_timer = 0
        self.snake_speed = self.SNAKE_SPEED_MEDIUM
        
        self.growing = False
        self.growth_remaining = 0
        
        self.apples_eaten = 0
        self.target_apples = 10
        
        self.difficulty = 'medium'
        
        self._init_board()
    
    def _init_board(self):
        self.board_offset_x = (SCREEN_WIDTH - self.board_width * self.cell_size) // 2
        self.board_offset_y = (SCREEN_HEIGHT - self.board_height * self.cell_size) // 2
    
    def _load_level_data(self):
        if game_engine.current_level:
            level_data = game_engine.current_level.get('data', {})
            self.board_width = level_data.get('board_width', 25)
            self.board_height = level_data.get('board_height', 20)
            self.target_apples = level_data.get('target_apples', 10)
            self.difficulty = level_data.get('difficulty', 'medium')
        else:
            self.board_width = 25
            self.board_height = 20
            self.target_apples = 10
            self.difficulty = 'medium'
        
        self.snake_speed = {
            'easy': self.SNAKE_SPEED_EASY,
            'medium': self.SNAKE_SPEED_MEDIUM,
            'hard': self.SNAKE_SPEED_HARD
        }.get(self.difficulty, self.SNAKE_SPEED_MEDIUM)
        
        self._init_board()
        
        start_x = self.board_width // 2 - 2
        start_y = self.board_height // 2
        
        self.snake = [
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y)
        ]
        
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        
        self.growing = False
        self.growth_remaining = 0
        
        self.apples_eaten = 0
        self.snake_move_timer = pygame.time.get_ticks()
        
        self._spawn_food()
    
    def _spawn_food(self):
        import random
        
        while True:
            x = random.randint(0, self.board_width - 1)
            y = random.randint(0, self.board_height - 1)
            
            if (x, y) not in self.snake:
                self.food = (x, y)
                self.food_timer = pygame.time.get_ticks()
                break
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
        
        if self.menu_button.visible:
            self.menu_button.handle_event(event)
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                if self.direction != (0, 1):
                    self.next_direction = (0, -1)
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                if self.direction != (0, -1):
                    self.next_direction = (0, 1)
            elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                if self.direction != (1, 0):
                    self.next_direction = (-1, 0)
            elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                if self.direction != (-1, 0):
                    self.next_direction = (1, 0)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if not self.game_over and not self.is_paused:
                mouse_pos = pygame.mouse.get_pos()
                x = mouse_pos[0]
                y = mouse_pos[1]
                
                head_x, head_y = self.snake[0]
                head_pixel_x = self.board_offset_x + head_x * self.cell_size
                head_pixel_y = self.board_offset_y + head_y * self.cell_size
                
                dx = x - (head_pixel_x + self.cell_size // 2)
                dy = y - (head_pixel_y + self.cell_size // 2)
                
                if abs(dx) > abs(dy):
                    if dx > 0 and self.direction != (-1, 0):
                        self.next_direction = (1, 0)
                    elif dx < 0 and self.direction != (1, 0):
                        self.next_direction = (-1, 0)
                else:
                    if dy > 0 and self.direction != (0, -1):
                        self.next_direction = (0, 1)
                    elif dy < 0 and self.direction != (0, 1):
                        self.next_direction = (0, -1)
    
    def _handle_game_event(self, event):
        pass
    
    def update(self, dt):
        if not self.game_over and not self.is_paused:
            current_time = pygame.time.get_ticks()
            
            if current_time - self.snake_move_timer >= self.snake_speed:
                self._move_snake()
                self.snake_move_timer = current_time
        
        super().update(dt)
    
    def _move_snake(self):
        self.direction = self.next_direction
        
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        if self._check_collision(new_head):
            self.game_over = True
            return
        
        self.snake.insert(0, new_head)
        
        if new_head == self.food:
            self.growing = True
            self.growth_remaining += 1
            self.apples_eaten += 1
            self.score += 100
            
            self._spawn_food()
        
        if not self.growing:
            self.snake.pop()
        else:
            if self.growth_remaining > 0:
                self.growth_remaining -= 1
                if self.growth_remaining == 0:
                    self.growing = False
            else:
                self.snake.pop()
                self.growing = False
    
    def _check_collision(self, head):
        x, y = head
        
        if x < 0 or x >= self.board_width or y < 0 or y >= self.board_height:
            return True
        
        if head in self.snake:
            return True
        
        return False
    
    def _check_win(self) -> bool:
        return self.apples_eaten >= self.target_apples
    
    def _get_hint(self):
        if not self.food:
            return None
        
        head_x, head_y = self.snake[0]
        food_x, food_y = self.food
        
        dx = food_x - head_x
        dy = food_y - head_y
        
        suggested_direction = None
        
        if dx != 0 and self.direction[0] == 0:
            suggested_direction = (1 if dx > 0 else -1, 0)
        elif dy != 0 and self.direction[1] == 0:
            suggested_direction = (0, 1 if dy > 0 else -1)
        
        if suggested_direction is None:
            if abs(dx) > abs(dy):
                if dx != 0:
                    suggested_direction = (1 if dx > 0 else -1, 0)
                else:
                    suggested_direction = (0, 1 if dy > 0 else -1)
            else:
                if dy != 0:
                    suggested_direction = (0, 1 if dy > 0 else -1)
                else:
                    suggested_direction = (1 if dx > 0 else -1, 0)
        
        return {
            'type': 'snake_hint',
            'head': (head_x, head_y),
            'food': (food_x, food_y),
            'suggested_direction': suggested_direction
        }
    
    def _render_board(self):
        self._draw_board_background()
        
        if self.hint_active and self.hint_data:
            self._draw_hint()
        
        self._draw_food()
        
        self._draw_snake()
        
        self._draw_game_info()
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (self.board_offset_x, self.board_offset_y, 
                         self.board_width * self.cell_size, 
                         self.board_height * self.cell_size), 3)
    
    def _draw_board_background(self):
        for row in range(self.board_height):
            for col in range(self.board_width):
                x = self.board_offset_x + col * self.cell_size
                y = self.board_offset_y + row * self.cell_size
                
                if (row + col) % 2 == 0:
                    pygame.draw.rect(self.screen, LIGHT_GRAY, (x, y, self.cell_size, self.cell_size))
                else:
                    pygame.draw.rect(self.screen, WHITE, (x, y, self.cell_size, self.cell_size))
    
    def _draw_snake(self):
        for i, (x, y) in enumerate(self.snake):
            pixel_x = self.board_offset_x + x * self.cell_size
            pixel_y = self.board_offset_y + y * self.cell_size
            
            padding = 2
            
            if i == 0:
                color = self.COLOR_SNAKE_HEAD
            else:
                color = self.COLOR_SNAKE_BODY
            
            pygame.draw.rect(self.screen, color, 
                            (pixel_x + padding, pixel_y + padding, 
                             self.cell_size - 2 * padding, 
                             self.cell_size - 2 * padding), 
                            border_radius=6)
            
            if i == 0:
                eye_size = 4
                eye_offset = 8
                
                if self.direction == (1, 0):
                    eye1_x = pixel_x + self.cell_size - eye_offset
                    eye2_x = pixel_x + self.cell_size - eye_offset
                    eye1_y = pixel_y + eye_offset
                    eye2_y = pixel_y + self.cell_size - eye_offset
                elif self.direction == (-1, 0):
                    eye1_x = pixel_x + eye_offset
                    eye2_x = pixel_x + eye_offset
                    eye1_y = pixel_y + eye_offset
                    eye2_y = pixel_y + self.cell_size - eye_offset
                elif self.direction == (0, -1):
                    eye1_x = pixel_x + eye_offset
                    eye2_x = pixel_x + self.cell_size - eye_offset
                    eye1_y = pixel_y + eye_offset
                    eye2_y = pixel_y + eye_offset
                else:
                    eye1_x = pixel_x + eye_offset
                    eye2_x = pixel_x + self.cell_size - eye_offset
                    eye1_y = pixel_y + self.cell_size - eye_offset
                    eye2_y = pixel_y + self.cell_size - eye_offset
                
                pygame.draw.circle(self.screen, WHITE, (eye1_x, eye1_y), eye_size)
                pygame.draw.circle(self.screen, WHITE, (eye2_x, eye2_y), eye_size)
                pygame.draw.circle(self.screen, BLACK, (eye1_x, eye1_y), eye_size // 2)
                pygame.draw.circle(self.screen, BLACK, (eye2_x, eye2_y), eye_size // 2)
    
    def _draw_food(self):
        if not self.food:
            return
        
        x, y = self.food
        pixel_x = self.board_offset_x + x * self.cell_size
        pixel_y = self.board_offset_y + y * self.cell_size
        
        center_x = pixel_x + self.cell_size // 2
        center_y = pixel_y + self.cell_size // 2
        
        current_time = pygame.time.get_ticks()
        pulse = 1.0 + 0.1 * abs(((current_time - self.food_timer) % 1000) / 500 - 1)
        radius = int((self.cell_size // 2 - 4) * pulse)
        
        glow_surface = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (*self.COLOR_FOOD_GLOW, 80), 
                          (self.cell_size // 2, self.cell_size // 2), 
                          radius + 4)
        self.screen.blit(glow_surface, (pixel_x, pixel_y))
        
        pygame.draw.circle(self.screen, self.COLOR_FOOD, (center_x, center_y), radius)
        
        highlight_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surface, (255, 255, 255, 100), 
                           (radius // 2, radius // 3, radius, radius // 2))
        self.screen.blit(highlight_surface, (center_x - radius, center_y - radius))
        
        stem_x = center_x + radius // 3
        stem_y = center_y - radius
        pygame.draw.line(self.screen, (34, 139, 34), 
                        (stem_x, stem_y), (stem_x, stem_y - 6), 2)
        
        leaf_x = stem_x + 2
        leaf_y = stem_y - 4
        pygame.draw.ellipse(self.screen, (34, 139, 34), 
                           (leaf_x - 4, leaf_y - 3, 8, 6))
    
    def _draw_hint(self):
        if not self.hint_data:
            return
        
        head = self.hint_data.get('head', (0, 0))
        suggested_direction = self.hint_data.get('suggested_direction', (1, 0))
        
        head_pixel_x = self.board_offset_x + head[0] * self.cell_size + self.cell_size // 2
        head_pixel_y = self.board_offset_y + head[1] * self.cell_size + self.cell_size // 2
        
        arrow_length = self.cell_size * 1.5
        end_x = head_pixel_x + suggested_direction[0] * arrow_length
        end_y = head_pixel_y + suggested_direction[1] * arrow_length
        
        arrow_surface = pygame.Surface((self.cell_size * 3, self.cell_size * 3), pygame.SRCALPHA)
        arrow_center = self.cell_size * 3 // 2
        
        pygame.draw.line(arrow_surface, (255, 165, 0, 200), 
                        (arrow_center, arrow_center), 
                        (arrow_center + suggested_direction[0] * self.cell_size, 
                         arrow_center + suggested_direction[1] * self.cell_size), 6)
        
        self.screen.blit(arrow_surface, 
                        (head_pixel_x - arrow_center, head_pixel_y - arrow_center))
    
    def _draw_game_info(self):
        info_x = self.board_offset_x
        info_y = self.board_offset_y - 50
        
        apples_text = resource_manager.render_text(
            f"苹果: {self.apples_eaten}/{self.target_apples}", 24, DARK_GRAY
        )
        if apples_text:
            self.screen.blit(apples_text, (info_x, info_y))
        
        snake_length = len(self.snake)
        length_text = resource_manager.render_text(
            f"蛇身长度: {snake_length}", 24, DARK_GRAY
        )
        if length_text:
            text_width = length_text.get_width()
            self.screen.blit(length_text, 
                           (self.board_offset_x + self.board_width * self.cell_size - text_width, info_y))
    
    def _render_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        if self._check_win():
            win_text = resource_manager.render_text(
                "恭喜通关！", 48, GREEN
            )
        else:
            win_text = resource_manager.render_text(
                "游戏结束！", 48, RED
            )
        
        if win_text:
            text_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(win_text, text_rect)
        
        score_text = resource_manager.render_text(
            f"用时: {self._format_time(self.elapsed_time)} | 得分: {self.score} | 苹果: {self.apples_eaten}",
            28, WHITE
        )
        if score_text:
            text_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(score_text, text_rect)
        
        if self.menu_button.visible:
            self.menu_button.render(self.screen)
