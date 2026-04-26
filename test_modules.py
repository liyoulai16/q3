import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_module(name, import_func):
    try:
        print(f"Testing {name}...", end=" ", flush=True)
        import_func()
        print("OK")
        return True
    except Exception as e:
        print(f"FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("=" * 50)
    print("Puzzle Game Platform - Module Test")
    print("=" * 50)
    
    all_passed = True
    
    all_passed = test_module("config", lambda: __import__("config")) and all_passed
    
    def test_database():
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
                    print(f"(Cleaned: {os.path.basename(lock_file)})", end=" ", flush=True)
                except:
                    pass
        
        import database
        db = database.get_db()
        db._ensure_connected()
    
    all_passed = test_module("database", test_database) and all_passed
    
    all_passed = test_module("resource_manager", lambda: __import__("resource_manager")) and all_passed
    
    all_passed = test_module("ui_components", lambda: __import__("ui_components")) and all_passed
    
    all_passed = test_module("game_state", lambda: __import__("game_state")) and all_passed
    
    all_passed = test_module("game_base", lambda: __import__("game_base")) and all_passed
    
    all_passed = test_module("level_manager", lambda: __import__("level_manager")) and all_passed
    
    def test_game_engine():
        import pygame
        pygame.init()
        from game_engine import GameEngine
        
        from game_engine import game_engine
        game_engine._init_player()
    
    all_passed = test_module("game_engine", test_game_engine) and all_passed
    
    print("\n" + "=" * 50)
    if all_passed:
        print("All modules passed!")
    else:
        print("Some modules failed!")
    print("=" * 50)
    
    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
