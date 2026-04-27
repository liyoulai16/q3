import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, DARK_GRAY, BLUE, GREEN, 
                    BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR)
from ui_components import Button, Label
from resource_manager import resource_manager
from game_engine import game_engine

GAME_HELPS = {
    'sudoku': {
        'name': '数独',
        'icon': '9x9',
        'description': '经典逻辑推理游戏，填写数字1-9使每行、每列、每个3x3宫格内数字不重复。',
        'rules': [
            '游戏棋盘为9x9的网格，分为9个3x3的宫格',
            '目标是在空格中填入数字1-9',
            '每行中的数字1-9不能重复',
            '每列中的数字1-9不能重复',
            '每个3x3宫格中的数字1-9不能重复',
            '初始给出的数字为固定数字，不可修改'
        ],
        'controls': [
            '鼠标点击：选择要填写的格子',
            '数字键1-9：在选中的格子中填入对应数字',
            'Delete或Backspace：清除选中格子中的数字',
            'ESC键：返回主菜单'
        ],
        'tips': [
            '从数字最多的行、列或宫格开始',
            '使用排除法确定某个格子只能填什么数字',
            '注意观察同一数字在不同区域的位置关系'
        ]
    },
    'sliding': {
        'name': '滑动拼图',
        'icon': '3x3/4x4/5x5',
        'description': '经典数字拼图游戏，通过滑动数字方块，将打乱的数字按顺序排列。',
        'rules': [
            '游戏棋盘为N x N的网格（3x3、4x4或5x5）',
            '有一个空白格子，其他格子填充有数字',
            '只能将数字方块滑动到相邻的空白位置',
            '目标是将所有数字按从小到大的顺序排列',
            '空白格子应位于右下角'
        ],
        'controls': [
            '鼠标点击：点击与空白格相邻的数字方块进行滑动',
            '方向键↑↓←→：控制空白格向对应方向移动',
            'ESC键：返回主菜单'
        ],
        'tips': [
            '先完成第一行和第一列',
            '使用"循环移动"技巧调整数字位置',
            '记住逆序数奇偶性是判断可解性的关键'
        ]
    },
    'memory': {
        'name': '记忆翻牌',
        'icon': '配对',
        'description': '考验记忆力的经典游戏，翻开卡片找到相同图案的配对。',
        'rules': [
            '游戏卡片正面朝下放置',
            '每次可以翻开两张卡片',
            '如果两张卡片图案相同，则配对成功，卡片保持翻开',
            '如果图案不同，则卡片会自动翻回',
            '目标是在最少的尝试次数内完成所有配对'
        ],
        'controls': [
            '鼠标点击：翻开卡片',
            'ESC键：返回主菜单'
        ],
        'tips': [
            '专注记住每张卡片的位置',
            '可以按顺序翻牌来帮助记忆',
            '发现配对后立即记住其位置'
        ]
    },
    'connect': {
        'name': '连连看',
        'icon': '连线',
        'description': '经典消除游戏，找到相同图案并通过不超过两次转弯的路径连接消除。',
        'rules': [
            '游戏棋盘上分布着各种图案的方块',
            '点击两个相同图案的方块',
            '两个方块之间必须存在一条路径连接',
            '路径转弯次数不能超过2次',
            '路径不能穿过其他方块',
            '目标是消除棋盘上所有的方块'
        ],
        'controls': [
            '鼠标点击：选择第一个方块',
            '再次点击：选择第二个方块进行连接',
            'ESC键：返回主菜单'
        ],
        'tips': [
            '先消除边缘和角落的方块',
            '注意观察可以直接直线连接的方块',
            '路径可以延伸到棋盘外的空白区域'
        ]
    }
}

class GameHelp(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self.game_buttons = []
        self.selected_game = None
        self.scroll_offset = 0
        self.max_scroll = 0
        self._init_ui()
    
    def _init_ui(self):
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=30, width=600, height=50,
            text="游戏说明", font_size=36
        )
        self.ui_elements.append(title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        self._init_game_buttons()
    
    def _init_game_buttons(self):
        for btn in self.game_buttons:
            if btn in self.ui_elements:
                self.ui_elements.remove(btn)
        self.game_buttons.clear()
        
        button_width = 160
        button_height = 50
        button_spacing = 20
        start_x = (SCREEN_WIDTH - 4 * button_width - 3 * button_spacing) // 2
        start_y = 90
        
        game_list = list(GAME_HELPS.items())
        
        for i, (game_key, game_info) in enumerate(game_list):
            x = start_x + i * (button_width + button_spacing)
            y = start_y
            
            is_selected = self.selected_game == game_key
            
            if is_selected:
                button = Button(
                    x=x, y=y, width=button_width, height=button_height,
                    text=game_info['name'], 
                    on_click=lambda g=game_key: self._on_game_select(g),
                    font_size=24,
                    color=ACCENT_COLOR,
                    hover_color=(120, 160, 255)
                )
            else:
                button = Button(
                    x=x, y=y, width=button_width, height=button_height,
                    text=game_info['name'], 
                    on_click=lambda g=game_key: self._on_game_select(g),
                    font_size=24
                )
            
            self.game_buttons.append(button)
            self.ui_elements.append(button)
        
        if not self.selected_game and game_list:
            self.selected_game = game_list[0][0]
            self._init_game_buttons()
    
    def _on_back_click(self):
        self.game_engine.change_state('menu')
    
    def _on_game_select(self, game_key):
        if self.selected_game != game_key:
            self.selected_game = game_key
            self.scroll_offset = 0
            self._init_game_buttons()
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 4:
                self.scroll_offset = max(0, self.scroll_offset - 30)
            elif event.button == 5:
                self.scroll_offset = min(self.max_scroll, self.scroll_offset + 30)
    
    def update(self, dt):
        for element in self.ui_elements:
            element.update(dt)
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        self._draw_decorative_elements()
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        if self.selected_game:
            self._render_game_help()
    
    def _render_game_help(self):
        game_info = GAME_HELPS.get(self.selected_game)
        if not game_info:
            return
        
        content_rect = pygame.Rect(50, 155, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 200)
        
        content_surface_height = 1000
        content_surface = pygame.Surface((content_rect.width, content_surface_height), pygame.SRCALPHA)
        
        y = 10
        line_height = 28
        
        name_text = resource_manager.render_text(game_info['name'], 32, ACCENT_COLOR)
        if name_text:
            content_surface.blit(name_text, (20, y))
        y += 45
        
        desc_label = resource_manager.render_text("游戏简介:", 22, DARK_GRAY)
        if desc_label:
            content_surface.blit(desc_label, (20, y))
        y += line_height
        
        self._render_wrapped_text(content_surface, game_info['description'], 40, y, 
                                   content_rect.width - 60, GRAY, 18)
        y += 80
        
        rules_label = resource_manager.render_text("游戏规则:", 22, BLUE)
        if rules_label:
            content_surface.blit(rules_label, (20, y))
        y += line_height
        
        for rule in game_info['rules']:
            bullet = resource_manager.render_text("•", 18, BLUE)
            if bullet:
                content_surface.blit(bullet, (35, y + 2))
            
            self._render_wrapped_text(content_surface, rule, 55, y, 
                                       content_rect.width - 80, DARK_GRAY, 18)
            y += line_height
        
        y += 15
        
        controls_label = resource_manager.render_text("操作方式:", 22, GREEN)
        if controls_label:
            content_surface.blit(controls_label, (20, y))
        y += line_height
        
        for control in game_info['controls']:
            bullet = resource_manager.render_text("•", 18, GREEN)
            if bullet:
                content_surface.blit(bullet, (35, y + 2))
            
            self._render_wrapped_text(content_surface, control, 55, y, 
                                       content_rect.width - 80, DARK_GRAY, 18)
            y += line_height
        
        y += 15
        
        tips_label = resource_manager.render_text("游戏技巧:", 22, ACCENT_COLOR)
        if tips_label:
            content_surface.blit(tips_label, (20, y))
        y += line_height
        
        for tip in game_info['tips']:
            bullet = resource_manager.render_text("★", 18, ACCENT_COLOR)
            if bullet:
                content_surface.blit(bullet, (35, y + 2))
            
            self._render_wrapped_text(content_surface, tip, 55, y, 
                                       content_rect.width - 80, DARK_GRAY, 18)
            y += line_height
        
        self.max_scroll = max(0, y - content_rect.height)
        if self.scroll_offset > self.max_scroll:
            self.scroll_offset = self.max_scroll
        
        visible_rect = pygame.Rect(0, self.scroll_offset, content_rect.width, content_rect.height)
        self.screen.blit(content_surface, content_rect.topleft, visible_rect)
        
        if self.max_scroll > 0:
            scrollbar_height = int(content_rect.height * (content_rect.height / (content_rect.height + self.max_scroll)))
            scrollbar_y = content_rect.y + int(self.scroll_offset * (content_rect.height - scrollbar_height) / self.max_scroll)
            
            scrollbar_bg = pygame.Rect(content_rect.right - 8, content_rect.y, 6, content_rect.height)
            pygame.draw.rect(self.screen, (200, 200, 200), scrollbar_bg, border_radius=3)
            
            scrollbar_handle = pygame.Rect(content_rect.right - 8, scrollbar_y, 6, scrollbar_height)
            pygame.draw.rect(self.screen, ACCENT_COLOR, scrollbar_handle, border_radius=3)
    
    def _render_wrapped_text(self, surface, text, x, y, max_width, color, font_size):
        words = text.split(' ')
        lines = []
        current_line = ''
        
        for word in words:
            test_line = current_line + word + ' ' if current_line else word + ' '
            test_surface = resource_manager.render_text(test_line, font_size, color)
            if test_surface and test_surface.get_width() > max_width and current_line:
                lines.append(current_line.strip())
                current_line = word + ' '
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line.strip())
        
        line_y = y
        for line in lines:
            text_surface = resource_manager.render_text(line, font_size, color)
            if text_surface:
                surface.blit(text_surface, (x, line_y))
            line_y += 24
    
    def _draw_decorative_elements(self):
        import random
        random.seed(56)
        
        for _ in range(12):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(15, 45)
            alpha = random.randint(8, 30)
            
            surface = pygame.Surface((size, size), pygame.SRCALPHA)
            color_variation = random.choice([BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR])
            pygame.draw.circle(surface, (*color_variation, alpha), (size // 2, size // 2), size // 2)
            self.screen.blit(surface, (x, y))
        
        border_rect = pygame.Rect(18, 18, SCREEN_WIDTH - 36, SCREEN_HEIGHT - 36)
        pygame.draw.rect(self.screen, (*ACCENT_COLOR, 45), border_rect, 2, border_radius=14)
    
    def on_enter(self, previous_state: GameState = None):
        if not self.selected_game:
            self.selected_game = 'sudoku'
            self._init_game_buttons()
    
    def on_exit(self):
        pass
