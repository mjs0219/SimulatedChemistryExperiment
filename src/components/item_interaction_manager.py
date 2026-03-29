# 物品交互管理器 - 处理物品交互、合并和碰撞检测

import math
import pygame
from typing import List, Tuple, Dict, Any, Optional
from ..logger import logger


class ItemInteractionManager:
    """管理物品交互、合并和碰撞检测的类"""

    # 吸附判定常量
    LID_HORIZONTAL_THRESHOLD = 15  # 减小水平判定范围
    LID_VERTICAL_MIN = 5  # 减小垂直判定范围
    LID_VERTICAL_MAX = 40  # 减小垂直判定范围
    GLASS_HORIZONTAL_THRESHOLD = 50
    GLASS_VERTICAL_THRESHOLD = 50
    RUBBER_STOPPER_HORIZONTAL_THRESHOLD = 25
    RUBBER_STOPPER_VERTICAL_MIN = 10
    RUBBER_STOPPER_VERTICAL_MAX = 60
    MATCH_STICK_COLLISION_DISTANCE = 100
    MERGE_DISTANCE_THRESHOLD = 5

    def __init__(self):
        """初始化物品交互管理器"""
        # 酒精灯瓶点燃状态
        self.lit_alcohol_lamp_bottles: List[int] = []

        # 镊子棉花状态
        self.tweezers_has_cotton = False
        self.tweezers_cotton_offset: Tuple[int, int] = (0, 0)

        # 药匙与高锰酸钾瓶的组合状态: {高锰酸钾瓶索引: 药匙索引}
        self.spoon_on_kmno4_bottle: Dict[int, int] = {}

        # 小木条点燃状态: {小木条索引: 是否点燃}
        self.lit_xiaomutiao: Dict[int, bool] = {}

        # 小木条点燃计时器: {小木条索引: (开始碰撞时间, 当前碰撞的火焰物品索引)}
        self.xiaomutiao_ignite_timer: Dict[int, Tuple[Optional[int], Optional[int]]] = {}

        # 小木条点燃后切换图片计时器: {小木条索引: 点燃完成时间}
        self.xiaomutiao_burning_timer: Dict[int, int] = {}

        # 小木条是否显示火星状态: {小木条索引: 是否显示火星}
        self.xiaomutiao_showing_sparks: Dict[int, bool] = {}

    # 小木条火焰检测框大小
    XIAOMUTIAO_FLAME_BOX_SIZE = 40  # 小木条检测框大小（40x40）
    MATCH_STICK_FLAME_BOX_SIZE = 50  # 火柴棍火焰检测框大小（50x50）
    ALCOHOL_LAMP_FLAME_BOX_SIZE = 50  # 酒精灯火焰检测框大小（50x50）

    # 小木条点燃所需持续时间（毫秒）
    XIAOMUTIAO_IGNITE_DURATION = 2000  # 2秒

    # 小木条点燃后切换为火星图片的延迟时间（毫秒）
    XIAOMUTIAO_SPARKS_DELAY = 2000  # 2秒

    # 集气瓶带氧气瓶口检测框大小
    GAS_JAR_OXYGEN_FLAME_BOX_SIZE = 60  # 集气瓶带氧气检测框大小（60x60）
    # 带火星的小木条检测框大小
    SPARKS_XIAOMUTIAO_FLAME_BOX_SIZE = 50  # 带火星的小木条检测框大小（50x50）

    def get_xiaomutiao_flame_box(self, xiaomutiao_pos: Tuple[int, int]) -> pygame.Rect:
        """获取小木条火焰检测框（40x40，中心在y + 230）"""
        x, y = xiaomutiao_pos
        center_x = x
        center_y = y + 230
        half_size = self.XIAOMUTIAO_FLAME_BOX_SIZE // 2
        return pygame.Rect(center_x - half_size, center_y - half_size,
                          self.XIAOMUTIAO_FLAME_BOX_SIZE, self.XIAOMUTIAO_FLAME_BOX_SIZE)

    def get_match_stick_flame_box(self, match_stick_pos: Tuple[int, int]) -> pygame.Rect:
        """获取火柴棍火焰检测框（50x50，中心在火柴棍位置）"""
        x, y = match_stick_pos
        half_size = self.MATCH_STICK_FLAME_BOX_SIZE // 2
        return pygame.Rect(x - half_size, y - half_size,
                          self.MATCH_STICK_FLAME_BOX_SIZE, self.MATCH_STICK_FLAME_BOX_SIZE)

    def get_alcohol_lamp_flame_box(self, lamp_pos: Tuple[int, int]) -> pygame.Rect:
        """获取酒精灯火焰检测框（50x50，中心在火焰位置x-10, y-80）"""
        x, y = lamp_pos
        flame_x = x - 10
        flame_y = y - 80
        half_size = self.ALCOHOL_LAMP_FLAME_BOX_SIZE // 2
        return pygame.Rect(flame_x - half_size, flame_y - half_size,
                          self.ALCOHOL_LAMP_FLAME_BOX_SIZE, self.ALCOHOL_LAMP_FLAME_BOX_SIZE)

    def get_gas_jar_oxygen_box(self, gas_jar_pos: Tuple[int, int], is_rotated: bool = False) -> pygame.Rect:
        """获取集气瓶带氧气瓶口检测框（60x60，中心在瓶口位置）"""
        x, y = gas_jar_pos
        if is_rotated:
            center_x = x
            center_y = y + 80
        else:
            center_x = x
            center_y = y - 70
        half_size = self.GAS_JAR_OXYGEN_FLAME_BOX_SIZE // 2
        return pygame.Rect(center_x - half_size, center_y - half_size,
                          self.GAS_JAR_OXYGEN_FLAME_BOX_SIZE, self.GAS_JAR_OXYGEN_FLAME_BOX_SIZE)

    def get_sparks_xiaomutiao_box(self, xiaomutiao_pos: Tuple[int, int]) -> pygame.Rect:
        """获取带火星的小木条检测框（50x50，中心在下部分位置）"""
        x, y = xiaomutiao_pos
        center_x = x
        center_y = y + 230
        half_size = self.SPARKS_XIAOMUTIAO_FLAME_BOX_SIZE // 2
        return pygame.Rect(center_x - half_size, center_y - half_size,
                          self.SPARKS_XIAOMUTIAO_FLAME_BOX_SIZE, self.SPARKS_XIAOMUTIAO_FLAME_BOX_SIZE)

    def check_xiaomutiao_flame_collision(self, stage_items: List[Tuple],
                                         xiaomutiao_index: int,
                                         xiaomutiao_pos: Tuple[int, int]) -> bool:
        """
        双向检测：小木条检测框与火焰检测框相互碰撞，持续2秒后点燃

        Args:
            stage_items: 舞台上的物品列表
            xiaomutiao_index: 小木条索引
            xiaomutiao_pos: 小木条位置 (x, y)

        Returns:
            是否接触到火焰（已点燃返回True，正在计时返回False）
        """
        current_time = pygame.time.get_ticks()

        # 获取小木条检测框
        xiaomutiao_box = self.get_xiaomutiao_flame_box(xiaomutiao_pos)

        # 检查是否与酒精灯火焰碰撞
        collided_flame_index = None
        for i, item in enumerate(stage_items):
            if i == xiaomutiao_index:
                continue

            category_name, item_name, x, y = item

            # 检查与酒精灯瓶火焰的双向碰撞
            if item_name == '酒精灯瓶' and i in self.lit_alcohol_lamp_bottles:
                alcohol_lamp_box = self.get_alcohol_lamp_flame_box((x, y))
                if xiaomutiao_box.colliderect(alcohol_lamp_box):
                    collided_flame_index = i
                    break

        # 如果发生碰撞，处理计时逻辑
        if collided_flame_index is not None:
            # 如果已经点燃，直接返回True
            if xiaomutiao_index in self.lit_xiaomutiao:
                return True

            # 获取当前计时状态
            timer_data = self.xiaomutiao_ignite_timer.get(xiaomutiao_index, (None, None))
            start_time, last_flame_index = timer_data

            # 如果是新的碰撞或第一次碰撞，开始计时
            if start_time is None or last_flame_index != collided_flame_index:
                self.xiaomutiao_ignite_timer[xiaomutiao_index] = (current_time, collided_flame_index)
            else:
                # 检查是否持续碰撞达到2秒
                elapsed = current_time - start_time
                if elapsed >= self.XIAOMUTIAO_IGNITE_DURATION:
                    # 达到2秒，点燃小木条
                    self.lit_xiaomutiao[xiaomutiao_index] = True
                    # 启动切换图片计时器（2秒后切换为带火星的小木条）
                    self.xiaomutiao_burning_timer[xiaomutiao_index] = current_time
                    # 清除计时器
                    if xiaomutiao_index in self.xiaomutiao_ignite_timer:
                        del self.xiaomutiao_ignite_timer[xiaomutiao_index]
                    return True

            return False
        else:
            # 没有碰撞，清除计时器
            if xiaomutiao_index in self.xiaomutiao_ignite_timer:
                del self.xiaomutiao_ignite_timer[xiaomutiao_index]
            return False

    def is_xiaomutiao_lit(self, xiaomutiao_index: int) -> bool:
        """检查小木条是否被点燃"""
        return self.lit_xiaomutiao.get(xiaomutiao_index, False)

    def update_xiaomutiao_sparks_state(self, xiaomutiao_index: int) -> bool:
        """
        更新小木条火星状态，检查是否应该显示火星图片

        Returns:
            是否显示火星图片
        """
        if xiaomutiao_index not in self.lit_xiaomutiao:
            return False

        # 如果已经在显示火星状态，直接返回True
        if self.xiaomutiao_showing_sparks.get(xiaomutiao_index, False):
            return True

        # 检查是否达到切换时间
        if xiaomutiao_index in self.xiaomutiao_burning_timer:
            current_time = pygame.time.get_ticks()
            ignite_time = self.xiaomutiao_burning_timer[xiaomutiao_index]
            elapsed = current_time - ignite_time

            if elapsed >= self.XIAOMUTIAO_SPARKS_DELAY:
                # 达到2秒，切换为火星状态
                self.xiaomutiao_showing_sparks[xiaomutiao_index] = True
                # 清除计时器
                del self.xiaomutiao_burning_timer[xiaomutiao_index]
                return True

        return False

    def is_xiaomutiao_showing_sparks(self, xiaomutiao_index: int) -> bool:
        """检查小木条是否显示火星图片"""
        return self.xiaomutiao_showing_sparks.get(xiaomutiao_index, False)

    def check_sparks_xiaomutiao_gas_jar_oxygen_collision(
        self, stage_items: List[Tuple],
        xiaomutiao_index: int,
        xiaomutiao_pos: Tuple[int, int]
    ) -> Optional[Tuple[int, int]]:
        """
        双向检测：带火星的小木条与集气瓶带氧气瓶口的碰撞检测

        Args:
            stage_items: 舞台上的物品列表
            xiaomutiao_index: 带火星的小木条索引
            xiaomutiao_pos: 带火星的小木条位置 (x, y)

        Returns:
            碰撞点位置 (x, y) 或 None
        """
        sparks_box = self.get_sparks_xiaomutiao_box(xiaomutiao_pos)

        for i, item in enumerate(stage_items):
            if i == xiaomutiao_index:
                continue

            category_name, item_name, x, y = item

            if item_name in ('集气瓶带氧气', '集气瓶带氧气_旋转'):
                is_rotated = (item_name == '集气瓶带氧气_旋转')
                gas_jar_box = self.get_gas_jar_oxygen_box((x, y), is_rotated)

                if sparks_box.colliderect(gas_jar_box):
                    return (xiaomutiao_pos[0], xiaomutiao_pos[1] + 230)

        return None

    # ==================== 通用合并检测方法 ====================

    def check_lid_merge(self, stage_items: List[Tuple], lid_pos: Tuple[int, int],
                        bottle_name: str) -> Optional[Tuple[int, int]]:
        """
        通用盖子合并检测（适用于酒精灯盖、高锰酸钾盖）

        Args:
            stage_items: 舞台上的物品列表
            lid_pos: 盖子当前位置
            bottle_name: 瓶子名称（如 '酒精灯瓶', '高锰酸钾瓶'）

        Returns:
            瓶子位置 (x, y) 或 None
        """
        for item in stage_items:
            category_name, item_name, bottle_x, bottle_y = item
            if item_name == bottle_name:
                horizontal_dist = abs(lid_pos[0] - bottle_x)
                vertical_dist = bottle_y - lid_pos[1]

                if (horizontal_dist <= self.LID_HORIZONTAL_THRESHOLD and
                    self.LID_VERTICAL_MIN <= vertical_dist <= self.LID_VERTICAL_MAX):
                    return (bottle_x, bottle_y)
        return None

    def check_alcohol_lamp_lid_merge(self, stage_items: List[Tuple],
                                     lid_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """检查酒精灯盖是否靠近酒精灯瓶"""
        return self.check_lid_merge(stage_items, lid_pos, '酒精灯瓶')

    def check_kmno4_lid_merge(self, stage_items: List[Tuple],
                              lid_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """检查高锰酸钾盖是否靠近高锰酸钾瓶"""
        return self.check_lid_merge(stage_items, lid_pos, '高锰酸钾瓶')

    def check_distilled_water_lid_merge(self, stage_items: List[Tuple],
                                        lid_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """检查蒸馏水盖是否靠近蒸馏水瓶"""
        return self.check_lid_merge(stage_items, lid_pos, '蒸馏水瓶')

    def check_gas_jar_glass_merge(self, stage_items: List[Tuple],
                                  glass_pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """
        检查玻璃片是否靠近集气瓶

        Returns:
            集气瓶位置 (x, y) 或 None
        """
        for item in stage_items:
            category_name, item_name, bottle_x, bottle_y = item
            if item_name == '集气瓶':
                horizontal_dist = abs(glass_pos[0] - bottle_x)
                vertical_dist = abs(glass_pos[1] - (bottle_y - 70))

                if (horizontal_dist <= self.GLASS_HORIZONTAL_THRESHOLD and
                    vertical_dist <= self.GLASS_VERTICAL_THRESHOLD):
                    return (bottle_x, bottle_y)
        return None

    def check_gas_jar_water_glass_merge(self, stage_items: List[Tuple],
                                        glass_pos: Tuple[int, int]) -> Optional[Tuple[int, int, bool]]:
        """
        检查玻璃片是否靠近集气瓶水（包括旋转版本）

        Returns:
            (集气瓶水位置 x, 集气瓶水位置 y, 是否旋转) 或 None
        """
        for item in stage_items:
            category_name, item_name, bottle_x, bottle_y = item
            if item_name in ('集气瓶水', '集气瓶水_旋转'):
                is_rotated = (item_name == '集气瓶水_旋转')
                # 普通版本检测点在上方（-70），旋转版本检测点在下方（+70）
                offset_y = 70 if is_rotated else -70
                horizontal_dist = abs(glass_pos[0] - bottle_x)
                vertical_dist = abs(glass_pos[1] - (bottle_y + offset_y))

                if (horizontal_dist <= self.GLASS_HORIZONTAL_THRESHOLD and
                    vertical_dist <= self.GLASS_VERTICAL_THRESHOLD):
                    return (bottle_x, bottle_y, is_rotated)
        return None

    def execute_gas_jar_water_merge(self, stage_items: List[Tuple],
                                    bottle_pos: Tuple[int, int],
                                    is_rotated: bool = False) -> None:
        """执行集气瓶水合并（玻璃片版本）"""
        if is_rotated:
            # 如果是旋转版本，合并后也是旋转版本
            self.execute_merge(stage_items, bottle_pos,
                              ('集气瓶水_旋转', '玻璃片_旋转'),
                              '反应容器', '集气瓶带水加盖_旋转')
        else:
            self.execute_merge(stage_items, bottle_pos,
                              ('集气瓶水', '玻璃片'),
                              '反应容器', '集气瓶带水加盖')

    def check_gas_jar_oxygen_glass_merge(self, stage_items: List[Tuple],
                                         glass_pos: Tuple[int, int]) -> Optional[Tuple[int, int, bool]]:
        """
        检查玻璃片是否靠近集气瓶带氧气（包括旋转版本）

        Returns:
            (集气瓶带氧气位置 x, 集气瓶带氧气位置 y, 是否旋转) 或 None
        """
        for item in stage_items:
            category_name, item_name, bottle_x, bottle_y = item
            if item_name in ('集气瓶带氧气', '集气瓶带氧气_旋转'):
                is_rotated = (item_name == '集气瓶带氧气_旋转')
                # 普通版本检测点在上方（-70），旋转版本检测点在下方（+70）
                offset_y = 70 if is_rotated else -70
                horizontal_dist = abs(glass_pos[0] - bottle_x)
                vertical_dist = abs(glass_pos[1] - (bottle_y + offset_y))

                if (horizontal_dist <= self.GLASS_HORIZONTAL_THRESHOLD and
                    vertical_dist <= self.GLASS_VERTICAL_THRESHOLD):
                    return (bottle_x, bottle_y, is_rotated)
        return None

    def execute_gas_jar_oxygen_merge(self, stage_items: List[Tuple],
                                     bottle_pos: Tuple[int, int],
                                     is_rotated: bool = False) -> None:
        """执行集气瓶带氧气合并（玻璃片版本）"""
        if is_rotated:
            # 如果是旋转版本，合并后也是旋转版本
            self.execute_merge(stage_items, bottle_pos,
                              ('集气瓶带氧气_旋转', '玻璃片_旋转'),
                              '反应容器', '集气瓶带氧气加盖_旋转')
        else:
            self.execute_merge(stage_items, bottle_pos,
                              ('集气瓶带氧气', '玻璃片'),
                              '反应容器', '集气瓶带氧气加盖')

    # ==================== 碰撞检测方法 ====================

    def check_match_stick_collision(self, stage_items: List[Tuple],
                                    match_stick_index: int,
                                    match_stick_pos: Tuple[int, int]) -> Optional[int]:
        """
        检查火柴棍是否与酒精灯瓶碰撞

        Returns:
            被点燃的酒精灯瓶索引 或 None
        """
        match_stick_x, match_stick_y = match_stick_pos

        for i, item in enumerate(stage_items):
            if i == match_stick_index:
                continue

            category_name, item_name, x, y = item
            if item_name == '酒精灯瓶':
                distance = math.sqrt((match_stick_x - x) ** 2 + (match_stick_y - y) ** 2)

                if distance <= self.MATCH_STICK_COLLISION_DISTANCE:
                    if i not in self.lit_alcohol_lamp_bottles:
                        self.lit_alcohol_lamp_bottles.append(i)
                    return i
        return None

    def check_tweezers_cotton_collision(self, stage_items: List[Tuple],
                                        tweezers_pos: Tuple[int, int],
                                        item_images: Dict[str, Any]) -> Optional[int]:
        """
        检查镊子检测框是否与棉花碰撞

        Args:
            stage_items: 舞台上的物品列表
            tweezers_pos: 镊子的位置
            item_images: 物品图片字典（用于获取矩形）

        Returns:
            棉花物品的索引，如果没有碰撞返回 None
        """
        detection_box = self._get_tweezers_detection_box(tweezers_pos)

        for i, item in enumerate(stage_items):
            category_name, item_name, x, y = item
            if item_name == '棉花':
                # 获取棉花的矩形区域
                cotton_rect = self._get_item_rect_at_pos(item_name, x, y, item_images)
                # 检查检测框与棉花是否碰撞
                if detection_box.colliderect(cotton_rect):
                    return i
        return None

    def _get_tweezers_detection_box(self, tweezers_pos: Tuple[int, int]) -> pygame.Rect:
        """获取镊子左下角的50x50像素检测框"""
        tweezers_x, tweezers_y = tweezers_pos
        # 检测框位于镊子左下角（往回移动50像素，总共偏移130像素）
        box_x = tweezers_x - 130  # 向左偏移130像素（原180-50）
        box_y = tweezers_y + 60  # 向下偏移60像素
        return pygame.Rect(box_x, box_y, 50, 50)

    def check_tweezers_cotton_tube_double_collision(self, stage_items: List[Tuple],
                                                     tweezers_pos: Tuple[int, int]) -> Optional[int]:
        """
        双向检测：镊子夹棉花的检测框与黑色试管最上方的检测框相互碰撞

        Args:
            stage_items: 舞台上的物品列表
            tweezers_pos: 镊子夹棉花的位置

        Returns:
            黑色试管索引 或 None
        """
        # 镊子夹棉花的检测框（左下角，向左偏移130像素，向下偏移60像素）
        tweezers_detection_box = self._get_tweezers_detection_box(tweezers_pos)

        for i, item in enumerate(stage_items):
            category_name, item_name, tube_x, tube_y = item
            if item_name == '黑色试管':
                # 黑色试管最上方往下的50x50检测框（向下偏移200像素）
                tube_detection_box = pygame.Rect(tube_x - 25, tube_y - 200, 50, 50)

                # 双向检测：两个检测框是否相互碰撞
                if tweezers_detection_box.colliderect(tube_detection_box):
                    logger.debug(f"双向检测成功：镊子夹棉花({tweezers_pos[0]},{tweezers_pos[1]})与黑色试管({tube_x},{tube_y})")
                    return i
        return None

    def get_tweezers_cotton_tube_detection_box(self, tube_pos: Tuple[int, int]) -> pygame.Rect:
        """获取黑色试管最上方往下的50x50像素检测框（用于开发者模式绘制）"""
        tube_x, tube_y = tube_pos
        return pygame.Rect(tube_x - 25, tube_y - 200, 50, 50)

    def check_spoon_kmno4_double_collision(self, stage_items: List[Tuple],
                                           spoon_pos: Tuple[int, int]) -> Optional[int]:
        """
        双向检测：药匙头部检测框与高锰酸钾瓶顶端检测框相互碰撞

        Args:
            stage_items: 舞台上的物品列表
            spoon_pos: 药匙的位置

        Returns:
            高锰酸钾瓶索引 或 None
        """
        # 药匙头部的50x50检测框（向左偏移200像素，勺子位置）
        spoon_x, spoon_y = spoon_pos
        spoon_detection_box = pygame.Rect(spoon_x - 200, spoon_y - 25, 50, 50)

        for i, item in enumerate(stage_items):
            category_name, item_name, bottle_x, bottle_y = item
            if item_name == '高锰酸钾瓶':
                # 高锰酸钾瓶最顶部往上的50x50检测框（向上偏移150像素）
                bottle_detection_box = pygame.Rect(bottle_x - 25, bottle_y - 150, 50, 50)

                # 双向检测：两个检测框是否相互碰撞
                if spoon_detection_box.colliderect(bottle_detection_box):
                    return i
        return None

    def get_spoon_detection_box(self, spoon_pos: Tuple[int, int]) -> pygame.Rect:
        """获取药匙头部的50x50像素检测框（用于开发者模式绘制）"""
        spoon_x, spoon_y = spoon_pos
        return pygame.Rect(spoon_x - 200, spoon_y - 25, 50, 50)

    def get_kmno4_detection_box(self, bottle_pos: Tuple[int, int]) -> pygame.Rect:
        """获取高锰酸钾瓶最顶部往上的50x50像素检测框（用于开发者模式绘制）"""
        bottle_x, bottle_y = bottle_pos
        return pygame.Rect(bottle_x - 25, bottle_y - 150, 50, 50)

    def check_yaochihei_shiguan_double_collision(self, stage_items: List[Tuple],
                                                  yaochihei_pos: Tuple[int, int]) -> Optional[int]:
        """
        双向检测：黑色药匙头部检测框与试管口检测框相互碰撞

        Args:
            stage_items: 舞台上的物品列表
            yaochihei_pos: 黑色药匙的位置

        Returns:
            试管索引 或 None
        """
        # 黑色药匙头部的50x50检测框（向左偏移200像素，勺子位置）
        yaochihei_x, yaochihei_y = yaochihei_pos
        yaochihei_detection_box = pygame.Rect(yaochihei_x - 200, yaochihei_y - 25, 50, 50)

        for i, item in enumerate(stage_items):
            category_name, item_name, tube_x, tube_y = item
            if item_name == '试管':
                # 试管口往上的50x50检测框（向上偏移190像素）
                tube_detection_box = pygame.Rect(tube_x - 25, tube_y - 190, 50, 50)

                # 双向检测：两个检测框是否相互碰撞
                if yaochihei_detection_box.colliderect(tube_detection_box):
                    logger.debug(f"双向检测成功：黑色药匙({yaochihei_x},{yaochihei_y})与试管({tube_x},{tube_y})")
                    return i
        return None

    def get_yaochihei_detection_box(self, yaochihei_pos: Tuple[int, int]) -> pygame.Rect:
        """获取黑色药匙头部的50x50像素检测框（用于开发者模式绘制）"""
        yaochihei_x, yaochihei_y = yaochihei_pos
        return pygame.Rect(yaochihei_x - 200, yaochihei_y - 25, 50, 50)

    def get_shiguan_detection_box(self, tube_pos: Tuple[int, int]) -> pygame.Rect:
        """获取试管口往上的50x50像素检测框（用于开发者模式绘制）"""
        tube_x, tube_y = tube_pos
        return pygame.Rect(tube_x - 25, tube_y - 190, 50, 50)

    def get_heiteshiguanmianhua_detection_box(self, heiteshiguanmianhua_pos: Tuple[int, int]) -> pygame.Rect:
        """获取黑色试管棉花上部往上的50x50像素检测框（用于开发者模式绘制）"""
        tube_x, tube_y = heiteshiguanmianhua_pos
        return pygame.Rect(tube_x - 25, tube_y - 220, 50, 50)

    def get_xiangjiaosai_detection_box(self, stopper_pos: Tuple[int, int]) -> pygame.Rect:
        """获取橡胶塞的50x50像素检测框（用于开发者模式绘制）"""
        stopper_x, stopper_y = stopper_pos
        return pygame.Rect(stopper_x - 25, stopper_y - 25, 50, 50)

    def check_xiangjiaosai_heiteshiguanmianhua_double_collision(self, stage_items: List[Tuple],
                                                                 stopper_pos: Tuple[int, int]) -> Optional[int]:
        """
        双向检测：橡胶塞检测框与黑色试管棉花上部检测框相互碰撞（拖动橡胶塞时）

        Args:
            stage_items: 舞台上的物品列表
            stopper_pos: 橡胶塞的位置

        Returns:
            黑色试管棉花索引 或 None
        """
        # 橡胶塞的50x50检测框（以橡胶塞中心为基准）
        stopper_x, stopper_y = stopper_pos
        stopper_detection_box = pygame.Rect(stopper_x - 25, stopper_y - 25, 50, 50)

        for i, item in enumerate(stage_items):
            category_name, item_name, heiteshiguanmianhua_x, heiteshiguanmianhua_y = item
            if item_name == '黑色试管棉花':
                # 黑色试管棉花上部的50x50检测框（向上偏移220像素）
                heiteshiguanmianhua_detection_box = pygame.Rect(heiteshiguanmianhua_x - 25, heiteshiguanmianhua_y - 220, 50, 50)

                # 双向检测：两个检测框是否相互碰撞
                if stopper_detection_box.colliderect(heiteshiguanmianhua_detection_box):
                    logger.debug(f"双向检测成功：橡胶塞({stopper_x},{stopper_y})与黑色试管棉花({heiteshiguanmianhua_x},{heiteshiguanmianhua_y})")
                    return i
        return None

    def _get_item_rect_at_pos(self, item_name: str, x: int, y: int,
                              item_images: Dict[str, Any], scale: float = 1.0) -> pygame.Rect:
        """获取物品在指定位置的矩形区域"""
        if f'{item_name}_stage' in item_images:
            image = item_images[f'{item_name}_stage']
        elif item_name in item_images:
            image = item_images[item_name]
        else:
            icon_size = int(80 * scale)
            return pygame.Rect(x - icon_size // 2, y - icon_size // 2, icon_size, icon_size)

        mask = pygame.mask.from_surface(image)
        if mask.count() == 0:
            return image.get_rect()

        bbox = mask.get_bounding_rects()[0]
        offset_x = (bbox.centerx - image.get_width() // 2) * scale
        offset_y = (bbox.centery - image.get_height() // 2) * scale
        scaled_width = int(bbox.width * scale)
        scaled_height = int(bbox.height * scale)

        return pygame.Rect(
            int(x - scaled_width // 2 + offset_x),
            int(y - scaled_height // 2 + offset_y),
            scaled_width,
            scaled_height
        )

    # ==================== 合并执行方法 ====================

    def execute_merge(self, stage_items: List[Tuple], bottle_pos: Tuple[int, int],
                      item_names_to_remove: Tuple[str, ...],
                      new_item_category: str, new_item_name: str) -> None:
        """
        通用合并执行方法

        Args:
            stage_items: 舞台上的物品列表
            bottle_pos: 瓶子位置
            item_names_to_remove: 需要移除的物品名称元组
            new_item_category: 新物品的类别
            new_item_name: 新物品的名称
        """
        indices_to_remove = []
        for i, item in enumerate(stage_items):
            if item[1] in item_names_to_remove:
                indices_to_remove.append(i)

        indices_to_remove.sort(reverse=True)
        for idx in indices_to_remove:
            stage_items.pop(idx)

        stage_items.append((new_item_category, new_item_name, bottle_pos[0], bottle_pos[1]))

    def execute_alcohol_lamp_merge(self, stage_items: List[Tuple],
                                   bottle_pos: Tuple[int, int]) -> None:
        """执行酒精灯合并"""
        self.execute_merge(stage_items, bottle_pos,
                          ('酒精灯瓶', '酒精灯盖'),
                          '辅助器材', '酒精灯')
        self.lit_alcohol_lamp_bottles = []

    def execute_kmno4_merge(self, stage_items: List[Tuple],
                            bottle_pos: Tuple[int, int]) -> None:
        """执行高锰酸钾合并"""
        self.execute_merge(stage_items, bottle_pos,
                          ('高锰酸钾瓶', '高锰酸钾盖'),
                          '固体药品', '高锰酸钾')

    def execute_distilled_water_merge(self, stage_items: List[Tuple],
                                      bottle_pos: Tuple[int, int]) -> None:
        """执行蒸馏水合并"""
        self.execute_merge(stage_items, bottle_pos,
                          ('蒸馏水瓶', '蒸馏水盖'),
                          '液体药品', '蒸馏水')

    def execute_gas_jar_merge(self, stage_items: List[Tuple],
                              bottle_pos: Tuple[int, int]) -> None:
        """执行集气瓶合并（玻璃片版本）"""
        self.execute_merge(stage_items, bottle_pos,
                          ('集气瓶', '玻璃片'),
                          '反应容器', '集气瓶加盖')

    # ==================== 索引更新方法 ====================

    def update_indices_after_removal(self, removed_index: int) -> None:
        """删除物品后更新所有相关索引"""
        self._update_lit_bottle_indices(removed_index)
        self._update_xiaomutiao_indices(removed_index)

    def _update_dict_indices(self, data_dict: Dict[int, Any], removed_index: int) -> Dict[int, Any]:
        """通用方法：更新字典中的索引
        
        Args:
            data_dict: 需要更新索引的字典
            removed_index: 被移除的索引
            
        Returns:
            更新索引后的新字典
        """
        new_dict = {}
        for idx, value in data_dict.items():
            if idx == removed_index:
                continue
            new_idx = idx if idx < removed_index else idx - 1
            new_dict[new_idx] = value
        return new_dict

    def _update_xiaomutiao_indices(self, removed_index: int) -> None:
        """更新小木条点燃状态和计时器的索引"""
        # 使用通用方法更新所有相关字典
        self.lit_xiaomutiao = self._update_dict_indices(self.lit_xiaomutiao, removed_index)
        self.xiaomutiao_ignite_timer = self._update_dict_indices(self.xiaomutiao_ignite_timer, removed_index)
        self.xiaomutiao_burning_timer = self._update_dict_indices(self.xiaomutiao_burning_timer, removed_index)
        self.xiaomutiao_showing_sparks = self._update_dict_indices(self.xiaomutiao_showing_sparks, removed_index)

    def _update_lit_bottle_indices(self, removed_index: int) -> None:
        """更新被点燃酒精灯瓶的索引"""
        new_lit_bottles = []
        for idx in self.lit_alcohol_lamp_bottles:
            if idx < removed_index:
                new_lit_bottles.append(idx)
            elif idx > removed_index:
                new_lit_bottles.append(idx - 1)
        self.lit_alcohol_lamp_bottles = new_lit_bottles

    # ==================== 实验1铁架台试管与酒精灯火焰双向检测 ====================

    # 酒精灯火焰特效双向检测框大小（用于与铁架台试管检测）
    ALCOHOL_LAMP_FLAME_EFFECT_BOX_SIZE = 50  # 50x50像素检测框

    def get_alcohol_lamp_flame_effect_box(self, lamp_pos: Tuple[int, int]) -> pygame.Rect:
        """获取酒精灯火焰特效位置的检测框（50x50，中心在火焰特效位置x, y-100）

        Args:
            lamp_pos: 酒精灯瓶位置 (x, y)

        Returns:
            火焰特效检测框矩形
        """
        x, y = lamp_pos
        # 火焰特效中心位置（相对于酒精灯瓶中心：往上100像素）
        flame_x = x
        flame_y = y - 100
        half_size = self.ALCOHOL_LAMP_FLAME_EFFECT_BOX_SIZE // 2
        return pygame.Rect(flame_x - half_size, flame_y - half_size,
                          self.ALCOHOL_LAMP_FLAME_EFFECT_BOX_SIZE, self.ALCOHOL_LAMP_FLAME_EFFECT_BOX_SIZE)

    def check_tiejiatai_tube_alcohol_lamp_flame_collision(self, stage_items: List[Tuple],
                                                           tiejiatai_tube_left_box: pygame.Rect) -> bool:
        """
        双向检测：实验1铁架台试管部分左侧检测框与酒精灯瓶火焰特效检测框相互碰撞

        Args:
            stage_items: 舞台上的物品列表
            tiejiatai_tube_left_box: 铁架台试管部分左侧检测框

        Returns:
            是否检测到碰撞
        """
        for i, item in enumerate(stage_items):
            category_name, item_name, x, y = item

            # 检查与酒精灯瓶火焰特效的双向碰撞（只有火焰特效生成时才有效）
            if item_name == '酒精灯瓶' and i in self.lit_alcohol_lamp_bottles:
                # 使用火焰特效位置的检测框
                flame_effect_box = self.get_alcohol_lamp_flame_effect_box((x, y))
                if tiejiatai_tube_left_box.colliderect(flame_effect_box):
                    return True
        return False

    # ==================== 状态查询方法 ====================

    def is_item_lit(self, item_index: int) -> bool:
        """检查酒精灯瓶是否被点燃"""
        return item_index in self.lit_alcohol_lamp_bottles
