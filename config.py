import pygame
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
DATABASE_PATH = os.path.join(BASE_DIR, 'game_data.db')

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
BLUE = (0, 128, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

BUTTON_COLOR = (70, 130, 180)
BUTTON_HOVER_COLOR = (100, 160, 210)
BUTTON_TEXT_COLOR = WHITE

GAME_TYPES = {
    'sudoku': '数独',
    'sliding': '滑动拼图',
    'memory': '记忆翻牌',
    'connect': '连连看'
}

DIFFICULTY_LEVELS = {
    'easy': '简单',
    'medium': '中等',
    'hard': '困难'
}

FONT_CONFIG = {
    'debug': True,
    'custom_font': None,
    'custom_font_path': None,
}
