import pygame
import sys
import random
from time import sleep
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien
from powerup import PowerUp
from explosion import Explosion


class AlienInvasion:
    """管理游戏资源和行为的类"""

    def __init__(self):
        """初始化游戏并创建游戏资源"""
        pygame.init()
        self.settings = Settings()

        # 初始化屏幕
        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")

        # 创建存储游戏统计信息的实例，并创建记分牌
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        # 初始化游戏元素
        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        # 创建外星舰队
        self._create_fleet()

        # 创建Play按钮
        self.play_button = Button(self, "Play")

        # 游戏状态标志
        self.game_active = False
        self.multishot_active = False
        self.multishot_end_time = 0
        self.scatter_active = False
        self.scatter_end_time = 0

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                self._update_powerups()
                self._update_explosions()
                self._check_powerup_expiry()

            self._update_screen()

    def _check_events(self):
        """响应按键和鼠标事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """在玩家单击Play按钮时开始新游戏"""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self._start_game()

    def _start_game(self):
        """初始化新游戏的设置"""
        # 重置游戏统计信息
        self.settings.initialize_dynamic_settings()
        self.stats.reset_stats()
        self.game_active = True
        self.sb.prep_score()
        self.sb.prep_level()
        self.sb.prep_ships()

        # 清空余下的外星人和子弹
        self.aliens.empty()
        self.bullets.empty()
        self.powerups.empty()
        self.explosions.empty()

        # 创建新舰队并将飞船放在屏幕底部中央
        self._create_fleet()
        self.ship.center_ship()

        # 隐藏鼠标光标
        pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """响应按键按下（新增上下键）"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_UP:  # 新增：上箭头
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:  # 新增：下箭头
            self.ship.moving_down = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
        elif event.key == pygame.K_p and not self.game_active:
            self._start_game()

    def _check_keyup_events(self, event):
        """响应按键松开（新增上下键）"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
        elif event.key == pygame.K_UP:  # 新增：上箭头
            self.ship.moving_up = False
        elif event.key == pygame.K_DOWN:  # 新增：下箭头
            self.ship.moving_down = False

    def _fire_bullet(self):
        """创建子弹并加入编组"""
        if len(self.bullets) < self.settings.bullets_allowed:
            current_time = pygame.time.get_ticks()

            # 普通射击
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

            # 多重射击效果
            if self.multishot_active and current_time < self.multishot_end_time:
                new_bullet1 = Bullet(self)
                new_bullet1.rect.centerx = self.ship.rect.centerx - 15
                new_bullet1.rect.top = self.ship.rect.top
                self.bullets.add(new_bullet1)

                new_bullet2 = Bullet(self)
                new_bullet2.rect.centerx = self.ship.rect.centerx + 15
                new_bullet2.rect.top = self.ship.rect.top
                self.bullets.add(new_bullet2)

    def _update_bullets(self):
        """更新子弹的位置并删除消失的子弹"""
        self.bullets.update()

        # 删除已消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人的碰撞"""
        # 检查是否有子弹击中了外星人
        # 若是，就删除相应的子弹和外星人
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, False)

        if collisions:
            for aliens in collisions.values():
                for alien in aliens:
                    alien.health -= 1
                    if alien.health <= 0:
                        # 创建爆炸效果
                        explosion = Explosion(alien.rect.center, 50)
                        self.explosions.add(explosion)

                        # 增加分数
                        self.stats.score += alien.points
                        self.sb.prep_score()
                        self.sb.check_high_score()

                        # 30%概率掉落道具
                        if random.random() < 0.3:
                            powerup = PowerUp(self)
                            powerup.rect.center = alien.rect.center
                            self.powerups.add(powerup)

                        self.aliens.remove(alien)

        # 若所有外星人被消灭，清空子弹并创建新舰队
        if not self.aliens:
            self.bullets.empty()
            self.stats.level += 1
            self.sb.prep_level()
            self._update_level_settings()
            self._create_fleet()

    def _update_level_settings(self):
        """根据当前关卡更新游戏设置"""
        level = min(self.stats.level, len(self.settings.level_settings))
        level_data = self.settings.level_settings.get(
            level, self.settings.level_settings[max(self.settings.level_settings.keys())])

        self.settings.alien_speed = level_data['alien_speed']
        self.settings.fleet_drop_speed = level_data['fleet_drop_speed']

    def _create_fleet(self):
        """创建外星舰队"""
        level = min(self.stats.level, len(self.settings.level_settings))
        settings = self.settings.level_settings.get(
            level, self.settings.level_settings[1])

        # 创建一个外星人并计算一行可容纳多少个外星人
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        # 计算屏幕可容纳多少个外星人
        available_space_x = self.settings.screen_width - (2 * alien_width)
        number_aliens_x = available_space_x // (2 * alien_width)

        # 计算屏幕可容纳多少行外星人
        ship_height = self.ship.rect.height
        available_space_y = (self.settings.screen_height -
                             (3 * alien_height) - ship_height)
        number_rows = available_space_y // (2 * alien_height)

        # 限制最大外星人数量
        max_aliens = settings.get('alien_count', 20)
        created_aliens = 0

        # 创建外星舰队
        for row_number in range(number_rows):
            for alien_number in range(number_aliens_x):
                if created_aliens >= max_aliens:
                    return
                # 随机生成不同类型的外星人
                alien_type = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
                self._create_alien(alien_number, row_number, alien_type)
                created_aliens += 1

    def _create_alien(self, alien_number, row_number, alien_type):
        """创建一个外星人并将其放在当前行"""
        alien = Alien(self, alien_type)
        alien_width, alien_height = alien.rect.size
        alien.x = alien_width + 2 * alien_width * alien_number
        alien.rect.x = alien.x
        alien.rect.y = alien_height + 2 * alien_height * row_number
        self.aliens.add(alien)

    def _update_aliens(self):
        """
        检查是否有外星人位于屏幕边缘，
          并更新整支舰队的位置
        """
        self._check_fleet_edges()
        self.aliens.update()

        # 检测外星人和飞船之间的碰撞
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # 检测是否有外星人到达了屏幕底部
        self._check_aliens_bottom()

    def _check_fleet_edges(self):
        """有外星人到达边缘时采取相应的措施"""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """将整支舰队下移，并改变它们的方向"""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _ship_hit(self):
        """响应飞船被外星人撞到"""
        if self.stats.ships_left > 0:
            # 将ships_left减1并更新记分牌
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            # 清空余下的外星人和子弹
            self.aliens.empty()
            self.bullets.empty()
            self.powerups.empty()
            self.explosions.empty()

            # 创建新的舰队，并将飞船放在屏幕底部中央
            self._create_fleet()
            self.ship.center_ship()

            # 暂停
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _check_aliens_bottom(self):
        """检查是否有外星人到达了屏幕底部"""
        screen_rect = self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= screen_rect.bottom:
                # 像飞船被撞到一样处理
                self._ship_hit()
                break

    def _update_powerups(self):
        """更新道具位置并检测碰撞"""
        self.powerups.update()

        # 删除离开屏幕的道具
        for powerup in self.powerups.copy():
            if powerup.rect.top >= self.settings.screen_height:
                self.powerups.remove(powerup)

        # 检测飞船与道具的碰撞
        self._check_powerup_collisions()

    def _check_powerup_collisions(self):
        """处理道具与飞船的碰撞"""
        collisions = pygame.sprite.spritecollide(self.ship, self.powerups, True)
        if collisions:
            current_time = pygame.time.get_ticks()
            for powerup in collisions:
                self._activate_powerup(powerup.power_type, current_time)

    def _activate_powerup(self, power_type, current_time):
        """激活不同类型的道具效果"""
        if power_type == 'scatter':
            self.scatter_active = True
            self.scatter_end_time = current_time + self.settings.powerup_effect_duration
        elif power_type == 'shield':
            self.ship.shield_active = True
            self.ship.shield_end_time = current_time + self.settings.shield_duration
        elif power_type == 'speed':
            self.ship.speed_boost_active = True
            self.ship.speed_boost_end_time = current_time + self.settings.speed_boost_duration
            self.ship.original_speed = self.settings.ship_speed
            self.settings.ship_speed *= 1.5
        elif power_type == 'multishot':
            self.multishot_active = True
            self.multishot_end_time = current_time + self.settings.multishot_duration

    def _check_powerup_expiry(self):
        """检查道具效果是否过期"""
        current_time = pygame.time.get_ticks()

        # 多重射击效果过期
        if self.multishot_active and current_time > self.multishot_end_time:
            self.multishot_active = False

        # 散射效果过期
        if self.scatter_active and current_time > self.scatter_end_time:
            self.scatter_active = False

        # 速度提升效果过期
        if self.ship.speed_boost_active and current_time > self.ship.speed_boost_end_time:
            self.ship.speed_boost_active = False
            self.settings.ship_speed = self.ship.original_speed

        # 护盾效果过期
        if self.ship.shield_active and current_time > self.ship.shield_end_time:
            self.ship.shield_active = False

    def _update_explosions(self):
        """更新爆炸特效"""
        self.explosions.update()

    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        self.ship.blitme()

        # 绘制所有子弹
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()

        # 绘制所有外星人
        self.aliens.draw(self.screen)

        # 绘制所有道具
        self.powerups.draw(self.screen)

        # 绘制所有爆炸特效
        self.explosions.draw(self.screen)

        # 绘制记分牌
        self.sb.show_score()

        # 如果游戏处于非活动状态，就绘制Play按钮
        if not self.game_active:
            self.play_button.draw_button()

        # 让最近绘制的屏幕可见
        pygame.display.flip()


if __name__ == '__main__':
    # 创建游戏实例并运行游戏
    ai = AlienInvasion()
    ai.run_game()