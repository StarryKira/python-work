import pygame.font
from pygame.sprite import Group

from ship import Ship


class Scoreboard:
    """A class to report scoring information."""

    def __init__(self, ai_game):
        """Initialize scorekeeping attributes."""
        self.ai_game = ai_game
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()
        self.settings = ai_game.settings
        self.stats = ai_game.stats

        # Font settings for scoring information.
        self.text_color = (255, 255, 255)
        self.label_color = (0, 255, 100)
        self.font = pygame.font.SysFont('arial', 28, bold=True)
        self.label_font = pygame.font.SysFont('arial', 20, bold=True)

        # Prepare the initial score images.
        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_ships()

    def prep_score(self):
        """Turn the score into a rendered image."""
        rounded_score = round(self.stats.score, -1)
        score_str = f"{rounded_score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color)
        self.score_label = self.label_font.render("SCORE", True, self.label_color)

        # Display the score at the top right of the screen.
        self.score_rect = self.score_image.get_rect()
        self.score_rect.right = self.screen_rect.right - 20
        self.score_rect.top = 15
        
        self.score_label_rect = self.score_label.get_rect()
        self.score_label_rect.right = self.score_rect.right
        self.score_label_rect.bottom = self.score_rect.top - 5

    def prep_high_score(self):
        """Turn the high score into a rendered image."""
        high_score = round(self.stats.high_score, -1)
        high_score_str = f"{high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True, self.text_color)
        self.high_score_label = self.label_font.render("HIGH SCORE", True, self.label_color)
        
        # Center the high score at the top of the screen.
        self.high_score_rect = self.high_score_image.get_rect()
        self.high_score_rect.centerx = self.screen_rect.centerx
        self.high_score_rect.top = 15
        
        self.high_score_label_rect = self.high_score_label.get_rect()
        self.high_score_label_rect.centerx = self.high_score_rect.centerx
        self.high_score_label_rect.bottom = self.high_score_rect.top - 5

    def prep_level(self):
        """Turn the level into a rendered image."""
        level_str = f"LEVEL {self.stats.level}"
        self.level_image = self.font.render(level_str, True, self.label_color)

        # Position the level at top left.
        self.level_rect = self.level_image.get_rect()
        self.level_rect.left = 20
        self.level_rect.top = 15

    def prep_ships(self):
        """Show how many ships are left."""
        self.ships = Group()
        self.ships_label = self.label_font.render("LIVES", True, self.label_color)
        for ship_number in range(self.stats.ships_left):
            ship = Ship(self.ai_game)
            ship.rect.x = 20 + ship_number * (ship.rect.width + 5)
            ship.rect.y = 55
            self.ships.add(ship)

    def check_high_score(self):
        """Check to see if there's a new high score."""
        if self.stats.score > self.stats.high_score:
            self.stats.high_score = self.stats.score
            self.prep_high_score()

    def show_score(self):
        """Draw scores, level, and ships to the screen with backgrounds."""
        # Draw score with background
        score_bg = pygame.Rect(self.score_rect.left - 10, self.score_label_rect.top - 5,
                               self.score_rect.width + 20, 
                               self.score_rect.bottom - self.score_label_rect.top + 10)
        s = pygame.Surface((score_bg.width, score_bg.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), s.get_rect(), border_radius=8)
        self.screen.blit(s, score_bg)
        pygame.draw.rect(self.screen, (0, 150, 0), score_bg, 2, border_radius=8)
        self.screen.blit(self.score_label, self.score_label_rect)
        self.screen.blit(self.score_image, self.score_rect)
        
        # Draw high score with background
        hs_bg = pygame.Rect(self.high_score_rect.left - 10, self.high_score_label_rect.top - 5,
                            self.high_score_rect.width + 20,
                            self.high_score_rect.bottom - self.high_score_label_rect.top + 10)
        s = pygame.Surface((hs_bg.width, hs_bg.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), s.get_rect(), border_radius=8)
        self.screen.blit(s, hs_bg)
        pygame.draw.rect(self.screen, (255, 215, 0), hs_bg, 2, border_radius=8)
        self.screen.blit(self.high_score_label, self.high_score_label_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        
        # Draw level with background
        level_bg = pygame.Rect(self.level_rect.left - 10, self.level_rect.top - 5,
                               self.level_rect.width + 20, self.level_rect.height + 10)
        s = pygame.Surface((level_bg.width, level_bg.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (0, 0, 0, 150), s.get_rect(), border_radius=8)
        self.screen.blit(s, level_bg)
        pygame.draw.rect(self.screen, (0, 150, 0), level_bg, 2, border_radius=8)
        self.screen.blit(self.level_image, self.level_rect)
        
        # Draw ships
        self.ships.draw(self.screen)
