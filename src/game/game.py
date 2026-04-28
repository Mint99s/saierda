# -*- coding: utf-8 -*-
"""
游戏主模块
实现游戏主循环和状态管理
"""
import pygame
import os
import sys
import io

# 设置控制台输出编码为UTF-8（解决Windows控制台乱码）
if sys.platform == 'win32':
    # 尝试设置控制台编码
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *
from entities.player import Player
from maps.map_manager import MapManager
from utils.asset_generator import generate_assets


class Game:
    """
    游戏主类
    管理游戏状态、主循环和渲染
    """
    
    def __init__(self):
        """
        初始化游戏
        """
        # 检查并生成素材
        self._check_and_generate_assets()
        
        # 初始化Pygame显示
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        
        # 游戏时钟
        self.clock = pygame.time.Clock()
        self.dt = 0  # 时间增量（毫秒）
        self.last_time = pygame.time.get_ticks()
        
        # 游戏状态
        self.game_state = STATE_MENU
        self.previous_state = None
        
        # 游戏对象
        self.player = None
        self.map_manager = None
        
        # 相机
        self.camera_x = 0
        self.camera_y = 0
        
        # 输入状态
        self.keys_pressed = {}
        self.keys_just_pressed = {}
        
        # 字体（支持中文）
        self.font_large = self._get_chinese_font(48)
        self.font_medium = self._get_chinese_font(36)
        self.font_small = self._get_chinese_font(24)
        
        # 消息系统
        self.messages = []
        self.message_duration = 3000  # 毫秒
        
        # 暂停
        self.running = True
        
    def _get_chinese_font(self, size):
        """
        获取支持中文的字体
        
        参数:
            size: 字体大小
            
        返回:
            pygame.font.Font: 字体对象
        """
        # 尝试的中文字体列表（按优先级排序）
        font_candidates = [
            # Windows常用中文字体
            'msyh.ttc',      # 微软雅黑
            'simhei.ttf',    # 黑体
            'simsun.ttc',    # 宋体
            'simkai.ttf',    # 楷体
            'simfang.ttf',   # 仿宋
            # macOS常用中文字体
            'PingFang.ttc',
            'STHeiti Light.ttc',
            # Linux常用中文字体
            'NotoSansCJK-Regular.ttc',
            'wqy-microhei.ttc',
        ]
        
        # 首先尝试使用pygame的SysFont
        try:
            # 尝试系统中文字体
            font = pygame.font.SysFont('microsoftyahei, simhei, sans-serif', size)
            return font
        except:
            pass
        
        # 尝试查找系统字体文件
        for font_name in font_candidates:
            try:
                # 尝试在常见字体路径查找
                font_paths = [
                    # Windows字体路径
                    'C:\\Windows\\Fonts\\' + font_name,
                    # macOS字体路径
                    '/Library/Fonts/' + font_name,
                    '/System/Library/Fonts/' + font_name,
                    # Linux字体路径
                    '/usr/share/fonts/truetype/' + font_name,
                    '/usr/share/fonts/opentype/' + font_name,
                ]
                
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        return pygame.font.Font(font_path, size)
            except:
                continue
        
        # 如果都失败了，使用默认字体
        print("警告: 未找到中文字体，中文可能显示为方块")
        return pygame.font.Font(None, size)
        
    def _check_and_generate_assets(self):
        """
        检查并生成游戏素材
        """
        # 检查关键素材是否存在
        needed_assets = [
            'player_down.png',
            'monster_down.png',
            'floor.png',
            'wall.png'
        ]
        
        assets_exist = True
        for asset in needed_assets:
            asset_path = os.path.join(IMAGES_DIR, asset)
            if not os.path.exists(asset_path):
                assets_exist = False
                break
                
        if not assets_exist:
            print("正在生成游戏素材...")
            generate_assets()
            print("素材生成完成！")
        else:
            print("游戏素材已存在，跳过生成。")
            
    def initialize(self):
        """
        初始化游戏对象
        """
        # 创建地图管理器并生成地图
        self.map_manager = MapManager()
        self.map_manager.generate_map(num_rooms=NUM_ROOMS)
        
        # 获取起始房间
        start_room = self.map_manager.get_current_room()
        
        # 创建玩家
        spawn_x, spawn_y = start_room.get_player_spawn()
        self.player = Player(spawn_x, spawn_y)
        
        # 标记起始房间为已探索
        start_room.explored = True
        
        # 添加初始消息
        self.add_message("欢迎来到冒险解谜游戏！")
        self.add_message("使用 WASD 或 方向键 移动")
        self.add_message("按 空格键 攻击，按 E 交互")
        self.add_message("按 ESC 暂停游戏")
        
    def run(self):
        """
        运行游戏主循环
        """
        print("游戏开始！")
        
        while self.running:
            # 计算时间增量
            current_time = pygame.time.get_ticks()
            self.dt = current_time - self.last_time
            self.last_time = current_time
            
            # 处理事件
            self._handle_events()
            
            # 更新游戏状态
            self._update()
            
            # 渲染
            self._render()
            
            # 控制帧率
            self.clock.tick(FPS)
            
        print("游戏结束。")
        
    def _handle_events(self):
        """
        处理游戏事件
        """
        # 重置刚按下的键
        self.keys_just_pressed = {}
        
        for event in pygame.event.get():
            # 退出事件
            if event.type == pygame.QUIT:
                self.running = False
                
            # 键盘按下事件
            elif event.type == pygame.KEYDOWN:
                self.keys_pressed[event.key] = True
                self.keys_just_pressed[event.key] = True
                
                # ESC键处理
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == STATE_PLAYING:
                        self.game_state = STATE_PAUSED
                    elif self.game_state == STATE_PAUSED:
                        self.game_state = STATE_PLAYING
                        
                # 回车键处理（菜单状态）
                elif event.key == pygame.K_RETURN:
                    if self.game_state == STATE_MENU:
                        self._start_new_game()
                    elif self.game_state == STATE_GAME_OVER:
                        self._start_new_game()
                    elif self.game_state == STATE_VICTORY:
                        self.game_state = STATE_MENU
                        
            # 键盘释放事件
            elif event.type == pygame.KEYUP:
                if event.key in self.keys_pressed:
                    del self.keys_pressed[event.key]
                    
    def _update(self):
        """
        更新游戏状态
        """
        if self.game_state == STATE_PLAYING:
            self._update_playing()
        elif self.game_state == STATE_MENU:
            self._update_menu()
        elif self.game_state == STATE_PAUSED:
            self._update_paused()
        elif self.game_state == STATE_GAME_OVER:
            self._update_game_over()
        elif self.game_state == STATE_VICTORY:
            self._update_victory()
            
        # 更新消息
        self._update_messages()
        
    def _update_playing(self):
        """
        更新游戏状态（PLAYING）
        """
        if not self.player or not self.map_manager:
            return
            
        # 处理玩家输入
        current_room = self.map_manager.get_current_room()
        
        # 获取所有有碰撞的实体
        solid_entities = current_room.get_all_solid_entities()
        
        # 使用 pygame.key.get_pressed() 获取键盘状态（推荐用于连续按键如移动）
        keys = pygame.key.get_pressed()
        
        # 玩家移动
        self.player.handle_input(
            keys,
            current_room.walls,
            solid_entities
        )
        
        # 玩家攻击（使用事件驱动的单次按键检测）
        if pygame.K_SPACE in self.keys_just_pressed:
            self.player.attack_attack()
            
        # 玩家交互（开门、开宝箱等）
        if pygame.K_e in self.keys_just_pressed:
            self._handle_interaction()
            
        # 处理推箱
        self._handle_box_pushing()
        
        # 更新玩家
        self.player.update(self.dt)
        
        # 更新地图（包含怪物等）
        self.map_manager.update(self.dt, self.player)
        
        # 检查房间切换
        should_switch, target_room_id, target_x, target_y = \
            self.map_manager.check_door_transition(self.player)
            
        if should_switch:
            success, new_x, new_y = self.map_manager.switch_room(
                target_room_id,
                target_x,
                target_y
            )
            if success:
                self.player.set_position(new_x, new_y)
                self.add_message(f"进入房间 {target_room_id}")
                
        # 更新相机
        self._update_camera()
        
        # 检查游戏结束条件
        self._check_game_end_conditions()
        
    def _handle_interaction(self):
        """
        处理玩家交互
        """
        current_room = self.map_manager.get_current_room()
        if not current_room:
            return
            
        # 检查与门的交互
        for door in current_room.doors:
            if self.player.distance_to(door) < TILE_SIZE * 1.5:
                if not door.is_open:
                    if door.is_locked:
                        if self.player.has_key():
                            door.open(self.player)
                            self.add_message("使用钥匙打开了门！")
                        else:
                            self.add_message("需要钥匙才能打开这扇门！")
                    else:
                        door.open(self.player)
                        self.add_message("打开了门！")
                break
                
        # 检查与宝箱的交互
        for chest in current_room.chests:
            if self.player.distance_to(chest) < TILE_SIZE * 1.5:
                if chest.can_open():
                    chest.open(self.player)
                    contents_desc = chest.get_contents_description()
                    self.add_message(f"打开宝箱获得: {contents_desc}")
                break
                
        # 检查与出口的交互
        for exit_point in current_room.exits:
            if self.player.distance_to(exit_point) < TILE_SIZE:
                if exit_point.can_exit(self.player):
                    if exit_point.exit_type == 'game':
                        self.game_state = STATE_VICTORY
                    elif exit_point.exit_type == 'boss' and current_room.cleared:
                        self.game_state = STATE_VICTORY
                    elif exit_point.exit_type == 'level':
                        # 可以在这里添加关卡切换逻辑
                        pass
                break
                
    def _handle_box_pushing(self):
        """
        处理推箱逻辑
        """
        current_room = self.map_manager.get_current_room()
        if not current_room or not current_room.boxes:
            return
            
        # 检查玩家移动方向
        dx = 0
        dy = 0
        
        if pygame.K_UP in self.keys_just_pressed or pygame.K_w in self.keys_just_pressed:
            dy = -1
        elif pygame.K_DOWN in self.keys_just_pressed or pygame.K_s in self.keys_just_pressed:
            dy = 1
        elif pygame.K_LEFT in self.keys_just_pressed or pygame.K_a in self.keys_just_pressed:
            dx = -1
        elif pygame.K_RIGHT in self.keys_just_pressed or pygame.K_d in self.keys_just_pressed:
            dx = 1
            
        if dx == 0 and dy == 0:
            return
            
        # 确定推动方向
        push_direction = None
        if dx != 0:
            push_direction = RIGHT if dx > 0 else LEFT
        else:
            push_direction = DOWN if dy > 0 else UP
            
        # 检查玩家面前是否有箱子
        player_cx, player_cy = self.player.get_center()
        check_x = player_cx + dx * TILE_SIZE
        check_y = player_cy + dy * TILE_SIZE
        
        for box in current_room.boxes:
            box_cx, box_cy = box.get_center()
            if abs(check_x - box_cx) < TILE_SIZE // 2 and abs(check_y - box_cy) < TILE_SIZE // 2:
                # 尝试推动箱子
                success = box.push(
                    push_direction,
                    current_room.walls,
                    current_room.boxes,
                    current_room.buttons
                )
                if success:
                    self.add_message("推动了箱子！")
                break
                
    def _update_camera(self):
        """
        更新相机位置
        """
        if not self.player:
            return
            
        current_room = self.map_manager.get_current_room()
        if not current_room:
            return
            
        # 计算理想相机位置（玩家在屏幕中央
        target_camera_x = self.player.x - SCREEN_WIDTH // 2 + self.player.width // 2
        target_camera_y = self.player.y - SCREEN_HEIGHT // 2 + self.player.height // 2
        
        # 限制相机在房间范围内
        max_camera_x = current_room.pixel_width - SCREEN_WIDTH
        max_camera_y = current_room.pixel_height - SCREEN_HEIGHT
        
        target_camera_x = max(0, min(target_camera_x, max_camera_x))
        target_camera_y = max(0, min(target_camera_y, max_camera_y))
        
        # 平滑相机移动
        camera_smooth = 0.1
        self.camera_x += (target_camera_x - self.camera_x) * camera_smooth
        self.camera_y += (target_camera_y - self.camera_y) * camera_smooth
        
    def _check_game_end_conditions(self):
        """
        检查游戏结束条件
        """
        # 检查玩家是否死亡
        if self.player and self.player.is_dead:
            self.game_state = STATE_GAME_OVER
            self.add_message("你被击败了...")
            
        # 检查是否击败Boss并完成游戏
        current_room = self.map_manager.get_current_room()
        if current_room and current_room.is_boss_room:
            if current_room.cleared and self.player.health > 0:
                # 检查玩家是否靠近出口门
                for door in current_room.doors:
                    if door.door_type == 'boss' and door.is_open:
                        if self.player.distance_to(door) < TILE_SIZE:
                            self.game_state = STATE_VICTORY
                            
    def _update_menu(self):
        """
        更新菜单状态
        """
        pass
        
    def _update_paused(self):
        """
        更新暂停状态
        """
        pass
        
    def _update_game_over(self):
        """
        更新游戏结束状态
        """
        pass
        
    def _update_victory(self):
        """
        更新胜利状态
        """
        pass
        
    def _update_messages(self):
        """
        更新消息系统
        """
        current_time = pygame.time.get_ticks()
        
        # 移除过期消息
        self.messages = [
            msg for msg in self.messages
            if current_time - msg['time'] < self.message_duration
        ]
        
    def add_message(self, text):
        """
        添加消息
        
        参数:
            text: 消息文本
        """
        self.messages.append({
            'text': text,
            'time': pygame.time.get_ticks()
        })
        
    def _start_new_game(self):
        """
        开始新游戏
        """
        self.initialize()
        self.game_state = STATE_PLAYING
        
    def _render(self):
        """
        渲染游戏画面
        """
        # 清屏
        self.screen.fill(BLACK)
        
        # 根据游戏状态渲染
        if self.game_state == STATE_MENU:
            self._render_menu()
        elif self.game_state == STATE_PLAYING or self.game_state == STATE_PAUSED:
            self._render_game()
        elif self.game_state == STATE_GAME_OVER:
            self._render_game_over()
        elif self.game_state == STATE_VICTORY:
            self._render_victory()
            
        # 更新显示
        pygame.display.flip()
        
    def _render_menu(self):
        """
        渲染菜单界面
        """
        # 标题
        title = self.font_large.render(GAME_TITLE, True, GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        self.screen.blit(title, title_rect)
        
        # 提示
        hint = self.font_medium.render("按 ENTER 开始游戏", True, WHITE)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(hint, hint_rect)
        
        # 操作说明
        instructions = [
            "WASD / 方向键 - 移动",
            "空格键 - 攻击",
            "E - 交互（开门、开宝箱）",
            "ESC - 暂停"
        ]
        
        for i, instr in enumerate(instructions):
            text = self.font_small.render(instr, True, LIGHT_GRAY)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80 + i * 30))
            self.screen.blit(text, text_rect)
            
    def _render_game(self):
        """
        渲染游戏界面
        """
        current_room = self.map_manager.get_current_room()
        if not current_room:
            return
            
        # 渲染地图
        self._render_map(current_room)
        
        # 渲染出生点
        for spawn in current_room.spawn_points:
            spawn.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染按钮
        for button in current_room.buttons:
            button.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染箱子
        for box in current_room.boxes:
            box.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染门
        for door in current_room.doors:
            door.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染宝箱
        for chest in current_room.chests:
            chest.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染物品
        for item in current_room.items:
            item.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染怪物
        for monster in current_room.monsters:
            if monster.active:
                monster.draw(self.screen, self.camera_x, self.camera_y)
                monster.draw_health_bar(self.screen, self.camera_x, self.camera_y)
                
        # 渲染Boss
        if current_room.boss and current_room.boss.active:
            current_room.boss.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染玩家
        if self.player and self.player.active:
            self.player.draw(self.screen, self.camera_x, self.camera_y)
            
        # 渲染UI
        self._render_ui(current_room)
        
        # 渲染消息
        self._render_messages()
        
        # 渲染暂停界面
        if self.game_state == STATE_PAUSED:
            self._render_pause_overlay()
            
    def _render_map(self, room):
        """
        渲染地图瓦片
        
        参数:
            room: 房间对象
        """
        # 计算可见区域
        start_tile_x = max(0, int(self.camera_x) // TILE_SIZE - 1)
        start_tile_y = max(0, int(self.camera_y) // TILE_SIZE - 1)
        end_tile_x = min(room.width, int(self.camera_x + SCREEN_WIDTH) // TILE_SIZE + 1)
        end_tile_y = min(room.height, int(self.camera_y + SCREEN_HEIGHT) // TILE_SIZE + 1)
        
        # 加载地板和墙壁图片
        floor_image = None
        wall_image = None
        
        floor_path = os.path.join(IMAGES_DIR, 'floor.png')
        wall_path = os.path.join(IMAGES_DIR, 'wall.png')
        
        if os.path.exists(floor_path):
            floor_image = pygame.image.load(floor_path).convert()
            floor_image = pygame.transform.scale(floor_image, (TILE_SIZE, TILE_SIZE))
            
        if os.path.exists(wall_path):
            wall_image = pygame.image.load(wall_path).convert()
            wall_image = pygame.transform.scale(wall_image, (TILE_SIZE, TILE_SIZE))
            
        # 渲染瓦片
        for y in range(start_tile_y, end_tile_y):
            for x in range(start_tile_x, end_tile_x):
                tile_type = room.tile_map[y][x]
                screen_x = x * TILE_SIZE - self.camera_x
                screen_y = y * TILE_SIZE - self.camera_y
                
                if tile_type == TILE_WALL:
                    if wall_image:
                        self.screen.blit(wall_image, (screen_x, screen_y))
                    else:
                        pygame.draw.rect(self.screen, DARK_BROWN, (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                else:
                    if floor_image:
                        self.screen.blit(floor_image, (screen_x, screen_y))
                    else:
                        pygame.draw.rect(self.screen, (70, 130, 70), (screen_x, screen_y, TILE_SIZE, TILE_SIZE))
                        
    def _render_ui(self, room):
        """
        渲染UI元素
        
        参数:
            room: 当前房间
        """
        # 玩家生命值条
        if self.player:
            self.player.draw_health_bar(self.screen, 20, 20, width=200, height=20)
            
        # 玩家物品栏
        if self.player:
            self.player.draw_inventory(self.screen, 20, 50)
            
        # 房间信息
        room_info = self.font_small.render(f"房间: {room.room_id + 1}", True, WHITE)
        self.screen.blit(room_info, (SCREEN_WIDTH - 120, 20))
        
        # 已探索房间
        explored = self.map_manager.get_explored_rooms()
        total = len(self.map_manager.get_all_rooms())
        explored_text = self.font_small.render(f"已探索: {explored}/{total}", True, WHITE)
        self.screen.blit(explored_text, (SCREEN_WIDTH - 120, 50))
        
        # Boss生命值条（如果是Boss房间）
        if room.is_boss_room and room.boss and room.boss.active:
            room.boss.draw_health_bar(self.screen)
            
    def _render_messages(self):
        """
        渲染消息
        """
        current_time = pygame.time.get_ticks()
        
        for i, msg in enumerate(reversed(self.messages)):
            # 计算透明度
            elapsed = current_time - msg['time']
            if elapsed < self.message_duration:
                alpha = 255
                if elapsed > self.message_duration - 1000:
                    alpha = int(255 * (1 - (elapsed - (self.message_duration - 1000)) / 1000))
                    
                # 渲染消息
                text_surface = self.font_small.render(msg['text'], True, WHITE)
                text_surface.set_alpha(alpha)
                
                # 背景
                bg_surface = pygame.Surface((text_surface.get_width() + 20, text_surface.get_height() + 10))
                bg_surface.set_alpha(int(alpha * 0.7))
                bg_surface.fill(BLACK)
                
                # 位置
                x = (SCREEN_WIDTH - bg_surface.get_width()) // 2
                y = SCREEN_HEIGHT - 100 - i * 40
                
                self.screen.blit(bg_surface, (x, y))
                self.screen.blit(text_surface, (x + 10, y + 5))
                
    def _render_pause_overlay(self):
        """
        渲染暂停覆盖层
        """
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 暂停文本
        pause_text = self.font_large.render("游戏暂停", True, GOLD)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        hint_text = self.font_medium.render("按 ESC 继续游戏", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(hint_text, hint_rect)
        
    def _render_game_over(self):
        """
        渲染游戏结束界面
        """
        # 背景
        self.screen.fill(BLACK)
        
        # 游戏结束文本
        game_over_text = self.font_large.render("游戏结束", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(game_over_text, game_over_rect)
        
        # 统计信息
        if self.map_manager:
            explored = self.map_manager.get_explored_rooms()
            total = len(self.map_manager.get_all_rooms())
            cleared = self.map_manager.get_cleared_rooms()
            
            stats = [
                f"探索房间: {explored}/{total}",
                f"清除房间: {cleared}/{total}"
            ]
            
            for i, stat in enumerate(stats):
                text = self.font_medium.render(stat, True, WHITE)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + i * 40))
                self.screen.blit(text, text_rect)
                
        # 重新开始提示
        restart_hint = self.font_medium.render("按 ENTER 重新开始", True, GOLD)
        restart_rect = restart_hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 3 // 4))
        self.screen.blit(restart_hint, restart_rect)
        
    def _render_victory(self):
        """
        渲染胜利界面
        """
        # 背景
        self.screen.fill(DARK_GRAY)
        
        # 胜利文本
        victory_text = self.font_large.render("恭喜你赢了！", True, GOLD)
        victory_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(victory_text, victory_rect)
        
        # 完成提示
        hint1 = self.font_medium.render("你成功击败了Boss并完成了冒险！", True, WHITE)
        hint1_rect = hint1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(hint1, hint1_rect)
        
        hint2 = self.font_medium.render("按 ENTER 返回主菜单", True, GOLD)
        hint2_rect = hint2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT * 3 // 4))
        self.screen.blit(hint2, hint2_rect)
