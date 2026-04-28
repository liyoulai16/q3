import pygame
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
DATABASE_PATH = os.path.join(BASE_DIR, 'game_data.db')

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARKER_GRAY = (160, 160, 160)
DARK_GRAY = (64, 64, 64)
BLUE = (0, 128, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BRIGHT_RED = (255, 50, 50)
PURE_RED = (255, 0, 0)
YELLOW = (255, 255, 0)
HIGHLIGHT_ORANGE = (255, 165, 0)
HIGHLIGHT_CYAN = (0, 255, 255)
HIGHLIGHT_PINK = (255, 105, 180)
HIGHLIGHT_GREEN = (50, 205, 50)
BROWN = (139, 69, 19)

BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 160, 210)
BUTTON_TEXT_COLOR = WHITE
BUTTON_BORDER_COLOR = (50, 80, 120)

BG_TOP_COLOR = (135, 206, 250)
BG_MID_COLOR = (176, 224, 230)
BG_BOTTOM_COLOR = (240, 248, 255)
ACCENT_COLOR = (65, 105, 225)
SHADOW_COLOR = (0, 0, 0, 30)

GAME_TYPES = {
    'sudoku': '数独',
    'sliding': '滑动拼图',
    'memory': '记忆翻牌',
    'connect': '连连看',
    'minesweeper': '扫雷',
    'snake': '贪吃蛇',
    'sokoban': '推箱子'
}

DIFFICULTY_LEVELS = {
    'easy': '简单',
    'medium': '中等',
    'hard': '困难'
}

LEVELS_PER_GAME = 5

FONT_CONFIG = {
    'debug': True,
    'custom_font': None,
    'custom_font_path': None,
}
