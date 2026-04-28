import pygame
import random
import math
from typing import List, Tuple, Optional
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BG_TOP_COLOR, BG_BOTTOM_COLOR, ACCENT_COLOR


class Particle:
    SHAPE_CIRCLE = 0
    SHAPE_SQUARE = 1
    SHAPE_DIAMOND = 2
    SHAPE_STAR = 3
    
    def __init__(self, x: int, y: int, vx: float, vy: float, 
                 size: int, color: Tuple[int, int, int], alpha: int,
                 life: float, decay: float, shape: int = SHAPE_CIRCLE,
                 glow_size: int = 0, pulse_speed: float = 0.0):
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
        self.shape = shape
        self.glow_size = glow_size
        self.pulse_speed = pulse_speed
        self.pulse_phase = random.uniform(0, 6.28)
        self.rotation = random.uniform(0, 6.28)
        self.rotation_speed = random.uniform(-0.02, 0.02)
    
    def update(self, dt: float) -> bool:
        self.x += self.vx * dt / 16.0
        self.y += self.vy * dt / 16.0
        self.life -= self.decay * dt / 16.0
        
        if self.pulse_speed > 0:
            self.pulse_phase += self.pulse_speed * dt / 1000.0
        
        self.rotation += self.rotation_speed * dt / 16.0
        
        if self.x < -self.size * 2:
            self.x = SCREEN_WIDTH + self.size
        elif self.x > SCREEN_WIDTH + self.size * 2:
            self.x = -self.size
        
        if self.y < -self.size * 2:
            self.y = SCREEN_HEIGHT + self.size
        elif self.y > SCREEN_HEIGHT + self.size * 2:
            self.y = -self.size
        
        return self.life > 0
    
    def _get_pulse_factor(self) -> float:
        if self.pulse_speed <= 0:
            return 1.0
        return (math.sin(self.pulse_phase) + 1) / 2 * 0.4 + 0.6
    
    def render(self, screen: pygame.Surface):
        if self.life <= 0:
            return
        
        alpha_ratio = self.life / self.max_life
        pulse_factor = self._get_pulse_factor()
        current_alpha = int(self.alpha * alpha_ratio * pulse_factor)
        
        if current_alpha <= 0:
            return
        
        current_size = int(self.size * pulse_factor)
        
        if self.glow_size > 0:
            glow_layers = 3
            for i in range(glow_layers, 0, -1):
                glow_offset = self.glow_size * (i / glow_layers)
                glow_alpha = int(current_alpha * 0.15 * (i / glow_layers))
                glow_surface = pygame.Surface((current_size * 2 + int(glow_offset) * 2, 
                                               current_size * 2 + int(glow_offset) * 2), 
                                               pygame.SRCALPHA)
                
                center_x = current_size + int(glow_offset)
                center_y = current_size + int(glow_offset)
                glow_radius = current_size + int(glow_offset)
                
                pygame.draw.circle(
                    glow_surface,
                    (*self.color, glow_alpha),
                    (center_x, center_y),
                    glow_radius
                )
                
                screen.blit(glow_surface, 
                           (int(self.x - current_size - glow_offset), 
                            int(self.y - current_size - glow_offset)))
        
        surface_size = current_size * 2 + 4
        surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
        center_x = surface_size // 2
        center_y = surface_size // 2
        
        if self.shape == self.SHAPE_CIRCLE:
            pygame.draw.circle(
                surface,
                (*self.color, current_alpha),
                (center_x, center_y),
                current_size
            )
        
        elif self.shape == self.SHAPE_SQUARE:
            square_surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
            pygame.draw.rect(
                square_surface,
                (*self.color, current_alpha),
                (center_x - current_size, center_y - current_size, 
                 current_size * 2, current_size * 2),
                border_radius=2
            )
            
            rotated_square = pygame.transform.rotate(square_surface, math.degrees(self.rotation))
            new_rect = rotated_square.get_rect(center=(center_x, center_y))
            surface.blit(rotated_square, new_rect.topleft)
        
        elif self.shape == self.SHAPE_DIAMOND:
            points = [
                (center_x, center_y - current_size),
                (center_x + current_size, center_y),
                (center_x, center_y + current_size),
                (center_x - current_size, center_y)
            ]
            pygame.draw.polygon(
                surface,
                (*self.color, current_alpha),
                points
            )
        
        elif self.shape == self.SHAPE_STAR:
            star_surface = pygame.Surface((surface_size, surface_size), pygame.SRCALPHA)
            points = []
            for i in range(5):
                outer_angle = math.radians(i * 72 - 90)
                inner_angle = math.radians(i * 72 + 36 - 90)
                
                outer_x = center_x + current_size * math.cos(outer_angle)
                outer_y = center_y + current_size * math.sin(outer_angle)
                points.append((outer_x, outer_y))
                
                inner_x = center_x + current_size * 0.4 * math.cos(inner_angle)
                inner_y = center_y + current_size * 0.4 * math.sin(inner_angle)
                points.append((inner_x, inner_y))
            
            pygame.draw.polygon(
                star_surface,
                (*self.color, current_alpha),
                points
            )
            
            rotated_star = pygame.transform.rotate(star_surface, math.degrees(self.rotation))
            new_rect = rotated_star.get_rect(center=(center_x, center_y))
            surface.blit(rotated_star, new_rect.topleft)
        
        screen.blit(surface, (int(self.x - center_x), int(self.y - center_y)))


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
        self.max_particles = 180
        self.enabled = True
        self._connection_distance = 120
        
        self._color_palette = [
            (min(255, BG_TOP_COLOR[0] + 30), min(255, BG_TOP_COLOR[1] + 30), min(255, BG_TOP_COLOR[2] + 30)),
            (min(255, BG_TOP_COLOR[0] + 50), min(255, BG_TOP_COLOR[1] + 50), min(255, BG_TOP_COLOR[2] + 50)),
            (min(255, BG_BOTTOM_COLOR[0] + 20), min(255, BG_BOTTOM_COLOR[1] + 20), min(255, BG_BOTTOM_COLOR[2] + 20)),
            (min(255, ACCENT_COLOR[0] + 40), min(255, ACCENT_COLOR[1] + 40), min(255, ACCENT_COLOR[2] + 40)),
            (min(255, ACCENT_COLOR[0] + 20), min(255, ACCENT_COLOR[1] + 20), min(255, ACCENT_COLOR[2] + 60)),
            (255, 255, 255),
            (240, 248, 255),
            (200, 230, 255),
        ]
    
    def create_particle(self, x: Optional[int] = None, y: Optional[int] = None):
        if not self.enabled:
            return
        
        if len(self.particles) >= self.max_particles:
            return
        
        if x is None:
            x = random.randint(-50, SCREEN_WIDTH + 50)
        if y is None:
            y = random.randint(-50, SCREEN_HEIGHT + 50)
        
        color = random.choice(self._color_palette)
        
        size = random.randint(4, 12)
        
        alpha = random.randint(80, 200)
        
        life = random.uniform(200, 500)
        decay = random.uniform(0.2, 0.5)
        
        angle = random.uniform(0, 6.28)
        speed = random.uniform(0.5, 2.0)
        
        vx = math.cos(angle) * speed
        vy = math.sin(angle) * speed * 0.7
        
        shapes = [Particle.SHAPE_CIRCLE, Particle.SHAPE_CIRCLE, Particle.SHAPE_CIRCLE,
                  Particle.SHAPE_SQUARE, Particle.SHAPE_DIAMOND, Particle.SHAPE_STAR]
        shape = random.choice(shapes)
        
        glow_size = random.randint(2, 8) if random.random() < 0.6 else 0
        
        pulse_speed = random.uniform(1.0, 3.0) if random.random() < 0.7 else 0.0
        
        particle = Particle(x, y, vx, vy, size, color, alpha, life, decay, shape, glow_size, pulse_speed)
        self.particles.append(particle)
    
    def spawn_initial_particles(self):
        for _ in range(self.max_particles * 3 // 4):
            self.create_particle()
    
    def _draw_connections(self, screen: pygame.Surface):
        if len(self.particles) < 2:
            return
        
        particles_with_pos = [(p, p.x, p.y) for p in self.particles if p.life > 0]
        
        for i, (p1, x1, y1) in enumerate(particles_with_pos):
            for p2, x2, y2 in particles_with_pos[i + 1:]:
                dx = x2 - x1
                dy = y2 - y1
                distance = math.sqrt(dx * dx + dy * dy)
                
                if distance < self._connection_distance:
                    alpha_ratio = 1.0 - (distance / self._connection_distance)
                    
                    life_ratio1 = p1.life / p1.max_life
                    life_ratio2 = p2.life / p2.max_life
                    life_ratio = min(life_ratio1, life_ratio2)
                    
                    connection_alpha = int(40 * alpha_ratio * life_ratio)
                    
                    if connection_alpha > 5:
                        color = p1.color
                        pygame.draw.line(
                            screen,
                            (*color, connection_alpha),
                            (int(x1), int(y1)),
                            (int(x2), int(y2)),
                            1
                        )
    
    def update(self, dt: float):
        if not self.enabled:
            return
        
        spawn_chance = 0.6
        while random.random() < spawn_chance and len(self.particles) < self.max_particles:
            self.create_particle()
            spawn_chance *= 0.5
        
        self.particles = [p for p in self.particles if p.update(dt)]
    
    def render(self, screen: pygame.Surface):
        if not self.enabled:
            return
        
        self._draw_connections(screen)
        
        for particle in self.particles:
            particle.render(screen)
    
    def clear(self):
        self.particles.clear()


particle_system = ParticleSystem()
