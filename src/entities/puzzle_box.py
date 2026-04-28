# -*- coding: utf-8 -*-
"""
推箱谜题模块
实现可推动的箱子和谜题逻辑
"""
import pygame
import os
import sys

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .base_entity import BaseEntity


class PuzzleBox(BaseEntity):
    """
    推箱谜题的箱子类
    可以被玩家推动，用于触发机关或解开谜题
    """
    
    def __init__(self, x, y, box_id=0):
        """
        初始化箱子
        
        参数:
            x: X坐标
            y: Y坐标
            box_id: 箱子ID
        """
        image_path = os.path.join(IMAGES_DIR, 'box.png')
        super().__init__(x, y, image_path, width=TILE_SIZE, height=TILE_SIZE)
        
        self.box_id = box_id
        self.solid = True  # 箱子有碰撞
        self.can_interact = True
        
        # 箱子状态
        self.is_on_button = False
        self.current_button = None
        
        # 移动状态
        self.is_moving = False
        self.move_direction = None
        self.move_target_x = 0
        self.move_target_y = 0
        self.move_speed = BOX_PUSH_SPEED
        
        # 原始位置（用于重置谜题）
        self.original_x = x
        self.original_y = y
        
    def push(self, direction, walls=None, boxes=None, buttons=None):
        """
        推动箱子
        
        参数:
            direction: 推动方向 (UP, DOWN, LEFT, RIGHT)
            walls: 墙壁列表
            boxes: 其他箱子列表
            buttons: 按钮列表
            
        返回:
            bool: 是否成功推动
        """
        if self.is_moving:
            return False
        
        # 计算目标位置
        dx, dy = direction
        target_x = self.x + dx * TILE_SIZE
        target_y = self.y + dy * TILE_SIZE
        
        # 检查目标位置是否有墙壁
        if walls:
            target_rect = pygame.Rect(target_x, target_y, self.width, self.height)
            for wall in walls:
                if target_rect.colliderect(wall):
                    return False
        
        # 检查目标位置是否有其他箱子
        if boxes:
            target_rect = pygame.Rect(target_x, target_y, self.width, self.height)
            for box in boxes:
                if box is not self and box.active:
                    if target_rect.colliderect(box.rect):
                        return False
        
        # 可以推动，开始移动动画
        self.is_moving = True
        self.move_direction = direction
        self.move_target_x = target_x
        self.move_target_y = target_y
        
        return True
        
    def update(self, dt, buttons=None):
        """
        更新箱子状态
        
        参数:
            dt: 时间增量
            buttons: 按钮列表（用于检查是否压在按钮上）
        """
        super().update(dt, *[buttons])
        
        # 处理移动动画
        if self.is_moving:
            dx, dy = self.move_direction
            
            # 计算当前帧移动距离
            move_distance = self.move_speed * dt / 1000.0
            
            # 检查是否到达目标
            if dx != 0:
                remaining = abs(self.move_target_x - self.x)
                if remaining <= move_distance:
                    self.x = self.move_target_x
                    self.is_moving = False
                else:
                    self.x += dx * move_distance
                    
            if dy != 0:
                remaining = abs(self.move_target_y - self.y)
                if remaining <= move_distance:
                    self.y = self.move_target_y
                    self.is_moving = False
                else:
                    self.y += dy * move_distance
            
            # 更新矩形位置
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)
        
        # 检查是否在按钮上
        if buttons and not self.is_moving:
            self.check_button_collision(buttons)
            
    def check_button_collision(self, buttons):
        """
        检查与按钮的碰撞
        
        参数:
            buttons: 按钮列表
        """
        found_button = None
        
        for button in buttons:
            if button.active:
                # 检查箱子中心是否在按钮中心附近
                box_cx, box_cy = self.get_center()
                button_cx = button.x + button.width // 2
                button_cy = button.y + button.height // 2
                
                # 简单的碰撞检查
                if abs(box_cx - button_cx) < TILE_SIZE // 2 and abs(box_cy - button_cy) < TILE_SIZE // 2:
                    found_button = button
                    break
        
        # 更新按钮状态
        if found_button:
            if not self.is_on_button:
                # 刚压到按钮
                self.is_on_button = True
                self.current_button = found_button
                found_button.press(self)
        else:
            if self.is_on_button and self.current_button:
                # 离开按钮
                self.is_on_button = False
                if self.current_button.pressed_by is self:
                    self.current_button.release()
                self.current_button = None
                
    def reset(self):
        """
        重置箱子到原始位置
        """
        self.set_position(self.original_x, self.original_y)
        self.is_moving = False
        self.is_on_button = False
        if self.current_button and self.current_button.pressed_by is self:
            self.current_button.release()
        self.current_button = None


class PushPuzzle:
    """
    推箱谜题管理类
    管理多个箱子和按钮的谜题逻辑
    """
    
    def __init__(self, puzzle_id=0):
        """
        初始化推箱谜题
        
        参数:
            puzzle_id: 谜题ID
        """
        self.puzzle_id = puzzle_id
        self.boxes = []
        self.buttons = []
        self.solved = False
        self.solved_callback = None
        
        # 谜题状态
        self.original_box_positions = {}
        
    def add_box(self, box):
        """
        添加箱子
        
        参数:
            box: PuzzleBox对象
        """
        self.boxes.append(box)
        self.original_box_positions[box.box_id] = (box.original_x, box.original_y)
        
    def add_button(self, button):
        """
        添加按钮
        
        参数:
            button: Button对象
        """
        self.buttons.append(button)
        # 设置按钮需要箱子
        button.needs_box = True
        
    def check_solved(self):
        """
        检查谜题是否解开
        
        返回:
            bool: 是否解开
        """
        if not self.buttons:
            return True
            
        # 检查所有按钮是否都被按下
        for button in self.buttons:
            if not button.is_pressed:
                return False
                
        return True
        
    def update(self, dt):
        """
        更新谜题状态
        
        参数:
            dt: 时间增量
        """
        # 更新所有箱子
        for box in self.boxes:
            box.update(dt, self.buttons)
            
        # 检查是否解开
        was_solved = self.solved
        self.solved = self.check_solved()
        
        # 如果刚解开，调用回调
        if self.solved and not was_solved and self.solved_callback:
            self.solved_callback()
            
    def reset(self):
        """
        重置谜题
        """
        for box in self.boxes:
            box.reset()
            
        for button in self.buttons:
            button.release()
            
        self.solved = False
        
    def get_box_by_id(self, box_id):
        """
        根据ID获取箱子
        
        参数:
            box_id: 箱子ID
            
        返回:
            PuzzleBox: 箱子对象或None
        """
        for box in self.boxes:
            if box.box_id == box_id:
                return box
        return None
        
    def get_button_by_id(self, button_id):
        """
        根据ID获取按钮
        
        参数:
            button_id: 按钮ID
            
        返回:
            Button: 按钮对象或None
        """
        for button in self.buttons:
            if button.button_id == button_id:
                return button
        return None
