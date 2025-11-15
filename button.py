import pygame.font


class Button:
    """A class to build buttons for the game."""

    def __init__(self, ai_game, msg, x=None, y=None):
        """Initialize button attributes."""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # Set the dimensions and properties of the button.
        self.width, self.height = 250, 60
        self.button_color = (0, 150, 0)
        self.button_hover_color = (0, 180, 0)
        self.border_color = (0, 100, 0)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont('arial', 36, bold=True)
        
        self.is_hovered = False

        # Build the button's rect object and center it.
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        if x is not None and y is not None:
            self.rect.center = (x, y)
        else:
            self.rect.center = self.screen_rect.center

        # The button message needs to be prepped only once.
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        """Turn msg into a rendered image and center text on the button."""
        self.msg_image = self.font.render(msg, True, self.text_color)
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center

    def check_hover(self, mouse_pos):
        """Check if mouse is hovering over button."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def draw_button(self):
        """Draw glass-style button with gradient and glossy effect."""
        # Choose base color based on hover state
        if self.is_hovered:
            base_color = (80, 180, 255)  # Lighter blue when hovered
            glow_color = (100, 200, 255)
        else:
            base_color = (60, 150, 230)  # Blue glass color
            glow_color = (80, 170, 250)
        
        # Draw shadow
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 80), shadow_surface.get_rect(), border_radius=25)
        self.screen.blit(shadow_surface, shadow_rect)
        
        # Draw main button body with glass effect
        button_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        
        # Bottom darker part (gradient effect)
        bottom_rect = pygame.Rect(0, self.rect.height // 2, self.rect.width, self.rect.height // 2)
        pygame.draw.rect(button_surface, base_color, bottom_rect, border_radius=25)
        
        # Top lighter part (glossy highlight)
        top_rect = pygame.Rect(0, 0, self.rect.width, self.rect.height // 2 + 5)
        pygame.draw.rect(button_surface, glow_color, top_rect, border_radius=25)
        
        # Full button shape to blend
        pygame.draw.rect(button_surface, (*base_color, 200), button_surface.get_rect(), border_radius=25)
        
        # Add glossy highlight on top
        highlight_height = int(self.rect.height * 0.4)
        highlight_rect = pygame.Rect(8, 8, self.rect.width - 16, highlight_height)
        highlight_surface = pygame.Surface((highlight_rect.width, highlight_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(highlight_surface, (255, 255, 255, 100), highlight_surface.get_rect(), border_radius=20)
        button_surface.blit(highlight_surface, (8, 8))
        
        # Draw border with gradient
        pygame.draw.rect(button_surface, (30, 100, 180), button_surface.get_rect(), 3, border_radius=25)
        pygame.draw.rect(button_surface, (100, 200, 255, 150), button_surface.get_rect(), 2, border_radius=25)
        
        # Blit button to screen
        self.screen.blit(button_surface, self.rect)
        
        # Draw text
        self.screen.blit(self.msg_image, self.msg_image_rect)