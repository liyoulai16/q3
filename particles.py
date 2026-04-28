import pygame
import random
from typing import List, Tuple, Optional
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR


class Particle:
    def __init__(self, x: int, y: int, vx: float, vy: float, 
                 size: int, color: Tuple[int, int, int], alpha: int,
                 life: float, decay: float):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.size = size
        self.color = color
        self.alpha = alpha
        self.life = life
        self.max_life = life
        self.decay = decay
    
    def update(self, dt: float) -> bool:
        self.x += self.vx * dt / 16.0
        self.y += self.vy * dt / 16.0
        self.life -= self.decay * dt / 16.0
        return self.life > 0
    
    def render(self, screen: pygame.Surface):
        if self.life <= 0:
            return
        
        alpha_ratio = self.life / self.max_life
        current_alpha = int(self.alpha * alpha_ratio)
        
        if current_alpha <= 0:
            return
        
        surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            surface, 
            (*self.color, current_alpha), 
            (self.size, self.size), 
            self.size
        )
        screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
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
        self.particles: List[Particle] = []
        self.max_particles = 80
        self.enabled = True
    
    def create_particle(self, x: Optional[int] = None, y: Optional[int] = None):
        if not self.enabled:
            return
        
        if len(self.particles) >= self.max_particles:
            return
        
        if x is None:
            x = random.randint(0, SCREEN_WIDTH)
        if y is None:
            y = random.randint(0, SCREEN_HEIGHT)
        
        color_choices = [
            (min(255, BG_TOP_COLOR[0] + 20), min(255, BG_TOP_COLOR[1] + 20), min(255, BG_TOP_COLOR[2] + 20)),
            (min(255, BG_BOTTOM_COLOR[0] + 10), min(255, BG_BOTTOM_COLOR[1] + 10), min(255, BG_BOTTOM_COLOR[2] + 10)),
            (min(255, ACCENT_COLOR[0] + 30), min(255, ACCENT_COLOR[1] + 30), min(255, ACCENT_COLOR[2] + 30)),
            (255, 255, 255),
        ]
        color = random.choice(color_choices)
        
        size = random.randint(2, 5)
        alpha = random.randint(30, 80)
        life = random.uniform(100, 300)
        decay = random.uniform(0.3, 0.8)
        
        angle = random.uniform(0, 6.28)
        speed = random.uniform(0.2, 0.8)
        vx = random.choice([-1, 1]) * speed * random.uniform(0.5, 1.5)
        vy = random.choice([-1, 1]) * speed * random.uniform(0.3, 1.0)
        
        particle = Particle(x, y, vx, vy, size, color, alpha, life, decay)
        self.particles.append(particle)
    
    def spawn_initial_particles(self):
        for _ in range(self.max_particles // 2):
            self.create_particle()
    
    def update(self, dt: float):
        if not self.enabled:
            return
        
        spawn_chance = 0.3
        if random.random() < spawn_chance and len(self.particles) < self.max_particles:
            self.create_particle()
        
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def render(self, screen: pygame.Surface):
        if not self.enabled:
            return
        
        for particle in self.particles:
            particle.render(screen)
    
    def clear(self):
        self.particles.clear()


particle_system = ParticleSystem()
