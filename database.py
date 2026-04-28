import sqlite3
import json
import os
import time
import atexit
from datetime import datetime
from typing import Dict, List, Any, Optional
from config import DATABASE_PATH

class DatabaseManager:
    _instance = None
    _db_initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
            cls._instance._connection = None
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._connection = None
    
    def _cleanup_lock_files(self):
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
    
    def _close_connection(self):
        if self._connection is not None:
            try:
                self._connection.close()
            except Exception:
                pass
            self._connection = None
    
    def _connect(self):
        max_retries = 10
        last_error = None
        
        for attempt in range(max_retries):
            try:
                self._force_cleanup_all()
                
                self._connection = sqlite3.connect(
                    DATABASE_PATH, 
                    check_same_thread=False,
                    timeout=60.0
                )
                self._connection.row_factory = sqlite3.Row
                
                if not DatabaseManager._db_initialized:
                    self._init_tables_safe()
                    DatabaseManager._db_initialized = True
                else:
                    self._connection.isolation_level = None
                
                return
            except sqlite3.OperationalError as e:
                last_error = e
                err_msg = str(e).lower()
                if 'database is locked' in err_msg or 'unable to open database' in err_msg:
                    if attempt < max_retries - 1:
                        print(f"数据库连接失败，正在重试... (第 {attempt + 1}/{max_retries} 次)")
                        self._close_connection()
                        self._force_cleanup_all()
                        time.sleep(1.0)
                        continue
                raise
            except sqlite3.Error as e:
                last_error = e
                print(f"数据库连接错误: {e}")
                raise
        
        raise last_error
    
    def _force_cleanup_all(self):
        self._close_connection()
        
        import gc
        gc.collect()
        
        self._cleanup_lock_files()
    
    def _init_tables_safe(self):
        cursor = self._connection.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_played TIMESTAMP
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS game_types (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            is_active INTEGER DEFAULT 1
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS levels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_type_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            difficulty TEXT DEFAULT 'medium',
            data TEXT NOT NULL,
            is_custom INTEGER DEFAULT 0,
            creator_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (game_type_id) REFERENCES game_types (id),
            FOREIGN KEY (creator_id) REFERENCES players (id)
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS player_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            level_id INTEGER NOT NULL,
            best_time INTEGER,
            best_score INTEGER,
            is_completed INTEGER DEFAULT 0,
            completed_at TIMESTAMP,
            FOREIGN KEY (player_id) REFERENCES players (id),
            FOREIGN KEY (level_id) REFERENCES levels (id),
            UNIQUE(player_id, level_id)
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT NOT NULL UNIQUE,
            value TEXT
        )
        ''')
        
        self._init_game_types(cursor)
        self._connection.commit()
        
        self._connection.isolation_level = None
    
    def _ensure_game_types_exist(self):
        self._ensure_connected()
        cursor = self._connection.cursor()
        self._init_game_types(cursor)
        self._connection.commit()
    
    def _init_tables(self):
        cursor = self._connection.cursor()
        
        cursor.execute('BEGIN EXCLUSIVE')
        
        try:
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_played TIMESTAMP
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                is_active INTEGER DEFAULT 1
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS levels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_type_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                difficulty TEXT DEFAULT 'medium',
                data TEXT NOT NULL,
                is_custom INTEGER DEFAULT 0,
                creator_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (game_type_id) REFERENCES game_types (id),
                FOREIGN KEY (creator_id) REFERENCES players (id)
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS player_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                level_id INTEGER NOT NULL,
                best_time INTEGER,
                best_score INTEGER,
                is_completed INTEGER DEFAULT 0,
                completed_at TIMESTAMP,
                FOREIGN KEY (player_id) REFERENCES players (id),
                FOREIGN KEY (level_id) REFERENCES levels (id),
                UNIQUE(player_id, level_id)
            )
            ''')
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT NOT NULL UNIQUE,
                value TEXT
            )
            ''')
            
            self._init_game_types(cursor)
            self._connection.commit()
        except Exception as e:
            self._connection.rollback()
            raise
    
    def _init_game_types(self, cursor):
        game_types = [
            ('sudoku', '经典数独游戏，填充数字1-9使每行每列不重复'),
            ('sliding', '滑动拼图游戏，将数字块按顺序排列'),
            ('memory', '记忆翻牌游戏，找出所有配对的卡片'),
            ('connect', '连连看游戏，连接相同图案消除'),
            ('minesweeper', '经典扫雷游戏，左键揭开格子，右键标记地雷'),
            ('snake', '经典贪吃蛇游戏，方向键控制蛇移动吃苹果'),
            ('sokoban', '推箱子游戏，将所有箱子推到目标位置')
        ]
        
        for name, description in game_types:
            try:
                cursor.execute('''
                INSERT OR IGNORE INTO game_types (name, description)
                VALUES (?, ?)
                ''', (name, description))
            except sqlite3.IntegrityError:
                pass
    
    def _ensure_connected(self):
        if self._connection is None:
            self._connect()
    
    def get_game_type_id(self, game_type: str) -> Optional[int]:
        self._ensure_connected()
        cursor = self._connection.cursor()
        cursor.execute('SELECT id FROM game_types WHERE name = ?', (game_type,))
        result = cursor.fetchone()
        return result['id'] if result else None
    
    def create_player(self, name: str) -> int:
        self._ensure_connected()
        cursor = self._connection.cursor()
        try:
            cursor.execute('BEGIN')
            cursor.execute('''
            INSERT INTO players (name, created_at)
            VALUES (?, ?)
            ''', (name, datetime.now()))
            self._connection.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            self._connection.rollback()
            cursor.execute('SELECT id FROM players WHERE name = ?', (name,))
            return cursor.fetchone()['id']
    
    def get_player(self, player_id: int) -> Optional[Dict]:
        self._ensure_connected()
        cursor = self._connection.cursor()
        cursor.execute('SELECT * FROM players WHERE id = ?', (player_id,))
        result = cursor.fetchone()
        return dict(result) if result else None
    
    def save_level(self, game_type: str, name: str, difficulty: str, 
                   data: Any, is_custom: bool = False, creator_id: int = None) -> int:
        self._ensure_connected()
        game_type_id = self.get_game_type_id(game_type)
        if not game_type_id:
            raise ValueError(f"无效的游戏类型: {game_type}")
        
        cursor = self._connection.cursor()
        cursor.execute('BEGIN')
        try:
            cursor.execute('''
            INSERT INTO levels (game_type_id, name, difficulty, data, is_custom, creator_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (game_type_id, name, difficulty, json.dumps(data), 
                  1 if is_custom else 0, creator_id, datetime.now()))
            self._connection.commit()
            return cursor.lastrowid
        except Exception:
            self._connection.rollback()
            raise
    
    def get_levels(self, game_type: str = None, difficulty: str = None, 
                   is_custom: bool = None) -> List[Dict]:
        self._ensure_connected()
        cursor = self._connection.cursor()
        query = '''
        SELECT l.*, gt.name as game_type_name
        FROM levels l
        JOIN game_types gt ON l.game_type_id = gt.id
        WHERE 1=1
        '''
        params = []
        
        if game_type:
            query += ' AND gt.name = ?'
            params.append(game_type)
        
        if difficulty:
            query += ' AND l.difficulty = ?'
            params.append(difficulty)
        
        if is_custom is not None:
            query += ' AND l.is_custom = ?'
            params.append(1 if is_custom else 0)
        
        cursor.execute(query, params)
        levels = []
        for row in cursor.fetchall():
            level = dict(row)
            try:
                level['data'] = json.loads(level['data'])
            except (json.JSONDecodeError, TypeError):
                pass
            levels.append(level)
        return levels
    
    def get_level(self, level_id: int) -> Optional[Dict]:
        self._ensure_connected()
        cursor = self._connection.cursor()
        cursor.execute('''
        SELECT l.*, gt.name as game_type_name
        FROM levels l
        JOIN game_types gt ON l.game_type_id = gt.id
        WHERE l.id = ?
        ''', (level_id,))
        result = cursor.fetchone()
        if result:
            level = dict(result)
            level['data'] = json.loads(level['data'])
            return level
        return None
    
    def save_progress(self, player_id: int, level_id: int, 
                      time_spent: int = None, score: int = None, 
                      is_completed: bool = False):
        self._ensure_connected()
        cursor = self._connection.cursor()
        cursor.execute('BEGIN')
        
        try:
            cursor.execute('''
            SELECT * FROM player_progress 
            WHERE player_id = ? AND level_id = ?
            ''', (player_id, level_id))
            existing = cursor.fetchone()
            
            if existing:
                updates = []
                params = []
                
                if time_spent is not None:
                    if existing['best_time'] is None or time_spent < existing['best_time']:
                        updates.append('best_time = ?')
                        params.append(time_spent)
                
                if score is not None:
                    if existing['best_score'] is None or score > existing['best_score']:
                        updates.append('best_score = ?')
                        params.append(score)
                
                if is_completed:
                    updates.append('is_completed = 1')
                    updates.append('completed_at = ?')
                    params.append(datetime.now())
                
                if updates:
                    query = f'''
                    UPDATE player_progress 
                    SET {', '.join(updates)}
                    WHERE player_id = ? AND level_id = ?
                    '''
                    params.extend([player_id, level_id])
                    cursor.execute(query, params)
            else:
                cursor.execute('''
                    INSERT INTO player_progress 
                    (player_id, level_id, best_time, best_score, is_completed, completed_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ''', (player_id, level_id, time_spent, score, 
                          1 if is_completed else 0, 
                          datetime.now() if is_completed else None))
            
            self._connection.commit()
        except Exception:
            self._connection.rollback()
            raise
    
    def get_player_progress(self, player_id: int) -> List[Dict]:
        self._ensure_connected()
        cursor = self._connection.cursor()
        cursor.execute('''
            SELECT pp.*, l.name as level_name, gt.name as game_type_name
            FROM player_progress pp
            JOIN levels l ON pp.level_id = l.id
            JOIN game_types gt ON l.game_type_id = gt.id
            WHERE pp.player_id = ?
            ''', (player_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        if self._connection is not None:
            try:
                self._connection.close()
            except Exception:
                pass
            self._connection = None

def _close_db():
    if DatabaseManager._instance is not None:
        DatabaseManager._instance.close()

atexit.register(_close_db)

_db_instance = None

def get_db():
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance

def init_database():
    db = get_db()
    db._ensure_connected()
    return db

class _LazyDB:
    def __getattr__(self, name):
        db = get_db()
        return getattr(db, name)
    
    def __setattr__(self, name, value):
        if name.startswith('_'):
            super().__setattr__(name, value)
        else:
            db = get_db()
            setattr(db, name, value)

db = _LazyDB()
