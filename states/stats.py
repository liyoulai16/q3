import pygame
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_state import GameState
from config import (SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, GRAY, DARK_GRAY, BLUE, 
                    GAME_TYPES, BG_TOP_COLOR, BG_BOTTOM_COLOR)
from ui_components import Button, Label
from resource_manager import resource_manager
from game_engine import game_engine
from database import db
from level_manager import level_manager

class StatsScreen(GameState):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.ui_elements = []
        self._init_ui()
    
    def _init_ui(self):
        title_label = Label(
            x=SCREEN_WIDTH // 2 - 300, y=50, width=600, height=60,
            text="游戏统计", font_size=36
        )
        self.ui_elements.append(title_label)
        
        back_button = Button(
            x=20, y=20, width=100, height=40,
            text="返回", on_click=self._on_back_click
        )
        self.ui_elements.append(back_button)
        
        refresh_button = Button(
            x=SCREEN_WIDTH - 120, y=20, width=100, height=40,
            text="刷新", on_click=self._on_refresh_click
        )
        self.ui_elements.append(refresh_button)
    
    def _on_back_click(self):
        self.game_engine.change_state('menu')
    
    def _on_refresh_click(self):
        pass
    
    def handle_event(self, event):
        for element in self.ui_elements:
            element.handle_event(event)
    
    def update(self, dt):
        for element in self.ui_elements:
            element.update(dt)
    
    def render(self):
        resource_manager.draw_gradient_background(self.screen, BG_TOP_COLOR, BG_BOTTOM_COLOR)
        
        for element in self.ui_elements:
            element.render(self.screen)
        
        self._render_stats()
    
    def _render_stats(self):
        y = 120
        line_height = 35
        
        total_levels = level_manager.get_level_count()
        custom_levels = len(level_manager.get_levels(is_custom=True))
        
        stats_items = [
            ("总关卡数", str(total_levels)),
            ("自定义关卡数", str(custom_levels)),
        ]
        
        for label, value in stats_items:
            text = resource_manager.render_text(f"{label}: {value}", 24, BLACK)
            if text:
                self.screen.blit(text, (80, y))
            y += line_height
        
        y += 20
        
        game_stats_label = resource_manager.render_text("各游戏完成情况:", 24, BLUE)
        if game_stats_label:
            self.screen.blit(game_stats_label, (80, y))
        y += line_height + 10
        
        for game_key, game_name in GAME_TYPES.items():
            levels = level_manager.get_levels(game_key, is_custom=False)
            completed = 0
            
            if game_engine.current_player_id:
                progress = db.get_player_progress(game_engine.current_player_id)
                level_ids = [l['id'] for l in levels]
                
                for p in progress:
                    if p['level_id'] in level_ids and p['is_completed']:
                        completed += 1
            
            text = resource_manager.render_text(
                f"{game_name}: {completed}/{len(levels)} 已完成", 22, DARK_GRAY
            )
            if text:
                self.screen.blit(text, (100, y))
            y += line_height
        
        y += 20
        
        if game_engine.current_player_id:
            player_progress = db.get_player_progress(game_engine.current_player_id)
            
            if player_progress:
                best_time_label = resource_manager.render_text("最佳记录:", 24, BLUE)
                if best_time_label:
                    self.screen.blit(best_time_label, (80, y))
                y += line_height + 10
                
                completed_progress = [p for p in player_progress if p['is_completed']]
                completed_progress.sort(key=lambda x: x['best_time'] if x['best_time'] else 999999)
                
                for i, p in enumerate(completed_progress[:5]):
                    time_str = self._format_time(p['best_time']) if p['best_time'] else "--:--"
                    text = resource_manager.render_text(
                        f"{i+1}. {p['level_name']} - {time_str}", 20, DARK_GRAY
                    )
                    if text:
                        self.screen.blit(text, (100, y))
                    y += line_height - 5
            else:
                no_progress_label = resource_manager.render_text(
                    "暂无游戏记录，开始游戏吧！", 24, GRAY
                )
                if no_progress_label:
                    text_rect = no_progress_label.get_rect(center=(SCREEN_WIDTH // 2, y + 30))
                    self.screen.blit(no_progress_label, text_rect)
    
    def _format_time(self, seconds: int) -> str:
        if not seconds:
            return "--:--"
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes:02d}:{secs:02d}"
    
    def on_enter(self, previous_state: GameState = None):
        pass
    
    def on_exit(self):
        pass
