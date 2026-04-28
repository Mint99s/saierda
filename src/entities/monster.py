# -*- coding: utf-8 -*-
"""
怪物AI类模块
实现怪物的巡逻、追击、攻击等行为
"""
import pygame
import os
import sys
import random

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .base_entity import LivingEntity


class Monster(LivingEntity):
    """
    怪物类
    继承自有生命的实体基类，实现怪物AI行为
    """
    
    def __init__(self, x, y, monster_type='slime'):
        """
        初始化怪物
        
        参数:
            x: 初始X坐标
            y: 初始Y坐标
            monster_type: 怪物类型（默认 'slime'）
        """
        # 调用父类构造函数
        super().__init__(
            x, y,
            width=TILE_SIZE,
            height=TILE_SIZE,
            max_health=MONSTER_MAX_HEALTH
        )
        
        # 怪物类型
        self.monster_type = monster_type
        
        # 加载怪物精灵
        self.load_direction_sprites('monster')
        
        # 怪物属性
        self.speed = MONSTER_SPEED
        self.attack_damage = MONSTER_ATTACK_DAMAGE
        self.attack_range = MONSTER_ATTACK_RANGE
        self.attack_cooldown = MONSTER_ATTACK_COOLDOWN
        self.detection_range = MONSTER_DETECTION_RANGE
        
        # AI状态
        self.ai_state = 'patrol'  # 'patrol', 'chase', 'attack'
        self.patrol_timer = 0
        self.patrol_duration = 2000  # 毫秒
        self.patrol_direction = random.choice(DIRECTIONS)
        
        # 目标位置
        self.target = None
        
    def update(self, dt, player, walls=None, entities=None):
        """
        更新怪物状态和AI
        
        参数:
            dt: 时间增量
            player: 玩家对象
            walls: 墙壁列表
            entities: 其他实体列表
        """
        super().update(dt, *[player, walls, entities])
        
        # 更新AI行为
        self.update_ai(dt, player, walls, entities)
        
    def update_ai(self, dt, player, walls, entities):
        """
        更新AI行为
        
        参数:
            dt: 时间增量
            player: 玩家对象
            walls: 墙壁列表
            entities: 其他实体列表
        """
        if self.is_dead or not player.active:
            return
        
        # 计算到玩家的距离
        distance_to_player = self.distance_to(player)
        
        # 状态转换逻辑
        if distance_to_player <= self.attack_range:
            # 在攻击范围内
            self.ai_state = 'attack'
        elif distance_to_player <= self.detection_range:
            # 在检测范围内，追击玩家
            self.ai_state = 'chase'
        else:
            # 不在检测范围内，巡逻
            self.ai_state = 'patrol'
        
        # 执行对应状态的行为
        if self.ai_state == 'patrol':
            self.patrol(dt, walls, entities)
        elif self.ai_state == 'chase':
            self.chase(player, walls, entities)
        elif self.ai_state == 'attack':
            self.attack_player(player)
            
    def patrol(self, dt, walls, entities):
        """
        巡逻行为
        
        参数:
            dt: 时间增量
            walls: 墙壁列表
            entities: 其他实体列表
        """
        self.patrol_timer += dt
        
        # 定时改变巡逻方向
        if self.patrol_timer >= self.patrol_duration:
            self.patrol_timer = 0
            self.patrol_direction = random.choice(DIRECTIONS)
        
        # 计算移动向量
        dx = self.patrol_direction[0] * self.speed * 0.5  # 巡逻速度慢一些
        dy = self.patrol_direction[1] * self.speed * 0.5
        
        # 尝试移动
        moved = self.move(dx, dy, walls, entities)
        
        # 如果移动失败（撞到障碍物），改变方向
        if not moved and (dx != 0 or dy != 0):
            self.patrol_direction = random.choice(DIRECTIONS)
            
    def chase(self, player, walls, entities):
        """
        追击行为
        
        参数:
            player: 玩家对象
            walls: 墙壁列表
            entities: 其他实体列表
        """
        # 获取怪物和玩家的中心坐标
        monster_cx, monster_cy = self.get_center()
        player_cx, player_cy = player.get_center()
        
        # 计算到玩家的方向向量
        dx = 0
        dy = 0
        
        # 简单的追击AI：直接朝玩家方向移动
        if player_cx > monster_cx + 10:
            dx = self.speed
        elif player_cx < monster_cx - 10:
            dx = -self.speed
            
        if player_cy > monster_cy + 10:
            dy = self.speed
        elif player_cy < monster_cy - 10:
            dy = -self.speed
        
        # 斜向移动速度调整
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071
        
        # 移动
        self.move(dx, dy, walls, entities)
        
    def attack_player(self, player):
        """
        攻击玩家
        
        参数:
            player: 玩家对象
        """
        # 面朝玩家方向
        monster_cx, monster_cy = self.get_center()
        player_cx, player_cy = player.get_center()
        
        dx = player_cx - monster_cx
        dy = player_cy - monster_cy
        
        # 更新方向
        if abs(dx) > abs(dy):
            self.direction = RIGHT if dx > 0 else LEFT
        else:
            self.direction = DOWN if dy > 0 else UP
        
        # 尝试攻击
        if self.can_attack():
            self.attack(player)
            
    def draw(self, surface, camera_x=0, camera_y=0):
        """
        绘制怪物
        
        参数:
            surface: 目标表面
            camera_x: 相机X偏移
            camera_y: 相机Y偏移
        """
        if not self.active:
            return
        
        # 无敌状态闪烁（受伤时）
        if self.is_invincible:
            current_time = pygame.time.get_ticks()
            if (current_time // 100) % 2 == 0:
                temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                temp_surface.blit(self.image, (0, 0))
                temp_surface.set_alpha(128)
                surface.blit(temp_surface, (self.x - camera_x, self.y - camera_y))
            else:
                super().draw(surface, camera_x, camera_y)
        else:
            super().draw(surface, camera_x, camera_y)
            
    def draw_health_bar(self, surface, camera_x=0, camera_y=0):
        """
        绘制怪物生命值条
        
        参数:
            surface: 目标表面
            camera_x: 相机X偏移
            camera_y: 相机Y偏移
        """
        if not self.active or self.is_dead:
            return
        
        bar_width = self.width - 10
        bar_height = 5
        bar_x = self.x - camera_x + 5
        bar_y = self.y - camera_y - 10
        
        # 背景
        pygame.draw.rect(surface, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
        
        # 生命值
        health_width = int(bar_width * self.get_health_percentage())
        if health_width > 0:
            pygame.draw.rect(surface, RED, (bar_x, bar_y, health_width, bar_height))
        
        # 边框
        pygame.draw.rect(surface, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)


class Boss(Monster):
    """
    Boss类
    继承自怪物类，实现更强的Boss AI和属性
    """
    
    def __init__(self, x, y):
        """
        初始化Boss
        
        参数:
            x: 初始X坐标
            y: 初始Y坐标
        """
        # 调用父类构造函数
        super().__init__(x, y, monster_type='boss')
        
        # 重置Boss属性
        self.width = TILE_SIZE * 2
        self.height = TILE_SIZE * 2
        self.max_health = BOSS_MAX_HEALTH
        self.health = BOSS_MAX_HEALTH
        
        # 重新加载Boss精灵
        self.load_boss_sprites()
        
        # Boss属性
        self.speed = BOSS_SPEED
        self.attack_damage = BOSS_ATTACK_DAMAGE
        self.attack_range = BOSS_ATTACK_RANGE
        self.attack_cooldown = BOSS_ATTACK_COOLDOWN
        self.detection_range = BOSS_DETECTION_RANGE
        
        # Boss特殊状态
        self.special_attack_cooldown = 5000  # 特殊攻击冷却
        self.last_special_attack = 0
        self.is_special_attacking = False
        self.special_attack_duration = 1000
        
        # 阶段
        self.phase = 1  # 1: 正常, 2: 愤怒
        
    def load_boss_sprites(self):
        """
        加载Boss精灵
        """
        directions = ['up', 'down', 'left', 'right']
        for direction in directions:
            image_path = os.path.join(IMAGES_DIR, f'boss_{direction}.png')
            if os.path.exists(image_path):
                image = pygame.image.load(image_path).convert_alpha()
                image = pygame.transform.scale(image, (self.width, self.height))
                
                direction_key = {
                    'up': UP,
                    'down': DOWN,
                    'left': LEFT,
                    'right': RIGHT
                }.get(direction, DOWN)
                
                self.animation_frames[direction_key] = [image]
                
                if direction == 'down':
                    self.image = image
                    self.original_image = image.copy()
                    
    def update(self, dt, player, walls=None, entities=None):
        """
        更新Boss状态
        
        参数:
            dt: 时间增量
            player: 玩家对象
            walls: 墙壁列表
            entities: 其他实体列表
        """
        super().update(dt, player, walls, entities)
        
        # 检查阶段变化
        self.check_phase_transition()
        
        # 更新特殊攻击
        self.update_special_attack(dt, player)
        
    def check_phase_transition(self):
        """
        检查阶段转换
        """
        health_percentage = self.get_health_percentage()
        
        if health_percentage < 0.5 and self.phase == 1:
            # 生命值低于50%，进入愤怒阶段
            self.phase = 2
            self.speed *= 1.3  # 速度增加
            self.attack_damage = int(self.attack_damage * 1.5)  # 伤害增加
            
    def update_special_attack(self, dt, player):
        """
        更新特殊攻击
        
        参数:
            dt: 时间增量
            player: 玩家对象
        """
        current_time = pygame.time.get_ticks()
        
        # 特殊攻击逻辑
        if self.phase == 2:  # 愤怒阶段可以使用特殊攻击
            if not self.is_special_attacking:
                if current_time - self.last_special_attack >= self.special_attack_cooldown:
                    if self.distance_to(player) < self.attack_range * 2:
                        # 开始特殊攻击
                        self.is_special_attacking = True
                        self.special_attack_start_time = current_time
                        self.last_special_attack = current_time
        else:
            # 更新特殊攻击状态
            if self.is_special_attacking:
                if current_time - self.special_attack_start_time >= self.special_attack_duration:
                    self.is_special_attacking = False
                    
    def draw(self, surface, camera_x=0, camera_y=0):
        """
        绘制Boss
        
        参数:
            surface: 目标表面
            camera_x: 相机X偏移
            camera_y: 相机Y偏移
        """
        if not self.active:
            return
        
        # 愤怒阶段效果（红色闪烁）
        if self.phase == 2:
            current_time = pygame.time.get_ticks()
            if (current_time // 200) % 2 == 0:
                # 红色叠加
                temp_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                temp_surface.blit(self.image, (0, 0))
                
                # 创建红色叠加层
                red_overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                red_overlay.fill((255, 0, 0, 50))
                temp_surface.blit(red_overlay, (0, 0))
                
                surface.blit(temp_surface, (self.x - camera_x, self.y - camera_y))
            else:
                super().draw(surface, camera_x, camera_y)
        else:
            super().draw(surface, camera_x, camera_y)
            
        # 特殊攻击效果
        if self.is_special_attacking:
            cx = self.x - camera_x + self.width // 2
            cy = self.y - camera_y + self.height // 2
            
            # 绘制冲击波效果
            current_time = pygame.time.get_ticks()
            progress = (current_time - self.special_attack_start_time) / self.special_attack_duration
            radius = int(self.attack_range * 2 * progress)
            
            shockwave_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(
                shockwave_surface,
                (255, 100, 100, int(255 * (1 - progress))),
                (radius, radius),
                radius,
                5
            )
            surface.blit(shockwave_surface, (cx - radius, cy - radius))
            
    def draw_health_bar(self, surface, x=250, y=20, width=300, height=20):
        """
        绘制Boss生命值条（屏幕顶部）
        
        参数:
            surface: 目标表面
            x: X坐标
            y: Y坐标
            width: 宽度
            height: 高度
        """
        if not self.active or self.is_dead:
            return
        
        # 标题
        font = pygame.font.Font(None, 24)
        if self.phase == 2:
            title = font.render('BOSS (愤怒)', True, RED)
        else:
            title = font.render('BOSS', True, ORANGE)
        surface.blit(title, (x, y - 25))
        
        # 背景
        pygame.draw.rect(surface, DARK_GRAY, (x, y, width, height))
        
        # 生命值
        health_width = int(width * self.get_health_percentage())
        if health_width > 0:
            if self.phase == 2:
                color = RED
            else:
                color = ORANGE
            pygame.draw.rect(surface, color, (x, y, health_width, height))
        
        # 边框
        pygame.draw.rect(surface, WHITE, (x, y, width, height), 2)
        
        # 文字显示
        font = pygame.font.Font(None, 20)
        text = font.render(f'{self.health}/{self.max_health}', True, WHITE)
        text_rect = text.get_rect(center=(x + width // 2, y + height // 2))
        surface.blit(text, text_rect)
