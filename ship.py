import pygame
from pygame.sprite import Sprite

class Ship(Sprite):
    """管理飞船的类，支持上下左右移动"""

    def __init__(self, ai_game):
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        # 加载飞船图像并缩放到合适大小
        try:
            original_image = pygame.image.load('images/ship.bmp')
            # 自动缩放到设置中指定的大小（保持宽高比）
            target_width = self.settings.ship_width
            original_width, original_height = original_image.get_size()
            scale_factor = target_width / original_width
            target_height = int(original_height * scale_factor)
            self.image = pygame.transform.smoothscale(original_image, (target_width, target_height))
        except:
            # 若没有图片，用颜色块替代
            self.image = pygame.Surface((self.settings.ship_width, int(self.settings.ship_width * 0.8)))
            self.image.fill((60, 60, 60))  # 深灰色

        self.rect = self.image.get_rect()
        # 初始位置：屏幕底部中央
        self.rect.midbottom = self.screen_rect.midbottom

        # 存储精确位置（支持小数移动）
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)  # 新增：y轴位置

        # 移动标志（新增上下方向）
        self.moving_right = False
        self.moving_left = False
        self.moving_up = False    # 新增：上移标志
        self.moving_down = False  # 新增：下移标志

        # 道具效果属性（保持不变）
        self.shield_active = False
        self.shield_end_time = 0
        self.speed_boost_active = False
        self.speed_boost_end_time = 0
        self.original_speed = self.settings.ship_speed

    def update(self):
        """根据移动标志更新飞船位置（新增上下移动逻辑）"""
        # 左右移动（原有逻辑）
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed

        # 新增：上下移动逻辑
        if self.moving_up and self.rect.top > 0:  # 上移不超出屏幕顶部
            self.y -= self.settings.ship_speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:  # 下移不超出屏幕底部
            self.y += self.settings.ship_speed

        # 更新rect位置
        self.rect.x = self.x
        self.rect.y = self.y  # 新增：更新y轴位置

    def blitme(self):
        """绘制飞船和护盾（保持不变）"""
        if self.shield_active:
            shield_radius = max(self.rect.width, self.rect.height) // 2 + 10
            shield_center = self.rect.center
            s = pygame.Surface((self.screen_rect.width, self.screen_rect.height), pygame.SRCALPHA)
            pygame.draw.circle(s, (0, 100, 255, 100), shield_center, shield_radius)
            self.screen.blit(s, (0, 0))
        self.screen.blit(self.image, self.rect)

    def center_ship(self):
        """重置飞船到初始位置（保持不变）"""
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)  # 重置y轴位置