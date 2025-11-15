class Settings:
    """存储游戏《外星人入侵》中所有设置的类"""

    def __init__(self):
        """初始化游戏的静态设置"""
        # 屏幕设置
        self.screen_width = 1200
        self.screen_height = 750
        self.bg_color = (20, 20, 40)  # Dark blue background for space theme

        # 图片尺寸设置（可以调整这些值来改变图片大小）
        self.ship_width = 50  # 飞船宽度（像素）
        self.alien_width = 50  # 外星人宽度（像素）

        # 飞船设置（核心修改：降低移动速度）
        self.ship_limit = 3  # 飞船数量
        self.ship_speed = 0.3  # 飞船移动速度

        # 子弹设置
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (60, 60, 60)
        self.bullets_allowed = 5  # 子弹数量不变

        # 外星人设置
        self.fleet_direction = 1  # 1表示向右，-1表示向左
        self.fleet_drop_speed = 5  # 外星人下落速度不变

        # 道具系统设置（速度提升效果也会按比例降低）
        self.powerup_size = 40
        self.powerup_color = (255, 215, 0)
        self.powerup_speed = 0.8
        self.powerup_direction_change_interval = 2000  # 道具方向改变间隔（毫秒）
        self.powerup_effect_duration = 5000
        self.shield_duration = 3000
        self.speed_boost_duration = 4000
        # 速度提升倍率保持1.5，但基础速度降低后，实际提升后的速度也会更适中
        self.multishot_duration = 5000

        # 关卡设置
        self.level_settings = {
            1: {'alien_count': 12, 'alien_speed': 0.1, 'fleet_drop_speed': 5},
            2: {'alien_count': 18, 'alien_speed': 0.1, 'fleet_drop_speed': 5},
            3: {'alien_count': 24, 'alien_speed': 0.1, 'fleet_drop_speed': 5},
            4: {'alien_count': 30, 'alien_speed': 0.2, 'fleet_drop_speed': 5},
            5: {'alien_count': 36, 'alien_speed': 0.2, 'fleet_drop_speed': 6},
            6: {'alien_count': 42, 'alien_speed': 0.3, 'fleet_drop_speed': 6},
            7: {'alien_count': 48, 'alien_speed': 0.4, 'fleet_drop_speed': 7},
        }

        # 初始化动态设置
        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """初始化随游戏进行而变化的设置"""
        self.bullet_speed = 3.5  # 子弹速度不变
        self.alien_speed = self.level_settings[1]['alien_speed']  # 外星人初始速度不变
        self.alien_points = 50  # 计分不变

    def increase_speed(self):
        """提高关卡速度（保持不变）"""
        current_level = min(self.stats.level, len(self.level_settings))
        if current_level in self.level_settings:
            self.alien_speed = self.level_settings[current_level]['alien_speed']
            self.fleet_drop_speed = self.level_settings[current_level]['fleet_drop_speed']
        self.alien_points = int(self.alien_points * 1.1)