# -*- coding: utf-8 -*-
"""
房间类模块
实现单个房间的管理和渲染
"""
import pygame
import os
import sys
import random

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from entities.base_entity import BaseEntity
from entities.player import Player
from entities.monster import Monster, Boss
from entities.items import Key, HealthPotion, Chest
from entities.mechanics import Door, Button, Exit, SpawnPoint
from entities.puzzle_box import PuzzleBox, PushPuzzle


class Room:
    """
    房间类
    管理单个房间的所有实体和逻辑
    """
    
    def __init__(self, room_id=0, is_boss_room=False):
        """
        初始化房间
        
        参数:
            room_id: 房间ID
            is_boss_room: 是否是Boss房间
        """
        self.room_id = room_id
        self.is_boss_room = is_boss_room
        
        # 房间尺寸（单位：瓦片）
        self.width = ROOM_WIDTH
        self.height = ROOM_HEIGHT
        
        # 房间像素尺寸
        self.pixel_width = self.width * TILE_SIZE
        self.pixel_height = self.height * TILE_SIZE
        
        # 地图数据（二维数组）
        self.tile_map = [[TILE_FLOOR for _ in range(self.width)] for _ in range(self.height)]
        
        # 墙壁矩形列表（用于碰撞检测）
        self.walls = []
        
        # 实体列表
        self.monsters = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.chests = []
        self.doors = []
        self.buttons = []
        self.exits = []
        self.spawn_points = []
        self.boxes = []
        
        # 推箱谜题
        self.puzzles = []
        
        # Boss
        self.boss = None
        
        # 房间状态
        self.cleared = False
        self.explored = False
        
        # 房间主题
        self.theme = 'grass'  # 'grass', 'dungeon', 'cave'
        
    def generate(self, room_type='normal', difficulty=1):
        """
        生成房间内容
        
        参数:
            room_type: 房间类型 ('normal', 'puzzle', 'boss', 'start')
            difficulty: 难度等级
        """
        # 生成边界墙壁
        self._generate_boundary_walls()
        
        # 根据房间类型生成内容
        if room_type == 'start':
            self._generate_start_room()
        elif room_type == 'boss':
            self._generate_boss_room()
        elif room_type == 'puzzle':
            self._generate_puzzle_room()
        else:
            self._generate_normal_room(difficulty)
            
    def _generate_boundary_walls(self):
        """
        生成边界墙壁
        """
        for y in range(self.height):
            for x in range(self.width):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    self.tile_map[y][x] = TILE_WALL
                    
                    # 添加墙壁矩形用于碰撞检测
                    wall_rect = pygame.Rect(
                        x * TILE_SIZE,
                        y * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    self.walls.append(wall_rect)
                    
    def _generate_start_room(self):
        """
        生成起始房间
        """
        # 添加出生点
        spawn_x = self.pixel_width // 2 - TILE_SIZE // 2
        spawn_y = self.pixel_height // 2
        spawn = SpawnPoint(spawn_x, spawn_y, 'player')
        self.spawn_points.append(spawn)
        
        # 添加一些初始物品
        if random.random() < 0.5:
            key = Key(TILE_SIZE * 3, TILE_SIZE * 5)
            self.items.add(key)
            
        # 出口到下一个房间
        exit_door = Door(
            (self.width - 2) * TILE_SIZE,
            (self.height // 2) * TILE_SIZE,
            is_locked=False,
            is_open=False
        )
        self.doors.append(exit_door)
        
        # 在地图上标记门的位置
        door_tile_x = self.width - 2
        door_tile_y = self.height // 2
        self.tile_map[door_tile_y][door_tile_x] = TILE_DOOR
        
    def _generate_normal_room(self, difficulty):
        """
        生成普通房间
        
        参数:
            difficulty: 难度等级
        """
        # 随机生成一些内部墙壁
        num_internal_walls = random.randint(3, 8)
        for _ in range(num_internal_walls):
            x = random.randint(2, self.width - 3)
            y = random.randint(2, self.height - 3)
            self.tile_map[y][x] = TILE_WALL
            wall_rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            self.walls.append(wall_rect)
            
        # 生成怪物
        num_monsters = random.randint(1, 3) + difficulty
        for i in range(num_monsters):
            # 找一个安全的位置生成怪物
            while True:
                x = random.randint(2, self.width - 3) * TILE_SIZE
                y = random.randint(2, self.height - 3) * TILE_SIZE
                
                # 检查是否在墙壁上
                tile_x = x // TILE_SIZE
                tile_y = y // TILE_SIZE
                if self.tile_map[tile_y][tile_x] != TILE_WALL:
                    break
                    
            monster = Monster(x, y)
            self.monsters.add(monster)
            
        # 生成物品
        if random.random() < 0.4:
            # 钥匙
            while True:
                x = random.randint(2, self.width - 3) * TILE_SIZE
                y = random.randint(2, self.height - 3) * TILE_SIZE
                tile_x = x // TILE_SIZE
                tile_y = y // TILE_SIZE
                if self.tile_map[tile_y][tile_x] != TILE_WALL:
                    break
            key = Key(x, y)
            self.items.add(key)
            
        if random.random() < 0.5:
            # 生命药水
            while True:
                x = random.randint(2, self.width - 3) * TILE_SIZE
                y = random.randint(2, self.height - 3) * TILE_SIZE
                tile_x = x // TILE_SIZE
                tile_y = y // TILE_SIZE
                if self.tile_map[tile_y][tile_x] != TILE_WALL:
                    break
            health = HealthPotion(x, y)
            self.items.add(health)
            
        # 生成宝箱
        if random.random() < 0.4:
            while True:
                x = random.randint(2, self.width - 3) * TILE_SIZE
                y = random.randint(2, self.height - 3) * TILE_SIZE
                tile_x = x // TILE_SIZE
                tile_y = y // TILE_SIZE
                if self.tile_map[tile_y][tile_x] != TILE_WALL:
                    break
            chest = Chest(x, y)
            self.chests.append(chest)
            
        # 生成门
        # 随机方向的门
        door_positions = [
            (0, self.height // 2),  # 左边
            (self.width - 1, self.height // 2),  # 右边
            (self.width // 2, 0),  # 上边
            (self.width // 2, self.height - 1),  # 下边
        ]
        
        # 随机选择1-2个位置放门
        num_doors = random.randint(1, 2)
        selected_positions = random.sample(door_positions, num_doors)
        
        for tile_x, tile_y in selected_positions:
            is_locked = random.random() < 0.3  # 30%几率锁着
            door = Door(
                tile_x * TILE_SIZE,
                tile_y * TILE_SIZE,
                is_locked=is_locked
            )
            self.doors.append(door)
            self.tile_map[tile_y][tile_x] = TILE_DOOR_LOCKED if is_locked else TILE_DOOR
            
    def _generate_puzzle_room(self):
        """
        生成谜题房间
        """
        # 创建推箱谜题
        puzzle = PushPuzzle(puzzle_id=self.room_id)
        
        # 生成箱子和按钮
        num_pairs = random.randint(2, 3)
        
        # 清除中央区域的墙壁
        for y in range(3, self.height - 3):
            for x in range(3, self.width - 3):
                self.tile_map[y][x] = TILE_FLOOR
                # 从墙壁列表中移除
                wall_rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                if wall_rect in self.walls:
                    self.walls.remove(wall_rect)
        
        # 生成箱子和按钮对
        for i in range(num_pairs):
            # 箱子位置
            box_x = (4 + i * 3) * TILE_SIZE
            box_y = (self.height // 2) * TILE_SIZE
            box = PuzzleBox(box_x, box_y, box_id=i)
            self.boxes.append(box)
            puzzle.add_box(box)
            
            # 按钮位置
            button_x = (self.width - 5 - i * 3) * TILE_SIZE
            button_y = (self.height // 2) * TILE_SIZE
            button = Button(button_x, button_y, button_id=i)
            self.buttons.append(button)
            puzzle.add_button(button)
            
            # 门（作为谜题的奖励）
            door = Door(
                (self.width - 2) * TILE_SIZE,
                (self.height // 2) * TILE_SIZE,
                is_locked=True
            )
            self.doors.append(door)
            
            # 让按钮控制门
            button.add_target(door)
            
        self.puzzles.append(puzzle)
        
    def _generate_boss_room(self):
        """
        生成Boss房间
        """
        self.is_boss_room = True
        
        # 清除内部墙壁，给Boss足够空间
        for y in range(2, self.height - 2):
            for x in range(2, self.width - 2):
                self.tile_map[y][x] = TILE_FLOOR
                
        # 生成Boss（在房间中央偏右）
        boss_x = (self.width // 2 + 2) * TILE_SIZE
        boss_y = (self.height // 2) * TILE_SIZE - TILE_SIZE
        self.boss = Boss(boss_x, boss_y)
        
        # 出口（在房间右边，击败Boss后打开）
        exit_door = Door(
            (self.width - 2) * TILE_SIZE,
            (self.height // 2) * TILE_SIZE,
            is_locked=True,
            door_type='boss'
        )
        self.doors.append(exit_door)
        
        # 入口（在房间左边）
        entry_door = Door(
            TILE_SIZE,
            (self.height // 2) * TILE_SIZE,
            is_locked=False,
            door_type='boss'
        )
        self.doors.append(entry_door)
        
    def update(self, dt, player):
        """
        更新房间状态
        
        参数:
            dt: 时间增量
            player: 玩家对象
        """
        # 更新怪物
        for monster in self.monsters:
            monster.update(dt, player, self.walls, self.get_all_solid_entities())
            
            # 检查怪物攻击玩家
            if monster.distance_to(player) <= monster.attack_range:
                monster.attack(player)
                
            # 检查玩家攻击怪物
            if player.is_attacking:
                attack_area = player.get_attack_area()
                if attack_area and attack_area.colliderect(monster.rect):
                    monster.take_damage(player.attack_damage)
                    
        # 更新Boss
        if self.boss and self.boss.active:
            self.boss.update(dt, player, self.walls, self.get_all_solid_entities())
            
            # Boss攻击玩家
            if self.boss.distance_to(player) <= self.boss.attack_range:
                self.boss.attack(player)
                
            # 玩家攻击Boss
            if player.is_attacking:
                attack_area = player.get_attack_area()
                if attack_area and attack_area.colliderect(self.boss.rect):
                    self.boss.take_damage(player.attack_damage)
                    
        # 更新物品
        for item in self.items:
            item.update(dt)
            
            # 检查玩家拾取
            if player.collides_with(item):
                item.on_collect(player)
                
        # 更新谜题
        for puzzle in self.puzzles:
            puzzle.update(dt)
            
        # 更新箱子
        for box in self.boxes:
            box.update(dt, self.buttons)
            
        # 检查房间是否清除
        self.check_cleared()
        
    def get_all_solid_entities(self):
        """
        获取所有有碰撞的实体
        
        返回:
            list: 实体列表
        """
        entities = []
        
        # 怪物
        for monster in self.monsters:
            if monster.active and monster.solid:
                entities.append(monster)
                
        # Boss
        if self.boss and self.boss.active and self.boss.solid:
            entities.append(self.boss)
            
        # 宝箱
        for chest in self.chests:
            if chest.active and chest.solid:
                entities.append(chest)
                
        # 门
        for door in self.doors:
            if door.active and door.solid:
                entities.append(door)
                
        # 箱子
        for box in self.boxes:
            if box.active and box.solid:
                entities.append(box)
                
        return entities
        
    def check_cleared(self):
        """
        检查房间是否清除（所有怪物和Boss都被击败）
        """
        if self.cleared:
            return
            
        # 检查怪物
        all_monsters_dead = True
        for monster in self.monsters:
            if monster.active and not monster.is_dead:
                all_monsters_dead = False
                break
                
        # 检查Boss
        boss_dead = True
        if self.boss:
            if self.boss.active and not self.boss.is_dead:
                boss_dead = False
                
        if all_monsters_dead and boss_dead:
            self.cleared = True
            
            # 如果是Boss房间，打开出口门
            if self.is_boss_room:
                for door in self.doors:
                    if door.door_type == 'boss' and door.is_locked:
                        door.unlock()
                        
    def get_player_spawn(self):
        """
        获取玩家出生点
        
        返回:
            (x, y): 出生点坐标
        """
        # 优先使用出生点
        if self.spawn_points:
            return (self.spawn_points[0].x, self.spawn_points[0].y)
            
        # 默认在房间中央
        return (self.pixel_width // 2, self.pixel_height // 2)
        
    def get_tile_at(self, x, y):
        """
        获取指定位置的瓦片类型
        
        参数:
            x: 像素X坐标
            y: 像素Y坐标
            
        返回:
            int: 瓦片类型
        """
        tile_x = int(x) // TILE_SIZE
        tile_y = int(y) // TILE_SIZE
        
        if 0 <= tile_x < self.width and 0 <= tile_y < self.height:
            return self.tile_map[tile_y][tile_x]
        return TILE_WALL
