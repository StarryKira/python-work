import pygame
from pygame.math import Vector2
from pygame.sprite import Sprite
import math


class Bullet(Sprite):
    """A class to manage bullets fired from the ship."""

    def __init__(self, ai_game, direction=None, ship=None):
        """Create a bullet object at the ship's current position."""
        super().__init__()
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.color = self.settings.bullet_color

        # Create a bullet rect at (0, 0) and then set correct position.
        # Make bullet slightly wider for energy effect
        self.width = 8
        self.height = 20
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        
        # 使用指定的飞船或默认飞船
        source_ship = ship if ship is not None else ai_game.ship
        self.rect.midtop = source_ship.rect.midtop

        # Store the bullet's position as floats for fine-grained movement.
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        direction_vector = Vector2(direction) if direction is not None else Vector2(0, -1)
        if direction_vector.length_squared() == 0:
            direction_vector = Vector2(0, -1)
        self.velocity = direction_vector.normalize() * self.settings.bullet_speed
        
        # Animation for glow effect
        self.glow_phase = 0

    def update(self):
        """Move the bullet based on its velocity."""
        self.x += self.velocity.x
        self.y += self.velocity.y
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Update glow animation
        self.glow_phase += 0.2

    def off_screen(self):
        """Return True if the bullet has left the visible screen."""
        return not self.screen_rect.colliderect(self.rect)

    def draw_bullet(self):
        """Draw energy bullet with golden glow effect."""
        center_x = self.rect.centerx
        center_y = self.rect.centery
        
        # Calculate pulsing glow
        glow_intensity = int(50 + 30 * math.sin(self.glow_phase))
        
        # Draw outer glow layers (largest to smallest)
        for i in range(3, 0, -1):
            glow_size = i * 4
            alpha = 40 * (4 - i)
            glow_surface = pygame.Surface((self.width + glow_size * 2, self.height + glow_size * 2), pygame.SRCALPHA)
            
            # Draw elongated ellipse for glow
            glow_rect = glow_surface.get_rect()
            pygame.draw.ellipse(glow_surface, (255, 200, 50, alpha), glow_rect)
            
            glow_pos = (center_x - glow_size - self.width // 2, center_y - glow_size - self.height // 2)
            self.screen.blit(glow_surface, glow_pos)
        
        # Create bullet surface
        bullet_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw gradient bullet body (yellow to orange to brown)
        for y in range(self.height):
            # Calculate color gradient from top to bottom
            ratio = y / self.height
            if ratio < 0.3:  # Top - bright yellow
                r = 255
                g = 255
                b = int(150 + (1 - ratio / 0.3) * 105)
            elif ratio < 0.7:  # Middle - golden yellow
                r = 255
                g = int(255 - (ratio - 0.3) / 0.4 * 100)
                b = int(150 - (ratio - 0.3) / 0.4 * 100)
            else:  # Bottom - orange to brown
                r = int(255 - (ratio - 0.7) / 0.3 * 100)
                g = int(155 - (ratio - 0.7) / 0.3 * 80)
                b = int(50 - (ratio - 0.7) / 0.3 * 30)
            
            # Draw line with calculated color
            pygame.draw.line(bullet_surface, (r, g, b), (1, y), (self.width - 1, y))
        
        # Draw bright core highlight
        highlight_height = int(self.height * 0.4)
        highlight_rect = pygame.Rect(2, 2, self.width - 4, highlight_height)
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight_surface, (255, 255, 255, 150), highlight_surface.get_rect())
        bullet_surface.blit(highlight_surface, (2, 2))
        
        # Draw bullet outline
        pygame.draw.ellipse(bullet_surface, (200, 120, 30), bullet_surface.get_rect(), 1)
        
        # Blit bullet to screen
        self.screen.blit(bullet_surface, self.rect)
