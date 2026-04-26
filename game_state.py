from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class GameState(ABC):
    def __init__(self, game_engine):
        self.game_engine = game_engine
        self.screen = game_engine.screen
    
    @abstractmethod
    def handle_event(self, event):
        pass
    
    @abstractmethod
    def update(self, dt):
        pass
    
    @abstractmethod
    def render(self):
        pass
    
    @abstractmethod
    def on_enter(self, previous_state: 'GameState' = None):
        pass
    
    @abstractmethod
    def on_exit(self):
        pass

class StateManager:
    def __init__(self):
        self.states: Dict[str, GameState] = {}
        self.current_state: Optional[GameState] = None
        self.previous_state: Optional[GameState] = None
    
    def register_state(self, name: str, state: GameState):
        self.states[name] = state
    
    def get_state(self, name: str) -> Optional[GameState]:
        return self.states.get(name)
    
    def change_state(self, name: str):
        if name in self.states:
            if self.current_state:
                self.current_state.on_exit()
            
            self.previous_state = self.current_state
            self.current_state = self.states[name]
            self.current_state.on_enter(self.previous_state)
    
    def handle_event(self, event):
        if self.current_state:
            self.current_state.handle_event(event)
    
    def update(self, dt):
        if self.current_state:
            self.current_state.update(dt)
    
    def render(self):
        if self.current_state:
            self.current_state.render()
