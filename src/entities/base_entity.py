# -*- coding: utf-8 -*-
"""
游戏实体基类模块
定义所有游戏对象的基础类
"""
import pygame
import os
import sys

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *


class BaseEntity(pygame.sprite.Sprite):
    """
    游戏实体基类
    所有游戏对象（玩家、怪物、物品等）都继承此类
    """
    
    def __init__(self, x, y, image_path=None, width=TILE_SIZE, height=TILE_SIZE):
        """
        初始化实体
        
        参数:
            x: 实体的X坐标
            y: 实体的Y坐标
            image_path: 精灵图片路径（可选）
            width: 实体宽度
            height: 实体高度
        """
        super().__init__()
        
        # 设置位置
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # 创建矩形碰撞区域
        self.rect = pygame.Rect(x, y, width, height)
        
        # 加载图片或创建默认表面
        if image_path and os.path.exists(image_path):
            self.original_image = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (width, height))
        else:
            # 创建默认的红色方块
            self.image = pygame.Surface((width, height), pygame.SRCALPHA)
            self.image.fill((255, 0, 0, 128))
            self.original_image = self.image.copy()
        
        # 实体属性
        self.active = True  # 实体是否活跃
        self.solid = True   # 实体是否有碰撞
        self.can_interact = False  # 是否可以交互
        
    def update(self, dt, *args):
        """
        更新实体状态
        
        参数:
            dt: 时间增量（毫秒）
            *args: 其他参数
        """
        pass
    
    def draw(self, surface, camera_x=0, camera_y=0):
        """
        绘制实体到表面
        
        参数:
            surface: 目标表面
            camera_x: 相机X偏移
            camera_y: 相机Y偏移
        """
        if self.active:
            surface.blit(self.image, (self.x - camera_x, self.y - camera_y))
    
    def move(self, dx, dy):
        """
        移动实体
        
        参数:
            dx: X方向移动量
            dy: Y方向移动量
        """
        self.x += dx
        self.y += dy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
    
    def set_position(self, x, y):
        """
        设置实体位置
        
        参数:
            x: 新的X坐标
            y: 新的Y坐标
        """
        self.x = x
        self.y = y
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
    
    def get_center(self):
        """
        获取实体中心坐标
        
        返回:
            (center_x, center_y): 中心坐标元组
        """
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    def collides_with(self, other):
        """
        检查是否与其他实体碰撞
        
        参数:
            other: 其他实体
            
        返回:
            bool: 是否碰撞
        """
        if not self.active or not other.active:
            return False
        return self.rect.colliderect(other.rect)
    
    def distance_to(self, other):
        """
        计算到其他实体的距离
        
        参数:
            other: 其他实体
            
        返回:
            float: 距离
        """
        cx1, cy1 = self.get_center()
        cx2, cy2 = other.get_center()
        return ((cx1 - cx2) ** 2 + (cy1 - cy2) ** 2) ** 0.5
    
    def deactivate(self):
        """
        停用实体
        """
        self.active = False
    
    def activate(self):
        """
        激活实体
        """
        self.active = True


class MovableEntity(BaseEntity):
    """
    可移动实体基类
    玩家、怪物等可移动对象继承此类
    """
    
    def __init__(self, x, y, image_path=None, width=TILE_SIZE, height=TILE_SIZE):
        """
        初始化可移动实体
        
        参数:
            x: X坐标
            y: Y坐标
            image_path: 图片路径
            width: 宽度
            height: 高度
        """
        super().__init__(x, y, image_path, width, height)
        
        # 移动属性
        self.vx = 0  # X方向速度
        self.vy = 0  # Y方向速度
        self.speed = 0  # 移动速度
        self.direction = DOWN  # 当前方向
        
        # 动画相关
        self.animation_frames = {}  # 各方向的动画帧
        self.current_frame = 0
        self.animation_timer = 0
        self.animation_speed = 200  # 毫秒
        
        # 状态
        self.is_moving = False
        
    def update(self, dt, *args):
        """
        更新可移动实体状态
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 更新动画
        self.update_animation(dt)
        
    def update_animation(self, dt):
        """
        更新动画
        
        参数:
            dt: 时间增量
        """
        if self.is_moving and self.animation_frames:
            self.animation_timer += dt
            if self.animation_timer >= self.animation_speed:
                self.animation_timer = 0
                self.current_frame = (self.current_frame + 1) % len(self.animation_frames.get(self.direction, [self.image]))
                
                # 更新当前帧图片
                direction_frames = self.animation_frames.get(self.direction, [self.image])
                if direction_frames:
                    self.image = direction_frames[self.current_frame % len(direction_frames)]
    
    def move(self, dx, dy, walls=None, entities=None):
        """
        移动实体（带碰撞检测）
        
        参数:
            dx: X方向移动量
            dy: Y方向移动量
            walls: 墙壁列表
            entities: 其他实体列表
            
        返回:
            bool: 是否成功移动
        """
        if dx == 0 and dy == 0:
            self.is_moving = False
            return False
        
        self.is_moving = True
        
        # 保存原始位置
        original_x = self.x
        original_y = self.y
        
        # 尝试移动
        new_x = original_x + dx
        new_y = original_y + dy
        
        # 检查X方向碰撞
        self.x = new_x
        self.rect.x = int(new_x)
        
        if self.check_collision(walls, entities):
            self.x = original_x
            self.rect.x = int(original_x)
            dx = 0
        
        # 检查Y方向碰撞
        self.y = new_y
        self.rect.y = int(new_y)
        
        if self.check_collision(walls, entities):
            self.y = original_y
            self.rect.y = int(original_y)
            dy = 0
        
        # 更新方向
        if dx != 0:
            self.direction = RIGHT if dx > 0 else LEFT
        elif dy != 0:
            self.direction = DOWN if dy > 0 else UP
        
        return dx != 0 or dy != 0
    
    def check_collision(self, walls, entities):
        """
        检查碰撞
        
        参数:
            walls: 墙壁列表
            entities: 其他实体列表
            
        返回:
            bool: 是否发生碰撞
        """
        # 检查墙壁碰撞
        if walls:
            for wall in walls:
                if self.rect.colliderect(wall):
                    return True
        
        # 检查与其他实体碰撞
        if entities:
            for entity in entities:
                if entity is not self and entity.active and entity.solid:
                    if self.rect.colliderect(entity.rect):
                        return True
        
        return False
    
    def load_direction_sprites(self, base_name):
        """
        加载各方向的精灵图片
        
        参数:
            base_name: 图片基础名称（如 'player'）
        """
        directions = ['up', 'down', 'left', 'right']
        for direction in directions:
            image_path = os.path.join(IMAGES_DIR, f'{base_name}_{direction}.png')
            if os.path.exists(image_path):
                image = pygame.image.load(image_path).convert_alpha()
                image = pygame.transform.scale(image, (self.width, self.height))
                
                # 存储各方向的帧（目前每方向只有一帧）
                direction_key = {
                    'up': UP,
                    'down': DOWN,
                    'left': LEFT,
                    'right': RIGHT
                }.get(direction, DOWN)
                
                self.animation_frames[direction_key] = [image]
                
                # 设置初始图片
                if direction == 'down':
                    self.image = image
                    self.original_image = image.copy()


class LivingEntity(MovableEntity):
    """
    有生命的实体基类
    玩家、怪物、Boss等有血量的对象继承此类
    """
    
    def __init__(self, x, y, image_path=None, width=TILE_SIZE, height=TILE_SIZE, max_health=100):
        """
        初始化有生命的实体
        
        参数:
            x: X坐标
            y: Y坐标
            image_path: 图片路径
            width: 宽度
            height: 高度
            max_health: 最大生命值
        """
        super().__init__(x, y, image_path, width, height)
        
        # 生命值属性
        self.max_health = max_health
        self.health = max_health
        self.is_dead = False
        
        # 战斗属性
        self.attack_damage = 10
        self.attack_range = 40
        self.attack_cooldown = 1000  # 毫秒
        self.last_attack_time = 0
        
        # 受伤无敌时间
        self.invincible_time = 1000  # 毫秒
        self.last_damage_time = 0
        self.is_invincible = False
        
    def update(self, dt, *args):
        """
        更新有生命的实体状态
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 更新无敌状态
        self.update_invincibility(dt)
        
    def update_invincibility(self, dt):
        """
        更新无敌状态
        
        参数:
            dt: 时间增量
        """
        if self.is_invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_damage_time >= self.invincible_time:
                self.is_invincible = False
                
    def take_damage(self, damage):
        """
        受到伤害
        
        参数:
            damage: 伤害值
            
        返回:
            bool: 是否实际造成了伤害
        """
        if self.is_invincible or self.is_dead:
            return False
        
        # 扣除生命值
        self.health -= damage
        self.last_damage_time = pygame.time.get_ticks()
        self.is_invincible = True
        
        # 检查是否死亡
        if self.health <= 0:
            self.health = 0
            self.die()
        
        return True
    
    def heal(self, amount):
        """
        恢复生命值
        
        参数:
            amount: 恢复量
        """
        if not self.is_dead:
            self.health = min(self.health + amount, self.max_health)
    
    def die(self):
        """
        实体死亡
        """
        self.is_dead = True
        self.active = False
        
    def can_attack(self):
        """
        检查是否可以攻击
        
        返回:
            bool: 是否可以攻击
        """
        if self.is_dead:
            return False
        
        current_time = pygame.time.get_ticks()
        return current_time - self.last_attack_time >= self.attack_cooldown
    
    def attack(self, target):
        """
        攻击目标
        
        参数:
            target: 目标实体
            
        返回:
            bool: 是否成功攻击
        """
        if not self.can_attack():
            return False
        
        # 检查距离
        if self.distance_to(target) > self.attack_range:
            return False
        
        # 造成伤害
        target.take_damage(self.attack_damage)
        self.last_attack_time = pygame.time.get_ticks()
        
        return True
    
    def get_health_percentage(self):
        """
        获取生命值百分比
        
        返回:
            float: 0.0 ~ 1.0 的百分比
        """
        if self.max_health <= 0:
            return 0.0
        return self.health / self.max_health
