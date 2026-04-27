from typing import Dict, List, Optional, Any, Callable
from abc import ABC, abstractmethod
from database import db
from config import GAME_TYPES, DIFFICULTY_LEVELS

class LevelGenerator(ABC):
    @abstractmethod
    def generate(self, difficulty: str = 'medium') -> Any:
        pass
    
    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass
    
    @abstractmethod
    def to_dict(self, data: Any) -> Dict:
        pass
    
    @abstractmethod
    def from_dict(self, data: Dict) -> Any:
        pass

class SudokuGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        base = 3
        side = base * base
        
        def pattern(r, c):
            return (base * (r % base) + r // base + c) % side
        
        def shuffle(s):
            return random.sample(s, len(s))
        
        r_base = range(base)
        rows = [g * base + r for g in shuffle(r_base) for r in shuffle(r_base)]
        cols = [g * base + c for g in shuffle(r_base) for c in shuffle(r_base)]
        nums = shuffle(range(1, base * base + 1))
        
        board = [[nums[pattern(r, c)] for c in cols] for r in rows]
        
        squares = side * side
        empties = {
            'easy': 30,
            'medium': 45,
            'hard': 55
        }.get(difficulty, 45)
        
        for p in random.sample(range(squares), empties):
            board[p // side][p % side] = 0
        
        solution = [[nums[pattern(r, c)] for c in cols] for r in rows]
        
        return {
            'board': board,
            'solution': solution,
            'initial': [[cell for cell in row] for row in board]
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        if 'board' not in data or 'solution' not in data:
            return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data

class SlidingPuzzleGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        size = {
            'easy': 3,
            'medium': 4,
            'hard': 5
        }.get(difficulty, 4)
        
        tiles = list(range(1, size * size)) + [0]
        
        moves = {
            'easy': 50,
            'medium': 100,
            'hard': 200
        }.get(difficulty, 100)
        
        empty_pos = size * size - 1
        
        for _ in range(moves):
            neighbors = []
            row = empty_pos // size
            col = empty_pos % size
            
            if row > 0:
                neighbors.append(empty_pos - size)
            if row < size - 1:
                neighbors.append(empty_pos + size)
            if col > 0:
                neighbors.append(empty_pos - 1)
            if col < size - 1:
                neighbors.append(empty_pos + 1)
            
            swap_pos = random.choice(neighbors)
            tiles[empty_pos], tiles[swap_pos] = tiles[swap_pos], tiles[empty_pos]
            empty_pos = swap_pos
        
        initial = list(range(1, size * size)) + [0]
        
        return {
            'tiles': tiles,
            'initial': initial,
            'size': size,
            'empty_pos': empty_pos
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        if 'tiles' not in data or 'size' not in data:
            return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data

class MemoryGameGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        pairs = {
            'easy': 6,
            'medium': 8,
            'hard': 12
        }.get(difficulty, 8)
        
        cards = []
        for i in range(1, pairs + 1):
            cards.extend([i, i])
        
        random.shuffle(cards)
        
        return {
            'cards': cards,
            'revealed': [False] * len(cards),
            'matched': [False] * len(cards),
            'pairs': pairs
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        if 'cards' not in data:
            return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data

class ConnectGameGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        rows = {
            'easy': 4,
            'medium': 6,
            'hard': 8
        }.get(difficulty, 6)
        
        cols = {
            'easy': 4,
            'medium': 6,
            'hard': 8
        }.get(difficulty, 6)
        
        total = rows * cols
        if total % 2 != 0:
            total -= 1
        
        pairs = total // 2
        tiles = []
        for i in range(1, pairs + 1):
            tiles.extend([i, i])
        
        while len(tiles) < rows * cols:
            tiles.append(0)
        
        random.shuffle(tiles)
        
        board = [tiles[i * cols:(i + 1) * cols] for i in range(rows)]
        
        return {
            'board': board,
            'rows': rows,
            'cols': cols
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        if 'board' not in data:
            return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data

class LevelManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.generators: Dict[str, LevelGenerator] = {
            'sudoku': SudokuGenerator(),
            'sliding': SlidingPuzzleGenerator(),
            'memory': MemoryGameGenerator(),
            'connect': ConnectGameGenerator()
        }
    
    def get_generator(self, game_type: str) -> Optional[LevelGenerator]:
        return self.generators.get(game_type)
    
    def generate_level(self, game_type: str, difficulty: str = 'medium', 
                        name: str = None) -> int:
        generator = self.get_generator(game_type)
        if not generator:
            raise ValueError(f"不支持的游戏类型: {game_type}")
        
        data = generator.generate(difficulty)
        
        if name is None:
            name = f"{GAME_TYPES.get(game_type, game_type)} - {DIFFICULTY_LEVELS.get(difficulty, difficulty)}"
        
        return db.save_level(game_type, name, difficulty, data, is_custom=False)
    
    def create_custom_level(self, game_type: str, name: str, data: Any,
                            difficulty: str = 'medium', creator_id: int = None) -> int:
        generator = self.get_generator(game_type)
        if not generator:
            raise ValueError(f"不支持的游戏类型: {game_type}")
        
        if not generator.validate(data):
            raise ValueError("关卡数据验证失败")
        
        return db.save_level(game_type, name, difficulty, data, is_custom=True, creator_id=creator_id)
    
    def get_levels(self, game_type: str = None, difficulty: str = None,
                   is_custom: bool = None) -> List[Dict]:
        return db.get_levels(game_type, difficulty, is_custom)
    
    def get_level(self, level_id: int) -> Optional[Dict]:
        return db.get_level(level_id)
    
    def get_level_count(self, game_type: str = None) -> int:
        levels = self.get_levels(game_type)
        return len(levels)
    
    def ensure_default_levels(self):
        from config import LEVELS_PER_GAME
        
        for game_type in GAME_TYPES.keys():
            levels = self.get_levels(game_type, is_custom=False)
            if len(levels) < LEVELS_PER_GAME:
                difficulties = ['easy', 'medium', 'medium', 'hard', 'hard']
                for i in range(len(levels), LEVELS_PER_GAME):
                    difficulty = difficulties[i] if i < len(difficulties) else 'medium'
                    level_name = f"{GAME_TYPES.get(game_type, '')} - 第{i+1}关"
                    self.generate_level(game_type, difficulty, level_name)

level_manager = LevelManager()
