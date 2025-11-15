import random
import math

import pygame
from pygame.math import Vector2
from pygame.sprite import Sprite


class PowerUp(Sprite):
    """Randomly moving power-up that grants various power-ups."""

    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = self.screen.get_rect()

        # 随机选择道具类型
        self.power_type = random.choice(['scatter', 'shield', 'speed', 'multishot'])
        size = self.settings.powerup_size

        # 创建漂亮的道具图标
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # 根据类型设置不同外观
        if self.power_type == 'shield':
            # 蓝色护盾
            self._draw_shield_icon(size)
            self.color = (100, 150, 255)
            self.glow_color = (50, 100, 200)
            self.label = "SHIELD"
        elif self.power_type == 'speed':
            # 绿色速度
            self._draw_speed_icon(size)
            self.color = (100, 255, 100)
            self.glow_color = (50, 200, 50)
            self.label = "SPEED"
        elif self.power_type == 'multishot':
            # 紫色多重射击
            self._draw_multishot_icon(size)
            self.color = (255, 100, 255)
            self.glow_color = (200, 50, 200)
            self.label = "MULTI"
        else:  # scatter
            # 金色散射
            self._draw_scatter_icon(size)
            self.color = (255, 215, 0)
            self.glow_color = (200, 165, 0)
            self.label = "SCATTER"

        self.rect = self.image.get_rect()
        
        # 动画效果
        self.angle = 0
        self.pulse = 0

        # Place the power-up at a random location within the screen bounds.
        self.rect.x = random.randint(0, self.screen_rect.width - size)
        self.rect.y = random.randint(0, self.screen_rect.height - size)

        # Store precise position values for smooth movement.
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # Initialize random movement state.
        self.velocity = Vector2()
        self._set_random_velocity()
        current_time = pygame.time.get_ticks()
        self.next_direction_change = (
            current_time + self.settings.powerup_direction_change_interval
        )

    def _draw_shield_icon(self, size):
        """Draw a shield icon"""
        center = size // 2
        # Outer glow
        pygame.draw.circle(self.image, (50, 100, 200, 100), (center, center), size // 2)
        # Shield shape
        points = [(center, size - 5), (5, center), (center, 5), (size - 5, center)]
        pygame.draw.polygon(self.image, (100, 150, 255), points)
        pygame.draw.polygon(self.image, (150, 200, 255), points, 3)
        # Inner highlight
        pygame.draw.circle(self.image, (200, 220, 255, 150), (center, center), size // 4)
    
    def _draw_speed_icon(self, size):
        """Draw a speed/lightning icon"""
        center = size // 2
        # Outer glow
        pygame.draw.circle(self.image, (50, 200, 50, 100), (center, center), size // 2)
        # Lightning bolt
        points = [(center + 3, 5), (center - 2, center), (center + 5, center), (center - 3, size - 5)]
        pygame.draw.polygon(self.image, (100, 255, 100), points)
        pygame.draw.polygon(self.image, (200, 255, 200), points, 2)
        # Arrows
        for i in range(3):
            y = 8 + i * 8
            pygame.draw.line(self.image, (150, 255, 150), (center - 8, y), (center - 5, y + 3), 2)
            pygame.draw.line(self.image, (150, 255, 150), (center - 8, y), (center - 5, y - 3), 2)
    
    def _draw_multishot_icon(self, size):
        """Draw a multishot icon"""
        center = size // 2
        # Outer glow
        pygame.draw.circle(self.image, (200, 50, 200, 100), (center, center), size // 2)
        # Three bullets
        for offset in [-6, 0, 6]:
            pygame.draw.rect(self.image, (255, 100, 255), 
                           (center + offset - 2, 8, 4, 14), border_radius=2)
            pygame.draw.circle(self.image, (255, 150, 255), (center + offset, 8), 3)
        # Star burst
        for angle in range(0, 360, 45):
            x = center + int(math.cos(math.radians(angle)) * 10)
            y = center + int(math.sin(math.radians(angle)) * 10)
            pygame.draw.line(self.image, (255, 150, 255), (center, center), (x, y), 2)
    
    def _draw_scatter_icon(self, size):
        """Draw a scatter/star icon"""
        center = size // 2
        # Outer glow
        pygame.draw.circle(self.image, (200, 165, 0, 100), (center, center), size // 2)
        # Star shape
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            radius = (size // 2 - 5) if i % 2 == 0 else (size // 4)
            x = center + int(math.cos(angle) * radius)
            y = center + int(math.sin(angle) * radius)
            points.append((x, y))
        pygame.draw.polygon(self.image, (255, 215, 0), points)
        pygame.draw.polygon(self.image, (255, 255, 150), points, 2)
        # Center circle
        pygame.draw.circle(self.image, (255, 255, 200), (center, center), 5)
    
    def draw(self, screen):
        """Draw powerup with label"""
        # Draw the icon
        screen.blit(self.image, self.rect)
        
        # Draw label below icon
        font = pygame.font.SysFont('arial', 12, bold=True)
        label_surface = font.render(self.label, True, self.color)
        label_rect = label_surface.get_rect()
        label_rect.centerx = self.rect.centerx
        label_rect.top = self.rect.bottom + 2
        
        # Draw label background
        bg_rect = label_rect.inflate(6, 2)
        s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), s.get_rect(), border_radius=3)
        screen.blit(s, bg_rect)
        
        screen.blit(label_surface, label_rect)
    
    def _set_random_velocity(self):
        """Assign a new random velocity vector."""
        speed = self.settings.powerup_speed
        if speed <= 0:
            self.velocity = Vector2()
            return

        # Avoid zero-length vectors by re-rolling until we get a magnitude.
        direction = Vector2()
        while direction.length_squared() == 0:
            direction.x = random.uniform(-1, 1)
            direction.y = random.uniform(-1, 1)
        self.velocity = direction.normalize() * speed

    def update(self):
        """Move the power-up and keep it within the screen."""
        current_time = pygame.time.get_ticks()
        if current_time >= self.next_direction_change:
            self._set_random_velocity()
            self.next_direction_change = (
                current_time + self.settings.powerup_direction_change_interval
            )

        self.x += self.velocity.x
        self.y += self.velocity.y

        # Bounce off horizontal edges.
        if self.x < 0:
            self.x = 0
            self.velocity.x *= -1
        elif self.x + self.rect.width > self.screen_rect.width:
            self.x = self.screen_rect.width - self.rect.width
            self.velocity.x *= -1

        # Bounce off vertical edges.
        if self.y < 0:
            self.y = 0
            self.velocity.y *= -1
        elif self.y + self.rect.height > self.screen_rect.height:
            self.y = self.screen_rect.height - self.rect.height
            self.velocity.y *= -1

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)