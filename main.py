# -*- coding: utf-8 -*-
"""
俯视角冒险解谜游戏 - 主入口
"""
import pygame
import sys
import os

# 添加源代码目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from game.game import Game
from config.settings import *

def main():
    """游戏主函数"""
    # 初始化Pygame
    pygame.init()
    pygame.mixer.init()
    
    # 创建游戏实例
    game = Game()
    
    # 运行游戏主循环
    game.run()
    
    # 退出游戏
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
