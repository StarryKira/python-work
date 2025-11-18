import pygame
from pygame.sprite import Sprite

class Ship2(Sprite):
    """管理第二个飞船的类（双人模式），使用WASD控制"""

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
            # 为第二个飞船改变颜色以区分
            self.image = self.image.copy()
            # 将图像染成蓝色
            self.image.fill((100, 100, 255), special_flags=pygame.BLEND_MULT)
        except:
            # 若没有图片，用颜色块替代
            self.image = pygame.Surface((self.settings.ship_width, int(self.settings.ship_width * 0.8)))
            self.image.fill((100, 100, 255))  # 蓝色

        self.rect = self.image.get_rect()
        # 初始位置：屏幕底部左侧
        self.rect.midbottom = (self.screen_rect.width // 4, self.screen_rect.bottom)

        # 存储精确位置（支持小数移动）
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        # 移动标志（使用WASD）
        self.moving_right = False  # D键
        self.moving_left = False   # A键
        self.moving_up = False     # W键
        self.moving_down = False   # S键

        # 道具效果属性
        self.shield_active = False
        self.shield_end_time = 0
        self.speed_boost_active = False
        self.speed_boost_end_time = 0
        self.original_speed = self.settings.ship_speed

    def update(self):
        """根据移动标志更新飞船位置"""
        # 左右移动
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed

        # 上下移动
        if self.moving_up and self.rect.top > 0:
            self.y -= self.settings.ship_speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom:
            self.y += self.settings.ship_speed

        # 更新rect位置
        self.rect.x = self.x
        self.rect.y = self.y

    def blitme(self):
        """绘制飞船和护盾"""
        if self.shield_active:
            shield_radius = max(self.rect.width, self.rect.height) // 2 + 10
            shield_center = self.rect.center
            s = pygame.Surface((self.screen_rect.width, self.screen_rect.height), pygame.SRCALPHA)
            pygame.draw.circle(s, (0, 100, 255, 100), shield_center, shield_radius)
            self.screen.blit(s, (0, 0))
        self.screen.blit(self.image, self.rect)

    def center_ship(self):
        """重置飞船到初始位置"""
        self.rect.midbottom = (self.screen_rect.width // 4, self.screen_rect.bottom)
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

