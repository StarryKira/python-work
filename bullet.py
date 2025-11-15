import pygame
from pygame.math import Vector2
from pygame.sprite import Sprite


class Bullet(Sprite):
    """A class to manage bullets fired from the ship."""

    def __init__(self, ai_game, direction=None):
        """Create a bullet object at the ship's current position."""
        super().__init__()
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color

        # Create a bullet rect at (0, 0) and then set correct position.
        self.rect = pygame.Rect(0, 0, self.settings.bullet_width,
            self.settings.bullet_height)
        self.rect.midtop = ai_game.ship.rect.midtop

        # Store the bullet's position as floats for fine-grained movement.
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        direction_vector = Vector2(direction) if direction is not None else Vector2(0, -1)
        if direction_vector.length_squared() == 0:
            direction_vector = Vector2(0, -1)
        self.velocity = direction_vector.normalize() * self.settings.bullet_speed

    def update(self):
        """Move the bullet based on its velocity."""
        self.x += self.velocity.x
        self.y += self.velocity.y
        self.rect.x = self.x
        self.rect.y = self.y

    def off_screen(self):
        """Return True if the bullet has left the visible screen."""
        return not self.screen_rect.colliderect(self.rect)

    def draw_bullet(self):
        """Draw the bullet to the screen."""
        pygame.draw.rect(self.screen, self.color, self.rect)
