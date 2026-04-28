# -*- coding: utf-8 -*-
"""
机关系统模块
实现按钮、门、出口等机关功能
"""
import pygame
import os
import sys

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .base_entity import BaseEntity


class Door(BaseEntity):
    """
    门类
    可以是普通门或锁着的门
    """
    
    def __init__(self, x, y, is_locked=False, is_open=False, door_type='normal'):
        """
        初始化门
        
        参数:
            x: X坐标
            y: Y坐标
            is_locked: 是否锁着
            is_open: 是否打开
            door_type: 门类型 ('normal', 'exit', 'boss')
        """
        # 加载门图片
        self.closed_image_path = os.path.join(IMAGES_DIR, 'door_closed.png')
        self.locked_image_path = os.path.join(IMAGES_DIR, 'door_locked.png')
        self.open_image_path = os.path.join(IMAGES_DIR, 'door_open.png')
        
        # 确定初始图片
        if is_locked and not is_open:
            initial_image = self.locked_image_path
        elif not is_open:
            initial_image = self.closed_image_path
        else:
            initial_image = self.open_image_path
            
        super().__init__(x, y, initial_image, width=TILE_SIZE, height=TILE_SIZE)
        
        self.door_type = door_type
        self.is_locked = is_locked
        self.is_open = is_open
        self.solid = not is_open  # 关闭的门有碰撞
        self.can_interact = True
        
        # 门连接的房间
        self.target_room_id = None
        self.target_x = 0
        self.target_y = 0
        
    def open(self, player=None):
        """
        打开门
        
        参数:
            player: 玩家对象（可选，用于检查钥匙）
            
        返回:
            bool: 是否成功打开
        """
        if self.is_open:
            return False
        
        # 如果是锁着的门，检查钥匙
        if self.is_locked:
            if player and player.has_key():
                player.use_key()
                self.is_locked = False
            else:
                return False  # 没有钥匙，打不开
        
        self.is_open = True
        self.solid = False
        
        # 切换到打开的图片
        if os.path.exists(self.open_image_path):
            self.original_image = pygame.image.load(self.open_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
        
        return True
        
    def close(self):
        """
        关闭门
        
        返回:
            bool: 是否成功关闭
        """
        if not self.is_open:
            return False
        
        self.is_open = False
        self.solid = True
        
        # 切换到关闭的图片
        if self.is_locked and os.path.exists(self.locked_image_path):
            self.original_image = pygame.image.load(self.locked_image_path).convert_alpha()
        elif os.path.exists(self.closed_image_path):
            self.original_image = pygame.image.load(self.closed_image_path).convert_alpha()
            
        if self.original_image:
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
        
        return True
        
    def lock(self):
        """
        锁上门
        """
        self.is_locked = True
        if not self.is_open and os.path.exists(self.locked_image_path):
            self.original_image = pygame.image.load(self.locked_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
            
    def unlock(self):
        """
        解锁门
        """
        self.is_locked = False
        if not self.is_open and os.path.exists(self.closed_image_path):
            self.original_image = pygame.image.load(self.closed_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
            
    def set_target(self, room_id, x, y):
        """
        设置门的目标位置
        
        参数:
            room_id: 目标房间ID
            x: 目标X坐标
            y: 目标Y坐标
        """
        self.target_room_id = room_id
        self.target_x = x
        self.target_y = y


class Button(BaseEntity):
    """
    按钮类
    可以被按下触发机关
    """
    
    def __init__(self, x, y, button_id=0):
        """
        初始化按钮
        
        参数:
            x: X坐标
            y: Y坐标
            button_id: 按钮ID
        """
        self.up_image_path = os.path.join(IMAGES_DIR, 'button_up.png')
        self.down_image_path = os.path.join(IMAGES_DIR, 'button_down.png')
        
        super().__init__(x, y, self.up_image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.button_id = button_id
        self.is_pressed = False
        self.solid = False  # 按钮没有碰撞
        self.can_interact = True
        
        # 连接的目标（门、机关等）
        self.targets = []
        
        # 按钮状态
        self.needs_box = False  # 是否需要箱子压在上面
        self.pressed_by = None  # 被谁按下（玩家或箱子）
        
    def press(self, presser=None):
        """
        按下按钮
        
        参数:
            presser: 按下按钮的对象（玩家或箱子）
            
        返回:
            bool: 是否成功按下
        """
        if self.is_pressed:
            return False
        
        self.is_pressed = True
        self.pressed_by = presser
        
        # 切换到按下的图片
        if os.path.exists(self.down_image_path):
            self.original_image = pygame.image.load(self.down_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
        
        # 触发所有目标
        for target in self.targets:
            self._trigger_target(target)
        
        return True
        
    def release(self):
        """
        释放按钮
        
        返回:
            bool: 是否成功释放
        """
        if not self.is_pressed:
            return False
        
        self.is_pressed = False
        self.pressed_by = None
        
        # 切换到未按下的图片
        if os.path.exists(self.up_image_path):
            self.original_image = pygame.image.load(self.up_image_path).convert_alpha()
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
        
        # 取消触发所有目标
        for target in self.targets:
            self._untrigger_target(target)
        
        return True
        
    def _trigger_target(self, target):
        """
        触发目标
        
        参数:
            target: 目标对象
        """
        if isinstance(target, Door):
            target.open()
            
    def _untrigger_target(self, target):
        """
        取消触发目标
        
        参数:
            target: 目标对象
        """
        if isinstance(target, Door):
            target.close()
            
    def add_target(self, target):
        """
        添加目标
        
        参数:
            target: 目标对象
        """
        if target not in self.targets:
            self.targets.append(target)


class Exit(BaseEntity):
    """
    出口类
    用于完成关卡或游戏
    """
    
    def __init__(self, x, y, exit_type='level'):
        """
        初始化出口
        
        参数:
            x: X坐标
            y: Y坐标
            exit_type: 出口类型 ('level', 'game', 'boss')
        """
        image_path = os.path.join(IMAGES_DIR, 'exit.png')
        super().__init__(x, y, image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.exit_type = exit_type
        self.solid = False
        self.can_interact = True
        
        # 动画属性
        self.glow_offset = 0
        self.glow_speed = 0.03
        
    def update(self, dt, *args):
        """
        更新出口状态（发光动画）
        
        参数:
            dt: 时间增量
            *args: 其他参数
        """
        super().update(dt, *args)
        
        # 发光动画（通过alpha变化）
        self.glow_offset += self.glow_speed * dt
        
    def can_exit(self, player):
        """
        检查是否可以使用出口
        
        参数:
            player: 玩家对象
            
        返回:
            bool: 是否可以退出
        """
        # Boss出口需要击败Boss
        if self.exit_type == 'boss':
            # 这里可以添加检查Boss是否已击败的逻辑
            return True
        return True


class SpawnPoint(BaseEntity):
    """
    出生点类
    玩家的初始位置或复活点
    """
    
    def __init__(self, x, y, spawn_type='player'):
        """
        初始化出生点
        
        参数:
            x: X坐标
            y: Y坐标
            spawn_type: 出生点类型 ('player', 'monster')
        """
        image_path = os.path.join(IMAGES_DIR, 'spawn.png')
        super().__init__(x, y, image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.spawn_type = spawn_type
        self.solid = False
        self.can_interact = False
        self.active = False  # 出生点默认不显示
        
    def activate(self):
        """
        激活出生点（显示效果）
        """
        self.active = True
        
    def deactivate(self):
        """
        停用出生点
        """
        self.active = False
