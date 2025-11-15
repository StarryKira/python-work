import random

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

        # 根据类型设置不同颜色
        if self.power_type == 'shield':
            self.image = pygame.Surface((size, size))
            self.image.fill((0, 0, 255))  # 蓝色
        elif self.power_type == 'speed':
            self.image = pygame.Surface((size, size))
            self.image.fill((0, 255, 0))  # 绿色
        elif self.power_type == 'multishot':
            self.image = pygame.Surface((size, size))
            self.image.fill((255, 0, 255))  # 紫色
        else:  # scatter
            self.image = pygame.Surface((size, size))
            self.image.fill(self.settings.powerup_color)

        self.rect = self.image.get_rect()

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