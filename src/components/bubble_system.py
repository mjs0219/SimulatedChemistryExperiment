# 泡泡特效系统 - 模拟气体在水中上浮的效果
import pygame
import random
import math
from typing import List, Optional


class Bubble:
    """单个泡泡类"""

    def __init__(self, x, y, size=None):
        self.x = x
        self.y = y
        # 随机大小
        self.size = size if size else random.randint(3, 12)
        # 上升速度（小泡泡上升快，大泡泡上升慢）
        self.speed = random.uniform(1.5, 4.0) * (15 / self.size)
        # 左右摇摆幅度
        self.wobble_amplitude = random.uniform(0.5, 2.0)
        # 摇摆频率
        self.wobble_frequency = random.uniform(0.02, 0.05)
        # 初始相位
        self.wobble_phase = random.uniform(0, math.pi * 2)
        # 初始x位置（用于计算摇摆）
        self.base_x = x
        # 透明度
        self.alpha = random.randint(100, 180)
        # 生命周期
        self.life = 1.0
        # 生命周期衰减速率（增加以缩短上升距离）
        self.decay = random.uniform(0.03, 0.05)

    def update(self):
        """更新泡泡状态"""
        # 上升
        self.y -= self.speed
        # 左右摇摆
        self.x = self.base_x + math.sin(self.y * self.wobble_frequency + self.wobble_phase) * self.wobble_amplitude * 10
        # 生命周期衰减
        self.life -= self.decay
        # 大小随生命周期略微变化
        self.current_size = self.size * (0.8 + 0.2 * self.life)

    def draw(self, surface, camera_x=0, camera_y=0, stage_scale=1.0):
        """绘制泡泡

        Args:
            surface: 绘制表面
            camera_x: 相机x偏移
            camera_y: 相机y偏移
            stage_scale: 舞台缩放比例
        """
        if self.life <= 0:
            return

        # 计算屏幕坐标
        screen_x = int((self.x - camera_x) * stage_scale)
        screen_y = int((self.y - camera_y) * stage_scale)
        screen_size = int(self.current_size * stage_scale)

        # 如果泡泡在屏幕外，不绘制
        if screen_x < -screen_size * 2 or screen_x > surface.get_width() + screen_size * 2:
            return
        if screen_y < -screen_size * 2 or screen_y > surface.get_height() + screen_size * 2:
            return

        # 计算当前透明度
        current_alpha = int(self.alpha * self.life)

        # 创建透明表面
        bubble_surface = pygame.Surface((int(screen_size * 2 + 4), int(screen_size * 2 + 4)), pygame.SRCALPHA)

        # 绘制泡泡主体（半透明圆形）
        center = (int(screen_size + 2), int(screen_size + 2))

        # 外圈（较透明）
        pygame.draw.circle(bubble_surface, (255, 255, 255, current_alpha // 2), center, int(screen_size))

        # 内圈（较亮）
        pygame.draw.circle(bubble_surface, (255, 255, 255, current_alpha), center, int(screen_size * 0.8))

        # 高光（小白点，模拟反光）
        highlight_offset = (int(screen_size * 0.3), int(screen_size * 0.3))
        highlight_pos = (center[0] - highlight_offset[0], center[1] - highlight_offset[1])
        highlight_size = max(1, int(screen_size * 0.25))
        pygame.draw.circle(bubble_surface, (255, 255, 255, min(255, current_alpha + 50)), highlight_pos, highlight_size)

        # 绘制到主屏幕
        surface.blit(bubble_surface, (int(screen_x - screen_size - 2), int(screen_y - screen_size - 2)))

    def is_alive(self):
        """检查泡泡是否还活着"""
        return self.life > 0 and self.y > -self.size * 2


class BubbleSystem:
    """泡泡系统 - 管理多个泡泡"""

    def __init__(self):
        self.bubbles: List[Bubble] = []
        self.spawn_timer = 0
        self.spawn_interval = 5  # 每5帧生成一个新泡泡
        self.is_active = False  # 是否正在生成泡泡

    def spawn_bubble(self, x, y, size=None):
        """在指定位置生成泡泡"""
        # 添加一些随机偏移
        offset_x = random.uniform(-10, 10)
        offset_y = random.uniform(-5, 5)
        self.bubbles.append(Bubble(x + offset_x, y + offset_y, size))

    def start_spawning(self):
        """开始自动生成泡泡"""
        self.is_active = True

    def stop_spawning(self):
        """停止自动生成泡泡"""
        self.is_active = False

    def update(self, spawn_x=None, spawn_y=None):
        """更新所有泡泡

        Args:
            spawn_x: 自动生成泡泡的x位置
            spawn_y: 自动生成泡泡的y位置
        """
        # 自动生成泡泡
        if self.is_active and spawn_x is not None and spawn_y is not None:
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0
                # 随机生成1-3个泡泡
                for _ in range(random.randint(1, 3)):
                    self.spawn_bubble(spawn_x, spawn_y)

        # 更新所有泡泡
        for bubble in self.bubbles:
            bubble.update()

        # 移除死亡的泡泡
        self.bubbles = [b for b in self.bubbles if b.is_alive()]

    def draw(self, surface, camera_x=0, camera_y=0, stage_scale=1.0):
        """绘制所有泡泡"""
        for bubble in self.bubbles:
            bubble.draw(surface, camera_x, camera_y, stage_scale)

    def get_bubble_count(self):
        """获取当前泡泡数量"""
        return len(self.bubbles)

    def clear(self):
        """清除所有泡泡"""
        self.bubbles.clear()
