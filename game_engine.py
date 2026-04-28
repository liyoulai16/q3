import pygame
import sys
from typing import Optional
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WHITE
from game_state import StateManager
from resource_manager import resource_manager
from particles import particle_system

class GameEngine:
    _instance = None
    _db = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, title: str = "益智游戏平台"):
        if self._initialized:
            return
        self._initialized = True
        
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(title)
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False
        
        self.state_manager = StateManager()
        self.current_player_id: Optional[int] = None
        self.current_level: Optional[dict] = None
        self.custom_config: Optional[dict] = None
        
        self._db_initialized = False
        
        particle_system.spawn_initial_particles()
    
    def _get_db(self):
        if GameEngine._db is None:
            from database import db
            GameEngine._db = db
        return GameEngine._db
    
    def _init_player(self):
        if not self._db_initialized:
            db = self._get_db()
            self.current_player_id = db.create_player("默认玩家")
            self._db_initialized = True
    
    def register_state(self, name: str, state):
        self.state_manager.register_state(name, state)
    
    def change_state(self, name: str):
        self.state_manager.change_state(name)
    
    def get_state(self, name: str):
        return self.state_manager.get_state(name)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.on_escape()
            
            self.state_manager.handle_event(event)
    
    def on_escape(self):
        pass
    
    def update(self, dt):
        particle_system.update(dt)
        if not self.paused:
            self.state_manager.update(dt)
    
    def render(self):
        self.screen.fill(WHITE)
        self.state_manager.render()
        pygame.display.flip()
    
    def run(self):
        self._init_player()
        
        last_time = pygame.time.get_ticks()
        
        while self.running:
            current_time = pygame.time.get_ticks()
            dt = current_time - last_time
            last_time = current_time
            
            self.handle_events()
            self.update(dt)
            self.render()
            
            self.clock.tick(FPS)
        
        self.quit()
    
    def pause(self):
        self.paused = True
    
    def resume(self):
        self.paused = False
    
    def quit(self):
        self.running = False
        
        if GameEngine._db is not None:
            GameEngine._db.close()
        
        pygame.quit()
        sys.exit()
    
    def set_player(self, player_id: int):
        self.current_player_id = player_id
    
    def set_level(self, level: dict):
        self.current_level = level
    
    def save_progress(self, time_spent: int = None, score: int = None, is_completed: bool = False):
        if self.current_player_id and self.current_level and GameEngine._db is not None:
            GameEngine._db.save_progress(
                self.current_player_id,
                self.current_level['id'],
                time_spent,
                score,
                is_completed
            )

game_engine = GameEngine()
