import pygame
from pygame.sprite import Sprite

class Alien(Sprite):
    """表示单个外星人的类"""

    def __init__(self, ai_game, alien_type=1):  # 新增 alien_type 参数，默认值为1
        """初始化外星人并设置其起始位置"""
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        # 存储外星人类型和属性
        self.type = alien_type
        self.health = 1  # 默认生命值
        self.points = 50  # 默认分数
        self.speed_multiplier = 1.0  # 速度倍率

        # 根据类型设置不同属性
        if self.type == 2:  # 快速外星人
            self.image = pygame.image.load('images/fast_alien.bmp')  # 若没有图片可替换为颜色块
            self.speed_multiplier = 1.5
            self.points = 100
        elif self.type == 3:  # 重装外星人
            self.image = pygame.image.load('images/heavy_alien.bmp')  # 若没有图片可替换为颜色块
            self.speed_multiplier = 0.7
            self.points = 150
            self.health = 2  # 需要2发子弹消灭
        else:  # 普通外星人（默认）
            self.image = pygame.image.load('images/alien.bmp')  # 若没有图片可替换为颜色块
            # 若没有图片，可用下面的代码生成颜色块
            # self.image = pygame.Surface((50, 40))
            # self.image.fill((0, 255, 0))  # 绿色普通外星人

        self.rect = self.image.get_rect()

        # 每个外星人最初都在屏幕左上角附近
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        # 存储外星人的精确水平位置
        self.x = float(self.rect.x)

    def check_edges(self):
        """如果外星人位于屏幕边缘，就返回True"""
        screen_rect = self.screen.get_rect()
        return (self.rect.right >= screen_rect.right) or (self.rect.left <= 0)

    def update(self):
        """向左或向右移动外星人（考虑速度倍率）"""
        self.x += (self.settings.alien_speed *
                  self.settings.fleet_direction *
                  self.speed_multiplier)  # 应用速度倍率
        self.rect.x = self.x