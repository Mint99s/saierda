# -*- coding: utf-8 -*-
"""
游戏素材生成器 - 使用Pillow生成游戏所需的所有PNG图片
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont
import sys

# 添加父目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config.settings import *


class AssetGenerator:
    """游戏素材生成器类"""
    
    def __init__(self):
        """初始化素材生成器"""
        self.tile_size = TILE_SIZE
        self.images_dir = IMAGES_DIR
        
    def generate_all_assets(self):
        """生成所有游戏素材"""
        print("开始生成游戏素材...")
        
        # 生成地砖
        self.generate_floor_tile()
        self.generate_wall_tile()
        
        # 生成玩家
        self.generate_player_sprites()
        
        # 生成怪物
        self.generate_monster_sprites()
        
        # 生成Boss
        self.generate_boss_sprites()
        
        # 生成物品
        self.generate_key_sprite()
        self.generate_chest_sprites()
        self.generate_health_sprite()
        
        # 生成门
        self.generate_door_sprites()
        
        # 生成机关
        self.generate_button_sprites()
        self.generate_box_sprite()
        
        # 生成其他
        self.generate_exit_sprite()
        self.generate_spawn_sprite()
        
        print(f"所有素材已生成到: {self.images_dir}")
        
    def generate_floor_tile(self):
        """生成地板砖"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (70, 130, 70))  # 深绿色
        draw = ImageDraw.Draw(img)
        
        # 添加纹理
        for i in range(0, size, 8):
            draw.line([(i, 0), (i, size)], fill=(60, 110, 60), width=1)
            draw.line([(0, i), (size, i)], fill=(60, 110, 60), width=1)
        
        # 随机斑点
        for _ in range(5):
            x = random.randint(5, size-5)
            y = random.randint(5, size-5)
            draw.ellipse([(x-2, y-2), (x+2, y+2)], fill=(50, 100, 50))
        
        img.save(os.path.join(self.images_dir, 'floor.png'))
        print("✓ 地板砖已生成")
        
    def generate_wall_tile(self):
        """生成墙壁砖"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (101, 67, 33))  # 棕色
        draw = ImageDraw.Draw(img)
        
        # 砖块纹理
        for i in range(0, size, 12):
            for j in range(0, size, 12):
                # 砖块
                draw.rectangle([(j+1, i+1), (j+10, i+10)], 
                              fill=(139, 69, 19), outline=(80, 50, 20), width=1)
                # 高光
                draw.line([(j+2, i+2), (j+9, i+2)], fill=(160, 90, 40), width=1)
        
        img.save(os.path.join(self.images_dir, 'wall.png'))
        print("✓ 墙壁砖已生成")
        
    def generate_player_sprites(self):
        """生成玩家精灵（四个方向）"""
        size = self.tile_size
        directions = ['up', 'down', 'left', 'right']
        
        for direction in directions:
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 身体（绿色）
            draw.ellipse([(8, 12), (40, 44)], fill=(34, 139, 34))  # 森林绿
            draw.ellipse([(8, 12), (40, 44)], outline=(20, 100, 20), width=2)
            
            # 头部
            draw.ellipse([(14, 8), (34, 28)], fill=(255, 228, 181))  # 肤色
            draw.ellipse([(14, 8), (34, 28)], outline=(200, 180, 140), width=1)
            
            # 眼睛和方向指示
            if direction == 'up':
                # 向上：眼睛不明显
                draw.point([(20, 16), (28, 16)], fill=(0, 0, 0))
            elif direction == 'down':
                # 向下：眼睛明显
                draw.ellipse([(18, 14), (22, 18)], fill=(0, 0, 0))
                draw.ellipse([(26, 14), (30, 18)], fill=(0, 0, 0))
            elif direction == 'left':
                # 向左
                draw.ellipse([(16, 14), (20, 18)], fill=(0, 0, 0))
                draw.ellipse([(24, 14), (28, 18)], fill=(0, 0, 0))
            elif direction == 'right':
                # 向右
                draw.ellipse([(20, 14), (24, 18)], fill=(0, 0, 0))
                draw.ellipse([(28, 14), (32, 18)], fill=(0, 0, 0))
            
            # 帽子（蓝色）
            draw.rectangle([(12, 4), (36, 12)], fill=(0, 100, 200))
            draw.rectangle([(18, 2), (30, 8)], fill=(0, 120, 220))
            
            img.save(os.path.join(self.images_dir, f'player_{direction}.png'))
        
        print("✓ 玩家精灵已生成 (4个方向)")
        
    def generate_monster_sprites(self):
        """生成怪物精灵（史莱姆类型）"""
        size = self.tile_size
        directions = ['up', 'down', 'left', 'right']
        
        for direction in directions:
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # 史莱姆身体（紫色）
            draw.ellipse([(6, 16), (42, 46)], fill=(138, 43, 226))  # 蓝紫色
            draw.ellipse([(6, 16), (42, 46)], outline=(100, 20, 180), width=2)
            
            # 史莱姆顶部光泽
            draw.ellipse([(10, 18), (20, 24)], fill=(180, 80, 255), width=0)
            
            # 眼睛
            if direction == 'up':
                draw.ellipse([(16, 24), (22, 30)], fill=(255, 0, 0))
                draw.ellipse([(26, 24), (32, 30)], fill=(255, 0, 0))
            elif direction == 'down':
                draw.ellipse([(16, 28), (22, 34)], fill=(255, 0, 0))
                draw.ellipse([(26, 28), (32, 34)], fill=(255, 0, 0))
            elif direction == 'left':
                draw.ellipse([(14, 28), (20, 34)], fill=(255, 0, 0))
                draw.ellipse([(24, 28), (30, 34)], fill=(255, 0, 0))
            elif direction == 'right':
                draw.ellipse([(18, 28), (24, 34)], fill=(255, 0, 0))
                draw.ellipse([(28, 28), (34, 34)], fill=(255, 0, 0))
            
            # 瞳孔
            draw.ellipse([(18, 30), (20, 32)], fill=(0, 0, 0))
            draw.ellipse([(28, 30), (30, 32)], fill=(0, 0, 0))
            
            img.save(os.path.join(self.images_dir, f'monster_{direction}.png'))
        
        print("✓ 怪物精灵已生成 (4个方向)")
        
    def generate_boss_sprites(self):
        """生成Boss精灵（大型怪物）"""
        size = self.tile_size * 2  # Boss是两倍大小
        directions = ['up', 'down', 'left', 'right']
        
        for direction in directions:
            img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Boss身体（深红色）
            draw.ellipse([(10, 20), (86, 92)], fill=(139, 0, 0))  # 深红色
            draw.ellipse([(10, 20), (86, 92)], outline=(100, 0, 0), width=3)
            
            # Boss顶部光泽
            draw.ellipse([(20, 25), (40, 35)], fill=(200, 50, 50), width=0)
            
            # 眼睛（黄色）
            if direction == 'up':
                draw.ellipse([(30, 40), (42, 52)], fill=(255, 255, 0))
                draw.ellipse([(54, 40), (66, 52)], fill=(255, 255, 0))
            elif direction == 'down':
                draw.ellipse([(30, 50), (42, 62)], fill=(255, 255, 0))
                draw.ellipse([(54, 50), (66, 62)], fill=(255, 255, 0))
            elif direction == 'left':
                draw.ellipse([(26, 50), (38, 62)], fill=(255, 255, 0))
                draw.ellipse([(50, 50), (62, 62)], fill=(255, 255, 0))
            elif direction == 'right':
                draw.ellipse([(34, 50), (46, 62)], fill=(255, 255, 0))
                draw.ellipse([(58, 50), (70, 62)], fill=(255, 255, 0))
            
            # 瞳孔（黑色）
            draw.ellipse([(35, 53), (37, 55)], fill=(0, 0, 0))
            draw.ellipse([(59, 53), (61, 55)], fill=(0, 0, 0))
            
            # 角
            draw.polygon([(20, 20), (10, 5), (30, 15)], fill=(100, 0, 0))
            draw.polygon([(76, 20), (86, 5), (66, 15)], fill=(100, 0, 0))
            
            img.save(os.path.join(self.images_dir, f'boss_{direction}.png'))
        
        print("✓ Boss精灵已生成 (4个方向)")
        
    def generate_key_sprite(self):
        """生成钥匙精灵"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 钥匙头部（圆环）
        draw.ellipse([(12, 8), (28, 24)], fill=(255, 215, 0), outline=(180, 150, 0), width=2)
        draw.ellipse([(16, 12), (24, 20)], fill=(0, 0, 0, 0), outline=(180, 150, 0), width=2)
        
        # 钥匙柄
        draw.rectangle([(18, 24), (22, 40)], fill=(255, 215, 0), outline=(180, 150, 0), width=1)
        
        # 钥匙齿
        draw.rectangle([(22, 32), (32, 35)], fill=(255, 215, 0), outline=(180, 150, 0), width=1)
        draw.rectangle([(22, 38), (28, 41)], fill=(255, 215, 0), outline=(180, 150, 0), width=1)
        
        # 光泽
        draw.line([(14, 10), (18, 14)], fill=(255, 255, 200), width=2)
        
        img.save(os.path.join(self.images_dir, 'key.png'))
        print("✓ 钥匙精灵已生成")
        
    def generate_chest_sprites(self):
        """生成宝箱精灵（打开和关闭）"""
        size = self.tile_size
        
        # 关闭的宝箱
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 宝箱主体
        draw.rectangle([(8, 20), (40, 44)], fill=(139, 69, 19), outline=(101, 67, 33), width=2)
        
        # 宝箱盖子
        draw.rectangle([(6, 12), (42, 24)], fill=(160, 82, 45), outline=(139, 69, 19), width=2)
        
        # 锁扣
        draw.rectangle([(20, 20), (28, 28)], fill=(255, 215, 0), outline=(180, 150, 0), width=1)
        draw.ellipse([(22, 22), (26, 26)], fill=(139, 69, 19))
        
        # 装饰线条
        draw.line([(10, 30), (38, 30)], fill=(101, 67, 33), width=1)
        draw.line([(10, 38), (38, 38)], fill=(101, 67, 33), width=1)
        
        img.save(os.path.join(self.images_dir, 'chest_closed.png'))
        
        # 打开的宝箱
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 宝箱主体
        draw.rectangle([(8, 24), (40, 44)], fill=(139, 69, 19), outline=(101, 67, 33), width=2)
        
        # 打开的盖子（向上倾斜）
        draw.polygon([(6, 24), (6, 8), (42, 4), (42, 24)], fill=(160, 82, 45), outline=(139, 69, 19), width=2)
        
        # 宝箱内部的光芒
        draw.ellipse([(18, 28), (30, 38)], fill=(255, 255, 200, 200))
        draw.ellipse([(22, 30), (26, 34)], fill=(255, 215, 0))
        
        img.save(os.path.join(self.images_dir, 'chest_open.png'))
        
        print("✓ 宝箱精灵已生成 (2个状态)")
        
    def generate_health_sprite(self):
        """生成生命值精灵（心形）"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 心形
        draw.polygon([(24, 12), (12, 20), (8, 28), (12, 36), (24, 44), (36, 36), (40, 28), (36, 20)], 
                     fill=(255, 0, 0), outline=(200, 0, 0), width=2)
        
        # 内部高光
        draw.polygon([(20, 16), (14, 22), (16, 28), (20, 24)], 
                     fill=(255, 100, 100), width=0)
        
        # 光泽
        draw.line([(18, 18), (22, 14)], fill=(255, 200, 200), width=2)
        
        img.save(os.path.join(self.images_dir, 'health.png'))
        print("✓ 生命值精灵已生成")
        
    def generate_door_sprites(self):
        """生成门精灵（不同状态）"""
        size = self.tile_size
        
        # 普通门（关闭）
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        draw.rectangle([(4, 4), (44, 44)], fill=(101, 67, 33), outline=(80, 50, 20), width=2)
        draw.rectangle([(8, 8), (40, 40)], fill=(139, 69, 19), outline=(101, 67, 33), width=1)
        
        # 门把手
        draw.ellipse([(32, 22), (36, 26)], fill=(255, 215, 0), outline=(180, 150, 0), width=1)
        
        # 装饰线条
        draw.line([(16, 8), (16, 40)], fill=(101, 67, 33), width=1)
        draw.line([(28, 8), (28, 40)], fill=(101, 67, 33), width=1)
        
        img.save(os.path.join(self.images_dir, 'door_closed.png'))
        
        # 锁着的门
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        draw.rectangle([(4, 4), (44, 44)], fill=(80, 50, 20), outline=(60, 30, 10), width=2)
        draw.rectangle([(8, 8), (40, 40)], fill=(101, 67, 33), outline=(80, 50, 20), width=1)
        
        # 锁
        draw.rectangle([(18, 18), (30, 30)], fill=(169, 169, 169), outline=(128, 128, 128), width=2)
        draw.ellipse([(22, 22), (26, 26)], fill=(0, 0, 0))
        
        # 锁链效果
        draw.line([(8, 16), (16, 16)], fill=(169, 169, 169), width=2)
        draw.line([(32, 16), (40, 16)], fill=(169, 169, 169), width=2)
        
        img.save(os.path.join(self.images_dir, 'door_locked.png'))
        
        # 打开的门
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 门框
        draw.rectangle([(4, 4), (8, 44)], fill=(101, 67, 33), outline=(80, 50, 20), width=1)
        draw.rectangle([(4, 4), (44, 8)], fill=(101, 67, 33), outline=(80, 50, 20), width=1)
        
        # 打开的门（靠在左边）
        draw.polygon([(8, 8), (8, 40), (16, 36), (16, 12)], fill=(139, 69, 19), outline=(101, 67, 33), width=1)
        
        # 透出的光
        draw.rectangle([(12, 12), (40, 40)], fill=(255, 255, 200, 100))
        
        img.save(os.path.join(self.images_dir, 'door_open.png'))
        
        print("✓ 门精灵已生成 (3个状态)")
        
    def generate_button_sprites(self):
        """生成机关按钮精灵"""
        size = self.tile_size
        
        # 未按下的按钮
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 底座
        draw.rectangle([(12, 32), (36, 40)], fill=(128, 128, 128), outline=(100, 100, 100), width=1)
        
        # 按钮（凸起）
        draw.ellipse([(14, 20), (34, 34)], fill=(255, 165, 0), outline=(200, 130, 0), width=2)
        
        # 按钮高光
        draw.ellipse([(18, 22), (26, 28)], fill=(255, 200, 100), width=0)
        
        img.save(os.path.join(self.images_dir, 'button_up.png'))
        
        # 按下的按钮
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 底座（更深）
        draw.rectangle([(12, 34), (36, 42)], fill=(100, 100, 100), outline=(80, 80, 80), width=1)
        
        # 按钮（按下）
        draw.ellipse([(14, 28), (34, 36)], fill=(255, 140, 0), outline=(200, 110, 0), width=2)
        
        # 凹陷效果
        draw.ellipse([(12, 26), (36, 38)], outline=(80, 80, 80), width=1)
        
        img.save(os.path.join(self.images_dir, 'button_down.png'))
        
        print("✓ 按钮精灵已生成 (2个状态)")
        
    def generate_box_sprite(self):
        """生成推箱谜题的箱子精灵"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 箱子主体
        draw.rectangle([(6, 6), (42, 42)], fill=(160, 82, 45), outline=(139, 69, 19), width=2)
        
        # 木板纹理
        draw.line([(6, 18), (42, 18)], fill=(139, 69, 19), width=1)
        draw.line([(6, 30), (42, 30)], fill=(139, 69, 19), width=1)
        draw.line([(18, 6), (18, 42)], fill=(139, 69, 19), width=1)
        draw.line([(30, 6), (30, 42)], fill=(139, 69, 19), width=1)
        
        # 高光
        draw.line([(8, 8), (16, 8)], fill=(200, 120, 80), width=2)
        draw.line([(8, 8), (8, 16)], fill=(200, 120, 80), width=2)
        
        # 阴影
        draw.line([(32, 40), (40, 40)], fill=(101, 67, 33), width=2)
        draw.line([(40, 32), (40, 40)], fill=(101, 67, 33), width=2)
        
        img.save(os.path.join(self.images_dir, 'box.png'))
        print("✓ 箱子精灵已生成")
        
    def generate_exit_sprite(self):
        """生成出口精灵"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 发光效果
        draw.ellipse([(8, 8), (40, 40)], fill=(100, 255, 100, 150))
        draw.ellipse([(12, 12), (36, 36)], fill=(150, 255, 150, 200))
        
        # 中心的星
        draw.polygon([(24, 8), (28, 18), (38, 18), (30, 26), (34, 36), (24, 30), (14, 36), (18, 26), (10, 18), (20, 18)],
                     fill=(255, 255, 0), outline=(200, 200, 0), width=1)
        
        img.save(os.path.join(self.images_dir, 'exit.png'))
        print("✓ 出口精灵已生成")
        
    def generate_spawn_sprite(self):
        """生成出生点精灵"""
        size = self.tile_size
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # 圆形出生点
        draw.ellipse([(8, 8), (40, 40)], fill=(0, 191, 255, 100), outline=(0, 150, 200), width=2)
        
        # 内部圆圈
        draw.ellipse([(16, 16), (32, 32)], fill=(0, 255, 255, 150), outline=(0, 200, 200), width=1)
        
        # 中心点
        draw.ellipse([(22, 22), (26, 26)], fill=(255, 255, 255))
        
        img.save(os.path.join(self.images_dir, 'spawn.png'))
        print("✓ 出生点精灵已生成")


def generate_assets():
    """生成所有游戏素材的便捷函数"""
    generator = AssetGenerator()
    generator.generate_all_assets()


if __name__ == "__main__":
    generate_assets()
