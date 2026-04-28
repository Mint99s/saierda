# -*- coding: utf-8 -*-
"""
物品系统模块
实现钥匙、宝箱、生命值等物品的功能
"""
import pygame
import os
import sys
import random

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .base_entity import BaseEntity


class Item(BaseEntity):
    """
    物品基类
    所有可收集物品的基类
    """
    
    def __init__(self, x, y, image_path=None, item_type='generic'):
        """
        初始化物品
        
        参数:
            x: X坐标
            y: Y坐标
            image_path: 图片路径
            item_type: 物品类型
        """
        super().__init__(x, y, image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.item_type = item_type
        self.solid = False  # 物品没有碰撞
        self.can_interact = True  # 可以交互
        
    def on_collect(self, player):
        """
        物品被收集时的回调
        
        参数:
            player: 玩家对象
            
        返回:
            bool: 是否成功收集
        """
        self.deactivate()
        return True


class Key(Item):
    """
    钥匙类
    用于打开锁着的门
    """
    
    def __init__(self, x, y):
        """
        初始化钥匙
        
        参数:
            x: X坐标
            y: Y坐标
        """
        image_path = os.path.join(IMAGES_DIR, 'key.png')
        super().__init__(x, y, image_path, item_type='key')
        
        # 动画属性
        self.float_offset = 0
        self.float_speed = 0.05
        self.float_range = 5
        
    def update(self, dt, *args):
        """
        更新钥匙状态（浮动动画）
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 浮动动画
        self.float_offset += self.float_speed * dt
        float_y = int(self.float_range * (1 - abs(1 - 2 * ((self.float_offset % 1000) / 1000))))
        self.rect.y = int(self.y) + float_y
        
    def on_collect(self, player):
        """
        钥匙被收集
        
        参数:
            player: 玩家对象
            
        返回:
            bool: 是否成功收集
        """
        player.add_key(1)
        return super().on_collect(player)


class HealthPotion(Item):
    """
    生命药水类
    恢复玩家生命值
    """
    
    def __init__(self, x, y, heal_amount=HEALTH_PICKUP_AMOUNT):
        """
        初始化生命药水
        
        参数:
            x: X坐标
            y: Y坐标
            heal_amount: 恢复量
        """
        image_path = os.path.join(IMAGES_DIR, 'health.png')
        super().__init__(x, y, image_path, item_type='health')
        
        self.heal_amount = heal_amount
        
        # 动画属性
        self.float_offset = random.randint(0, 1000)
        self.float_speed = 0.04
        self.float_range = 4
        
    def update(self, dt, *args):
        """
        更新药水状态（浮动动画）
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 浮动动画
        self.float_offset += self.float_speed * dt
        float_y = int(self.float_range * (1 - abs(1 - 2 * ((self.float_offset % 1000) / 1000))))
        self.rect.y = int(self.y) + float_y
        
    def on_collect(self, player):
        """
        药水被收集
        
        参数:
            player: 玩家对象
            
        返回:
            bool: 是否成功收集
        """
        # 只有生命值未满时才能收集
        if player.health < player.max_health:
            player.heal(self.heal_amount)
            return super().on_collect(player)
        return False


class Chest(BaseEntity):
    """
    宝箱类
    可以打开获得物品
    """
    
    def __init__(self, x, y, contents=None):
        """
        初始化宝箱
        
        参数:
            x: X坐标
            y: Y坐标
            contents: 宝箱内容（可选）
        """
        # 加载关闭的宝箱图片
        self.closed_image_path = os.path.join(IMAGES_DIR, 'chest_closed.png')
        self.open_image_path = os.path.join(IMAGES_DIR, 'chest_open.png')
        
        super().__init__(x, y, self.closed_image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.solid = True  # 宝箱有碰撞
        self.can_interact = True
        
        # 宝箱状态
        self.is_open = False
        
        # 宝箱内容
        self.contents = contents if contents else self._generate_contents()
        
    def _generate_contents(self):
        """
        随机生成宝箱内容
        
        返回:
            dict: 内容描述
        """
        # 随机选择内容类型
        content_type = random.choice(['key', 'health', 'both'])
        
        contents = {}
        
        if content_type in ['key', 'both']:
            contents['keys'] = random.randint(1, 2)
            
        if content_type in ['health', 'both']:
            contents['health'] = random.randint(25, 50)
            
        return contents
        
    def open(self, player):
        """
        打开宝箱
        
        参数:
            player: 玩家对象
            
        返回:
            bool: 是否成功打开
        """
        if self.is_open:
            return False
        
        self.is_open = True
        
        # 切换到打开的图片
        if os.path.exists(self.open_image_path):
            self.original_image = pygame.image.load(self.open_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
        
        # 给予玩家内容
        if 'keys' in self.contents:
            player.add_key(self.contents['keys'])
            
        if 'health' in self.contents:
            player.heal(self.contents['health'])
        
        # 宝箱打开后不再有碰撞
        self.solid = False
        
        return True
        
    def can_open(self):
        """
        检查是否可以打开
        
        返回:
            bool: 是否可以打开
        """
        return not self.is_open and self.active
        
    def get_contents_description(self):
        """
        获取内容描述
        
        返回:
            str: 内容描述字符串
        """
        desc = []
        if 'keys' in self.contents:
            desc.append(f"{self.contents['keys']} 把钥匙")
        if 'health' in self.contents:
            desc.append(f"{self.contents['health']} 点生命值")
        return ", ".join(desc)
