import pygame
import sys
import random
from time import sleep
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from ship2 import Ship2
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
        self.ship2 = None  # 第二个飞船（双人模式时使用）
        self.bullets = pygame.sprite.Group()
        self.bullets2 = pygame.sprite.Group()  # 第二个玩家的子弹
        self.aliens = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()

        # 创建外星舰队
        self._create_fleet()

        # 创建按钮
        center_x = self.settings.screen_width // 2
        center_y = self.settings.screen_height // 2
        self.play_button = Button(self, "Play", center_x, center_y - 60)
        self.single_player_button = Button(self, "Single Player", center_x, center_y)
        self.two_player_button = Button(self, "Multiplayer", center_x, center_y + 60)
        self.back_button = Button(self, "Back", center_x, center_y + 120)

        # 游戏状态标志
        self.game_active = False
        self.show_mode_selection = False  # 是否显示模式选择界面
        self.is_two_player_mode = False   # 是否为双人模式
        self.multishot_active = False
        self.multishot_end_time = 0
        self.scatter_active = False
        self.scatter_end_time = 0
        
        # 创建星空背景
        self._create_stars()

    def run_game(self):
        """开始游戏的主循环"""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                if self.is_two_player_mode and self.ship2:
                    self.ship2.update()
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
            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = pygame.mouse.get_pos()
                self._update_button_hover(mouse_pos)
    
    def _update_button_hover(self, mouse_pos):
        """Update button hover states"""
        if not self.game_active:
            if not self.show_mode_selection:
                self.play_button.check_hover(mouse_pos)
            else:
                self.single_player_button.check_hover(mouse_pos)
                self.two_player_button.check_hover(mouse_pos)
                self.back_button.check_hover(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """处理按钮点击事件"""
        if not self.game_active:
            if not self.show_mode_selection:
                # 在主菜单，点击Play按钮显示模式选择
                if self.play_button.rect.collidepoint(mouse_pos):
                    self.show_mode_selection = True
            else:
                # 在模式选择界面
                if self.single_player_button.rect.collidepoint(mouse_pos):
                    self.is_two_player_mode = False
                    self._start_game()
                elif self.two_player_button.rect.collidepoint(mouse_pos):
                    self.is_two_player_mode = True
                    self._start_game()
                elif self.back_button.rect.collidepoint(mouse_pos):
                    self.show_mode_selection = False

    def _start_game(self):
        """初始化新游戏的设置"""
        # 重置游戏统计信息
        self.settings.initialize_dynamic_settings()
        self.stats.reset_stats()
        self.game_active = True
        self.show_mode_selection = False
        self.sb.prep_score()
        self.sb.prep_level()
        self.sb.prep_ships()

        # 清空余下的外星人和子弹
        self.aliens.empty()
        self.bullets.empty()
        self.bullets2.empty()
        self.powerups.empty()
        self.explosions.empty()

        # 根据模式初始化飞船
        if self.is_two_player_mode:
            if self.ship2 is None:
                self.ship2 = Ship2(self)
            self.ship2.center_ship()
            # 调整第一个飞船位置到右侧
            self.ship.rect.midbottom = (self.settings.screen_width * 3 // 4, self.settings.screen_height)
            self.ship.x = float(self.ship.rect.x)
            self.ship.y = float(self.ship.rect.y)
        else:
            self.ship.center_ship()

        # 创建新舰队
        self._create_fleet()

        # 隐藏鼠标光标
        pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """响应按键按下（支持双人模式）"""
        # 第一个玩家（方向键）
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_UP:
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = True
        elif event.key == pygame.K_RCTRL or event.key == pygame.K_KP0:  # 右Ctrl或小键盘0射击
            self._fire_bullet()
        
        # 第二个玩家（WASD）
        elif event.key == pygame.K_d and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_right = True
        elif event.key == pygame.K_a and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_left = True
        elif event.key == pygame.K_w and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_up = True
        elif event.key == pygame.K_s and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_down = True
        elif event.key == pygame.K_LCTRL and self.is_two_player_mode:  # 左Ctrl射击
            self._fire_bullet2()
        
        # 通用控制
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE and not self.is_two_player_mode:  # 单人模式空格射击
            self._fire_bullet()
        elif event.key == pygame.K_p and not self.game_active:
            if not self.show_mode_selection:
                self.show_mode_selection = True
            else:
                self.show_mode_selection = False

    def _check_keyup_events(self, event):
        """响应按键松开（支持双人模式）"""
        # 第一个玩家（方向键）
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
        elif event.key == pygame.K_UP:
            self.ship.moving_up = False
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = False
        
        # 第二个玩家（WASD）
        elif event.key == pygame.K_d and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_right = False
        elif event.key == pygame.K_a and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_left = False
        elif event.key == pygame.K_w and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_up = False
        elif event.key == pygame.K_s and self.is_two_player_mode:
            if self.ship2:
                self.ship2.moving_down = False

    def _fire_bullet(self):
        """第一个玩家射击"""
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
    
    def _fire_bullet2(self):
        """第二个玩家射击"""
        if self.ship2 and len(self.bullets2) < self.settings.bullets_allowed:
            # 从第二个飞船发射子弹
            new_bullet = Bullet(self, ship=self.ship2)
            self.bullets2.add(new_bullet)

    def _update_bullets(self):
        """更新子弹的位置并删除消失的子弹"""
        self.bullets.update()
        if self.is_two_player_mode:
            self.bullets2.update()

        # 删除已消失的子弹
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        
        if self.is_two_player_mode:
            for bullet in self.bullets2.copy():
                if bullet.rect.bottom <= 0:
                    self.bullets2.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """响应子弹和外星人的碰撞"""
        # 检查第一个玩家的子弹
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, False)
        
        # 检查第二个玩家的子弹（双人模式）
        if self.is_two_player_mode:
            collisions2 = pygame.sprite.groupcollide(
                self.bullets2, self.aliens, True, False)
            # 合并碰撞结果
            for alien_list in collisions2.values():
                if collisions:
                    collisions[list(collisions2.keys())[0]] = alien_list
                else:
                    collisions = collisions2
                    break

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
            if self.is_two_player_mode:
                self.bullets2.empty()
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
        
        # 检测第二个飞船的碰撞（双人模式）
        if self.is_two_player_mode and self.ship2:
            if pygame.sprite.spritecollideany(self.ship2, self.aliens):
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
            if self.is_two_player_mode:
                self.bullets2.empty()
            self.powerups.empty()
            self.explosions.empty()

            # 创建新的舰队，并将飞船放在屏幕底部中央
            self._create_fleet()
            self.ship.center_ship()

            # 暂停
            sleep(0.5)
        else:
            self.game_active = False
            self.show_mode_selection = False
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
        # 检测第一个玩家的碰撞
        collisions = pygame.sprite.spritecollide(self.ship, self.powerups, True)
        if collisions:
            current_time = pygame.time.get_ticks()
            for powerup in collisions:
                self._activate_powerup(powerup.power_type, current_time)
        
        # 检测第二个玩家的碰撞（双人模式）
        if self.is_two_player_mode and self.ship2:
            collisions2 = pygame.sprite.spritecollide(self.ship2, self.powerups, True)
            if collisions2:
                current_time = pygame.time.get_ticks()
                for powerup in collisions2:
                    self._activate_powerup(powerup.power_type, current_time, ship=self.ship2)

    def _activate_powerup(self, power_type, current_time, ship=None):
        """激活不同类型的道具效果"""
        # 如果没有指定飞船，默认使用第一个玩家的飞船
        target_ship = ship if ship is not None else self.ship
        
        if power_type == 'scatter':
            self.scatter_active = True
            self.scatter_end_time = current_time + self.settings.powerup_effect_duration
        elif power_type == 'shield':
            target_ship.shield_active = True
            target_ship.shield_end_time = current_time + self.settings.shield_duration
        elif power_type == 'speed':
            target_ship.speed_boost_active = True
            target_ship.speed_boost_end_time = current_time + self.settings.speed_boost_duration
            target_ship.original_speed = self.settings.ship_speed
            # 注意：速度提升会影响所有飞船，因为使用的是全局设置
            # 在双人模式下，两个玩家都会获得速度提升
            if not hasattr(self, '_speed_boost_count'):
                self._speed_boost_count = 0
            if self._speed_boost_count == 0:
                self.settings.ship_speed *= 1.5
            self._speed_boost_count += 1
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

        # 第一个玩家的速度提升效果过期
        if self.ship.speed_boost_active and current_time > self.ship.speed_boost_end_time:
            self.ship.speed_boost_active = False
            if hasattr(self, '_speed_boost_count'):
                self._speed_boost_count -= 1
                if self._speed_boost_count <= 0:
                    self.settings.ship_speed = self.ship.original_speed
                    self._speed_boost_count = 0

        # 第一个玩家的护盾效果过期
        if self.ship.shield_active and current_time > self.ship.shield_end_time:
            self.ship.shield_active = False
        
        # 第二个玩家的效果过期（双人模式）
        if self.is_two_player_mode and self.ship2:
            # 第二个玩家的速度提升效果过期
            if self.ship2.speed_boost_active and current_time > self.ship2.speed_boost_end_time:
                self.ship2.speed_boost_active = False
                if hasattr(self, '_speed_boost_count'):
                    self._speed_boost_count -= 1
                    if self._speed_boost_count <= 0:
                        self.settings.ship_speed = self.ship2.original_speed
                        self._speed_boost_count = 0
            
            # 第二个玩家的护盾效果过期
            if self.ship2.shield_active and current_time > self.ship2.shield_end_time:
                self.ship2.shield_active = False

    def _update_explosions(self):
        """更新爆炸特效"""
        self.explosions.update()

    def _create_stars(self):
        """Create starfield background"""
        self.stars = []
        for _ in range(150):
            x = random.randint(0, self.settings.screen_width)
            y = random.randint(0, self.settings.screen_height)
            size = random.randint(1, 3)
            brightness = random.randint(100, 255)
            self.stars.append({'x': x, 'y': y, 'size': size, 'brightness': brightness})
    
    def _draw_stars(self):
        """Draw starfield background"""
        for star in self.stars:
            color = (star['brightness'], star['brightness'], star['brightness'])
            pygame.draw.circle(self.screen, color, (star['x'], star['y']), star['size'])
    
    def _update_screen(self):
        """更新屏幕上的图像，并切换到新屏幕"""
        self.screen.fill(self.settings.bg_color)
        self._draw_stars()
        
        if self.game_active:
            # 游戏进行中
            self.ship.blitme()
            if self.is_two_player_mode and self.ship2:
                self.ship2.blitme()

            # 绘制所有子弹
            for bullet in self.bullets.sprites():
                bullet.draw_bullet()
            if self.is_two_player_mode:
                for bullet in self.bullets2.sprites():
                    bullet.draw_bullet()

            # 绘制所有外星人
            self.aliens.draw(self.screen)

            # 绘制所有道具（使用自定义draw方法）
            for powerup in self.powerups.sprites():
                powerup.draw(self.screen)

            # 绘制所有爆炸特效
            self.explosions.draw(self.screen)

            # 绘制记分牌
            self.sb.show_score()
            
            # 显示控制说明（双人模式）
            if self.is_two_player_mode:
                self._draw_controls_info()
        else:
            # 游戏菜单
            if not self.show_mode_selection:
                # 主菜单
                self.play_button.draw_button()
                self._draw_title()
            else:
                # 模式选择菜单
                self.single_player_button.draw_button()
                self.two_player_button.draw_button()
                self.back_button.draw_button()
                self._draw_mode_selection_title()

        # 让最近绘制的屏幕可见
        pygame.display.flip()
    
    def _draw_title(self):
        """Draw game title"""
        font = pygame.font.SysFont('arial', 80, bold=True)
        title_text = font.render("ALIEN INVASION", True, (0, 255, 100))
        title_rect = title_text.get_rect()
        title_rect.centerx = self.settings.screen_width // 2
        title_rect.y = 120
        
        # Draw glow effect for title
        glow_font = pygame.font.SysFont('arial', 82, bold=True)
        glow_text = glow_font.render("ALIEN INVASION", True, (0, 150, 50))
        glow_rect = glow_text.get_rect()
        glow_rect.center = title_rect.center
        
        self.screen.blit(glow_text, glow_rect)
        self.screen.blit(title_text, title_rect)
    
    def _draw_mode_selection_title(self):
        """Draw mode selection title"""
        font = pygame.font.SysFont('arial', 56, bold=True)
        title_text = font.render("SELECT GAME MODE", True, (0, 255, 100))
        title_rect = title_text.get_rect()
        title_rect.centerx = self.settings.screen_width // 2
        title_rect.y = 150
        
        # Draw glow effect for title
        glow_font = pygame.font.SysFont('arial', 58, bold=True)
        glow_text = glow_font.render("SELECT GAME MODE", True, (0, 150, 50))
        glow_rect = glow_text.get_rect()
        glow_rect.center = title_rect.center
        
        self.screen.blit(glow_text, glow_rect)
        self.screen.blit(title_text, title_rect)
    
    def _draw_controls_info(self):
        """Draw multiplayer controls info"""
        font = pygame.font.SysFont('arial', 18, bold=True)
        
        # Position at bottom of screen
        bottom_y = self.settings.screen_height - 80
        
        # Player 1 controls
        player1_text = font.render("P1: Arrow Keys + Right Ctrl", True, (255, 255, 255))
        player1_bg = pygame.Rect(10, bottom_y, player1_text.get_width() + 20, 28)
        s1 = pygame.Surface((player1_bg.width, player1_bg.height), pygame.SRCALPHA)
        pygame.draw.rect(s1, (0, 0, 0, 180), s1.get_rect(), border_radius=5)
        self.screen.blit(s1, player1_bg)
        pygame.draw.rect(self.screen, (0, 200, 0), player1_bg, 2, border_radius=5)
        self.screen.blit(player1_text, (20, bottom_y + 5))
        
        # Player 2 controls
        player2_text = font.render("P2: WASD + Left Ctrl", True, (255, 255, 255))
        player2_bg = pygame.Rect(10, bottom_y + 35, player2_text.get_width() + 20, 28)
        s2 = pygame.Surface((player2_bg.width, player2_bg.height), pygame.SRCALPHA)
        pygame.draw.rect(s2, (0, 0, 0, 180), s2.get_rect(), border_radius=5)
        self.screen.blit(s2, player2_bg)
        pygame.draw.rect(self.screen, (100, 150, 255), player2_bg, 2, border_radius=5)
        self.screen.blit(player2_text, (20, bottom_y + 40))


if __name__ == '__main__':
    # 创建游戏实例并运行游戏
    ai = AlienInvasion()
    ai.run_game()