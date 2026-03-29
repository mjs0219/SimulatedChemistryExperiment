# 动画管理器 - 管理所有动画状态

import pygame
import math
from typing import Optional, Tuple, List, Dict, Any


class AnimationManager:
    """管理所有动画状态的类"""

    # 动画类型常量
    TYPE_MATCH = 'match'
    TYPE_ALCOHOL_LAMP = 'alcohol_lamp'
    TYPE_KMNO4 = 'kmno4'
    TYPE_DISTILLED_WATER = 'distilled_water'  # 蒸馏水动画
    TYPE_GAS_JAR = 'gas_jar'
    TYPE_SPOON_KMNO4 = 'spoon_kmno4'  # 药匙与高锰酸钾动画
    TYPE_YAOCHIHEI_SHIGUAN = 'yaochihei_shiguan'  # 黑色药匙与试管动画
    TYPE_DISTILLED_WATER_ROTATE = 'distilled_water_rotate'  # 蒸馏水瓶旋转动画
    TYPE_GAS_JAR_WATER = 'gas_jar_water'  # 集气瓶水动画（玻璃片）
    TYPE_GAS_JAR_WATER_ROTATED = 'gas_jar_water_rotated'  # 集气瓶带水加盖旋转版动画
    TYPE_GAS_JAR_OXYGEN = 'gas_jar_oxygen'  # 集气瓶带氧气加盖动画
    TYPE_GAS_JAR_OXYGEN_ROTATED = 'gas_jar_oxygen_rotated'  # 集气瓶带氧气加盖旋转版动画

    # ========== 动画配置常量 ==========
    # 火柴动画配置
    MATCH_ANIMATION = {
        'duration': 1000,
        'box_offset': {'stick_start_x': -80, 'stick_start_y': 40, 'stick_end_x': 20, 'stick_end_y': -40}
    }

    # 瓶/盖分离动画配置（酒精灯、高锰酸钾、蒸馏水共用）
    BOTTLE_LID_ANIMATION = {
        'duration': 1000,
        'phase_1': {'move_y': -100, 'progress_end': 0.5},  # 第一阶段：向上移动
        'phase_2': {'move_x': -200, 'progress_start': 0.5}  # 第二阶段：向左移动
    }

    # 集气瓶动画配置
    GAS_JAR_ANIMATION = {
        'duration': 1000,
        'lid_offset_y': -130,  # 玻璃片起始偏移
        'lid_move_x': -200     # 玻璃片移动距离
    }

    # 药匙-高锰酸钾动画配置
    SPOON_KMNO4_ANIMATION = {
        'duration': 2000,
        'phases': {
            'rotation': {'end': 0.2, 'angle': 90},           # 旋转阶段：0-20%
            'move_above': {'start': 0.2, 'end': 0.6, 'offset_y': -400},  # 移动到上方：20-60%
            'move_down': {'start': 0.6, 'end': 1.0, 'offset_y': -200}    # 向下移动：60-100%
        }
    }

    # 黑色药匙-试管动画配置
    YAOCHIHEI_SHIGUAN_ANIMATION = {
        'duration': 2000,
        'phases': {
            'rotation': {'end': 0.2, 'angle': 90},           # 旋转阶段：0-20%
            'move_above': {'start': 0.2, 'end': 0.6, 'offset_y': -400},  # 移动到上方：20-60%
            'move_down': {'start': 0.6, 'end': 1.0, 'offset_y': 0}        # 向下移动：60-100%（到达试管位置）
        }
    }

    # 蒸馏水瓶旋转动画配置
    DISTILLED_WATER_ROTATE_ANIMATION = {
        'duration': 2500,  # 总持续时间：2.5秒
        'phases': {
            'rotate_ccw': {'start': 0, 'end': 0.4, 'angle': 90},    # 逆时针旋转90°：0-40%（1秒）
            'hold': {'start': 0.4, 'end': 0.8},                      # 停留：40-80%（1秒）
            'rotate_cw': {'start': 0.8, 'end': 1.0, 'angle': 0}      # 顺时针旋转回0°：80-100%（0.5秒）
        }
    }

    # 集气瓶水动画配置（与集气瓶相同）
    GAS_JAR_WATER_ANIMATION = {
        'duration': 1000,
        'lid_offset_y': -130,  # 玻璃片起始偏移
        'lid_move_x': -200     # 玻璃片移动距离
    }

    # 集气瓶带水加盖旋转版动画配置（玻璃片向相反方向移动）
    GAS_JAR_WATER_ROTATED_ANIMATION = {
        'duration': 1000,
        'lid_offset_y': 130,  # 玻璃片起始偏移（旋转后向下）
        'lid_move_x': 200     # 玻璃片移动距离（旋转后向右）
    }

    # 火柴棍燃烧配置
    MATCH_STICK_BURN_DURATION = 3000  # 燃烧持续时间（毫秒）

    def __init__(self):
        """初始化动画管理器"""
        # 存储所有动画状态
        self._animations: Dict[str, Dict[str, Any]] = {}

        # 火柴棍燃烧状态（独立于动画）
        self.match_stick_burning = False
        self.match_stick_burn_start_time: Optional[int] = None
        self.match_stick_burn_duration = self.MATCH_STICK_BURN_DURATION
        self.match_stick_item_index = -1

        # 音效相关
        self.fire_sound_started = False
        self.fire_sound_start_time: Optional[int] = None
        self.water_sound_played = False  # 蒸馏水音效是否已播放

        self._init_animations()

    def _init_animations(self):
        """初始化所有动画类型的状态"""
        animation_types = [
            self.TYPE_MATCH,
            self.TYPE_ALCOHOL_LAMP,
            self.TYPE_KMNO4,
            self.TYPE_DISTILLED_WATER,  # 蒸馏水动画
            self.TYPE_GAS_JAR,
            self.TYPE_SPOON_KMNO4,  # 药匙与高锰酸钾动画
            self.TYPE_YAOCHIHEI_SHIGUAN,  # 黑色药匙与试管动画
            self.TYPE_DISTILLED_WATER_ROTATE,  # 蒸馏水瓶旋转动画
            self.TYPE_GAS_JAR_WATER,  # 集气瓶水动画
            self.TYPE_GAS_JAR_WATER_ROTATED,  # 集气瓶带水加盖旋转版动画
            self.TYPE_GAS_JAR_OXYGEN,  # 集气瓶带氧气加盖动画
            self.TYPE_GAS_JAR_OXYGEN_ROTATED  # 集气瓶带氧气加盖旋转版动画
        ]

        # 动画默认持续时间映射
        default_durations = {
            self.TYPE_MATCH: self.MATCH_ANIMATION['duration'],
            self.TYPE_ALCOHOL_LAMP: self.BOTTLE_LID_ANIMATION['duration'],
            self.TYPE_KMNO4: self.BOTTLE_LID_ANIMATION['duration'],
            self.TYPE_DISTILLED_WATER: self.BOTTLE_LID_ANIMATION['duration'],
            self.TYPE_GAS_JAR: self.GAS_JAR_ANIMATION['duration'],
            self.TYPE_SPOON_KMNO4: self.SPOON_KMNO4_ANIMATION['duration'],
            self.TYPE_YAOCHIHEI_SHIGUAN: self.YAOCHIHEI_SHIGUAN_ANIMATION['duration'],
            self.TYPE_DISTILLED_WATER_ROTATE: self.DISTILLED_WATER_ROTATE_ANIMATION['duration'],
            self.TYPE_GAS_JAR_WATER: self.GAS_JAR_WATER_ANIMATION['duration'],
            self.TYPE_GAS_JAR_WATER_ROTATED: self.GAS_JAR_WATER_ROTATED_ANIMATION['duration'],
            self.TYPE_GAS_JAR_OXYGEN: self.GAS_JAR_ANIMATION['duration'],
            self.TYPE_GAS_JAR_OXYGEN_ROTATED: self.GAS_JAR_WATER_ROTATED_ANIMATION['duration'],
        }

        for anim_type in animation_types:
            self._animations[anim_type] = {
                'active': False,
                'stage_item_index': -1,
                'start_time': None,
                'duration': default_durations.get(anim_type, 1000),
                'positions': {}
            }

    def is_any_animation_active(self) -> bool:
        """检查是否有任何动画正在进行"""
        return any(anim['active'] for anim in self._animations.values())

    def is_animation_active(self, anim_type: str) -> bool:
        """检查特定动画是否正在进行"""
        return self._animations.get(anim_type, {}).get('active', False)

    def start_animation(self, anim_type: str, item_index: int, x: int, y: int,
                        extra_data: Optional[Dict] = None) -> None:
        """
        开始一个通用动画

        Args:
            anim_type: 动画类型
            item_index: 舞台上物品的索引
            x: 起始x坐标
            y: 起始y坐标
            extra_data: 额外数据（如试管-橡胶塞动画需要的第二个索引）
        """
        anim = self._animations[anim_type]
        anim['active'] = True
        anim['stage_item_index'] = item_index
        anim['start_time'] = pygame.time.get_ticks()

        if anim_type == self.TYPE_MATCH:
            anim['positions'] = {
                'box': (x, y),
                'stick': (x - 60, y)
            }
            self.fire_sound_started = False
            self.fire_sound_start_time = None

        elif anim_type in (self.TYPE_ALCOHOL_LAMP, self.TYPE_KMNO4, self.TYPE_DISTILLED_WATER, self.TYPE_GAS_JAR, self.TYPE_GAS_JAR_WATER, self.TYPE_GAS_JAR_WATER_ROTATED, self.TYPE_GAS_JAR_OXYGEN, self.TYPE_GAS_JAR_OXYGEN_ROTATED):
            anim['positions'] = {
                'base': (x, y),
                'lid': (x, y)
            }

        elif anim_type == self.TYPE_SPOON_KMNO4:
            # 药匙-高锰酸钾动画
            spoon_start_pos = extra_data.get('spoon_start_pos', (x, y)) if extra_data else (x, y)
            bottle_pos = extra_data.get('bottle_pos', (x, y)) if extra_data else (x, y)
            bottle_index = extra_data.get('bottle_index', -1) if extra_data else -1

            anim['positions'] = {
                'spoon': spoon_start_pos,
                'rotation': 0
            }
            anim['spoon_start_pos'] = spoon_start_pos
            anim['bottle_pos'] = bottle_pos
            anim['extra'] = {
                'bottle_index': bottle_index
            }

        elif anim_type == self.TYPE_YAOCHIHEI_SHIGUAN:
            # 黑色药匙-试管动画
            yaochihei_start_pos = extra_data.get('yaochihei_start_pos', (x, y)) if extra_data else (x, y)
            tube_pos = extra_data.get('tube_pos', (x, y)) if extra_data else (x, y)
            tube_index = extra_data.get('tube_index', -1) if extra_data else -1

            anim['positions'] = {
                'yaochihei': yaochihei_start_pos,
                'rotation': 0
            }
            anim['yaochihei_start_pos'] = yaochihei_start_pos
            anim['tube_pos'] = tube_pos
            anim['extra'] = {
                'tube_index': tube_index
            }

        elif anim_type == self.TYPE_DISTILLED_WATER_ROTATE:
            # 蒸馏水瓶旋转动画
            water_pos = extra_data.get('water_pos', (x, y)) if extra_data else (x, y)
            rotation_center = extra_data.get('rotation_center', (x, y - 105)) if extra_data else (x, y - 105)
            water_index = extra_data.get('water_index', -1) if extra_data else -1

            anim['water_pos'] = water_pos
            anim['rotation_center'] = rotation_center
            anim['rotation'] = 0
            anim['sound_played'] = False
            anim['extra'] = {
                'water_index': water_index
            }

    def update_animation(self, anim_type: str) -> Optional[Tuple[int, int]]:
        """
        更新指定类型的动画

        Args:
            anim_type: 动画类型

        Returns:
            动画结束时的盖子/玻璃片位置，或 None（动画未结束）
        """
        anim = self._animations[anim_type]

        if not anim['active']:
            return None

        current_time = pygame.time.get_ticks()
        elapsed = current_time - anim['start_time']
        duration = anim['duration']

        if elapsed >= duration:
            anim['active'] = False
            if anim_type == self.TYPE_MATCH:
                return anim['positions'].get('stick')
            elif anim_type in (self.TYPE_ALCOHOL_LAMP, self.TYPE_KMNO4, self.TYPE_DISTILLED_WATER, self.TYPE_GAS_JAR, self.TYPE_GAS_JAR_WATER, self.TYPE_GAS_JAR_WATER_ROTATED, self.TYPE_GAS_JAR_OXYGEN, self.TYPE_GAS_JAR_OXYGEN_ROTATED):
                return anim['positions'].get('lid')
            elif anim_type == self.TYPE_SPOON_KMNO4:
                return anim['positions'].get('spoon')
            elif anim_type == self.TYPE_YAOCHIHEI_SHIGUAN:
                return anim['positions'].get('yaochihei')
            elif anim_type == self.TYPE_DISTILLED_WATER_ROTATE:
                return anim.get('water_pos')
            return None

        progress = elapsed / duration
        positions = anim['positions']

        if anim_type == self.TYPE_MATCH:
            # 火柴动画：自左下往左上划过
            config = self.MATCH_ANIMATION
            box_x, box_y = positions['box']
            offset = config['box_offset']
            start_x = box_x + offset['stick_start_x']
            start_y = box_y + offset['stick_start_y']
            end_x = box_x + offset['stick_end_x']
            end_y = box_y + offset['stick_end_y']

            current_x = start_x + (end_x - start_x) * progress
            current_y = start_y + (end_y - start_y) * progress
            positions['stick'] = (current_x, current_y)

        elif anim_type in (self.TYPE_ALCOHOL_LAMP, self.TYPE_KMNO4, self.TYPE_DISTILLED_WATER):
            # 瓶/盖分离动画
            config = self.BOTTLE_LID_ANIMATION
            base_x, base_y = positions['base']
            phase_1 = config['phase_1']
            phase_2 = config['phase_2']

            if progress < phase_1['progress_end']:
                phase_progress = progress / phase_1['progress_end']
                current_x = base_x
                current_y = base_y + phase_1['move_y'] * phase_progress
            else:
                phase_progress = (progress - phase_2['progress_start']) / (1 - phase_2['progress_start'])
                current_x = base_x + phase_2['move_x'] * phase_progress
                current_y = base_y + phase_1['move_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_GAS_JAR:
            # 集气瓶动画
            config = self.GAS_JAR_ANIMATION
            base_x, base_y = positions['base']

            current_x = base_x + config['lid_move_x'] * progress
            current_y = base_y + config['lid_offset_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_GAS_JAR_WATER:
            # 集气瓶水动画（与集气瓶相同）
            config = self.GAS_JAR_WATER_ANIMATION
            base_x, base_y = positions['base']

            current_x = base_x + config['lid_move_x'] * progress
            current_y = base_y + config['lid_offset_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_GAS_JAR_WATER_ROTATED:
            # 集气瓶带水加盖旋转版动画（玻璃片向相反方向移动）
            config = self.GAS_JAR_WATER_ROTATED_ANIMATION
            base_x, base_y = positions['base']

            current_x = base_x + config['lid_move_x'] * progress
            current_y = base_y + config['lid_offset_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_GAS_JAR_OXYGEN:
            # 集气瓶带氧气加盖动画（与集气瓶相同）
            config = self.GAS_JAR_ANIMATION
            base_x, base_y = positions['base']

            current_x = base_x + config['lid_move_x'] * progress
            current_y = base_y + config['lid_offset_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_GAS_JAR_OXYGEN_ROTATED:
            # 集气瓶带氧气加盖旋转版动画（玻璃片向相反方向移动）
            config = self.GAS_JAR_WATER_ROTATED_ANIMATION
            base_x, base_y = positions['base']

            current_x = base_x + config['lid_move_x'] * progress
            current_y = base_y + config['lid_offset_y']

            positions['lid'] = (current_x, current_y)

        elif anim_type == self.TYPE_SPOON_KMNO4:
            # 药匙动画
            config = self.SPOON_KMNO4_ANIMATION
            phases = config['phases']
            spoon_start_pos = anim.get('spoon_start_pos', (0, 0))
            bottle_pos = anim.get('bottle_pos', (0, 0))
            bottle_x, bottle_y = bottle_pos

            # 目标位置
            target_above_x = bottle_x
            target_above_y = bottle_y + phases['move_above']['offset_y']
            final_x = bottle_x
            final_y = bottle_y + phases['move_down']['offset_y']

            # 旋转阶段
            if progress < phases['rotation']['end']:
                phase_progress = progress / phases['rotation']['end']
                current_x = spoon_start_pos[0]
                current_y = spoon_start_pos[1]
                rotation = phases['rotation']['angle'] * phase_progress
            # 移动到上方阶段
            elif progress < phases['move_above']['end']:
                phase_progress = (progress - phases['move_above']['start']) / (phases['move_above']['end'] - phases['move_above']['start'])
                current_x = spoon_start_pos[0] + (target_above_x - spoon_start_pos[0]) * phase_progress
                current_y = spoon_start_pos[1] + (target_above_y - spoon_start_pos[1]) * phase_progress
                rotation = phases['rotation']['angle']
            # 向下移动阶段
            else:
                phase_progress = (progress - phases['move_down']['start']) / (phases['move_down']['end'] - phases['move_down']['start'])
                current_x = target_above_x + (final_x - target_above_x) * phase_progress
                current_y = target_above_y + (final_y - target_above_y) * phase_progress
                rotation = phases['rotation']['angle']

            positions['spoon'] = (current_x, current_y)
            positions['rotation'] = rotation

        elif anim_type == self.TYPE_YAOCHIHEI_SHIGUAN:
            # 黑色药匙动画
            config = self.YAOCHIHEI_SHIGUAN_ANIMATION
            phases = config['phases']
            yaochihei_start_pos = anim.get('yaochihei_start_pos', (0, 0))
            tube_pos = anim.get('tube_pos', (0, 0))
            tube_x, tube_y = tube_pos

            # 目标位置
            target_above_x = tube_x
            target_above_y = tube_y + phases['move_above']['offset_y']
            final_x = tube_x
            final_y = tube_y + phases['move_down']['offset_y']

            # 旋转阶段
            if progress < phases['rotation']['end']:
                phase_progress = progress / phases['rotation']['end']
                current_x = yaochihei_start_pos[0]
                current_y = yaochihei_start_pos[1]
                rotation = phases['rotation']['angle'] * phase_progress
            # 移动到上方阶段
            elif progress < phases['move_above']['end']:
                phase_progress = (progress - phases['move_above']['start']) / (phases['move_above']['end'] - phases['move_above']['start'])
                current_x = yaochihei_start_pos[0] + (target_above_x - yaochihei_start_pos[0]) * phase_progress
                current_y = yaochihei_start_pos[1] + (target_above_y - yaochihei_start_pos[1]) * phase_progress
                rotation = phases['rotation']['angle']
            # 向下移动阶段
            else:
                phase_progress = (progress - phases['move_down']['start']) / (phases['move_down']['end'] - phases['move_down']['start'])
                current_x = target_above_x + (final_x - target_above_x) * phase_progress
                current_y = target_above_y + (final_y - target_above_y) * phase_progress
                rotation = phases['rotation']['angle']

            positions['yaochihei'] = (current_x, current_y)
            positions['rotation'] = rotation

        elif anim_type == self.TYPE_DISTILLED_WATER_ROTATE:
            # 蒸馏水瓶旋转动画
            config = self.DISTILLED_WATER_ROTATE_ANIMATION
            phases = config['phases']
            water_pos = anim.get('water_pos', (0, 0))

            # 逆时针旋转阶段 (0-40%)
            if progress < phases['rotate_ccw']['end']:
                phase_progress = progress / phases['rotate_ccw']['end']
                rotation = phases['rotate_ccw']['angle'] * phase_progress
                # 当旋转到90°时播放音效

            # 停留阶段 (40-80%)
            elif progress < phases['hold']['end']:
                rotation = phases['rotate_ccw']['angle']
            # 顺时针旋转回位阶段 (80-100%)
            else:
                phase_progress = (progress - phases['rotate_cw']['start']) / (phases['rotate_cw']['end'] - phases['rotate_cw']['start'])
                rotation = phases['rotate_ccw']['angle'] * (1 - phase_progress)

            anim['rotation'] = rotation

        return None

    def get_animation_positions(self, anim_type: str) -> Dict[str, Any]:
        """获取指定动画的当前位置信息"""
        anim = self._animations.get(anim_type, {})
        return {
            'active': anim.get('active', False),
            'positions': anim.get('positions', {})
        }

    def get_stage_item_index(self, anim_type: str) -> int:
        """获取动画关联的舞台物品索引"""
        return self._animations.get(anim_type, {}).get('stage_item_index', -1)

    def get_extra_data(self, anim_type: str) -> Optional[Dict]:
        """获取动画的额外数据"""
        return self._animations.get(anim_type, {}).get('extra')

    # 火柴棍燃烧相关方法
    def start_match_stick_burning(self) -> None:
        """开始火柴棍燃烧"""
        self.match_stick_burning = True
        self.match_stick_burn_start_time = pygame.time.get_ticks()

    def update_match_stick_burning(self) -> bool:
        """更新火柴棍燃烧状态，返回是否应该移除火柴棍"""
        if not self.match_stick_burning:
            return False

        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.match_stick_burn_start_time

        if elapsed >= self.match_stick_burn_duration:
            self.match_stick_burning = False
            self.match_stick_item_index = -1
            self.match_stick_burn_start_time = None
            return True

        return False

    def reset_match_stick_burning(self) -> None:
        """重置火柴棍燃烧状态"""
        self.match_stick_burning = False
        self.match_stick_item_index = -1
        self.match_stick_burn_start_time = None

    def get_match_stick_burn_progress(self) -> float:
        """
        获取火柴棍燃烧进度
        返回: 0.0 到 1.0，1.0 表示即将燃尽
        """
        if not self.match_stick_burning or self.match_stick_burn_start_time is None:
            return 0.0

        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.match_stick_burn_start_time
        progress = min(1.0, elapsed / self.match_stick_burn_duration)
        return progress

    # 音效相关方法
    def should_play_fire_sound(self, elapsed: int) -> bool:
        """检查是否应该播放音效"""
        if not self.fire_sound_started and elapsed >= 100:
            self.fire_sound_started = True
            self.fire_sound_start_time = elapsed
            return True
        return False

    def get_fire_sound_volume(self, elapsed: int) -> float:
        """获取当前音效音量（渐隐效果）"""
        if not self.fire_sound_started:
            return 1.0

        sound_elapsed = elapsed - 500
        if sound_elapsed < 500:
            return max(0, 1.0 - (sound_elapsed / 500))
        return 0.0
