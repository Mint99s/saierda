# -*- coding: utf-8 -*-
"""
地图管理器模块
实现多房间之间的切换和管理
"""
import pygame
import os
import sys
import random

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from .room import Room


class MapManager:
    """
    地图管理器类
    管理所有房间和房间之间的连接
    """
    
    def __init__(self):
        """
        初始化地图管理器
        """
        self.rooms = {}  # room_id -> Room对象
        self.current_room_id = 0
        self.next_room_id = 0
        
        # 房间连接关系
        self.connections = {}  # (room_id, door_index) -> (target_room_id, target_x, target_y)
        
    def generate_map(self, num_rooms=NUM_ROOMS):
        """
        生成完整的地图
        
        参数:
            num_rooms: 房间数量
        """
        print(f"生成地图，共 {num_rooms} 个房间...")
        
        # 清空现有房间
        self.rooms = {}
        self.connections = {}
        self.next_room_id = 0
        
        # 生成起始房间
        start_room = self._create_room(room_type='start')
        self.rooms[start_room.room_id] = start_room
        
        # 生成中间房间
        for i in range(1, num_rooms - 1):
            # 随机选择房间类型
            room_type = random.choice(['normal', 'normal', 'puzzle'])
            difficulty = min(i // 2 + 1, 3)
            
            room = self._create_room(room_type=room_type, difficulty=difficulty)
            self.rooms[room.room_id] = room
            
            # 连接到前一个房间
            self._connect_rooms(
                list(self.rooms.keys())[-2],  # 前一个房间
                room.room_id  # 当前房间
            )
            
        # 生成Boss房间
        if num_rooms > 1:
            boss_room = self._create_room(room_type='boss')
            self.rooms[boss_room.room_id] = boss_room
            
            # 连接到最后一个普通房间
            last_normal_room_id = list(self.rooms.keys())[-2]
            self._connect_rooms(last_normal_room_id, boss_room.room_id)
            
        # 设置当前房间为起始房间
        self.current_room_id = start_room.room_id
        
        print("地图生成完成！")
        
    def _create_room(self, room_type='normal', difficulty=1):
        """
        创建一个新房间
        
        参数:
            room_type: 房间类型
            difficulty: 难度
            
        返回:
            Room: 新房间对象
        """
        room_id = self.next_room_id
        self.next_room_id += 1
        
        is_boss_room = (room_type == 'boss')
        room = Room(room_id=room_id, is_boss_room=is_boss_room)
        room.generate(room_type=room_type, difficulty=difficulty)
        
        return room
        
    def _connect_rooms(self, room1_id, room2_id):
        """
        连接两个房间
        
        参数:
            room1_id: 第一个房间ID
            room2_id: 第二个房间ID
        """
        room1 = self.rooms.get(room1_id)
        room2 = self.rooms.get(room2_id)
        
        if not room1 or not room2:
            return
            
        # 确保房间1有门
        if not room1.doors:
            # 如果没有门，创建一个
            door = Door(
                (room1.width - 2) * TILE_SIZE,
                (room1.height // 2) * TILE_SIZE,
                is_locked=False
            )
            room1.doors.append(door)
            
        # 获取房间1的最后一个门
        door_index = len(room1.doors) - 1
        door1 = room1.doors[door_index]
        
        # 设置门1的目标
        # 目标位置在房间2的对应位置
        target_x = TILE_SIZE * 2
        target_y = (room2.height // 2) * TILE_SIZE
        
        door1.set_target(room2_id, target_x, target_y)
        
        # 确保房间2有返回门
        if not room2.doors:
            # 创建返回门
            return_door = Door(
                TILE_SIZE,
                (room2.height // 2) * TILE_SIZE,
                is_locked=False
            )
            room2.doors.append(return_door)
            
        # 设置返回门的目标
        return_door_index = len(room2.doors) - 1
        return_door = room2.doors[return_door_index]
        
        return_target_x = (room1.width - 3) * TILE_SIZE
        return_target_y = (room1.height // 2) * TILE_SIZE
        
        return_door.set_target(room1_id, return_target_x, return_target_y)
        
    def get_current_room(self):
        """
        获取当前房间
        
        返回:
            Room: 当前房间对象
        """
        return self.rooms.get(self.current_room_id)
        
    def switch_room(self, target_room_id, player_x=None, player_y=None):
        """
        切换到指定房间
        
        参数:
            target_room_id: 目标房间ID
            player_x: 玩家在新房间的X坐标（可选）
            player_y: 玩家在新房间的Y坐标（可选）
            
        返回:
            tuple: (success, new_x, new_y)
        """
        if target_room_id not in self.rooms:
            return (False, None, None)
            
        # 切换当前房间
        old_room_id = self.current_room_id
        self.current_room_id = target_room_id
        
        # 获取新房间
        new_room = self.rooms[target_room_id]
        
        # 确定玩家位置
        if player_x is None or player_y is None:
            # 使用房间的默认出生点
            player_x, player_y = new_room.get_player_spawn()
            
        # 标记房间为已探索
        new_room.explored = True
        
        print(f"从房间 {old_room_id} 切换到房间 {target_room_id}")
        
        return (True, player_x, player_y)
        
    def check_door_transition(self, player):
        """
        检查玩家是否通过门进行房间切换
        
        参数:
            player: 玩家对象
            
        返回:
            tuple: (should_switch, target_room_id, target_x, target_y)
        """
        current_room = self.get_current_room()
        if not current_room:
            return (False, None, None, None)
            
        # 检查玩家与门的碰撞
        for door in current_room.doors:
            if not door.active:
                continue
                
            # 检查玩家是否靠近门
            distance = player.distance_to(door)
            if distance < TILE_SIZE:
                # 检查门是否打开
                if door.is_open:
                    # 如果门有目标，切换房间
                    if door.target_room_id is not None:
                        return (True, door.target_room_id, door.target_x, door.target_y)
                else:
                    # 门没打开，尝试打开
                    if door.is_locked:
                        # 需要钥匙
                        if player.has_key():
                            # 提示玩家可以使用钥匙
                            pass
                    else:
                        # 普通门可以直接打开
                        door.open(player)
                        
        return (False, None, None, None)
        
    def update(self, dt, player):
        """
        更新当前房间
        
        参数:
            dt: 时间增量
            player: 玩家对象
        """
        current_room = self.get_current_room()
        if current_room:
            current_room.update(dt, player)
            
    def get_room_by_id(self, room_id):
        """
        根据ID获取房间
        
        参数:
            room_id: 房间ID
            
        返回:
            Room: 房间对象或None
        """
        return self.rooms.get(room_id)
        
    def get_all_rooms(self):
        """
        获取所有房间
        
        返回:
            dict: 房间ID到房间对象的映射
        """
        return self.rooms.copy()
        
    def get_explored_rooms(self):
        """
        获取已探索的房间数量
        
        返回:
            int: 已探索房间数
        """
        count = 0
        for room in self.rooms.values():
            if room.explored:
                count += 1
        return count
        
    def get_cleared_rooms(self):
        """
        获取已清除的房间数量
        
        返回:
            int: 已清除房间数
        """
        count = 0
        for room in self.rooms.values():
            if room.cleared:
                count += 1
        return count
