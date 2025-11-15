import pygame
from pygame.sprite import Sprite


class Explosion(Sprite):
    """爆炸特效类"""

    def __init__(self, center, size=50):
        super().__init__()
        self.size = size
        # 爆炸颜色阶段（黄→橙→红→灰）
        self.color_stages = [(255, 255, 0), (255, 165, 0), (255, 0, 0), (100, 100, 100)]
        self.current_stage = 0
        # 创建带透明通道的表面
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=center)
        self.frame_rate = 5  # 每5帧更新一次爆炸状态
        self.frame = 0

    def update(self):
        """更新爆炸动画帧"""
        self.frame += 1
        if self.frame % self.frame_rate == 0:
            self.current_stage += 1
            # 动画结束后删除爆炸特效
            if self.current_stage >= len(self.color_stages):
                self.kill()
                return

        # 绘制当前阶段的爆炸效果（圆形渐变）
        self.image.fill((0, 0, 0, 0))  # 透明背景
        # 半径随动画阶段减小
        radius = self.size // 2 * (1 - self.current_stage / len(self.color_stages))
        pygame.draw.circle(
            self.image,
            self.color_stages[self.current_stage],
            (self.size // 2, self.size // 2),
            int(radius)
        )