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


class MinesweeperGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        configs = {
            'easy': {'rows': 9, 'cols': 9, 'mines': 10},
            'medium': {'rows': 12, 'cols': 12, 'mines': 25},
            'hard': {'rows': 16, 'cols': 16, 'mines': 50}
        }
        
        config = configs.get(difficulty, configs['medium'])
        rows = config['rows']
        cols = config['cols']
        mine_count = config['mines']
        
        board = [[0 for _ in range(cols)] for _ in range(rows)]
        revealed = [[False for _ in range(cols)] for _ in range(rows)]
        flagged = [[False for _ in range(cols)] for _ in range(rows)]
        
        mine_positions = set()
        while len(mine_positions) < mine_count:
            r = random.randint(0, rows - 1)
            c = random.randint(0, cols - 1)
            mine_positions.add((r, c))
        
        for r, c in mine_positions:
            board[r][c] = -1
        
        for r in range(rows):
            for c in range(cols):
                if board[r][c] == -1:
                    continue
                count = 0
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < rows and 0 <= nc < cols:
                            if board[nr][nc] == -1:
                                count += 1
                board[r][c] = count
        
        return {
            'board': board,
            'revealed': revealed,
            'flagged': flagged,
            'rows': rows,
            'cols': cols,
            'mine_count': mine_count,
            'flag_count': 0
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        required_keys = ['board', 'rows', 'cols', 'mine_count']
        for key in required_keys:
            if key not in data:
                return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data


class SnakeGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        configs = {
            'easy': {'board_width': 20, 'board_height': 15, 'target_apples': 5, 'difficulty': 'easy'},
            'medium': {'board_width': 25, 'board_height': 20, 'target_apples': 10, 'difficulty': 'medium'},
            'hard': {'board_width': 30, 'board_height': 22, 'target_apples': 15, 'difficulty': 'hard'}
        }
        
        config = configs.get(difficulty, configs['medium'])
        
        return {
            'board_width': config['board_width'],
            'board_height': config['board_height'],
            'target_apples': config['target_apples'],
            'difficulty': config['difficulty']
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        required_keys = ['board_width', 'board_height', 'target_apples', 'difficulty']
        for key in required_keys:
            if key not in data:
                return False
        return True
    
    def to_dict(self, data: Any) -> Dict:
        return data
    
    def from_dict(self, data: Dict) -> Any:
        return data


class SokobanGenerator(LevelGenerator):
    def generate(self, difficulty: str = 'medium') -> Any:
        import random
        
        levels = {
            'easy': [
                {
                    'board': [
                        [1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 1],
                        [1, 0, 3, 0, 0, 0, 1],
                        [1, 0, 0, 2, 4, 0, 1],
                        [1, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1]
                    ],
                    'player_pos': (3, 3),
                    'boxes': [(2, 2)],
                    'targets': [(3, 4)]
                },
                {
                    'board': [
                        [1, 1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 2, 3, 0, 4, 0, 1],
                        [1, 0, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1, 1]
                    ],
                    'player_pos': (2, 2),
                    'boxes': [(2, 3)],
                    'targets': [(2, 5)]
                }
            ],
            'medium': [
                {
                    'board': [
                        [1, 1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 0, 3, 0, 0, 0, 1],
                        [1, 0, 0, 0, 0, 3, 0, 1],
                        [1, 0, 4, 2, 4, 0, 0, 1],
                        [1, 0, 0, 0, 0, 4, 0, 1],
                        [1, 0, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1, 1]
                    ],
                    'player_pos': (4, 3),
                    'boxes': [(2, 3), (3, 5)],
                    'targets': [(4, 2), (4, 4), (5, 5)]
                },
                {
                    'board': [
                        [0, 1, 1, 1, 1, 1, 0],
                        [1, 1, 0, 0, 0, 1, 1],
                        [1, 0, 0, 3, 0, 0, 1],
                        [1, 0, 3, 2, 3, 0, 1],
                        [1, 0, 0, 4, 4, 4, 1],
                        [1, 1, 0, 0, 0, 1, 1],
                        [0, 1, 1, 1, 1, 1, 0]
                    ],
                    'player_pos': (3, 3),
                    'boxes': [(2, 3), (3, 2), (3, 4)],
                    'targets': [(4, 3), (4, 4), (4, 5)]
                }
            ],
            'hard': [
                {
                    'board': [
                        [1, 1, 1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 1, 0, 0, 0, 1],
                        [1, 0, 3, 0, 0, 0, 3, 0, 1],
                        [1, 0, 0, 0, 2, 0, 0, 0, 1],
                        [1, 0, 3, 0, 0, 0, 3, 0, 1],
                        [1, 0, 0, 0, 4, 4, 0, 0, 1],
                        [1, 0, 0, 4, 4, 0, 0, 0, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1, 1, 1]
                    ],
                    'player_pos': (3, 4),
                    'boxes': [(2, 2), (2, 6), (4, 2), (4, 6)],
                    'targets': [(5, 4), (5, 5), (6, 3), (6, 4)]
                },
                {
                    'board': [
                        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 0, 1, 1, 0, 1, 1, 0, 0, 1],
                        [1, 0, 1, 3, 0, 3, 1, 0, 0, 1],
                        [1, 0, 0, 0, 2, 0, 0, 4, 0, 1],
                        [1, 0, 1, 3, 0, 3, 1, 4, 0, 1],
                        [1, 0, 1, 1, 0, 1, 1, 0, 0, 1],
                        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
                    ],
                    'player_pos': (4, 4),
                    'boxes': [(3, 3), (3, 5), (5, 3), (5, 5)],
                    'targets': [(4, 7), (5, 7)]
                }
            ]
        }
        
        level_list = levels.get(difficulty, levels['medium'])
        selected_level = random.choice(level_list)
        
        return {
            'board': selected_level['board'],
            'player_pos': selected_level['player_pos'],
            'boxes': selected_level['boxes'],
            'targets': selected_level['targets']
        }
    
    def validate(self, data: Any) -> bool:
        if not isinstance(data, dict):
            return False
        required_keys = ['board', 'player_pos', 'boxes', 'targets']
        for key in required_keys:
            if key not in data:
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
            'connect': ConnectGameGenerator(),
            'minesweeper': MinesweeperGenerator(),
            'snake': SnakeGenerator(),
            'sokoban': SokobanGenerator()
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
