import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def _cleanup_lock_files():
    from config import DATABASE_PATH
    
    lock_files = [
        DATABASE_PATH + '-wal',
        DATABASE_PATH + '-shm',
        DATABASE_PATH + '-journal'
    ]
    
    for lock_file in lock_files:
        if os.path.exists(lock_file):
            try:
                os.remove(lock_file)
                print(f"已清理锁文件: {os.path.basename(lock_file)}")
            except Exception as e:
                print(f"无法清理锁文件 {lock_file}: {e}")

def main():
    try:
        print("正在清理数据库锁文件...")
        _cleanup_lock_files()
        time.sleep(0.5)
        
        import pygame
        from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
        
        print("正在初始化游戏引擎...")
        
        from game_engine import GameEngine, game_engine
        from states import MainMenu, GameSelect, LevelSelect, GameHelp, StatsScreen
        from games import SudokuGame, SlidingGame, MemoryGame, ConnectGame, MinesweeperGame, SnakeGame, SokobanGame
        from level_manager import level_manager
        from database import db
        
        print("正在注册游戏状态...")
        
        main_menu = MainMenu(game_engine)
        game_select = GameSelect(game_engine)
        level_select = LevelSelect(game_engine)
        game_help = GameHelp(game_engine)
        stats_screen = StatsScreen(game_engine)
        
        sudoku_game = SudokuGame(game_engine)
        sliding_game = SlidingGame(game_engine)
        memory_game = MemoryGame(game_engine)
        connect_game = ConnectGame(game_engine)
        minesweeper_game = MinesweeperGame(game_engine)
        snake_game = SnakeGame(game_engine)
        sokoban_game = SokobanGame(game_engine)
        
        game_engine.register_state('menu', main_menu)
        game_engine.register_state('game_select', game_select)
        game_engine.register_state('level_select', level_select)
        game_engine.register_state('game_help', game_help)
        game_engine.register_state('stats', stats_screen)
        game_engine.register_state('sudoku', sudoku_game)
        game_engine.register_state('sliding', sliding_game)
        game_engine.register_state('memory', memory_game)
        game_engine.register_state('connect', connect_game)
        game_engine.register_state('minesweeper', minesweeper_game)
        game_engine.register_state('snake', snake_game)
        game_engine.register_state('sokoban', sokoban_game)
        
        print("正在初始化关卡数据...")
        db._ensure_game_types_exist()
        level_manager.ensure_default_levels()
        
        game_engine.change_state('menu')
        
        print("=" * 50)
        print("益智游戏平台已启动")
        print(f"窗口大小: {SCREEN_WIDTH}x{SCREEN_HEIGHT}")
        print(f"帧率: {FPS} FPS")
        print("=" * 50)
        print("游戏操作说明:")
        print("  数独: 点击格子后按数字键1-9输入")
        print("  滑动拼图: 点击数字或使用方向键移动")
        print("  记忆翻牌: 点击卡片翻牌配对")
        print("  连连看: 点击相同图案连接消除")
        print("  扫雷: 左键点击揭开格子，右键标记地雷")
        print("  贪吃蛇: 方向键或WASD控制蛇的移动")
        print("  推箱子: 方向键或WASD移动，Ctrl+Z撤销")
        print("=" * 50)
        
        game_engine.run()
        
    except pygame.error as e:
        print(f"Pygame 错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"程序错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
