# -*- coding: utf-8 -*-
"""
玩家角色类模块
实现玩家的移动、攻击、交互等功能
"""
import pygame
import os
import sys

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .base_entity import LivingEntity


class Player(LivingEntity):
    """
    玩家角色类
    继承自有生命的实体基类，实现玩家特有的功能
    """
    
    def __init__(self, x, y):
        """
        初始化玩家
        
        参数:
            x: 初始X坐标
            y: 初始Y坐标
        """
        # 调用父类构造函数
        super().__init__(
            x, y,
            width=TILE_SIZE,
            height=TILE_SIZE,
            max_health=PLAYER_MAX_HEALTH
        )
        
        # 加载玩家精灵
        self.load_direction_sprites('player')
        
        # 玩家属性
        self.speed = PLAYER_SPEED
        self.attack_damage = PLAYER_ATTACK_DAMAGE
        self.attack_range = PLAYER_ATTACK_RANGE
        self.attack_cooldown = PLAYER_ATTACK_COOLDOWN
        self.invincible_time = PLAYER_INVINCIBLE_TIME
        
        # 物品栏
        self.keys = 0  # 钥匙数量
        
        # 攻击状态
        self.is_attacking = False
        self.attack_duration = 300  # 攻击动画持续时间（毫秒）
        self.attack_start_time = 0
        
        # 攻击特效
        self.attack_effect = None
        self.attack_effect_duration = 200
        
    def handle_input(self, keys, walls=None, entities=None):
        """
        处理玩家输入
        
        参数:
            keys: pygame键盘输入状态
            walls: 墙壁列表
            entities: 其他实体列表
        """
        dx = 0
        dy = 0
        
        # 移动输入
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed
            
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
        
        # 如果同时按下两个方向键，调整速度（斜向移动）
        if dx != 0 and dy != 0:
            dx *= 0.7071  # 1/sqrt(2)
            dy *= 0.7071
        
        # 执行移动
        self.move(dx, dy, walls, entities)
        
    def attack_attack(self):
        """
        执行攻击动作
        """
        if self.can_attack() and not self.is_attacking:
            self.is_attacking = True
            self.attack_start_time = pygame.time.get_ticks()
            self.last_attack_time = pygame.time.get_ticks()
            
            # 创建攻击特效
            self.create_attack_effect()
            
    def create_attack_effect(self):
        """
        创建攻击特效
        """
        # 计算攻击位置（基于玩家方向）
        cx, cy = self.get_center()
        
        if self.direction == UP:
            attack_x = cx
            attack_y = cy - self.attack_range // 2
        elif self.direction == DOWN:
            attack_x = cx
            attack_y = cy + self.attack_range // 2
        elif self.direction == LEFT:
            attack_x = cx - self.attack_range // 2
            attack_y = cy
        elif self.direction == RIGHT:
            attack_x = cx + self.attack_range // 2
            attack_y = cy
        else:
            attack_x = cx
            attack_y = cy + self.attack_range // 2
        
        self.attack_effect = {
            'x': attack_x,
            'y': attack_y,
            'start_time': pygame.time.get_ticks(),
            'duration': self.attack_effect_duration
        }
        
    def get_attack_area(self):
        """
        获取攻击区域（用于碰撞检测）
        
        返回:
            pygame.Rect: 攻击区域矩形
        """
        if not self.is_attacking:
            return None
        
        cx, cy = self.get_center()
        attack_size = self.attack_range
        
        # 根据方向确定攻击区域
        if self.direction == UP:
            return pygame.Rect(
                cx - attack_size // 2,
                cy - attack_size,
                attack_size,
                attack_size
            )
        elif self.direction == DOWN:
            return pygame.Rect(
                cx - attack_size // 2,
                cy,
                attack_size,
                attack_size
            )
        elif self.direction == LEFT:
            return pygame.Rect(
                cx - attack_size,
                cy - attack_size // 2,
                attack_size,
                attack_size
            )
        elif self.direction == RIGHT:
            return pygame.Rect(
                cx,
                cy - attack_size // 2,
                attack_size,
                attack_size
            )
        
        # 默认向下攻击
        return pygame.Rect(
            cx - attack_size // 2,
            cy,
            attack_size,
            attack_size
        )
        
    def update(self, dt, *args):
        """
        更新玩家状态
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 更新攻击状态
        current_time = pygame.time.get_ticks()
        if self.is_attacking:
            if current_time - self.attack_start_time >= self.attack_duration:
                self.is_attacking = False
                self.attack_effect = None
        
    def draw(self, surface, camera_x=0, camera_y=0):
        """
        绘制玩家
        
        参数:
            surface: 目标表面
            camera_x: 相机X偏移
            camera_y: 相机Y偏移
        """
        if not self.active:
            return
        
        # 无敌状态闪烁
        if self.is_invincible:
            current_time = pygame.time.get_ticks()
            # 每100毫秒闪烁一次
            if (current_time // 100) % 2 == 0:
                # 绘制半透明效果
                temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                temp_surface.blit(self.image, (0, 0))
                temp_surface.set_alpha(128)
                surface.blit(temp_surface, (self.x - camera_x, self.y - camera_y))
            else:
                super().draw(surface, camera_x, camera_y)
        else:
            super().draw(surface, camera_x, camera_y)
        
        # 绘制攻击特效
        if self.attack_effect:
            effect_x = self.attack_effect['x'] - camera_x
            effect_y = self.attack_effect['y'] - camera_y
            
            # 计算特效透明度（确保在有效范围内）
            elapsed = pygame.time.get_ticks() - self.attack_effect['start_time']
            progress = elapsed / self.attack_effect['duration']
            alpha = int(255 * max(0, 1 - progress))  # 确保alpha不小于0
            
            if alpha > 0:
                # 绘制攻击范围（圆形）
                attack_surface = pygame.Surface((self.attack_range * 2, self.attack_range * 2), pygame.SRCALPHA)
                # 使用RGB颜色绘制，然后设置表面透明度
                pygame.draw.circle(
                    attack_surface,
                    (255, 255, 0),  # RGB颜色（不带alpha）
                    (self.attack_range, self.attack_range),
                    self.attack_range // 2,
                    3
                )
                # 设置整个表面的透明度
                attack_surface.set_alpha(alpha)
                surface.blit(
                    attack_surface,
                    (effect_x - self.attack_range, effect_y - self.attack_range)
                )
            
    def add_key(self, count=1):
        """
        添加钥匙
        
        参数:
            count: 添加的数量
        """
        self.keys += count
        
    def use_key(self):
        """
        使用钥匙
        
        返回:
            bool: 是否成功使用
        """
        if self.keys > 0:
            self.keys -= 1
            return True
        return False
        
    def has_key(self):
        """
        检查是否有钥匙
        
        返回:
            bool: 是否有钥匙
        """
        return self.keys > 0
        
    def draw_health_bar(self, surface, x, y, width=100, height=10):
        """
        绘制生命值条
        
        参数:
            surface: 目标表面
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
        """
        # 背景
        pygame.draw.rect(surface, DARK_GRAY, (x, y, width, height))
        
        # 生命值
        health_width = int(width * self.get_health_percentage())
        if health_width > 0:
            # 根据生命值颜色变化
            if self.get_health_percentage() > 0.5:
                color = GREEN
            elif self.get_health_percentage() > 0.25:
                color = YELLOW
            else:
                color = RED
                
            pygame.draw.rect(surface, color, (x, y, health_width, height))
        
        # 边框
        pygame.draw.rect(surface, WHITE, (x, y, width, height), 1)
        
        # 文字显示
        font = pygame.font.Font(None, 20)
        text = font.render(f'{self.health}/{self.max_health}', True, WHITE)
        text_rect = text.get_rect(center=(x + width // 2, y + height // 2))
        surface.blit(text, text_rect)
        
    def draw_inventory(self, surface, x, y):
        """
        绘制物品栏
        
        参数:
            surface: 目标表面
            x: X坐标
            y: Y坐标
        """
        # 绘制钥匙图标
        key_icon_path = os.path.join(IMAGES_DIR, 'key.png')
        if os.path.exists(key_icon_path):
            key_icon = pygame.image.load(key_icon_path).convert_alpha()
            key_icon = pygame.transform.scale(key_icon, (24, 24))
            surface.blit(key_icon, (x, y))
            
            # 绘制钥匙数量
            font = pygame.font.Font(None, 24)
            text = font.render(f' x {self.keys}', True, GOLD)
            surface.blit(text, (x + 28, y + 2))
        else:
            # 如果没有图片，绘制简单的钥匙图标
            font = pygame.font.Font(None, 24)
            text = font.render(f'钥匙: {self.keys}', True, GOLD)
            surface.blit(text, (x, y))
