# 实验室页面组件

import pygame
import os
import sys
import math
import random
from typing import List, Tuple, Optional, Dict, Any
from ..constants import (
    SEARCH_BOX_WIDTH, SEARCH_BOX_HEIGHT,
    CATEGORY_ICON_SIZE, CATEGORY_SPACING, ITEM_DISPLAY_WIDTH,
    ITEM_DISPLAY_HEIGHT, ITEM_ICON_SIZE, TRASH_CAN_RADIUS, TRASH_CAN_X,
    TITLE_FONT_SIZE, SUBTITLE_FONT_SIZE, TEXT_FONT_SIZE,
    ITEM_CATEGORIES, ITEMS,
    DEV_MODE, DEV_HITBOX_COLOR, DEV_COLLISION_COLOR, DEV_TEXT_COLOR
)
from .animation_manager import AnimationManager
from .item_interaction_manager import ItemInteractionManager
from .bubble_system import BubbleSystem
from ..logger import logger


class LabPage:
    # 物品图片配置: (相对路径, 是否创建缩略图)
    ITEM_IMAGE_CONFIG = {
        # 反应容器
        '烧杯': ('fanyingrongqi/beaker/beaker.png', True),
        '试管': ('fanyingrongqi/test tube/test tube.png', True),
        '黑色试管': ('fanyingrongqi/test tube/heitest tube.png', True),
        '黑色试管棉花': ('fanyingrongqi/test tube/heitest tube_mianhua.png', True),
        '实验1试管': ('fanyingrongqi/test tube/Experiment1testtube.png', True),
        '量筒100ml': ('fanyingrongqi/liangtong/liangtong100ml.png', True),
        '量筒50ml': ('fanyingrongqi/liangtong/liangotng50ml.png', True),
        '烧瓶': ('fanyingrongqi/shaoping/yuandishaoping.png', True),
        '集气瓶': ('fanyingrongqi/jiqiping/jiqiping.png', True),
        # 辅助器材
        '镊子': ('fuzhuqicai/niezi/niezi.png', True),
        '镊子夹棉花': ('fuzhuqicai/niezi/niezimianhua.png', True),
        '酒精灯': ('fuzhuqicai/jiujingdeng/jiujingdeng.png', True),
        '导管': ('fuzhuqicai/daoguan/daoguan1.png', True),
        '胶头滴管': ('fuzhuqicai/jiaotoudiguan/jiaotoudiguan.png', True),
        '火柴': ('fuzhuqicai/huochai/huochai.png', True),
        '药匙': ('fuzhuqicai/yaochi/yaochi.png', True),
        '玻璃片': ('fuzhuqicai/bolipian/bolipian.png', True),
        '铁架台': ('fuzhuqicai/tiejiatai/tiejiatai-tiejia.png', True),
        '实验1铁架台': ('fuzhuqicai/tiejiatai/Experiment1tiejiatai.png', True),
        '实验1铁架台(2)': ('fuzhuqicai/tiejiatai/Experiment1tiejiatai(2).png', True),
        '橡胶塞': ('fuzhuqicai/xiangjiaosai/xiangjiaosai.png', True),
        '棉花': ('fuzhuqicai/mianhua/mianhua.png', True),
        '水槽': ('fuzhuqicai/shuicao/shuicaoi.png', True),
        '小木条': ('fuzhuqicai/xiaomutiao/xiaomutiao.png', True),
        '带火星的小木条': ('fuzhuqicai/xiaomutiao/huoxingxiaomutiao.png', True),
        '热毛巾': ('fuzhuqicai/remaojing/remaojing.png', True),
        # 动画专用图片
        '火柴盒': ('fuzhuqicai/huochai/huochaihe.png', False),
        '火柴棍': ('fuzhuqicai/huochai/huochaigun.png', False),
        '酒精灯瓶': ('fuzhuqicai/jiujingdeng/jiujingdengping.png', False),
        '酒精灯盖': ('fuzhuqicai/jiujingdeng/jiujingdenggai.png', False),
        # 高锰酸钾动画专用图片
        '高锰酸钾瓶': ('gutiyaoping/gaomengsuanjia/gaomengsuanjiaping.png', False),
        '高锰酸钾盖': ('gutiyaoping/gaomengsuanjia/gaomengsuanjiapinggai.png', False),
        # 蒸馏水动画专用图片
        '蒸馏水瓶': ('yetiyaoping/zhengliushui/zhengliushuiping.png', False),
        '蒸馏水盖': ('yetiyaoping/zhengliushui/zhengliushuigai.png', False),
        # 集气瓶动画专用图片
        '集气瓶加盖': ('fanyingrongqi/jiqiping/jiqipingjiagai.png', False),
        '集气瓶带水': ('fanyingrongqi/jiqiping/jiqipingshui.png', False),
        '集气瓶带水加盖': ('fanyingrongqi/jiqiping/jiqipingshuijiagai.png', False),
        '集气瓶带水加盖_旋转': ('fanyingrongqi/jiqiping/jiqipingshuijiagai.png', False),
        '集气瓶水_旋转': ('fanyingrongqi/jiqiping/jiqipingshui.png', False),
        '集气瓶带氧气': ('fanyingrongqi/jiqiping/jiqipingdaiyangqi.png', False),
        '集气瓶带氧气_旋转': ('fanyingrongqi/jiqiping/jiqipingdaiyangqi.png', False),
        '集气瓶带氧气加盖': ('fanyingrongqi/jiqiping/jiqipingdaiyangqijiagai.png', False),
        '集气瓶带氧气加盖_旋转': ('fanyingrongqi/jiqiping/jiqipingdaiyangqijiagai.png', False),
        '玻璃片_旋转': ('fuzhuqicai/bolipian/bolipian.png', False),
        # 固体药品
        '高锰酸钾': ('gutiyaoping/gaomengsuanjia/gaomengsuanjia.png', True),
        '氯酸钾': ('gutiyaoping/lvsuanjia/lvsuanija.png', True),
        '铁粉': ('gutiyaoping/tiefen/tiefen.png', True),
        '氧化铜': ('gutiyaoping/yanghuatong/yanghuatong.png', True),
        # 液体药品
        '蒸馏水': ('yetiyaoping/zhengliushui/zhengliushui.png', True),
        '稀盐酸': ('yetiyaoping/xiyansuan/xiyansuan.png', True),
        # 气体药品
        '氧气': ('qitiyaoping/yangqi/yangqi.png', True),
        '二氧化碳': ('qitiyaoping/eryanghuatan/eryanghuatan.png', True),
    }

    # 物品缩放配置
    ITEM_SCALE_CONFIG = {
        '橡胶塞': 0.8,
        '试管': 1.5,
        '黑色试管': 1.5,
        '黑色试管棉花': 1.5,
        '实验1试管': 1.5,
        '药匙': 1.5,
        '药匙_黑': 1.5,
        '铁架台': 4.0,
        '实验1铁架台': 4.0,
        '实验1铁架台(2)': 4.0,
        '水槽': 2.5,
        '小木条': 2.0,
        '带火星的小木条': 2.0,
        '导管': 2.0,
    }

    # 类变量：物品栏固定宽度
    ITEM_BAR_FIXED_WIDTH = 420  # 基于初始窗口 1400 * 0.3 = 420

    # ========== 碰撞检测框偏移常量 ==========
    # 镊子检测框偏移（相对于镊子中心）
    TWEEZERS_DETECTION_OFFSET_X = -130  # 向左偏移130像素
    TWEEZERS_DETECTION_OFFSET_Y = 60    # 向下偏移60像素
    TWEEZERS_DETECTION_SIZE = 50        # 50x50像素检测框

    # 药匙检测框偏移（相对于药匙中心）
    SPOON_DETECTION_OFFSET_X = -200     # 向左偏移200像素
    SPOON_DETECTION_OFFSET_Y = -25      # 向上偏移25像素
    SPOON_DETECTION_SIZE = 50           # 50x50像素检测框

    # 黑色试管检测框偏移（相对于试管中心）
    BLACK_TUBE_DETECTION_OFFSET_Y = -200  # 向上偏移200像素
    BLACK_TUBE_DETECTION_SIZE = 50        # 50x50像素检测框

    # 高锰酸钾瓶检测框偏移（相对于瓶子中心）
    KMNO4_BOTTLE_DETECTION_OFFSET_Y = -150  # 向上偏移150像素
    KMNO4_BOTTLE_DETECTION_SIZE = 50        # 50x50像素检测框

    # 试管口检测框偏移（相对于试管中心）
    TUBE_MOUTH_DETECTION_OFFSET_Y = -190  # 向上偏移190像素
    TUBE_MOUTH_DETECTION_SIZE = 50        # 50x50像素检测框

    # 黑色试管棉花检测框偏移（相对于试管中心）
    BLACK_TUBE_COTTON_DETECTION_OFFSET_Y = -220  # 向上偏移220像素
    BLACK_TUBE_COTTON_DETECTION_SIZE = 50        # 50x50像素检测框

    # 橡胶塞检测框（以中心为基准）
    RUBBER_STOPPER_DETECTION_SIZE = 50    # 50x50像素检测框

    # 小木条火焰检测框偏移（相对于小木条中心）
    XIAOMUTIAO_FLAME_OFFSET_Y = 230       # 向下偏移230像素
    XIAOMUTIAO_FLAME_BOX_SIZE = 40        # 40x40像素检测框

    # 酒精灯火焰检测框偏移（相对于酒精灯瓶中心）
    ALCOHOL_LAMP_FLAME_OFFSET_X = -10     # 向左偏移10像素
    ALCOHOL_LAMP_FLAME_OFFSET_Y = -80     # 向上偏移80像素
    ALCOHOL_LAMP_FLAME_BOX_SIZE = 50      # 50x50像素检测框

    # 火柴棍火焰检测框大小
    MATCH_STICK_FLAME_BOX_SIZE = 50       # 50x50像素检测框

    # 水槽碰撞箱尺寸
    SHUICAO_COLLISION_WIDTH = 235         # 宽度235像素
    SHUICAO_COLLISION_HEIGHT = 140        # 高度140像素

    # 导管多矩形碰撞箱配置（相对于导管中心）
    DAOGUAN_TOP_RECT = {'width': 190, 'height': 15, 'offset_x': -5, 'offset_y': -85}
    DAOGUAN_RIGHT_RECT = {'width': 15, 'height': 155, 'offset_x': 80, 'offset_y': 0}
    DAOGUAN_BOTTOM_RECT = {'width': 60, 'height': 25, 'offset_x': 105, 'offset_y': 60}

    # 实验1铁架台(2)导管部分碰撞箱配置（整体中心相对于铁架台中心：往右60，往下62，整体缩小1倍）
    # 顶部水平段：原偏移(-5, -85)/2 + (60, 62) = (57.5, 19.5)，尺寸/2
    EXP1_TIEJIATAI2_DAOGUAN_TOP = {'width': 95, 'height': 7, 'offset_x': 57, 'offset_y': 19}
    # 右侧垂直段：原偏移(80, 0)/2 + (60, 62) = (100, 62)，尺寸/2
    EXP1_TIEJIATAI2_DAOGUAN_RIGHT = {'width': 7, 'height': 77, 'offset_x': 100, 'offset_y': 62}
    # 底部小段：原偏移(105, 60)/2 + (60, 62) = (112, 92)，尺寸/2
    EXP1_TIEJIATAI2_DAOGUAN_BOTTOM = {'width': 30, 'height': 12, 'offset_x': 112, 'offset_y': 92}

    # 铁架台双矩形碰撞箱配置（相对于铁架台中心）
    # 铁架台由底座（下方大矩形）和立柱（上方细矩形）组成
    TIEJIATAI_BASE_RECT = {'width': 110, 'height': 25, 'offset_x': 0, 'offset_y': 118}  # 底座（向上移动50像素）
    TIEJIATAI_POLE_RECT = {'width': 20, 'height': 260, 'offset_x': -30, 'offset_y': -10}   # 立柱（向右移动50像素）

    # 实验1铁架台第三个碰撞箱（中心下方20像素，大小与底座相同）
    TIEJIATAI_EXP1_THIRD_RECT = {'width': 130, 'height': 25, 'offset_x': -30, 'offset_y': 15}  # 第三个碰撞箱

    # 实验1铁架台第三个碰撞箱右侧检测框（50x50，用于与导管双向检测）
    TIEJIATAI_EXP1_THIRD_RIGHT_DETECTION = {'width': 50, 'height': 50, 'offset_x': 110, 'offset_y': 75}  # 相对于铁架台中心（往右60，往下50）

    # 导管第一个碰撞箱（顶部水平段）左侧检测框（20x20，用于与实验1铁架台双向检测）
    DAOGUAN_TOP_LEFT_DETECTION = {'width': 20, 'height': 20, 'offset_x': -190, 'offset_y': -165}  # 相对于导管中心（左移100，上移50）

    # 铁架台实验1试管专用检测框配置（相对于铁架台中心：往下40像素，往左90像素）
    TIEJIATAI_TUBE_DETECTION = {'offset_x': -140, 'offset_y': 40, 'size': 50}  # 50x50像素检测框

    # 实验1铁架台试管部分左侧检测框配置（相对于铁架台中心：往下40像素，往左340像素，50x50像素，用于与酒精灯火焰双向检测）
    TIEJIATAI_TUBE_LEFT_DETECTION = {'offset_x': -340, 'offset_y': 40, 'size': 50}  # 50x50像素检测框

    def __init__(self, screen, font_path):
        """
        初始化实验室页面
        :param screen: 屏幕表面
        :param font_path: 字体路径
        """
        self.screen = screen
        self.font_path = font_path
        self.selected_category = 0  # 当前选中的分类

        # 舞台上的物品列表
        self.stage_items = []  # 存储舞台上的物品，格式: (category_name, item_name, x, y)



        # 初始化管理器
        self.anim_manager = AnimationManager()
        self.interaction_manager = ItemInteractionManager()
        self.bubble_system = BubbleSystem()  # 泡泡系统

        # 初始化音效
        self._load_sounds()

        # 氧气收集进度条状态
        self.oxygen_collection = {
            'active': False,  # 是否正在收集
            'item_index': -1,  # 正在收集的集气瓶索引
            'progress': 0.0,  # 进度 0.0 - 1.0
            'duration': 5.0,  # 收集时间5秒
            'completed': False,  # 是否完成
            'complete_timer': 0.0,  # 完成显示计时器
            'complete_display_time': 1.0,  # 显示"收集完成"1秒
        }

        # 拖拽相关状态
        self.dragged_item = None  # 当前拖动的物品
        self.potential_drag_item = None  # 准备拖拽的物品（鼠标按下但还未移动足够距离）
        self.is_dragging = False  # 是否正在拖拽
        self.drag_start_pos = (0, 0)  # 拖拽起始位置
        self.drag_stage_item_index = -1  # 拖拽的舞台物品索引，-1表示从物品栏拖拽
        self.DRAG_THRESHOLD = 20  # 拖拽阈值（增加到20像素，避免误触发拖拽）
        self.drag_offset = (0, 0)  # 鼠标点击位置相对于物品中心的偏移量

        # 特殊物品拖拽状态
        self.potential_match_item = False
        self.potential_alcohol_lamp_item = False
        self.potential_kmno4_item = False
        self.potential_distilled_water_item = False
        self.potential_gas_jar_item = False
        self.potential_gas_jar_water_item = False
        self.dragged_match_box = False
        self.dragged_match_stick_index = -1
        self.dragged_lit_bottle = False

        # 药匙旋转状态（检测到高锰酸钾后旋转90°）
        self.spoon_rotated = False
        
        # 带火星的小木条是否曾经与集气瓶带氧气碰撞过
        self.sparks_xiaomutiao_has_collided: bool = False

        # 垃圾桶状态
        self.trash_can_open = False
        self.trash_can_radius = 40
        self.trash_can_pos = (80, 0)

        # 相机/视口系统 - 实现无限舞台
        self.camera_x = 0  # 相机X偏移
        self.camera_y = 0  # 相机Y偏移
        self.is_panning = False  # 是否在平移背景
        self.pan_start_pos = (0, 0)  # 平移起始位置
        self.pan_start_camera = (0, 0)  # 平移起始相机位置

        # 舞台缩放系统
        self.stage_scale = 1.0  # 舞台缩放比例（0.25 - 2.0）
        self.MIN_STAGE_SCALE = 0.25  # 最小缩放25%
        self.MAX_STAGE_SCALE = 2.0  # 最大缩放200%
        self.ALT_KEY_PRESSED = False  # Alt键是否按下

        # 相机控制UI
        self.show_zoom_menu = False  # 是否显示缩放菜单
        self.zoom_levels = [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]  # 可选缩放级别
        self.zoom_labels = ['25%', '50%', '75%', '100%', '125%', '150%', '175%', '200%']
        self.camera_control_height = 40  # 控制栏高度
        self.camera_control_padding = 10  # 内边距

        # 模板按钮和模板选择窗口
        self.template_button_rect = None  # 模板按钮矩形区域
        self.show_template_window = False  # 是否显示模板选择窗口
        self.template_images = {}  # 模板预览图片
        self._load_template_images()

        # 蒸馏水瓶对齐后的悬浮窗
        self.show_distilled_water_popup = False  # 是否显示悬浮窗
        self.distilled_water_popup_rect = None   # 悬浮窗矩形区域
        self.distilled_water_popup_world_pos = (0, 0)  # 悬浮窗位置（世界坐标，相对于蒸馏水瓶的偏移）
        self.distilled_water_popup_target_index = -1  # 关联的蒸馏水瓶索引
        self.distilled_water_popup_pressed = False  # 悬浮窗是否被按下（变蓝）
        self.distilled_water_popup_press_time = 0   # 按下时间戳

        # 加载物品图片
        self.item_images = {}
        self._load_item_images()

    def _world_to_screen(self, world_x: int, world_y: int) -> tuple:
        """将世界坐标转换为屏幕坐标（应用相机偏移和舞台缩放）

        Args:
            world_x, world_y: 世界坐标

        Returns:
            (screen_x, screen_y): 屏幕坐标
        """
        # 先应用相机偏移，再应用缩放
        screen_x = (world_x - self.camera_x) * self.stage_scale
        screen_y = (world_y - self.camera_y) * self.stage_scale
        return (screen_x, screen_y)

    def _screen_to_world(self, screen_x: int, screen_y: int) -> tuple:
        """将屏幕坐标转换为世界坐标（考虑相机偏移和舞台缩放）

        Args:
            screen_x, screen_y: 屏幕坐标

        Returns:
            (world_x, world_y): 世界坐标
        """
        # 先除以缩放比例，再加上相机偏移
        world_x = screen_x / self.stage_scale + self.camera_x
        world_y = screen_y / self.stage_scale + self.camera_y
        return (world_x, world_y)

    def _get_image_bounding_box(self, image: pygame.Surface) -> pygame.Rect:
        """获取图片中非透明像素的边界框"""
        mask = pygame.mask.from_surface(image)
        if mask.count() == 0:
            return image.get_rect()
        return mask.get_bounding_rects()[0]

    def _get_item_rect_at_pos(self, item_name: str, x: int, y: int, scale: float = 1.0) -> pygame.Rect:
        """获取物品在指定位置的矩形区域（基于非透明像素边缘）"""
        # 处理水槽的特殊情况 - 使用固定尺寸矩形，以中心为基准
        if item_name == '水槽':
            scaled_width = int(self.SHUICAO_COLLISION_WIDTH * scale)
            scaled_height = int(self.SHUICAO_COLLISION_HEIGHT * scale)
            return pygame.Rect(
                int(x - scaled_width // 2),
                int(y - scaled_height // 2),
                scaled_width,
                scaled_height
            )

        # 处理黑色药匙的特殊情况 - 使用传入的scale参数，与普通物品相同的处理逻辑
        if item_name == '药匙_黑' and '药匙_黑' in self.item_images:
            image = self.item_images['药匙_黑']
            # 先获取边界框，再对结果进行缩放（与普通物品相同的逻辑）
            bbox = self._get_image_bounding_box(image)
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

        if f'{item_name}_stage' in self.item_images:
            image = self.item_images[f'{item_name}_stage']
        elif item_name in self.item_images:
            image = self.item_images[item_name]
        else:
            icon_size = int(80 * scale)
            return pygame.Rect(x - icon_size // 2, y - icon_size // 2, icon_size, icon_size)

        bbox = self._get_image_bounding_box(image)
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

    def _get_daoguan_collision_rects(self, x: int, y: int, scale: float = 1.0) -> List[pygame.Rect]:
        """获取导管的多矩形碰撞箱（L形状，用3个矩形近似）"""
        # 使用类常量配置导管碰撞箱
        top_config = self.DAOGUAN_TOP_RECT
        right_config = self.DAOGUAN_RIGHT_RECT
        bottom_config = self.DAOGUAN_BOTTOM_RECT

        # 1. 顶部水平段
        top_width = int(top_config['width'] * scale)
        top_height = int(top_config['height'] * scale)
        top_offset_y = int(abs(top_config['offset_y']) * scale)
        top_offset_x = int(top_config['offset_x'] * scale)
        top_rect = pygame.Rect(
            x - top_width // 2 + top_offset_x,
            y - top_offset_y - top_height // 2,
            top_width,
            top_height
        )

        # 2. 右侧垂直段
        right_width = int(right_config['width'] * scale)
        right_height = int(right_config['height'] * scale)
        right_offset_x = int(right_config['offset_x'] * scale)
        right_offset_y = int(right_config['offset_y'] * scale)
        right_rect = pygame.Rect(
            x + right_offset_x - right_width // 2,
            y + right_offset_y - right_height // 2,
            right_width,
            right_height
        )

        # 3. 底部小段
        bottom_width = int(bottom_config['width'] * scale)
        bottom_height = int(bottom_config['height'] * scale)
        bottom_offset_x = int(bottom_config['offset_x'] * scale)
        bottom_offset_y = int(bottom_config['offset_y'] * scale)
        bottom_rect = pygame.Rect(
            x + bottom_offset_x - bottom_width // 2,
            y + bottom_offset_y - bottom_height // 2,
            bottom_width,
            bottom_height
        )

        return [top_rect, right_rect, bottom_rect]

    def _get_exp1_tiejiatai2_daoguan_rects(self, x: int, y: int, scale: float = 1.0) -> List[pygame.Rect]:
        """获取实验1铁架台(2)的导管部分碰撞箱（3个矩形组成L形）

        Args:
            x, y: 铁架台中心坐标
            scale: 缩放比例

        Returns:
            [顶部水平段矩形, 右侧垂直段矩形, 底部小段矩形]
        """
        top_config = self.EXP1_TIEJIATAI2_DAOGUAN_TOP
        right_config = self.EXP1_TIEJIATAI2_DAOGUAN_RIGHT
        bottom_config = self.EXP1_TIEJIATAI2_DAOGUAN_BOTTOM

        # 顶部水平段
        top_width = int(top_config['width'] * scale)
        top_height = int(top_config['height'] * scale)
        top_offset_x = int(top_config['offset_x'] * scale)
        top_offset_y = int(top_config['offset_y'] * scale)
        top_rect = pygame.Rect(
            x + top_offset_x - top_width // 2,
            y + top_offset_y - top_height // 2,
            top_width,
            top_height
        )

        # 右侧垂直段
        right_width = int(right_config['width'] * scale)
        right_height = int(right_config['height'] * scale)
        right_offset_x = int(right_config['offset_x'] * scale)
        right_offset_y = int(right_config['offset_y'] * scale)
        right_rect = pygame.Rect(
            x + right_offset_x - right_width // 2,
            y + right_offset_y - right_height // 2,
            right_width,
            right_height
        )

        # 底部小段
        bottom_width = int(bottom_config['width'] * scale)
        bottom_height = int(bottom_config['height'] * scale)
        bottom_offset_x = int(bottom_config['offset_x'] * scale)
        bottom_offset_y = int(bottom_config['offset_y'] * scale)
        bottom_rect = pygame.Rect(
            x + bottom_offset_x - bottom_width // 2,
            y + bottom_offset_y - bottom_height // 2,
            bottom_width,
            bottom_height
        )

        return [top_rect, right_rect, bottom_rect]

    def _get_tiejiatai_collision_rects(self, x: int, y: int, scale: float = 1.0, is_exp1: bool = False) -> List[pygame.Rect]:
        """获取铁架台的碰撞箱（底座+立柱，实验1铁架台还有第三个碰撞箱）

        Args:
            x, y: 铁架台中心坐标
            scale: 缩放比例
            is_exp1: 是否是实验1铁架台（有第三个碰撞箱）

        Returns:
            [底座矩形, 立柱矩形] 或 [底座矩形, 立柱矩形, 第三个矩形]
        """
        base_config = self.TIEJIATAI_BASE_RECT
        pole_config = self.TIEJIATAI_POLE_RECT

        # 底座矩形（下方大矩形）
        base_width = int(base_config['width'] * scale)
        base_height = int(base_config['height'] * scale)
        base_offset_x = int(base_config['offset_x'] * scale)
        base_offset_y = int(base_config['offset_y'] * scale)
        base_rect = pygame.Rect(
            x + base_offset_x - base_width // 2,
            y + base_offset_y - base_height // 2,
            base_width,
            base_height
        )

        # 立柱矩形（上方细矩形）
        pole_width = int(pole_config['width'] * scale)
        pole_height = int(pole_config['height'] * scale)
        pole_offset_x = int(pole_config['offset_x'] * scale)
        pole_offset_y = int(pole_config['offset_y'] * scale)
        pole_rect = pygame.Rect(
            x + pole_offset_x - pole_width // 2,
            y + pole_offset_y - pole_height // 2,
            pole_width,
            pole_height
        )

        rects = [base_rect, pole_rect]

        # 实验1铁架台添加第三个碰撞箱
        if is_exp1:
            third_config = self.TIEJIATAI_EXP1_THIRD_RECT
            third_width = int(third_config['width'] * scale)
            third_height = int(third_config['height'] * scale)
            third_offset_x = int(third_config['offset_x'] * scale)
            third_offset_y = int(third_config['offset_y'] * scale)
            third_rect = pygame.Rect(
                x + third_offset_x - third_width // 2,
                y + third_offset_y - third_height // 2,
                third_width,
                third_height
            )
            rects.append(third_rect)

        return rects

    def _get_tiejiatai_tube_detection_box(self, tiejiatai_x: int, tiejiatai_y: int, scale: float = 1.0) -> pygame.Rect:
        """获取铁架台上实验1试管的检测框位置

        Args:
            tiejiatai_x, tiejiatai_y: 铁架台中心坐标
            scale: 缩放比例

        Returns:
            实验1试管检测框矩形
        """
        config = self.TIEJIATAI_TUBE_DETECTION
        box_size = int(config['size'] * scale)
        offset_x = int(config['offset_x'] * scale)
        offset_y = int(config['offset_y'] * scale)

        box_x = tiejiatai_x + offset_x - box_size // 2
        box_y = tiejiatai_y + offset_y - box_size // 2

        return pygame.Rect(box_x, box_y, box_size, box_size)

    def _get_tiejiatai_tube_left_detection_box(self, tiejiatai_x: int, tiejiatai_y: int, scale: float = 1.0) -> pygame.Rect:
        """获取实验1铁架台试管部分左侧的检测框位置（用于与酒精灯火焰双向检测）

        Args:
            tiejiatai_x, tiejiatai_y: 铁架台中心坐标
            scale: 缩放比例

        Returns:
            检测框矩形
        """
        config = self.TIEJIATAI_TUBE_LEFT_DETECTION
        box_size = int(config['size'] * scale)
        offset_x = int(config['offset_x'] * scale)
        offset_y = int(config['offset_y'] * scale)

        box_x = tiejiatai_x + offset_x - box_size // 2
        box_y = tiejiatai_y + offset_y - box_size // 2

        return pygame.Rect(box_x, box_y, box_size, box_size)

    def _get_tiejiatai_exp1_third_right_detection_box(self, tiejiatai_x: int, tiejiatai_y: int, scale: float = 1.0) -> pygame.Rect:
        """获取实验1铁架台第三个碰撞箱右侧的检测框位置（用于与导管双向检测）

        Args:
            tiejiatai_x, tiejiatai_y: 铁架台中心坐标
            scale: 缩放比例

        Returns:
            检测框矩形
        """
        config = self.TIEJIATAI_EXP1_THIRD_RIGHT_DETECTION
        width = int(config['width'] * scale)
        height = int(config['height'] * scale)
        offset_x = int(config['offset_x'] * scale)
        offset_y = int(config['offset_y'] * scale)

        box_x = tiejiatai_x + offset_x - width // 2
        box_y = tiejiatai_y + offset_y - height // 2

        return pygame.Rect(box_x, box_y, width, height)

    def _get_daoguan_top_left_detection_box(self, daoguan_x: int, daoguan_y: int, scale: float = 1.0) -> pygame.Rect:
        """获取导管第一个碰撞箱（顶部水平段）左侧的检测框位置（用于与实验1铁架台双向检测）

        Args:
            daoguan_x, daoguan_y: 导管中心坐标
            scale: 缩放比例

        Returns:
            检测框矩形
        """
        config = self.DAOGUAN_TOP_LEFT_DETECTION
        width = int(config['width'] * scale)
        height = int(config['height'] * scale)
        offset_x = int(config['offset_x'] * scale)
        offset_y = int(config['offset_y'] * scale)

        box_x = daoguan_x + offset_x - width // 2
        box_y = daoguan_y + offset_y - height // 2

        return pygame.Rect(box_x, box_y, width, height)

    def _check_tiejiatai_tube_detection(self, tube_x: int, tube_y: int) -> bool:
        """检查实验1试管是否在铁架台的检测框内

        Args:
            tube_x, tube_y: 实验1试管的屏幕坐标

        Returns:
            是否在检测框内
        """
        return self._check_tiejiatai_tube_detection_with_index(tube_x, tube_y) is not None

    def _check_tiejiatai_tube_detection_with_index(self, tube_x: int, tube_y: int) -> Optional[int]:
        """检查实验1试管是否在铁架台的检测框内，返回铁架台索引

        Args:
            tube_x, tube_y: 实验1试管的屏幕坐标

        Returns:
            铁架台在stage_items中的索引，如果未检测到则返回None
        """
        # 查找舞台上的铁架台
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '铁架台':
                # 将铁架台世界坐标转换为屏幕坐标
                screen_tiejiatai_x, screen_tiejiatai_y = self._world_to_screen(x, y)
                # 获取检测框
                detection_box = self._get_tiejiatai_tube_detection_box(
                    int(screen_tiejiatai_x), int(screen_tiejiatai_y), scale=self.stage_scale
                )
                # 检查试管中心是否在检测框内
                if detection_box.collidepoint(int(tube_x), int(tube_y)):
                    return i
        return None

    def _handle_mouse_down(self, mouse_pos: tuple, current_width: int, current_height: int, preset_index: int = -1) -> None:
        """处理鼠标按下事件
        
        Args:
            mouse_pos: 鼠标位置
            current_width: 当前窗口宽度
            current_height: 当前窗口高度
            preset_index: 预设的物品索引（如果>=0，则直接使用该索引，不再进行检测）
        """
        # 处理物品分类点击
        category_rects = self._get_category_rects(current_width, current_height)
        for i, rect in enumerate(category_rects):
            if rect.collidepoint(mouse_pos):
                self.selected_category = i
                return

        # 如果提供了预设索引，直接使用
        if preset_index >= 0 and preset_index < len(self.stage_items):
            i = preset_index
            item = self.stage_items[i]
            category_name, item_name, x, y = item
            
            item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
            total_scale = item_scale * self.stage_scale
            screen_x, screen_y = self._world_to_screen(x, y)
            
            # 获取物品的矩形区域用于计算偏移
            if item_name == '导管':
                daoguan_rects = self._get_daoguan_collision_rects(int(screen_x), int(screen_y), scale=total_scale)
                item_rect = daoguan_rects[0]
            elif item_name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                is_exp1 = (item_name in ('实验1铁架台', '实验1铁架台(2)'))
                if item_name == '实验1铁架台(2)':
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=True)
                    item_rect = tiejiatai_rects[0]
                else:
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=is_exp1)
                    item_rect = tiejiatai_rects[0]
            else:
                item_rect = self._get_item_rect_at_pos(item_name, int(screen_x), int(screen_y), scale=total_scale)
            
            # 动画进行中禁止拖动
            if self.anim_manager.is_any_animation_active():
                return
            
            # 计算偏移量 - 使用物品屏幕中心位置作为基准
            offset_x = mouse_pos[0] - screen_x
            offset_y = mouse_pos[1] - screen_y
            self.drag_offset = (offset_x, offset_y)
            
            # 设置潜在拖拽物品
            self.potential_drag_item = (category_name, item_name, screen_x, screen_y)
            self.drag_start_pos = mouse_pos
            self.is_dragging = False
            self.drag_stage_item_index = i
            
            # 设置潜在点击物品
            self.potential_match_item = (item_name == '火柴')
            self.potential_alcohol_lamp_item = (item_name == '酒精灯')
            self.potential_kmno4_item = (item_name == '高锰酸钾')
            self.potential_distilled_water_item = (item_name == '蒸馏水')
            self.potential_gas_jar_item = (item_name == '集气瓶加盖')
            self.potential_gas_jar_water_item = (item_name in ('集气瓶带水加盖', '集气瓶带水加盖_旋转'))
            self.potential_gas_jar_water_rotated = (item_name == '集气瓶带水加盖_旋转')
            self.potential_gas_jar_oxygen_item = (item_name in ('集气瓶带氧气加盖', '集气瓶带氧气加盖_旋转'))
            self.potential_gas_jar_oxygen_rotated = (item_name == '集气瓶带氧气加盖_旋转')
            
            if item_name == '镊子夹棉花':
                self.interaction_manager.tweezers_has_cotton = True
            
            return

        # 检查是否点击了舞台上的物品（如果没有预设索引）
        for i in range(len(self.stage_items) - 1, -1, -1):
            item = self.stage_items[i]
            category_name, item_name, x, y = item

            item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
            # 应用舞台缩放
            total_scale = item_scale * self.stage_scale
            # 将物品坐标转换为屏幕坐标（考虑相机偏移和舞台缩放）
            screen_x, screen_y = self._world_to_screen(x, y)

            # 导管使用多矩形碰撞检测
            if item_name == '导管':
                daoguan_rects = self._get_daoguan_collision_rects(int(screen_x), int(screen_y), scale=total_scale)
                clicked = any(rect.collidepoint(mouse_pos) for rect in daoguan_rects)
                if not clicked:
                    continue
                # 使用第一个矩形的中心作为物品中心计算偏移
                item_rect = daoguan_rects[0]
            # 铁架台、实验1铁架台和实验1铁架台(2)使用双矩形碰撞检测
            elif item_name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                is_exp1 = (item_name in ('实验1铁架台', '实验1铁架台(2)'))
                # 实验1铁架台(2)使用组合碰撞箱（铁架台部分 + 导管部分）
                if item_name == '实验1铁架台(2)':
                    # 铁架台部分
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=True)
                    # 导管部分
                    daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(screen_x), int(screen_y), scale=total_scale)
                    # 合并所有碰撞箱
                    all_rects = tiejiatai_rects + daoguan_rects
                    clicked = any(rect.collidepoint(mouse_pos) for rect in all_rects)
                    if not clicked:
                        continue
                    # 使用底座矩形的中心作为物品中心计算偏移
                    item_rect = tiejiatai_rects[0]
                else:
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=is_exp1)
                    clicked = any(rect.collidepoint(mouse_pos) for rect in tiejiatai_rects)
                    if not clicked:
                        continue
                    # 使用底座矩形的中心作为物品中心计算偏移
                    item_rect = tiejiatai_rects[0]
            else:
                item_rect = self._get_item_rect_at_pos(item_name, int(screen_x), int(screen_y), scale=total_scale)
                if not item_rect.collidepoint(mouse_pos):
                    continue

            if True:  # 已经在上面的条件中判断了点击
                # 动画进行中禁止拖动
                if self.anim_manager.is_any_animation_active():
                    return

                # 计算鼠标点击位置相对于物品屏幕中心的偏移量
                # 这是屏幕坐标的差值，不需要考虑舞台缩放
                offset_x = mouse_pos[0] - screen_x
                offset_y = mouse_pos[1] - screen_y
                self.drag_offset = (offset_x, offset_y)

                # 准备拖拽 - 存储物品的屏幕中心位置，而不是鼠标点击位置
                self.potential_drag_item = (category_name, item_name, screen_x, screen_y)
                self.drag_start_pos = mouse_pos
                self.is_dragging = False
                self.drag_stage_item_index = i
                self.potential_match_item = (item_name == '火柴')
                self.potential_alcohol_lamp_item = (item_name == '酒精灯')
                self.potential_kmno4_item = (item_name == '高锰酸钾')
                self.potential_distilled_water_item = (item_name == '蒸馏水')
                self.potential_gas_jar_item = (item_name == '集气瓶加盖')
                self.potential_gas_jar_water_item = (item_name in ('集气瓶带水加盖', '集气瓶带水加盖_旋转'))
                self.potential_gas_jar_water_rotated = (item_name == '集气瓶带水加盖_旋转')
                self.potential_gas_jar_oxygen_item = (item_name in ('集气瓶带氧气加盖', '集气瓶带氧气加盖_旋转'))
                self.potential_gas_jar_oxygen_rotated = (item_name == '集气瓶带氧气加盖_旋转')

                # 如果点击的是夹棉花的镊子，记录状态
                if item_name == '镊子夹棉花':
                    self.interaction_manager.tweezers_has_cotton = True

                return

        # 检查是否点击了物品栏中的物品
        item_display_rect, _ = self._get_item_display_rect(current_width, current_height)
        if item_display_rect.collidepoint(mouse_pos):
            category_name = ITEM_CATEGORIES[self.selected_category]['name']
            items = [(category_name, item) for item in ITEMS[category_name]]
            clicked_item = self._get_clicked_item(mouse_pos, item_display_rect, items)

            if clicked_item:
                # 物品栏物品从中心开始拖拽，偏移量为0
                self.drag_offset = (0, 0)
                self.potential_drag_item = (clicked_item[0], clicked_item[1], mouse_pos[0], mouse_pos[1])
                self.drag_start_pos = mouse_pos
                self.is_dragging = False
                self.drag_stage_item_index = -1

    def _start_dragging(self) -> None:
        """开始拖拽"""
        # 处理夹棉花镊子的拖拽
        if self.potential_drag_item and self.potential_drag_item[1] == '镊子夹棉花':
            category_name, item_name, x, y = self.potential_drag_item
            self.dragged_item = (category_name, '镊子', x, y)
            self.interaction_manager.tweezers_has_cotton = True
        else:
            self.dragged_item = self.potential_drag_item

        self.is_dragging = True

        if self.drag_stage_item_index >= 0:
            if self.drag_stage_item_index >= len(self.stage_items):
                self.drag_stage_item_index = -1
                return

            # 处理火柴盒拖拽
            category_name, item_name, x, y = self.stage_items[self.drag_stage_item_index]
            if item_name == '火柴' and self.anim_manager.match_stick_burning:
                self.dragged_match_box = True
                self.dragged_match_stick_index = self.anim_manager.match_stick_item_index
                if self.dragged_match_stick_index > self.drag_stage_item_index:
                    self.dragged_match_stick_index -= 1

            # 处理酒精灯瓶点燃状态
            removed_index = self.drag_stage_item_index
            self.dragged_lit_bottle = self.interaction_manager.is_item_lit(removed_index)
            if self.dragged_lit_bottle:
                self.interaction_manager.lit_alcohol_lamp_bottles.remove(removed_index)

            # 处理小木条点燃状态
            category_name, item_name, x, y = self.stage_items[self.drag_stage_item_index]
            if item_name == '小木条':
                if self.interaction_manager.is_xiaomutiao_lit(removed_index):
                    # 将点燃状态从正数索引转移到-1（拖拽状态）
                    self.interaction_manager.lit_xiaomutiao[-1] = True
                    del self.interaction_manager.lit_xiaomutiao[removed_index]
                    # 转移切换图片计时器
                    if removed_index in self.interaction_manager.xiaomutiao_burning_timer:
                        timer_data = self.interaction_manager.xiaomutiao_burning_timer[removed_index]
                        self.interaction_manager.xiaomutiao_burning_timer[-1] = timer_data
                        del self.interaction_manager.xiaomutiao_burning_timer[removed_index]
                    # 转移火星状态
                    if removed_index in self.interaction_manager.xiaomutiao_showing_sparks:
                        self.interaction_manager.xiaomutiao_showing_sparks[-1] = True
                        del self.interaction_manager.xiaomutiao_showing_sparks[removed_index]
                # 如果正在计时，将计时器从正数索引转移到-1
                elif removed_index in self.interaction_manager.xiaomutiao_ignite_timer:
                    timer_data = self.interaction_manager.xiaomutiao_ignite_timer[removed_index]
                    self.interaction_manager.xiaomutiao_ignite_timer[-1] = timer_data
                    del self.interaction_manager.xiaomutiao_ignite_timer[removed_index]

            self.stage_items.pop(removed_index)
            self.interaction_manager.update_indices_after_removal(removed_index)

    def _handle_mouse_motion(self, mouse_pos: tuple, current_height: int) -> None:
        """处理鼠标移动事件"""
        # 检查是否开始拖拽
        if self.potential_drag_item and not self.is_dragging:
            distance = math.sqrt((mouse_pos[0] - self.drag_start_pos[0])**2 +
                               (mouse_pos[1] - self.drag_start_pos[1])**2)
            if distance > self.DRAG_THRESHOLD:
                self._start_dragging()

        # 更新拖动物品位置
        if self.is_dragging and self.dragged_item:
            category_name, item_name, old_screen_x, old_screen_y = self.dragged_item
            
            # 新的屏幕位置：鼠标位置减去拖拽偏移量（让点击位置跟随鼠标）
            new_x = mouse_pos[0] - self.drag_offset[0]
            new_y = mouse_pos[1] - self.drag_offset[1]
            
            # 物品屏幕中心位置
            item_center_pos = (new_x, new_y)
            
            # 转换为世界坐标
            item_world_pos = self._screen_to_world(new_x, new_y)

            # 酒精灯盖靠近酒精灯瓶时的吸附合并逻辑
            if item_name == '酒精灯盖':
                merge_pos = self.interaction_manager.check_alcohol_lamp_lid_merge(self.stage_items, item_world_pos)
                if merge_pos:
                    self.interaction_manager.execute_alcohol_lamp_merge(self.stage_items, merge_pos)
                    self._reset_drag_state()
                    return

            # 高锰酸钾盖靠近高锰酸钾瓶时的吸附合并逻辑
            if item_name == '高锰酸钾盖':
                merge_pos = self.interaction_manager.check_kmno4_lid_merge(self.stage_items, item_world_pos)
                if merge_pos:
                    self.interaction_manager.execute_kmno4_merge(self.stage_items, merge_pos)
                    self._reset_drag_state()
                    return

            # 蒸馏水盖靠近蒸馏水瓶时的吸附合并逻辑
            if item_name == '蒸馏水盖':
                merge_pos = self.interaction_manager.check_distilled_water_lid_merge(self.stage_items, item_world_pos)
                if merge_pos:
                    self.interaction_manager.execute_distilled_water_merge(self.stage_items, merge_pos)
                    self._reset_drag_state()
                    return

            # 玻璃片靠近集气瓶时的吸附合并逻辑
            if item_name == '玻璃片':
                merge_pos = self.interaction_manager.check_gas_jar_glass_merge(self.stage_items, item_world_pos)
                if merge_pos:
                    self.interaction_manager.execute_gas_jar_merge(self.stage_items, merge_pos)
                    self._reset_drag_state()
                    return
                # 玻璃片靠近集气瓶水时的吸附合并逻辑（支持旋转版本）
                merge_result = self.interaction_manager.check_gas_jar_water_glass_merge(self.stage_items, item_world_pos)
                if merge_result:
                    bottle_x, bottle_y, is_rotated = merge_result
                    self.interaction_manager.execute_gas_jar_water_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)
                    self._reset_drag_state()
                    return
                # 玻璃片靠近集气瓶带氧气时的吸附合并逻辑
                merge_result = self.interaction_manager.check_gas_jar_oxygen_glass_merge(self.stage_items, item_world_pos)
                if merge_result:
                    bottle_x, bottle_y, is_rotated = merge_result
                    self.interaction_manager.execute_gas_jar_oxygen_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)
                    self._reset_drag_state()
                    return

            # 玻璃片_旋转靠近集气瓶水_旋转时的吸附合并逻辑
            if item_name == '玻璃片_旋转':
                merge_result = self.interaction_manager.check_gas_jar_water_glass_merge(self.stage_items, item_world_pos)
                if merge_result:
                    bottle_x, bottle_y, is_rotated = merge_result
                    self.interaction_manager.execute_gas_jar_water_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)
                    self._reset_drag_state()
                    return

            # 玻璃片_旋转靠近集气瓶带氧气_旋转时的吸附合并逻辑
            if item_name == '玻璃片_旋转':
                merge_result = self.interaction_manager.check_gas_jar_oxygen_glass_merge(self.stage_items, item_world_pos)
                if merge_result:
                    bottle_x, bottle_y, is_rotated = merge_result
                    self.interaction_manager.execute_gas_jar_oxygen_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)
                    self._reset_drag_state()
                    return

            self.dragged_item = (category_name, item_name, new_x, new_y)

            # 检测火柴棍与酒精灯瓶碰撞
            if item_name == '火柴棍':
                self.interaction_manager.check_match_stick_collision(self.stage_items, -1, item_world_pos)

            # 检测小木条与火焰特效的碰撞
            if item_name == '小木条':
                self.interaction_manager.check_xiaomutiao_flame_collision(self.stage_items, -1, item_world_pos)

            # 检测药匙与高锰酸钾瓶的双向碰撞
            if item_name == '药匙':
                kmno4_index = self.interaction_manager.check_spoon_kmno4_double_collision(
                    self.stage_items, item_world_pos
                )
                if kmno4_index is not None:
                    # 检测到后，触发动画（如果动画未激活）
                    if not self.anim_manager.is_animation_active(AnimationManager.TYPE_SPOON_KMNO4):
                        bottle_x, bottle_y = self.stage_items[kmno4_index][2], self.stage_items[kmno4_index][3]
                        self.anim_manager.start_animation(
                            AnimationManager.TYPE_SPOON_KMNO4,
                            kmno4_index, bottle_x, bottle_y,
                            extra_data={
                                'spoon_start_pos': item_world_pos,
                                'bottle_pos': (bottle_x, bottle_y),
                                'bottle_index': kmno4_index
                            }
                        )

            # 检测镊子与棉花的碰撞
            if item_name == '镊子' and not self.interaction_manager.tweezers_has_cotton:
                cotton_index = self.interaction_manager.check_tweezers_cotton_collision(
                    self.stage_items, item_world_pos, self.item_images
                )
                if cotton_index is not None:
                    self._switch_to_tweezers_with_cotton(cotton_index)

            # 检测黑色药匙与试管的双向碰撞
            if item_name == '药匙_黑':
                tube_index = self.interaction_manager.check_yaochihei_shiguan_double_collision(
                    self.stage_items, item_world_pos
                )
                if tube_index is not None:
                    # 检测到后，触发动画（如果动画未激活）
                    if not self.anim_manager.is_animation_active(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN):
                        tube_x, tube_y = self.stage_items[tube_index][2], self.stage_items[tube_index][3]
                        self.anim_manager.start_animation(
                            AnimationManager.TYPE_YAOCHIHEI_SHIGUAN,
                            tube_index, tube_x, tube_y,
                            extra_data={
                                'yaochihei_start_pos': item_world_pos,
                                'tube_pos': (tube_x, tube_y),
                                'tube_index': tube_index
                            }
                        )

            # 检测镊子夹棉花与黑色试管的双向碰撞
            if item_name == '镊子' and self.interaction_manager.tweezers_has_cotton:
                black_tube_index = self.interaction_manager.check_tweezers_cotton_tube_double_collision(
                    self.stage_items, item_world_pos
                )
                if black_tube_index is not None:
                    # 双向检测成功，切换图片
                    self._switch_tweezers_cotton_to_tube(black_tube_index)

            # 检测橡胶塞与黑色试管棉花的双向碰撞（只有拖动橡胶塞时才能合并）
            if item_name == '橡胶塞':
                heiteshiguanmianhua_index = self.interaction_manager.check_xiangjiaosai_heiteshiguanmianhua_double_collision(
                    self.stage_items, item_world_pos
                )
                if heiteshiguanmianhua_index is not None:
                    # 双向检测成功，执行合并
                    self._merge_stopper_with_heiteshiguanmianhua(heiteshiguanmianhua_index)

            # 检测实验1试管是否在铁架台的检测框内
            if item_name == '实验1试管':
                tiejiatai_index = self._check_tiejiatai_tube_detection_with_index(new_x, new_y)
                if tiejiatai_index is not None:
                    # 检测到后，生成实验1铁架台
                    self._merge_tube_with_tiejiatai(tiejiatai_index)
                    self._reset_drag_state()
                    return

            # 检测实验1铁架台与导管的双向碰撞
            if item_name == '实验1铁架台':
                self._check_exp1_tiejiatai_daoguan_double_collision(new_x, new_y)

            # 检测导管与实验1铁架台的双向碰撞
            if item_name == '导管':
                self._check_daoguan_exp1_tiejiatai_double_collision(new_x, new_y)

            # 检测是否在垃圾桶上方
            self.trash_can_open = self._is_over_trash_can(mouse_pos, current_height)

    def _is_over_trash_can(self, mouse_pos: tuple, current_height: int) -> bool:
        """检查鼠标是否在垃圾桶上方"""
        trash_can_y = current_height - 80
        distance = ((mouse_pos[0] - self.trash_can_pos[0]) ** 2 +
                   (mouse_pos[1] - trash_can_y) ** 2) ** 0.5
        return distance < self.trash_can_radius

    def _place_item_on_stage(self, mouse_pos: tuple) -> None:
        """放置物品到舞台"""
        category_name, item_name, drag_screen_x, drag_screen_y = self.dragged_item
        
        # 计算放置时的屏幕位置（考虑拖拽偏移量，让点击位置对准鼠标）
        place_screen_x = mouse_pos[0] - self.drag_offset[0]
        place_screen_y = mouse_pos[1] - self.drag_offset[1]
        
        # 转换为世界坐标
        world_x, world_y = self._screen_to_world(place_screen_x, place_screen_y)
        new_item_pos = (world_x, world_y)

        # 如果药匙动画正在播放，不放置药匙（动画结束会自动放置）
        if item_name == '药匙' and self.anim_manager.is_animation_active(AnimationManager.TYPE_SPOON_KMNO4):
            return

        # 如果黑色药匙-试管动画正在播放，不放置黑色药匙（动画结束会自动放置为普通药匙）
        if item_name == '药匙_黑' and self.anim_manager.is_animation_active(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN):
            return

        # 处理镊子放置（如果夹着棉花，放置为夹棉花的镊子）
        if item_name == '镊子' and self.interaction_manager.tweezers_has_cotton:
            self.stage_items.append((category_name, '镊子夹棉花', new_item_pos[0], new_item_pos[1]))
            self.interaction_manager.tweezers_has_cotton = False
            return

        self.stage_items.append((category_name, item_name, new_item_pos[0], new_item_pos[1]))

        new_index = len(self.stage_items) - 1

        # 检查酒精灯瓶/盖合并
        if item_name in ('酒精灯瓶', '酒精灯盖'):
            self._check_merge_on_place(new_item_pos, item_name,
                                       ('酒精灯瓶', '酒精灯盖'),
                                       '辅助器材', '酒精灯')

        # 检查高锰酸钾瓶/盖合并
        if item_name in ('高锰酸钾瓶', '高锰酸钾盖'):
            self._check_merge_on_place(new_item_pos, item_name,
                                       ('高锰酸钾瓶', '高锰酸钾盖'),
                                       '固体药品', '高锰酸钾')

        # 检查玻璃片与集气瓶合并
        if item_name == '玻璃片':
            merge_pos = self.interaction_manager.check_gas_jar_glass_merge(self.stage_items, new_item_pos)
            if merge_pos:
                self.interaction_manager.execute_gas_jar_merge(self.stage_items, merge_pos)
            else:
                # 检查玻璃片与集气瓶水合并（支持旋转版本）
                merge_result = self.interaction_manager.check_gas_jar_water_glass_merge(self.stage_items, new_item_pos)
                if merge_result:
                    bottle_x, bottle_y, is_rotated = merge_result
                    self.interaction_manager.execute_gas_jar_water_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)
                else:
                    # 检查玻璃片与集气瓶带氧气合并（支持旋转版本）
                    merge_result = self.interaction_manager.check_gas_jar_oxygen_glass_merge(self.stage_items, new_item_pos)
                    if merge_result:
                        bottle_x, bottle_y, is_rotated = merge_result
                        self.interaction_manager.execute_gas_jar_oxygen_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)

        # 检查玻璃片_旋转与集气瓶水_旋转合并
        if item_name == '玻璃片_旋转':
            merge_result = self.interaction_manager.check_gas_jar_water_glass_merge(self.stage_items, new_item_pos)
            if merge_result:
                bottle_x, bottle_y, is_rotated = merge_result
                self.interaction_manager.execute_gas_jar_water_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)

        # 检查玻璃片_旋转与集气瓶带氧气_旋转合并
        if item_name == '玻璃片_旋转':
            merge_result = self.interaction_manager.check_gas_jar_oxygen_glass_merge(self.stage_items, new_item_pos)
            if merge_result:
                bottle_x, bottle_y, is_rotated = merge_result
                self.interaction_manager.execute_gas_jar_oxygen_merge(self.stage_items, (bottle_x, bottle_y), is_rotated)

        # 检查集气瓶与蒸馏水瓶碰撞，对齐蒸馏水瓶
        if item_name == '集气瓶':
            self._align_distilled_water_to_gas_jar(new_item_pos)

        # 检查蒸馏水瓶与集气瓶碰撞，对齐蒸馏水瓶
        if item_name == '蒸馏水瓶':
            self._align_distilled_water_to_gas_jar_on_place(new_item_pos)

        # 检查火柴棍碰撞，并更新火柴棍索引
        if item_name == '火柴棍':
            self.interaction_manager.check_match_stick_collision(self.stage_items, new_index, new_item_pos)
            if self.anim_manager.match_stick_burning:
                self.anim_manager.match_stick_item_index = new_index

        # 检查小木条与火焰特效的碰撞
        if item_name == '小木条':
            # 如果拖拽时已经被点燃，将点燃状态从-1转移到new_index
            if self.interaction_manager.is_xiaomutiao_lit(-1):
                self.interaction_manager.lit_xiaomutiao[new_index] = True
                del self.interaction_manager.lit_xiaomutiao[-1]
                # 转移切换图片计时器
                if -1 in self.interaction_manager.xiaomutiao_burning_timer:
                    timer_data = self.interaction_manager.xiaomutiao_burning_timer[-1]
                    self.interaction_manager.xiaomutiao_burning_timer[new_index] = timer_data
                    del self.interaction_manager.xiaomutiao_burning_timer[-1]
                # 转移火星状态
                if -1 in self.interaction_manager.xiaomutiao_showing_sparks:
                    self.interaction_manager.xiaomutiao_showing_sparks[new_index] = True
                    del self.interaction_manager.xiaomutiao_showing_sparks[-1]
            # 如果拖拽时正在计时，将计时器从-1转移到new_index
            elif -1 in self.interaction_manager.xiaomutiao_ignite_timer:
                timer_data = self.interaction_manager.xiaomutiao_ignite_timer[-1]
                self.interaction_manager.xiaomutiao_ignite_timer[new_index] = timer_data
                del self.interaction_manager.xiaomutiao_ignite_timer[-1]
            else:
                self.interaction_manager.check_xiaomutiao_flame_collision(self.stage_items, new_index, new_item_pos)

        # 恢复酒精灯瓶点燃状态
        if item_name == '酒精灯瓶' and self.dragged_lit_bottle:
            self.interaction_manager.lit_alcohol_lamp_bottles.append(new_index)

        # 检查集气瓶带水加盖与水槽碰撞，旋转并对齐
        if item_name == '集气瓶带水加盖':
            self._align_gas_jar_water_covered_to_shuicao(new_item_pos, new_index)

        # 检查集气瓶带水加盖_旋转与水槽碰撞，保持旋转并对齐
        if item_name == '集气瓶带水加盖_旋转':
            self._align_rotated_gas_jar_water_covered_to_shuicao(new_item_pos, new_index)

        # 检查集气瓶水_旋转与水槽碰撞，保持旋转并对齐
        if item_name == '集气瓶水_旋转':
            self._align_rotated_gas_jar_water_to_shuicao(new_item_pos, new_index)

        # 检查玻璃片_旋转与水槽碰撞，保持旋转并对齐
        if item_name == '玻璃片_旋转':
            self._align_rotated_glass_to_shuicao(new_item_pos, new_index)

        # 检查集气瓶带氧气加盖_旋转与水槽碰撞，保持旋转并对齐
        if item_name == '集气瓶带氧气加盖_旋转':
            self._align_rotated_gas_jar_oxygen_covered_to_shuicao(new_item_pos, new_index)

        # 检查集气瓶带氧气_旋转与水槽碰撞，保持旋转并对齐
        if item_name == '集气瓶带氧气_旋转':
            self._align_rotated_gas_jar_oxygen_to_shuicao(new_item_pos, new_index)

        # 检查水槽与实验1铁架台(2)的拖动接触
        if item_name == '水槽':
            self._check_shuicao_tiejiatai2_contact(new_item_pos, new_index)

    def _check_shuicao_tiejiatai2_contact(self, shuicao_pos: tuple, shuicao_index: int) -> None:
        """检查水槽与实验1铁架台(2)的拖动接触，如果接触则将水槽放在指定位置"""
        shuicao_x, shuicao_y = shuicao_pos

        # 获取水槽和实验1铁架台(2)的缩放配置
        shuicao_scale = self.ITEM_SCALE_CONFIG.get('水槽', 2.5)
        tiejiatai_scale = self.ITEM_SCALE_CONFIG.get('实验1铁架台(2)', 4.0)

        # 获取水槽的碰撞箱（使用配置缩放）
        shuicao_rect = pygame.Rect(
            int(shuicao_x - self.SHUICAO_COLLISION_WIDTH * shuicao_scale // 2),
            int(shuicao_y - self.SHUICAO_COLLISION_HEIGHT * shuicao_scale // 2),
            int(self.SHUICAO_COLLISION_WIDTH * shuicao_scale),
            int(self.SHUICAO_COLLISION_HEIGHT * shuicao_scale)
        )

        for i, item in enumerate(self.stage_items):
            if i == shuicao_index:
                continue
            cat_name, item_name, tiejiatai_x, tiejiatai_y = item
            if item_name == '实验1铁架台(2)':
                # 获取实验1铁架台(2)的所有碰撞箱（使用配置缩放）
                tiejiatai_rects = self._get_tiejiatai_collision_rects(
                    int(tiejiatai_x), int(tiejiatai_y), scale=tiejiatai_scale, is_exp1=True
                )
                daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(
                    int(tiejiatai_x), int(tiejiatai_y), scale=tiejiatai_scale
                )
                all_rects = tiejiatai_rects + daoguan_rects

                # 检查水槽是否与实验1铁架台(2)的任何碰撞箱接触
                for rect in all_rects:
                    if shuicao_rect.colliderect(rect):
                        # 接触成功，将水槽移动到实验1铁架台(2)的右侧520像素，下330像素
                        new_x = tiejiatai_x + 520
                        new_y = tiejiatai_y + 330
                        self.stage_items[shuicao_index] = ('辅助器材', '水槽', new_x, new_y)
                        return

    def _align_gas_jar_water_covered_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查集气瓶带水加盖与水槽碰撞，旋转180°并对齐中心（往上偏移100像素）"""
        item_x, item_y = item_pos

        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取集气瓶带水加盖的碰撞箱
                item_rect = self._get_item_rect_at_pos('集气瓶带水加盖', item_x, item_y)

                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 碰撞检测成功，将集气瓶带水加盖移动到水槽中心往上100像素并旋转180°
                    new_y = shuicao_y - 100
                    self.stage_items[item_index] = ('反应容器', '集气瓶带水加盖_旋转', shuicao_x, new_y)
                    return

    def _align_rotated_gas_jar_water_covered_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查集气瓶带水加盖_旋转与水槽碰撞，保持旋转；如果未碰撞则恢复为正常状态"""
        item_x, item_y = item_pos
        
        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取集气瓶带水加盖_旋转的碰撞箱（使用相同的图片，碰撞箱相同）
                item_rect = self._get_item_rect_at_pos('集气瓶带水加盖', item_x, item_y)
                
                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 已经在水槽中，保持当前位置（不强制对齐中心）
                    self.stage_items[item_index] = ('反应容器', '集气瓶带水加盖_旋转', item_x, item_y)
                    return
        
        # 未与水槽碰撞，恢复为正常状态（取消旋转）
        self.stage_items[item_index] = ('反应容器', '集气瓶带水加盖', item_x, item_y)

    def _align_rotated_gas_jar_water_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查集气瓶水_旋转与水槽碰撞，保持旋转；如果未碰撞则恢复为正常状态"""
        item_x, item_y = item_pos
        
        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取集气瓶水_旋转的碰撞箱
                item_rect = self._get_item_rect_at_pos('集气瓶水', item_x, item_y)
                
                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 已经在水槽中，保持当前位置（不强制对齐中心）
                    self.stage_items[item_index] = ('反应容器', '集气瓶水_旋转', item_x, item_y)
                    return
        
        # 未与水槽碰撞，恢复为正常状态（取消旋转）
        self.stage_items[item_index] = ('反应容器', '集气瓶水', item_x, item_y)

    def _align_rotated_glass_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查玻璃片_旋转与水槽碰撞，保持旋转；如果未碰撞则恢复为正常状态"""
        item_x, item_y = item_pos
        
        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取玻璃片_旋转的碰撞箱
                item_rect = self._get_item_rect_at_pos('玻璃片', item_x, item_y)
                
                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 已经在水槽中，保持当前位置（不强制对齐中心）
                    self.stage_items[item_index] = ('辅助器材', '玻璃片_旋转', item_x, item_y)
                    return
        
        # 未与水槽碰撞，恢复为正常状态（取消旋转）
        self.stage_items[item_index] = ('辅助器材', '玻璃片', item_x, item_y)

    def _align_rotated_gas_jar_oxygen_covered_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查集气瓶带氧气加盖_旋转与水槽碰撞，保持旋转；如果未碰撞则恢复为正常状态"""
        item_x, item_y = item_pos
        
        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取集气瓶带氧气加盖_旋转的碰撞箱（使用相同的图片，碰撞箱相同）
                item_rect = self._get_item_rect_at_pos('集气瓶带氧气加盖', item_x, item_y)
                
                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 已经在水槽中，保持当前位置（不强制对齐中心）
                    self.stage_items[item_index] = ('反应容器', '集气瓶带氧气加盖_旋转', item_x, item_y)
                    return
        
        # 未与水槽碰撞，恢复为正常状态（取消旋转）
        self.stage_items[item_index] = ('反应容器', '集气瓶带氧气加盖', item_x, item_y)

    def _align_rotated_gas_jar_oxygen_to_shuicao(self, item_pos: tuple, item_index: int) -> None:
        """检查集气瓶带氧气_旋转与水槽碰撞，保持旋转；如果未碰撞则恢复为正常状态"""
        item_x, item_y = item_pos
        
        for i, item in enumerate(self.stage_items):
            if i == item_index:
                continue
            cat_name, item_name, shuicao_x, shuicao_y = item
            if item_name == '水槽':
                # 获取水槽的碰撞箱
                shuicao_rect = self._get_shuicao_rect_at_pos(shuicao_x, shuicao_y)
                # 获取集气瓶带氧气_旋转的碰撞箱
                item_rect = self._get_item_rect_at_pos('集气瓶带氧气', item_x, item_y)
                
                # 检查碰撞
                if item_rect.colliderect(shuicao_rect):
                    # 已经在水槽中，保持当前位置（不强制对齐中心）
                    self.stage_items[item_index] = ('反应容器', '集气瓶带氧气_旋转', item_x, item_y)
                    return
        
        # 未与水槽碰撞，恢复为正常状态（取消旋转）
        self.stage_items[item_index] = ('反应容器', '集气瓶带氧气', item_x, item_y)

    def _get_shuicao_rect_at_pos(self, x: int, y: int) -> pygame.Rect:
        """获取水槽在指定位置的矩形区域"""
        scale = self.ITEM_SCALE_CONFIG.get('水槽', 1.0)
        scaled_width = int(self.SHUICAO_COLLISION_WIDTH * scale)
        scaled_height = int(self.SHUICAO_COLLISION_HEIGHT * scale)
        return pygame.Rect(
            int(x - scaled_width // 2),
            int(y - scaled_height // 2),
            scaled_width,
            scaled_height
        )

    def _check_merge_on_place(self, new_pos: tuple, new_item_name: str,
                              item_names: tuple, category: str, result_name: str) -> None:
        """检查放置时的合并"""
        other_item_name = item_names[1] if new_item_name == item_names[0] else item_names[0]
        other_item_pos = None

        for item in self.stage_items[:-1]:  # 排除刚添加的物品
            if item[1] == other_item_name:
                other_item_pos = (item[2], item[3])
                break

        if other_item_pos:
            distance = ((new_pos[0] - other_item_pos[0]) ** 2 + (new_pos[1] - other_item_pos[1]) ** 2) ** 0.5
            if distance <= self.interaction_manager.MERGE_DISTANCE_THRESHOLD:
                # 执行合并
                self.interaction_manager.execute_merge(self.stage_items, other_item_pos,
                                                       item_names, category, result_name)

    def _align_distilled_water_to_gas_jar(self, gas_jar_pos: Tuple[int, int]) -> None:
        """当集气瓶放置时，检查是否与蒸馏水瓶碰撞，如果是则对齐蒸馏水瓶"""
        gas_jar_x, gas_jar_y = gas_jar_pos

        # 获取集气瓶的碰撞箱
        gas_jar_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
        gas_jar_total_scale = gas_jar_scale * self.stage_scale
        gas_jar_rect = self._get_item_rect_at_pos('集气瓶', int(gas_jar_x), int(gas_jar_y), scale=gas_jar_total_scale)

        # 查找舞台上的蒸馏水瓶
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '蒸馏水瓶':
                # 获取蒸馏水瓶的碰撞箱
                water_scale = self.ITEM_SCALE_CONFIG.get('蒸馏水瓶', 1.0)
                water_total_scale = water_scale * self.stage_scale
                water_rect = self._get_item_rect_at_pos('蒸馏水瓶', int(x), int(y), scale=water_total_scale)

                # 检查碰撞
                if gas_jar_rect.colliderect(water_rect):
                    # 对齐蒸馏水瓶：x轴在集气瓶右侧70像素，y轴向上15像素
                    new_x = gas_jar_x + 70
                    new_y = gas_jar_y - 15
                    self.stage_items[i] = (category_name, item_name, new_x, new_y)
                    # 显示悬浮窗在蒸馏水瓶右侧
                    self._show_distilled_water_popup(new_x, new_y, i)
                    return

    def _align_distilled_water_to_gas_jar_on_place(self, water_pos: Tuple[int, int]) -> None:
        """当蒸馏水瓶放置时，检查是否与集气瓶碰撞，如果是则对齐蒸馏水瓶"""
        water_x, water_y = water_pos

        # 获取蒸馏水瓶的碰撞箱
        water_scale = self.ITEM_SCALE_CONFIG.get('蒸馏水瓶', 1.0)
        water_total_scale = water_scale * self.stage_scale
        water_rect = self._get_item_rect_at_pos('蒸馏水瓶', int(water_x), int(water_y), scale=water_total_scale)

        # 查找舞台上的集气瓶
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '集气瓶':
                # 获取集气瓶的碰撞箱
                gas_jar_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                gas_jar_total_scale = gas_jar_scale * self.stage_scale
                gas_jar_rect = self._get_item_rect_at_pos('集气瓶', int(x), int(y), scale=gas_jar_total_scale)

                # 检查碰撞
                if water_rect.colliderect(gas_jar_rect):
                    # 对齐蒸馏水瓶：x轴在集气瓶右侧70像素，y轴向上15像素
                    new_x = x + 70
                    new_y = y - 15
                    # 更新蒸馏水瓶的位置（最后添加的物品）
                    last_index = len(self.stage_items) - 1
                    cat, name, _, _ = self.stage_items[last_index]
                    self.stage_items[last_index] = (cat, name, new_x, new_y)
                    # 显示悬浮窗在蒸馏水瓶右侧
                    self._show_distilled_water_popup(new_x, new_y, last_index)
                    return

    def _show_distilled_water_popup(self, water_x: int, water_y: int, water_index: int) -> None:
        """显示蒸馏水瓶对齐后的悬浮窗"""
        # 保存世界坐标和关联的蒸馏水瓶索引
        # 悬浮窗显示在蒸馏水瓶右侧50像素处（世界坐标）
        popup_world_x = water_x + 50 / self.stage_scale  # 转换为世界坐标偏移
        popup_world_y = water_y
        self.distilled_water_popup_world_pos = (popup_world_x, popup_world_y)
        self.distilled_water_popup_target_index = water_index
        self.show_distilled_water_popup = True

    def _draw_distilled_water_popup(self) -> None:
        """绘制蒸馏水瓶对齐后的悬浮窗"""
        if not self.show_distilled_water_popup:
            return

        # 检查关联的蒸馏水瓶是否还存在
        if self.distilled_water_popup_target_index < 0 or self.distilled_water_popup_target_index >= len(self.stage_items):
            self.show_distilled_water_popup = False
            return

        # 获取关联的蒸馏水瓶位置
        _, item_name, water_x, water_y = self.stage_items[self.distilled_water_popup_target_index]
        if item_name != '蒸馏水瓶':
            # 蒸馏水瓶已被移除或改变，隐藏悬浮窗
            self.show_distilled_water_popup = False
            return

        # 计算悬浮窗的屏幕位置（基于蒸馏水瓶当前位置）
        popup_world_x = water_x + 50 / self.stage_scale
        popup_world_y = water_y
        popup_x, popup_y = self._world_to_screen(popup_world_x, popup_world_y)
        popup_x, popup_y = int(popup_x), int(popup_y)

        popup_radius = 32  # 圆形悬浮窗半径

        # 检查是否需要恢复白色（按下超过0.2秒）
        if self.distilled_water_popup_pressed:
            elapsed_time = (pygame.time.get_ticks() - self.distilled_water_popup_press_time) / 1000.0
            if elapsed_time >= 0.2:  # 0.2秒后恢复白色
                self.distilled_water_popup_pressed = False

        # 根据按下状态选择背景色
        if self.distilled_water_popup_pressed:
            bg_color = (100, 150, 255)  # 蓝色背景（被按下）
            arrow_color = (100, 150, 255)  # 箭头也是蓝色
        else:
            bg_color = (255, 255, 255)  # 白色背景（未按下）
            arrow_color = (255, 255, 255)  # 箭头也是白色

        # 绘制左侧小尖角（指向蒸馏水瓶，像对话框的尾巴）
        arrow_points = [
            (popup_x - popup_radius - 6, popup_y),        # 箭头顶点（最左）
            (popup_x - popup_radius + 3, popup_y - 6),     # 箭头上边
            (popup_x - popup_radius + 3, popup_y + 6),     # 箭头下边
        ]
        pygame.draw.polygon(self.screen, arrow_color, arrow_points)

        # 绘制圆形背景
        pygame.draw.circle(self.screen, bg_color, (popup_x, popup_y), popup_radius)

        # 绘制菱形烧杯图标（45度旋转的正方形）
        icon_color = (60, 60, 60)  # 深灰色图标
        icon_size = 18  # 菱形半边长
        
        # 菱形外框（45度旋转的正方形）
        diamond_points = [
            (popup_x, popup_y - icon_size),      # 上顶点
            (popup_x + icon_size, popup_y),      # 右顶点
            (popup_x, popup_y + icon_size),      # 下顶点
            (popup_x - icon_size, popup_y),      # 左顶点
        ]
        # 绘制菱形外框（粗线条）
        pygame.draw.polygon(self.screen, icon_color, diamond_points, 3)
        
        # 绘制菱形内部的两条线（形成烧杯形状）
        # 左下到右上的斜线（底部）
        pygame.draw.line(self.screen, icon_color,
                        (popup_x - icon_size + 4, popup_y + 4),
                        (popup_x + icon_size - 4, popup_y - 4), 3)
        
        # 绘制液体（填充下半部分，黑色填充）
        liquid_color = (40, 40, 40)  # 黑色液体
        # 液体是一个三角形区域
        liquid_points = [
            (popup_x - icon_size + 6, popup_y + 2),      # 左下
            (popup_x + icon_size - 6, popup_y - 2),      # 右上（液面）
            (popup_x, popup_y + icon_size - 3),          # 底部
        ]
        pygame.draw.polygon(self.screen, liquid_color, liquid_points)

        # 保存悬浮窗的点击区域（圆形）
        self.distilled_water_popup_rect = pygame.Rect(
            popup_x - popup_radius, popup_y - popup_radius,
            popup_radius * 2, popup_radius * 2
        )

    def _handle_distilled_water_popup_click(self, mouse_pos: tuple) -> bool:
        """处理悬浮窗的点击事件"""
        if not self.show_distilled_water_popup:
            return False

        # 检查关联的蒸馏水瓶是否还存在
        if self.distilled_water_popup_target_index < 0 or self.distilled_water_popup_target_index >= len(self.stage_items):
            self.show_distilled_water_popup = False
            return False

        # 获取关联的蒸馏水瓶位置
        _, item_name, water_x, water_y = self.stage_items[self.distilled_water_popup_target_index]
        if item_name != '蒸馏水瓶':
            self.show_distilled_water_popup = False
            return False

        # 计算悬浮窗的当前屏幕位置
        popup_world_x = water_x + 50 / self.stage_scale
        popup_world_y = water_y
        popup_x, popup_y = self._world_to_screen(popup_world_x, popup_world_y)

        # 检查是否点击在圆形悬浮窗内
        distance = ((mouse_pos[0] - popup_x) ** 2 + (mouse_pos[1] - popup_y) ** 2) ** 0.5
        if distance <= 32:  # 半径32
            # 设置为按下状态，记录时间
            self.distilled_water_popup_pressed = True
            self.distilled_water_popup_press_time = pygame.time.get_ticks()
            # 启动蒸馏水瓶旋转动画
            self._start_distilled_water_rotation_animation()
            return True
        return False

    def _start_distilled_water_rotation_animation(self) -> None:
        """启动蒸馏水瓶旋转动画"""
        if self.distilled_water_popup_target_index < 0 or self.distilled_water_popup_target_index >= len(self.stage_items):
            return

        _, item_name, water_x, water_y = self.stage_items[self.distilled_water_popup_target_index]
        if item_name != '蒸馏水瓶':
            return

        # 计算旋转中心（与开发者模式显示的一致）
        rotation_center_x = water_x - 28
        rotation_center_y = water_y - 105

        # 启动动画
        self.anim_manager.start_animation(
            AnimationManager.TYPE_DISTILLED_WATER_ROTATE,
            self.distilled_water_popup_target_index,
            water_x, water_y,
            extra_data={
                'water_pos': (water_x, water_y),
                'rotation_center': (rotation_center_x, rotation_center_y),
                'water_index': self.distilled_water_popup_target_index
            }
        )

    def _check_exp1_tiejiatai_daoguan_double_collision(self, tiejiatai_x: int, tiejiatai_y: int) -> None:
        """检测实验1铁架台第三个碰撞箱右侧与导管第一个碰撞箱左侧的双向碰撞"""
        # 获取实验1铁架台的检测框
        tiejiatai_box = self._get_tiejiatai_exp1_third_right_detection_box(
            int(tiejiatai_x), int(tiejiatai_y), scale=self.stage_scale
        )

        # 查找舞台上的导管
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '导管':
                # 将导管世界坐标转换为屏幕坐标
                screen_daoguan_x, screen_daoguan_y = self._world_to_screen(x, y)
                # 获取导管的检测框
                daoguan_box = self._get_daoguan_top_left_detection_box(
                    int(screen_daoguan_x), int(screen_daoguan_y), scale=self.stage_scale
                )
                # 双向检测
                if tiejiatai_box.colliderect(daoguan_box):
                    # 生成实验1铁架台(2)
                    self._merge_exp1_tiejiatai_with_daoguan(i)
                    return

    def _check_daoguan_exp1_tiejiatai_double_collision(self, daoguan_x: int, daoguan_y: int) -> None:
        """检测导管第一个碰撞箱左侧与实验1铁架台第三个碰撞箱右侧的双向碰撞"""
        # 获取导管的检测框
        daoguan_box = self._get_daoguan_top_left_detection_box(
            int(daoguan_x), int(daoguan_y), scale=self.stage_scale
        )

        # 查找舞台上的实验1铁架台
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '实验1铁架台':
                # 将铁架台世界坐标转换为屏幕坐标
                screen_tiejiatai_x, screen_tiejiatai_y = self._world_to_screen(x, y)
                # 获取实验1铁架台的检测框
                tiejiatai_box = self._get_tiejiatai_exp1_third_right_detection_box(
                    int(screen_tiejiatai_x), int(screen_tiejiatai_y), scale=self.stage_scale
                )
                # 双向检测
                if daoguan_box.colliderect(tiejiatai_box):
                    # 生成实验1铁架台(2)
                    self._merge_exp1_tiejiatai_with_daoguan(i)
                    return

    def _switch_tweezers_cotton_to_tube(self, black_tube_index: int) -> None:
        """双向检测成功后，将镊子夹棉花切换为镊子，黑色试管切换为黑色试管棉花"""
        if black_tube_index < len(self.stage_items):
            # 获取黑色试管的位置
            _, _, tube_x, tube_y = self.stage_items[black_tube_index]
            # 将黑色试管替换为黑色试管棉花
            self.stage_items[black_tube_index] = ('反应容器', '黑色试管棉花', tube_x, tube_y)

            # 将镊子夹棉花切换回普通镊子（在拖动状态下）
            if self.dragged_item and self.dragged_item[1] == '镊子':
                # 保持当前位置，只切换图片显示
                self.interaction_manager.tweezers_has_cotton = False

    def _merge_stopper_with_heiteshiguanmianhua(self, heiteshiguanmianhua_index: int) -> None:
        """双向检测成功后，将橡胶塞与黑色试管棉花合并为实验1试管（拖动橡胶塞时）"""
        if heiteshiguanmianhua_index < len(self.stage_items):
            # 获取黑色试管棉花的位置
            _, _, tube_x, tube_y = self.stage_items[heiteshiguanmianhua_index]

            # 移除黑色试管棉花
            self.stage_items.pop(heiteshiguanmianhua_index)
            # 更新索引
            if heiteshiguanmianhua_index < self.drag_stage_item_index:
                self.drag_stage_item_index -= 1
            self.interaction_manager.update_indices_after_removal(heiteshiguanmianhua_index)

            # 在原黑色试管棉花位置创建实验1试管
            self.stage_items.append(('反应容器', '实验1试管', tube_x, tube_y))

            # 重置拖拽状态（橡胶塞被"使用"掉了）
            self._reset_drag_state()

    def _merge_tube_with_tiejiatai(self, tiejiatai_index: int) -> None:
        """实验1试管与铁架台合并为实验1铁架台"""
        if tiejiatai_index < len(self.stage_items):
            # 获取铁架台的位置
            _, _, tiejiatai_x, tiejiatai_y = self.stage_items[tiejiatai_index]

            # 移除铁架台
            self.stage_items.pop(tiejiatai_index)
            # 更新索引
            if tiejiatai_index < self.drag_stage_item_index:
                self.drag_stage_item_index -= 1
            self.interaction_manager.update_indices_after_removal(tiejiatai_index)

            # 在铁架台位置创建实验1铁架台
            self.stage_items.append(('辅助器材', '实验1铁架台', tiejiatai_x, tiejiatai_y))

    def _merge_exp1_tiejiatai_with_daoguan(self, tiejiatai_index: int) -> None:
        """实验1铁架台与导管合并为实验1铁架台(2)"""
        if tiejiatai_index < len(self.stage_items):
            # 获取实验1铁架台的位置
            _, _, tiejiatai_x, tiejiatai_y = self.stage_items[tiejiatai_index]

            # 移除实验1铁架台
            self.stage_items.pop(tiejiatai_index)
            # 更新索引
            if tiejiatai_index < self.drag_stage_item_index:
                self.drag_stage_item_index -= 1
            self.interaction_manager.update_indices_after_removal(tiejiatai_index)

            # 在实验1铁架台位置创建实验1铁架台(2)
            self.stage_items.append(('辅助器材', '实验1铁架台(2)', tiejiatai_x, tiejiatai_y))

            # 重置拖拽状态
            self._reset_drag_state()

    def _reset_drag_state(self) -> None:
        """重置拖拽状态"""
        self.dragged_item = None
        self.is_dragging = False
        self.trash_can_open = False
        self.dragged_match_box = False
        self.dragged_match_stick_index = -1
        self.dragged_lit_bottle = False
        self.drag_offset = (0, 0)  # 重置拖拽偏移量
        self.potential_drag_item = None
        self.drag_stage_item_index = -1
        self.potential_match_item = False
        self.potential_alcohol_lamp_item = False
        self.potential_kmno4_item = False
        self.potential_gas_jar_item = False
        self.potential_gas_jar_water_item = False
        self.potential_gas_jar_oxygen_item = False

    def _find_stage_item_at_pos(self, item_name: str, mouse_pos: tuple) -> int:
        """查找舞台上指定位置的物品索引"""
        for i, item in enumerate(self.stage_items):
            cat_name, name, x, y = item
            if name == item_name:
                # 将世界坐标转换为屏幕坐标（考虑相机偏移）
                screen_x = x - self.camera_x
                screen_y = y - self.camera_y

                # 导管使用多矩形碰撞检测
                if name == '导管':
                    item_scale = self.ITEM_SCALE_CONFIG.get(name, 1.0)
                    total_scale = item_scale * self.stage_scale
                    daoguan_rects = self._get_daoguan_collision_rects(int(screen_x), int(screen_y), scale=total_scale)
                    if any(rect.collidepoint(mouse_pos) for rect in daoguan_rects):
                        return i
                # 铁架台、实验1铁架台和实验1铁架台(2)使用双矩形碰撞检测
                elif name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                    item_scale = self.ITEM_SCALE_CONFIG.get(name, 1.0)
                    total_scale = item_scale * self.stage_scale
                    # 实验1铁架台(2)使用组合碰撞箱
                    if name == '实验1铁架台(2)':
                        tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=True)
                        daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(screen_x), int(screen_y), scale=total_scale)
                        all_rects = tiejiatai_rects + daoguan_rects
                        if any(rect.collidepoint(mouse_pos) for rect in all_rects):
                            return i
                    else:
                        is_exp1 = (name in ('实验1铁架台', '实验1铁架台(2)'))
                        tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=is_exp1)
                        if any(rect.collidepoint(mouse_pos) for rect in tiejiatai_rects):
                            return i
                else:
                    item_rect = self._get_item_rect_at_pos(item_name, screen_x, screen_y)
                    if item_rect.collidepoint(mouse_pos):
                        return i
        return -1

    def _handle_mouse_up(self, mouse_pos: tuple, current_height: int) -> None:
        """处理鼠标释放事件"""
        if self.is_dragging and self.dragged_item:
            if not self._is_over_trash_can(mouse_pos, current_height):
                self._place_item_on_stage(mouse_pos)
            self._reset_drag_state()

        elif not self.is_dragging and self.potential_drag_item:
            # 处理单击事件（火柴或酒精灯动画）
            # 使用点击时记录的索引，避免重新查找时鼠标位置偏移导致找不到
            idx = self.drag_stage_item_index

            if self.potential_match_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                self.anim_manager.start_animation(AnimationManager.TYPE_MATCH, idx, x, y)
                self.stage_items[idx] = ('辅助器材', '火柴_动画中', x, y)

            elif self.potential_alcohol_lamp_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                self.anim_manager.start_animation(AnimationManager.TYPE_ALCOHOL_LAMP, idx, x, y)
                self.stage_items[idx] = ('辅助器材', '酒精灯_动画中', x, y)

            elif self.potential_kmno4_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                self.anim_manager.start_animation(AnimationManager.TYPE_KMNO4, idx, x, y)
                self.stage_items[idx] = ('固体药品', '高锰酸钾_动画中', x, y)

            elif self.potential_distilled_water_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                self.anim_manager.start_animation(AnimationManager.TYPE_DISTILLED_WATER, idx, x, y)
                self.stage_items[idx] = ('液体药品', '蒸馏水_动画中', x, y)

            elif self.potential_gas_jar_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                self.anim_manager.start_animation(AnimationManager.TYPE_GAS_JAR, idx, x, y)
                self.stage_items[idx] = ('反应容器', '集气瓶加盖_动画中', x, y)

            elif self.potential_gas_jar_water_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                # 根据是否是旋转版本选择动画类型
                if hasattr(self, 'potential_gas_jar_water_rotated') and self.potential_gas_jar_water_rotated:
                    self.anim_manager.start_animation(AnimationManager.TYPE_GAS_JAR_WATER_ROTATED, idx, x, y)
                else:
                    self.anim_manager.start_animation(AnimationManager.TYPE_GAS_JAR_WATER, idx, x, y)
                self.stage_items[idx] = ('反应容器', '集气瓶带水加盖_动画中', x, y)

            elif self.potential_gas_jar_oxygen_item and idx >= 0:
                _, _, x, y = self.stage_items[idx]
                # 根据是否是旋转版本选择动画类型
                if hasattr(self, 'potential_gas_jar_oxygen_rotated') and self.potential_gas_jar_oxygen_rotated:
                    self.anim_manager.start_animation(AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED, idx, x, y)
                else:
                    self.anim_manager.start_animation(AnimationManager.TYPE_GAS_JAR_OXYGEN, idx, x, y)
                self.stage_items[idx] = ('反应容器', '集气瓶带氧气加盖_动画中', x, y)

            else:
                # 检查是否点击了夹棉花的镊子
                idx = self._find_stage_item_at_pos('镊子夹棉花', mouse_pos)
                if idx >= 0:
                    _, _, x, y = self.stage_items[idx]
                    self._switch_to_tweezers_without_cotton(idx, x, y)

            self._reset_drag_state()

    def _switch_to_tweezers_with_cotton(self, cotton_index: int) -> None:
        """切换到夹棉花的镊子图片并删除棉花"""
        if cotton_index < len(self.stage_items):
            _, _, cotton_x, cotton_y = self.stage_items[cotton_index]
            self.stage_items.pop(cotton_index)
            self.interaction_manager.update_indices_after_removal(cotton_index)
            self.interaction_manager.tweezers_has_cotton = True
            self.interaction_manager.tweezers_cotton_offset = (cotton_x, cotton_y)

    def _switch_to_tweezers_without_cotton(self, tweezers_index: int, tweezers_x: int, tweezers_y: int) -> None:
        """切换回普通镊子并在旁边生成棉花"""
        if tweezers_index < len(self.stage_items):
            self.stage_items.pop(tweezers_index)
            self.interaction_manager.update_indices_after_removal(tweezers_index)
            self.stage_items.append(('辅助器材', '镊子', tweezers_x + 30, tweezers_y))
            self.stage_items.append(('辅助器材', '棉花', tweezers_x - 50, tweezers_y + 20))
            self.interaction_manager.tweezers_has_cotton = False
            self.interaction_manager.tweezers_cotton_offset = (0, 0)

    def handle_events(self, event, current_width, current_height):
        """处理实验室页面事件"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()

            # 首先检查是否点击了蒸馏水瓶对齐后的悬浮窗
            if self._handle_distilled_water_popup_click(mouse_pos):
                return False

            # 检查是否点击了模板选择窗口
            if self.show_template_window:
                if self._handle_template_click(mouse_pos):
                    return False

            # 检查是否点击了模板按钮
            if hasattr(self, 'template_button_rect') and self.template_button_rect.collidepoint(mouse_pos):
                self.show_template_window = True
                return False

            # 首先检查是否点击了相机控制UI
            if self._handle_camera_control_click(mouse_pos):
                return False

            # 检查是否点击在物品栏区域（使用固定宽度）
            item_bar_width = self.ITEM_BAR_FIXED_WIDTH
            item_bar_x = current_width - item_bar_width

            # 如果点击在物品栏区域，不启动背景平移
            if mouse_pos[0] >= item_bar_x:
                self._handle_mouse_down(mouse_pos, current_width, current_height)
            else:
                # 检查是否点击在舞台物品上（小物品优先）
                clicked_item_info = None  # 存储点击到的物品信息 (index, area)
                
                for i in range(len(self.stage_items) - 1, -1, -1):
                    item = self.stage_items[i]
                    category_name, item_name, x, y = item
                    item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
                    # 应用舞台缩放
                    total_scale = item_scale * self.stage_scale
                    # 考虑相机偏移和舞台缩放
                    screen_x, screen_y = self._world_to_screen(x, y)

                    # 导管使用多矩形碰撞检测
                    if item_name == '导管':
                        daoguan_rects = self._get_daoguan_collision_rects(int(screen_x), int(screen_y), scale=total_scale)
                        if any(rect.collidepoint(mouse_pos) for rect in daoguan_rects):
                            # 计算导管的总面积（使用未缩放的碰撞箱）
                            base_daoguan_rects = self._get_daoguan_collision_rects(int(x), int(y), scale=item_scale)
                            total_area = sum(rect.width * rect.height for rect in base_daoguan_rects)
                            if clicked_item_info is None or total_area < clicked_item_info[1]:
                                clicked_item_info = (i, total_area)
                    # 铁架台、实验1铁架台和实验1铁架台(2)使用双矩形碰撞检测
                    elif item_name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                        # 实验1铁架台(2)使用组合碰撞箱
                        if item_name == '实验1铁架台(2)':
                            tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=True)
                            daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(screen_x), int(screen_y), scale=total_scale)
                            all_rects = tiejiatai_rects + daoguan_rects
                            if any(rect.collidepoint(mouse_pos) for rect in all_rects):
                                # 计算总面积（使用未缩放的碰撞箱）
                                base_tiejiatai_rects = self._get_tiejiatai_collision_rects(int(x), int(y), scale=item_scale, is_exp1=True)
                                base_daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(x), int(y), scale=item_scale)
                                base_all_rects = base_tiejiatai_rects + base_daoguan_rects
                                total_area = sum(rect.width * rect.height for rect in base_all_rects)
                                if clicked_item_info is None or total_area < clicked_item_info[1]:
                                    clicked_item_info = (i, total_area)
                        else:
                            is_exp1 = (item_name in ('实验1铁架台', '实验1铁架台(2)'))
                            tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=is_exp1)
                            if any(rect.collidepoint(mouse_pos) for rect in tiejiatai_rects):
                                # 计算总面积（使用未缩放的碰撞箱）
                                base_tiejiatai_rects = self._get_tiejiatai_collision_rects(int(x), int(y), scale=item_scale, is_exp1=is_exp1)
                                total_area = sum(rect.width * rect.height for rect in base_tiejiatai_rects)
                                if clicked_item_info is None or total_area < clicked_item_info[1]:
                                    clicked_item_info = (i, total_area)
                    else:
                        item_rect = self._get_item_rect_at_pos(item_name, int(screen_x), int(screen_y), scale=total_scale)
                        if item_rect.collidepoint(mouse_pos):
                            # 计算面积（使用未缩放的碰撞箱）
                            base_item_rect = self._get_item_rect_at_pos(item_name, int(x), int(y), scale=item_scale)
                            area = base_item_rect.width * base_item_rect.height
                            if clicked_item_info is None or area < clicked_item_info[1]:
                                clicked_item_info = (i, area)

                if clicked_item_info is not None:
                    # 传递找到的物品索引（小物品优先）
                    self._handle_mouse_down(mouse_pos, current_width, current_height, preset_index=clicked_item_info[0])
                else:
                    # 点击在背景上，启动平移
                    self.is_panning = True
                    self.pan_start_pos = mouse_pos
                    self.pan_start_camera = (self.camera_x, self.camera_y)
        elif event.type == pygame.MOUSEMOTION:
            if self.is_panning:
                # 处理背景平移
                mouse_pos = pygame.mouse.get_pos()
                dx = mouse_pos[0] - self.pan_start_pos[0]
                dy = mouse_pos[1] - self.pan_start_pos[1]
                self.camera_x = self.pan_start_camera[0] - dx
                self.camera_y = self.pan_start_camera[1] - dy
            else:
                self._handle_mouse_motion(pygame.mouse.get_pos(), current_height)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.is_panning:
                self.is_panning = False
            else:
                self._handle_mouse_up(pygame.mouse.get_pos(), current_height)

        # 处理Alt键按下/释放
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LALT or event.key == pygame.K_RALT:
                self.ALT_KEY_PRESSED = True
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_LALT or event.key == pygame.K_RALT:
                self.ALT_KEY_PRESSED = False

        # 处理滚轮缩放（需要Alt键按下）
        elif event.type == pygame.MOUSEWHEEL:
            if self.ALT_KEY_PRESSED:
                # 根据滚轮方向调整缩放比例
                # event.y > 0 表示向上滚动（放大），< 0 表示向下滚动（缩小）
                zoom_step = 0.1  # 每次缩放10%
                old_scale = self.stage_scale
                if event.y > 0:
                    new_scale = min(self.stage_scale + zoom_step, self.MAX_STAGE_SCALE)
                else:
                    new_scale = max(self.stage_scale - zoom_step, self.MIN_STAGE_SCALE)

                # 以鼠标位置为中心进行缩放：调整相机偏移
                if new_scale != old_scale:
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    # 计算鼠标在世界坐标系中的位置（缩放前）
                    world_x_before = mouse_x / old_scale + self.camera_x
                    world_y_before = mouse_y / old_scale + self.camera_y
                    # 更新缩放比例
                    self.stage_scale = new_scale
                    # 计算鼠标在新缩放比例下应该对应的世界坐标
                    # 保持鼠标指向的世界坐标不变，反推新的相机位置
                    self.camera_x = world_x_before - mouse_x / new_scale
                    self.camera_y = world_y_before - mouse_y / new_scale

        return False

    def draw(self, current_width, current_height, dev_mode=None):
        """绘制实验室页面

        Args:
            current_width: 当前窗口宽度
            current_height: 当前窗口高度
            dev_mode: 开发者模式开关，如果为None则使用常量DEV_MODE
        """
        # 使用传入的dev_mode或默认常量
        is_dev_mode = dev_mode if dev_mode is not None else DEV_MODE

        # 绘制深灰色背景
        self.screen.fill((50, 50, 60))

        # 计算右侧物品栏位置和宽度
        item_bar_width = self.ITEM_BAR_FIXED_WIDTH
        item_bar_x = current_width - item_bar_width

        # 更新动画
        self._update_animations()

        # 绘制舞台上的物品（考虑相机偏移）
        self._draw_stage_items()

        # 绘制动画（考虑相机偏移）
        self._draw_animations()

        # 绘制泡泡特效（在舞台物品上层）
        self.bubble_system.draw(self.screen, self.camera_x, self.camera_y, self.stage_scale)

        # 绘制氧气收集进度条
        self._draw_oxygen_collection_progress()

        # 绘制拖动物品（不考虑相机偏移，跟随鼠标）
        self._draw_dragged_item()

        # 绘制蒸馏水瓶对齐后的悬浮窗
        self._draw_distilled_water_popup()

        # 绘制垃圾桶（不考虑相机偏移，固定在屏幕位置）
        self._draw_trash_can(current_height)

        # 绘制相机控制UI（左下角）
        self._draw_camera_control(current_height)

        # 绘制相机位置信息（开发者模式）
        if is_dev_mode:
            self._draw_text(f"相机: ({int(self.camera_x)}, {int(self.camera_y)})", 12, DEV_TEXT_COLOR, 60, 40)

        # 开发者模式：绘制碰撞箱
        if is_dev_mode:
            self._draw_dev_hitboxes(current_height)

        # 绘制物品栏背景（在最上层）
        pygame.draw.rect(self.screen, (40, 40, 50),
                       (item_bar_x, 0, item_bar_width, current_height))

        # 绘制物品栏标题
        self._draw_text('实验器材', TITLE_FONT_SIZE, (0, 150, 255),
                       item_bar_x + 60, 30)

        # 绘制模板按钮（实验器材右边）
        template_btn_rect = pygame.Rect(item_bar_x + 130, 15, 60, 28)
        pygame.draw.rect(self.screen, (0, 150, 255), template_btn_rect, border_radius=5)
        self._draw_text('模板', 16, (255, 255, 255), template_btn_rect.centerx, template_btn_rect.centery)
        self.template_button_rect = template_btn_rect
        pygame.draw.line(self.screen, (0, 150, 255),
                       (item_bar_x + 30, 50),
                       (item_bar_x + 170, 50), 2)

        # 绘制分类
        self._draw_categories(item_bar_x, current_height)

        # 绘制物品展示区域
        self._draw_item_display(item_bar_x, item_bar_width, current_height)

        # 绘制模板选择窗口（在最最上层）
        if self.show_template_window:
            self._draw_template_window()

    def _update_animations(self) -> None:
        """更新所有动画"""
        # 更新火柴动画
        match_result = self.anim_manager.update_animation(AnimationManager.TYPE_MATCH)
        if match_result:
            # 动画结束，恢复火柴状态
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_MATCH)
            if idx >= 0 and idx < len(self.stage_items):
                _, _, x, y = self.stage_items[idx]
                if self.stage_items[idx][1] == '火柴_动画中':
                    self.stage_items[idx] = ('辅助器材', '火柴', x, y)

            # 添加火柴棍并开始燃烧
            if self.anim_manager.match_stick_burning:
                # 移除旧的火柴棍
                for i, item in enumerate(self.stage_items):
                    if item[1] == '火柴棍':
                        self.stage_items.pop(i)
                        break
                self.anim_manager.reset_match_stick_burning()

            self.stage_items.append(('辅助器材', '火柴棍', match_result[0], match_result[1]))
            self.anim_manager.match_stick_item_index = len(self.stage_items) - 1
            self.anim_manager.start_match_stick_burning()

        # 更新火柴棍燃烧
        if self.anim_manager.update_match_stick_burning():
            # 移除火柴棍
            removed_index = None
            for i, item in enumerate(self.stage_items):
                if item[1] == '火柴棍':
                    removed_index = i
                    self.stage_items.pop(i)
                    break
            # 更新其他物品的索引
            if removed_index is not None:
                self.interaction_manager.update_indices_after_removal(removed_index)

        # 更新酒精灯动画
        alcohol_lamp_result = self.anim_manager.update_animation(AnimationManager.TYPE_ALCOHOL_LAMP)
        if alcohol_lamp_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_ALCOHOL_LAMP)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                # 更新其他物品的索引
                self.interaction_manager.update_indices_after_removal(idx)
            self.stage_items.append(('辅助器材', '酒精灯瓶',
                                     self.anim_manager._animations[AnimationManager.TYPE_ALCOHOL_LAMP]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_ALCOHOL_LAMP]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '酒精灯盖', alcohol_lamp_result[0], alcohol_lamp_result[1]))

        # 更新高锰酸钾动画
        kmno4_result = self.anim_manager.update_animation(AnimationManager.TYPE_KMNO4)
        if kmno4_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_KMNO4)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                # 更新其他物品的索引
                self.interaction_manager.update_indices_after_removal(idx)
            self.stage_items.append(('固体药品', '高锰酸钾瓶',
                                     self.anim_manager._animations[AnimationManager.TYPE_KMNO4]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_KMNO4]['positions']['base'][1]))
            self.stage_items.append(('固体药品', '高锰酸钾盖', kmno4_result[0], kmno4_result[1]))

        # 更新蒸馏水动画
        distilled_water_result = self.anim_manager.update_animation(AnimationManager.TYPE_DISTILLED_WATER)
        if distilled_water_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_DISTILLED_WATER)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                # 更新其他物品的索引
                self.interaction_manager.update_indices_after_removal(idx)
            self.stage_items.append(('液体药品', '蒸馏水瓶',
                                     self.anim_manager._animations[AnimationManager.TYPE_DISTILLED_WATER]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_DISTILLED_WATER]['positions']['base'][1]))
            self.stage_items.append(('液体药品', '蒸馏水盖', distilled_water_result[0], distilled_water_result[1]))

        # 更新集气瓶动画
        gas_jar_result = self.anim_manager.update_animation(AnimationManager.TYPE_GAS_JAR)
        if gas_jar_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_GAS_JAR)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                # 更新其他物品的索引
                self.interaction_manager.update_indices_after_removal(idx)
            self.stage_items.append(('反应容器', '集气瓶',
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '玻璃片', gas_jar_result[0], gas_jar_result[1]))

        # 更新集气瓶水动画
        gas_jar_water_result = self.anim_manager.update_animation(AnimationManager.TYPE_GAS_JAR_WATER)
        if gas_jar_water_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_GAS_JAR_WATER)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                self.interaction_manager.update_indices_after_removal(idx)
            # 动画结束后生成集气瓶水和玻璃片（分离后的物品）
            self.stage_items.append(('反应容器', '集气瓶水',
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_WATER]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_WATER]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '玻璃片', gas_jar_water_result[0], gas_jar_water_result[1]))

        # 更新集气瓶带水加盖_旋转动画
        gas_jar_water_rotated_result = self.anim_manager.update_animation(AnimationManager.TYPE_GAS_JAR_WATER_ROTATED)
        if gas_jar_water_rotated_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_GAS_JAR_WATER_ROTATED)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                self.interaction_manager.update_indices_after_removal(idx)
            # 动画结束后生成旋转后的集气瓶水和玻璃片（分离后的物品，保持旋转状态）
            self.stage_items.append(('反应容器', '集气瓶水_旋转',
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_WATER_ROTATED]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_WATER_ROTATED]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '玻璃片_旋转', gas_jar_water_rotated_result[0], gas_jar_water_rotated_result[1]))

        # 更新集气瓶带氧气加盖动画
        gas_jar_oxygen_result = self.anim_manager.update_animation(AnimationManager.TYPE_GAS_JAR_OXYGEN)
        if gas_jar_oxygen_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_GAS_JAR_OXYGEN)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                self.interaction_manager.update_indices_after_removal(idx)
            # 动画结束后生成集气瓶带氧气和玻璃片（分离后的物品）
            self.stage_items.append(('反应容器', '集气瓶带氧气',
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_OXYGEN]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_OXYGEN]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '玻璃片', gas_jar_oxygen_result[0], gas_jar_oxygen_result[1]))

        # 更新集气瓶带氧气加盖_旋转动画
        gas_jar_oxygen_rotated_result = self.anim_manager.update_animation(AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED)
        if gas_jar_oxygen_rotated_result:
            idx = self.anim_manager.get_stage_item_index(AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED)
            if idx >= 0 and idx < len(self.stage_items):
                self.stage_items.pop(idx)
                self.interaction_manager.update_indices_after_removal(idx)
            # 动画结束后生成旋转后的集气瓶带氧气和玻璃片（分离后的物品，保持旋转状态）
            self.stage_items.append(('反应容器', '集气瓶带氧气_旋转',
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED]['positions']['base'][0],
                                     self.anim_manager._animations[AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED]['positions']['base'][1]))
            self.stage_items.append(('辅助器材', '玻璃片_旋转', gas_jar_oxygen_rotated_result[0], gas_jar_oxygen_rotated_result[1]))

        # 更新药匙-高锰酸钾动画
        spoon_result = self.anim_manager.update_animation(AnimationManager.TYPE_SPOON_KMNO4)
        if spoon_result:
            # 动画结束，将药匙放置到最终位置
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_SPOON_KMNO4, {})
            extra = anim_data.get('extra', {})
            bottle_index = extra.get('bottle_index', -1)
            if bottle_index >= 0 and bottle_index < len(self.stage_items):
                # 获取药匙最终位置
                spoon_x, spoon_y = spoon_result
                # 添加黑色药匙到舞台（使用特殊标记）
                self.stage_items.append(('固体药品', '药匙_黑', spoon_x, spoon_y))
            # 重置拖动状态
            self._reset_drag_state()

        # 更新黑色药匙-试管动画
        yaochihei_result = self.anim_manager.update_animation(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN)
        if yaochihei_result:
            # 动画结束，将黑色药匙变为普通药匙并放置到最终位置
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN, {})
            extra = anim_data.get('extra', {})
            tube_index = extra.get('tube_index', -1)
            # 获取药匙最终位置
            yaochihei_x, yaochihei_y = yaochihei_result
            # 添加普通药匙到舞台（正常方向，不旋转）
            self.stage_items.append(('辅助器材', '药匙', yaochihei_x, yaochihei_y))
            # 将试管替换为黑色试管
            if tube_index >= 0 and tube_index < len(self.stage_items):
                _, _, tube_x, tube_y = self.stage_items[tube_index]
                self.stage_items[tube_index] = ('反应容器', '黑色试管', tube_x, tube_y)
            # 重置拖动状态
            self._reset_drag_state()

        # 更新蒸馏水瓶旋转动画
        was_active = self.anim_manager.is_animation_active(AnimationManager.TYPE_DISTILLED_WATER_ROTATE)
        self.anim_manager.update_animation(AnimationManager.TYPE_DISTILLED_WATER_ROTATE)
        is_active = self.anim_manager.is_animation_active(AnimationManager.TYPE_DISTILLED_WATER_ROTATE)
        # 动画结束时隐藏悬浮窗
        if was_active and not is_active:
            self.show_distilled_water_popup = False

        # 更新氧气收集进度条
        self._update_oxygen_collection()

        # 检测实验1铁架台试管部分左侧检测框与酒精灯火焰的双向碰撞
        self._check_tiejiatai_tube_flame_collision()

    def _check_tiejiatai_tube_flame_collision(self) -> None:
        """检测实验1铁架台(2)试管部分左侧检测框与酒精灯火焰的双向碰撞"""
        # 查找舞台上的实验1铁架台(2)
        collision_detected = False
        tiejiatai2_pos = None
        
        for item in self.stage_items:
            category_name, item_name, x, y = item
            if item_name == '实验1铁架台(2)':
                tiejiatai2_pos = (x, y)
                # 直接使用世界坐标计算检测框位置
                config = self.TIEJIATAI_TUBE_LEFT_DETECTION
                box_size = config['size']
                offset_x = config['offset_x']
                offset_y = config['offset_y']
                
                # 计算世界坐标系下的检测框位置
                box_x = x + offset_x - box_size // 2
                box_y = y + offset_y - box_size // 2
                world_box = pygame.Rect(box_x, box_y, box_size, box_size)
                
                # 执行双向检测
                if self.interaction_manager.check_tiejiatai_tube_alcohol_lamp_flame_collision(
                    self.stage_items, world_box
                ):
                    collision_detected = True
        
        # 如果检测到碰撞，在最右侧碰撞箱（导管底部小段）位置生成泡泡
        if collision_detected and tiejiatai2_pos is not None:
            x, y = tiejiatai2_pos
            # 导管底部小段碰撞箱配置：offset_x=112, offset_y=92, width=30, height=12
            # 使用碰撞箱的最右边缘位置（导管出口），再往右移动300像素，往下移动300像素
            spawn_x = x + 112 + 15 + 360  # 右边缘 + 300 + 20
            spawn_y = y + 92 + 6 + 260   # 下边缘 + 300 - 10
            self.bubble_system.start_spawning()
            self.bubble_system.update(spawn_x, spawn_y)
            # 播放泡泡音效
            if self.bubble_sound and not self.bubble_sound_playing:
                self.bubble_sound.play(-1)  # 循环播放
                self.bubble_sound_playing = True
            # 检查泡泡生成位置的检测框是否与集气瓶水_旋转碰撞
            self._check_bubble_spawn_collision(spawn_x, spawn_y)
        else:
            self.bubble_system.stop_spawning()
            # 继续更新已有的泡泡（让它们自然消失）
            self.bubble_system.update()
            # 停止泡泡音效
            if self.bubble_sound and self.bubble_sound_playing:
                self.bubble_sound.stop()
                self.bubble_sound_playing = False

    def _check_bubble_spawn_collision(self, spawn_x: int, spawn_y: int) -> None:
        """检查泡泡生成位置的检测框是否与集气瓶水_旋转碰撞，碰撞后开始氧气收集进度"""
        # 创建泡泡生成位置的检测框（50x50像素）
        bubble_spawn_box = pygame.Rect(spawn_x - 25, spawn_y - 25, 50, 50)

        # 检查与集气瓶水_旋转的碰撞
        for i, item in enumerate(self.stage_items):
            cat_name, item_name, item_x, item_y = item
            if item_name == '集气瓶水_旋转':
                # 获取集气瓶水_旋转的碰撞箱（使用正确的缩放比例）
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶水', 3.0)
                item_rect = self._get_item_rect_at_pos('集气瓶水', item_x, item_y, scale=item_scale)
                if bubble_spawn_box.colliderect(item_rect):
                    # 碰撞成功，开始氧气收集进度（如果还没开始且未完成）
                    if not self.oxygen_collection['active'] and not self.oxygen_collection['completed']:
                        self.oxygen_collection['active'] = True
                        self.oxygen_collection['item_index'] = i
                        self.oxygen_collection['progress'] = 0.0
                    return

        # 如果没有碰撞，重置进度（除非已经完成或在显示完成状态）
        if not self.oxygen_collection['completed']:
            self.oxygen_collection['active'] = False
            self.oxygen_collection['item_index'] = -1
            self.oxygen_collection['progress'] = 0.0

    def _update_oxygen_collection(self) -> None:
        """更新氧气收集进度条"""
        import time

        if self.oxygen_collection['completed']:
            # 显示"收集完成"1秒
            self.oxygen_collection['complete_timer'] += 1 / 60  # 假设60fps
            
            # 第一次进入completed状态时立即切换图片（保持旋转）
            if self.oxygen_collection['complete_timer'] <= 1 / 60:
                item_index = self.oxygen_collection['item_index']
                if item_index >= 0 and item_index < len(self.stage_items):
                    cat_name, item_name, x, y = self.stage_items[item_index]
                    if item_name == '集气瓶水_旋转':
                        # 切换为旋转版本的集气瓶带氧气
                        self.stage_items[item_index] = ('反应容器', '集气瓶带氧气_旋转', x, y)
            
            if self.oxygen_collection['complete_timer'] >= self.oxygen_collection['complete_display_time']:
                # 重置状态
                self.oxygen_collection = {
                    'active': False,
                    'item_index': -1,
                    'progress': 0.0,
                    'duration': 5.0,
                    'completed': False,
                    'complete_timer': 0.0,
                    'complete_display_time': 1.0,
                }
            return

        if self.oxygen_collection['active']:
            # 更新进度
            self.oxygen_collection['progress'] += 1 / 60 / self.oxygen_collection['duration']
            if self.oxygen_collection['progress'] >= 1.0:
                self.oxygen_collection['progress'] = 1.0
                self.oxygen_collection['active'] = False
                self.oxygen_collection['completed'] = True
                self.oxygen_collection['complete_timer'] = 0.0

    def _draw_oxygen_collection_progress(self) -> None:
        """绘制氧气收集进度条"""
        if not self.oxygen_collection['active'] and not self.oxygen_collection['completed']:
            return

        item_index = self.oxygen_collection['item_index']
        if item_index < 0 or item_index >= len(self.stage_items):
            return

        cat_name, item_name, item_x, item_y = self.stage_items[item_index]
        if item_name not in ('集气瓶水_旋转', '集气瓶带氧气_旋转'):
            return

        # 转换为屏幕坐标
        screen_x, screen_y = self._world_to_screen(item_x, item_y)

        # 进度条尺寸
        bar_width = 100 * self.stage_scale
        bar_height = 10 * self.stage_scale
        bar_x = screen_x - bar_width // 2
        bar_y = screen_y - 60 * self.stage_scale  # 在集气瓶上方

        if self.oxygen_collection['completed']:
            # 显示"收集完成"
            self._draw_text("收集完成", int(16 * self.stage_scale), (0, 255, 0), int(screen_x), int(bar_y))
        else:
            # 绘制进度条背景
            pygame.draw.rect(self.screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
            # 绘制进度条填充
            progress_width = bar_width * self.oxygen_collection['progress']
            pygame.draw.rect(self.screen, (0, 200, 0), (bar_x, bar_y, progress_width, bar_height))
            # 绘制进度条边框
            pygame.draw.rect(self.screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
            # 显示百分比
            progress_text = f"{int(self.oxygen_collection['progress'] * 100)}%"
            self._draw_text(progress_text, int(12 * self.stage_scale), (255, 255, 255), int(screen_x), int(bar_y + bar_height // 2))

    def _draw_camera_control(self, current_height: int) -> None:
        """绘制相机控制UI（左下角，垃圾桶右侧）"""
        # 控制栏位置和尺寸
        # 与垃圾桶底部对齐（垃圾桶中心在 current_height - 80，高度80，底部在 current_height - 40）
        # 相机控制栏高度40，要底部对齐，y应该是 current_height - 40 - 40 = current_height - 80
        control_y = current_height - 80
        # 将相机控制UI放在垃圾桶右侧（垃圾桶在 x=80，宽度80）
        control_x = 150  # 垃圾桶右侧留出足够间距
        button_size = self.camera_control_height
        
        # 绘制背景面板
        panel_width = 120
        panel_height = self.camera_control_height
        panel_rect = pygame.Rect(control_x, control_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, (40, 40, 50), panel_rect, border_radius=5)
        pygame.draw.rect(self.screen, (100, 100, 120), panel_rect, width=1, border_radius=5)
        
        # 绘制重置相机按钮（靶心图标）
        reset_btn_rect = pygame.Rect(control_x, control_y, button_size, button_size)
        # 绘制按钮背景
        pygame.draw.rect(self.screen, (60, 60, 70), reset_btn_rect, border_radius=5)
        # 绘制靶心图标
        center_x = control_x + button_size // 2
        center_y = control_y + button_size // 2
        # 外圆
        pygame.draw.circle(self.screen, (200, 200, 200), (center_x, center_y), 12, 2)
        # 内圆
        pygame.draw.circle(self.screen, (200, 200, 200), (center_x, center_y), 5, 2)
        # 十字线
        pygame.draw.line(self.screen, (200, 200, 200), (center_x - 15, center_y), (center_x + 15, center_y), 2)
        pygame.draw.line(self.screen, (200, 200, 200), (center_x, center_y - 15), (center_x, center_y + 15), 2)
        
        # 绘制分隔线
        pygame.draw.line(self.screen, (100, 100, 120), 
                        (control_x + button_size, control_y + 5),
                        (control_x + button_size, control_y + panel_height - 5), 1)
        
        # 绘制缩放比例显示和按钮
        zoom_x = control_x + button_size + 10
        zoom_y = control_y + panel_height // 2
        zoom_text = f"{int(self.stage_scale * 100)}%"
        
        # 绘制缩放文本
        self._draw_text(zoom_text, 14, (200, 200, 200), zoom_x + 25, zoom_y)
        
        # 绘制下拉箭头
        arrow_x = zoom_x + 55
        arrow_y = zoom_y
        pygame.draw.polygon(self.screen, (200, 200, 200), [
            (arrow_x - 4, arrow_y - 2),
            (arrow_x + 4, arrow_y - 2),
            (arrow_x, arrow_y + 4)
        ])
        
        # 保存按钮区域用于点击检测
        self._camera_control_rects = {
            'reset': reset_btn_rect,
            'zoom_button': pygame.Rect(zoom_x, control_y, 70, panel_height),
            'panel': panel_rect
        }
        
        # 如果显示缩放菜单，绘制菜单
        if self.show_zoom_menu:
            menu_width = 70
            menu_height = len(self.zoom_levels) * 30
            menu_x = zoom_x
            menu_y = control_y - menu_height
            
            # 绘制菜单背景
            menu_rect = pygame.Rect(menu_x, menu_y, menu_width, menu_height)
            pygame.draw.rect(self.screen, (40, 40, 50), menu_rect, border_radius=3)
            pygame.draw.rect(self.screen, (100, 100, 120), menu_rect, width=1, border_radius=3)
            
            # 绘制每个缩放选项
            for i, (level, label) in enumerate(zip(self.zoom_levels, self.zoom_labels)):
                option_y = menu_y + i * 30 + 15
                option_rect = pygame.Rect(menu_x, menu_y + i * 30, menu_width, 30)
                
                # 高亮当前选中的缩放级别
                if abs(level - self.stage_scale) < 0.01:
                    pygame.draw.rect(self.screen, (60, 80, 100), option_rect)
                
                # 绘制文本
                self._draw_text(label, 12, (200, 200, 200), menu_x + menu_width // 2, option_y)
            
            self._camera_control_rects['zoom_menu'] = menu_rect
            self._camera_control_rects['zoom_options'] = [
                pygame.Rect(menu_x, menu_y + i * 30, menu_width, 30)
                for i in range(len(self.zoom_levels))
            ]

    def _handle_camera_control_click(self, mouse_pos: tuple) -> bool:
        """处理相机控制UI的点击事件
        
        Returns:
            True 如果点击在控制UI内，False 否则
        """
        if not hasattr(self, '_camera_control_rects'):
            return False
        
        # 检查是否点击了重置按钮
        if self._camera_control_rects['reset'].collidepoint(mouse_pos):
            # 重置相机到 (0, 0)
            self.camera_x = 0
            self.camera_y = 0
            return True
        
        # 检查是否点击了缩放按钮
        if self._camera_control_rects['zoom_button'].collidepoint(mouse_pos):
            self.show_zoom_menu = not self.show_zoom_menu
            return True
        
        # 检查是否点击了缩放菜单选项
        if self.show_zoom_menu and 'zoom_options' in self._camera_control_rects:
            for i, option_rect in enumerate(self._camera_control_rects['zoom_options']):
                if option_rect.collidepoint(mouse_pos):
                    # 设置新的缩放级别（以屏幕中心为缩放中心）
                    old_scale = self.stage_scale
                    new_scale = self.zoom_levels[i]
                    
                    if new_scale != old_scale:
                        # 以屏幕中心为缩放中心
                        screen_center_x = self.screen.get_width() // 2
                        screen_center_y = self.screen.get_height() // 2
                        
                        # 计算屏幕中心在世界坐标系中的位置（缩放前）
                        world_center_x = screen_center_x / old_scale + self.camera_x
                        world_center_y = screen_center_y / old_scale + self.camera_y
                        
                        # 更新缩放比例
                        self.stage_scale = new_scale
                        
                        # 调整相机位置，使屏幕中心指向相同的世界坐标
                        self.camera_x = world_center_x - screen_center_x / new_scale
                        self.camera_y = world_center_y - screen_center_y / new_scale
                    
                    self.show_zoom_menu = False
                    return True
            
            # 点击在菜单外，关闭菜单
            if self._camera_control_rects['zoom_menu'].collidepoint(mouse_pos):
                return True
            else:
                self.show_zoom_menu = False
        
        return False

    def _draw_animations(self) -> None:
        """绘制所有动画（应用舞台缩放）"""
        # 绘制火柴动画
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_MATCH):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_MATCH)

            # 获取动画开始时间计算音效
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_MATCH, {})
            if anim_data.get('start_time'):
                elapsed = pygame.time.get_ticks() - anim_data['start_time']
                # 播放音效
                if self.anim_manager.should_play_fire_sound(elapsed):
                    if hasattr(self, 'fire_sound') and self.fire_sound:
                        self.fire_sound.play()

            if 'box' in positions['positions']:
                if '火柴盒' in self.item_images:
                    image = self.item_images['火柴盒']
                    box_x, box_y = positions['positions']['box']
                    screen_x, screen_y = self._world_to_screen(box_x, box_y)
                    if self.stage_scale != 1.0:
                        new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                        image = pygame.transform.scale(image, new_size)
                    rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                    self.screen.blit(image, rect)
            if 'stick' in positions['positions']:
                if '火柴棍' in self.item_images:
                    image = self.item_images['火柴棍']
                    stick_x, stick_y = positions['positions']['stick']
                    screen_x, screen_y = self._world_to_screen(stick_x, stick_y)
                    if self.stage_scale != 1.0:
                        new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                        image = pygame.transform.scale(image, new_size)
                    rect = image.get_rect(midleft=(int(screen_x) - int(100 * self.stage_scale), int(screen_y)))
                    self.screen.blit(image, rect)

        # 绘制酒精灯动画
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_ALCOHOL_LAMP):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_ALCOHOL_LAMP)
            if '酒精灯瓶' in self.item_images and 'base' in positions['positions']:
                image = self.item_images['酒精灯瓶']
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            if '酒精灯盖' in self.item_images and 'lid' in positions['positions']:
                image = self.item_images['酒精灯盖']
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制高锰酸钾动画（先绘制盖子，再绘制瓶子，使盖子在瓶子下方）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_KMNO4):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_KMNO4)
            # 播放拔玻璃塞音效（动画开始时播放一次）
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_KMNO4, {})
            if anim_data.get('start_time'):
                elapsed = pygame.time.get_ticks() - anim_data['start_time']
                if elapsed < 50 and self.glass_stopper_sound:  # 动画开始50ms内播放
                    self.glass_stopper_sound.play()
            # 先绘制盖子（在下方）
            if '高锰酸钾盖' in self.item_images and 'lid' in positions['positions']:
                image = self.item_images['高锰酸钾盖']
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            # 再绘制瓶子（在上方，覆盖盖子）
            if '高锰酸钾瓶' in self.item_images and 'base' in positions['positions']:
                image = self.item_images['高锰酸钾瓶']
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制蒸馏水动画（先绘制盖子，再绘制瓶子，使盖子在瓶子下方）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_DISTILLED_WATER):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_DISTILLED_WATER)
            # 播放拔玻璃塞音效（动画开始时播放一次）
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_DISTILLED_WATER, {})
            if anim_data.get('start_time'):
                elapsed = pygame.time.get_ticks() - anim_data['start_time']
                if elapsed < 50 and self.glass_stopper_sound:  # 动画开始50ms内播放
                    self.glass_stopper_sound.play()
            # 先绘制盖子（在下方）
            if '蒸馏水盖' in self.item_images and 'lid' in positions['positions']:
                image = self.item_images['蒸馏水盖']
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            # 再绘制瓶子（在上方，覆盖盖子）
            if '蒸馏水瓶' in self.item_images and 'base' in positions['positions']:
                image = self.item_images['蒸馏水瓶']
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制集气瓶动画
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_GAS_JAR):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_GAS_JAR)
            image_key = '集气瓶_stage' if '集气瓶_stage' in self.item_images else '集气瓶'
            if image_key in self.item_images and 'base' in positions['positions']:
                image = self.item_images[image_key]
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            glass_image_key = '玻璃片_stage' if '玻璃片_stage' in self.item_images else '玻璃片'
            if glass_image_key in self.item_images and 'lid' in positions['positions']:
                image = self.item_images[glass_image_key]
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制集气瓶水动画（与集气瓶相同）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_GAS_JAR_WATER):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_GAS_JAR_WATER)
            image_key = '集气瓶水_stage' if '集气瓶水_stage' in self.item_images else '集气瓶水'
            if image_key in self.item_images and 'base' in positions['positions']:
                image = self.item_images[image_key]
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            glass_image_key = '玻璃片_stage' if '玻璃片_stage' in self.item_images else '玻璃片'
            if glass_image_key in self.item_images and 'lid' in positions['positions']:
                image = self.item_images[glass_image_key]
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制集气瓶带水加盖_旋转动画（旋转180°）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_GAS_JAR_WATER_ROTATED):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_GAS_JAR_WATER_ROTATED)
            image_key = '集气瓶带水加盖_旋转'
            if image_key in self.item_images and 'base' in positions['positions']:
                image = self.item_images[image_key]
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            glass_image_key = '玻璃片_stage' if '玻璃片_stage' in self.item_images else '玻璃片'
            if glass_image_key in self.item_images and 'lid' in positions['positions']:
                image = self.item_images[glass_image_key]
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 玻璃片也旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制集气瓶带氧气加盖动画
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_GAS_JAR_OXYGEN):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_GAS_JAR_OXYGEN)
            # 动画过程中显示集气瓶带氧气（不带盖）
            image_key = '集气瓶带氧气'
            if image_key in self.item_images and 'base' in positions['positions']:
                image = self.item_images[image_key]
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            glass_image_key = '玻璃片_stage' if '玻璃片_stage' in self.item_images else '玻璃片'
            if glass_image_key in self.item_images and 'lid' in positions['positions']:
                image = self.item_images[glass_image_key]
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制集气瓶带氧气加盖_旋转动画（旋转180°）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED)
            # 动画过程中显示集气瓶带氧气_旋转（不带盖）
            image_key = '集气瓶带氧气_旋转'
            if image_key in self.item_images and 'base' in positions['positions']:
                image = self.item_images[image_key]
                base_x, base_y = positions['positions']['base']
                screen_x, screen_y = self._world_to_screen(base_x, base_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            glass_image_key = '玻璃片_stage' if '玻璃片_stage' in self.item_images else '玻璃片'
            if glass_image_key in self.item_images and 'lid' in positions['positions']:
                image = self.item_images[glass_image_key]
                lid_x, lid_y = positions['positions']['lid']
                screen_x, screen_y = self._world_to_screen(lid_x, lid_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 玻璃片也旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制药匙-高锰酸钾动画（药匙在瓶子下面）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_SPOON_KMNO4):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_SPOON_KMNO4)
            # 先绘制药匙（在下方）
            image_key = '药匙_stage' if '药匙_stage' in self.item_images else '药匙'
            if image_key in self.item_images and 'spoon' in positions['positions']:
                image = self.item_images[image_key]
                scale = self.ITEM_SCALE_CONFIG.get('药匙', 1.0) * self.stage_scale
                if scale != 1.0:
                    new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                    image = pygame.transform.scale(image, new_size)
                # 应用旋转
                rotation = positions['positions'].get('rotation', 0)
                if rotation != 0:
                    image = pygame.transform.rotate(image, rotation)
                spoon_x, spoon_y = positions['positions']['spoon']
                screen_x, screen_y = self._world_to_screen(spoon_x, spoon_y)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            # 再绘制高锰酸钾瓶（在上方）
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_SPOON_KMNO4, {})
            bottle_pos = anim_data.get('bottle_pos', (0, 0))
            if '高锰酸钾瓶' in self.item_images:
                image = self.item_images['高锰酸钾瓶']
                bottle_x, bottle_y = bottle_pos
                screen_x, screen_y = self._world_to_screen(bottle_x, bottle_y)
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

        # 绘制黑色药匙-试管动画（药匙在试管下面）
        if self.anim_manager.is_animation_active(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN):
            positions = self.anim_manager.get_animation_positions(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN)
            # 先绘制黑色药匙（在下方）
            if '药匙_黑' in self.item_images and 'yaochihei' in positions['positions']:
                image = self.item_images['药匙_黑']
                scale = self.ITEM_SCALE_CONFIG.get('药匙_黑', 1.0) * self.stage_scale
                if scale != 1.0:
                    new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                    image = pygame.transform.scale(image, new_size)
                # 应用旋转
                rotation = positions['positions'].get('rotation', 0)
                if rotation != 0:
                    image = pygame.transform.rotate(image, rotation)
                yaochihei_x, yaochihei_y = positions['positions']['yaochihei']
                screen_x, screen_y = self._world_to_screen(yaochihei_x, yaochihei_y)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            # 再绘制试管（在上方）
            anim_data = self.anim_manager._animations.get(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN, {})
            tube_pos = anim_data.get('tube_pos', (0, 0))
            if '试管_stage' in self.item_images:
                image = self.item_images['试管_stage']
                scale = self.ITEM_SCALE_CONFIG.get('试管', 1.0) * self.stage_scale
                if scale != 1.0:
                    new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
                    image = pygame.transform.scale(image, new_size)
                tube_x, tube_y = tube_pos
                screen_x, screen_y = self._world_to_screen(tube_x, tube_y)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)

    def _draw_dev_hitboxes(self, current_height: int) -> None:
        """开发者模式：绘制所有碰撞箱和检测范围"""
        # 绘制舞台上物品的碰撞箱
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item

            # 跳过正在动画中的物品
            if self._is_item_in_animation(i):
                continue

            # 应用相机偏移和舞台缩放
            screen_x, screen_y = self._world_to_screen(x, y)

            item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
            total_scale = item_scale * self.stage_scale

            # 导管使用多矩形碰撞箱绘制
            if item_name == '导管':
                daoguan_rects = self._get_daoguan_collision_rects(int(screen_x), int(screen_y), scale=total_scale)
                for j, rect in enumerate(daoguan_rects):
                    pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                # 使用第一个矩形的中心显示文字
                item_rect = daoguan_rects[0]
            # 铁架台、实验1铁架台和实验1铁架台(2)使用双矩形碰撞箱绘制
            elif item_name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                # 实验1铁架台(2)使用组合碰撞箱（铁架台部分 + 导管部分）
                if item_name == '实验1铁架台(2)':
                    # 铁架台部分（蓝色）
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=True)
                    for j, rect in enumerate(tiejiatai_rects):
                        pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                    # 导管部分（绿色，用于区分）
                    daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(screen_x), int(screen_y), scale=total_scale)
                    for j, rect in enumerate(daoguan_rects):
                        pygame.draw.rect(self.screen, (0, 255, 0), rect, 2)  # 绿色
                    # 使用底座矩形的中心显示文字
                    item_rect = tiejiatai_rects[0]
                else:
                    is_exp1 = (item_name in ('实验1铁架台', '实验1铁架台(2)'))
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(screen_x), int(screen_y), scale=total_scale, is_exp1=is_exp1)
                    for j, rect in enumerate(tiejiatai_rects):
                        pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                    # 使用底座矩形的中心显示文字
                    item_rect = tiejiatai_rects[0]
            else:
                item_rect = self._get_item_rect_at_pos(item_name, int(screen_x), int(screen_y), scale=total_scale)
                pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, item_rect, 2)

            scale_info = f"x{item_scale}(舞台:{self.stage_scale:.0%})" if item_scale != 1.0 or self.stage_scale != 1.0 else ""
            dev_text = f"{item_name}[{i}]{scale_info}"
            self._draw_text(dev_text, 10, DEV_TEXT_COLOR, item_rect.centerx, item_rect.top - 10)

        # 开发者模式：绘制蒸馏水瓶旋转点（当悬浮窗显示时）
        if self.show_distilled_water_popup and self.distilled_water_popup_target_index >= 0:
            self._draw_distilled_water_rotation_point()

        # 绘制拖动物品的碰撞箱
        if self.dragged_item:
            category_name, item_name, x, y = self.dragged_item
            item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
            total_scale = item_scale * self.stage_scale

            # 导管使用多矩形碰撞箱绘制
            if item_name == '导管':
                daoguan_rects = self._get_daoguan_collision_rects(int(x), int(y), scale=total_scale)
                for j, rect in enumerate(daoguan_rects):
                    pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                item_rect = daoguan_rects[0]
            # 铁架台、实验1铁架台和实验1铁架台(2)使用双矩形碰撞箱绘制
            elif item_name in ('铁架台', '实验1铁架台', '实验1铁架台(2)'):
                # 实验1铁架台(2)使用组合碰撞箱
                if item_name == '实验1铁架台(2)':
                    # 铁架台部分（蓝色）
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(x), int(y), scale=total_scale, is_exp1=True)
                    for j, rect in enumerate(tiejiatai_rects):
                        pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                    # 导管部分（绿色）
                    daoguan_rects = self._get_exp1_tiejiatai2_daoguan_rects(int(x), int(y), scale=total_scale)
                    for j, rect in enumerate(daoguan_rects):
                        pygame.draw.rect(self.screen, (0, 255, 0), rect, 2)
                    item_rect = tiejiatai_rects[0]
                else:
                    is_exp1 = (item_name in ('实验1铁架台', '实验1铁架台(2)'))
                    tiejiatai_rects = self._get_tiejiatai_collision_rects(int(x), int(y), scale=total_scale, is_exp1=is_exp1)
                    for j, rect in enumerate(tiejiatai_rects):
                        pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, rect, 2)
                    item_rect = tiejiatai_rects[0]
            else:
                item_rect = self._get_item_rect_at_pos(item_name, int(x), int(y), scale=total_scale)
                pygame.draw.rect(self.screen, DEV_HITBOX_COLOR, item_rect, 2)

            scale_info = f" x{item_scale}(舞台:{self.stage_scale:.0%})" if item_scale != 1.0 or self.stage_scale != 1.0 else ""
            self._draw_text(f"{item_name}(drag){scale_info}", 10, DEV_TEXT_COLOR, int(x), item_rect.top - 10)
            # 绘制拖动物品的中心点（用于检测的实际位置）
            pygame.draw.circle(self.screen, DEV_COLLISION_COLOR, (int(x), int(y)), 5, 2)
            # 计算并显示世界坐标
            world_x = int(x / self.stage_scale + self.camera_x) if self.stage_scale != 0 else 0
            world_y = int(y / self.stage_scale + self.camera_y) if self.stage_scale != 0 else 0
            self._draw_text(f"屏幕:({int(x)},{int(y)}) 世界:({world_x},{world_y})", 9, DEV_TEXT_COLOR, int(x), item_rect.bottom + 15)

        # 绘制火柴棍的碰撞检测范围
        if self.dragged_item and self.dragged_item[1] == '火柴棍':
            _, _, x, y = self.dragged_item
            pygame.draw.circle(self.screen, DEV_COLLISION_COLOR, (int(x), int(y)),
                             self.interaction_manager.MATCH_STICK_COLLISION_DISTANCE, 2)
            self._draw_text("碰撞范围:100px", 10, DEV_COLLISION_COLOR, x,
                          y - self.interaction_manager.MATCH_STICK_COLLISION_DISTANCE - 10)

        # 绘制小木条的火焰碰撞检测范围
        if self.dragged_item and self.dragged_item[1] == '小木条':
            _, _, x, y = self.dragged_item
            # 拖拽时的x,y是屏幕坐标（已应用相机偏移和舞台缩放）
            # 先绘制小木条中心点（红色）
            pygame.draw.circle(self.screen, (255, 0, 0), (int(x), int(y)), 5, 2)
            # 检测框中心在y + 230 * stage_scale（屏幕坐标，往下移动120像素）
            center_x = x
            center_y = y + 230 * self.stage_scale
            half_size = 20 * self.stage_scale  # 40x40的一半
            # 直接绘制检测框（已经是屏幕坐标）
            scaled_box = pygame.Rect(
                int(center_x - half_size),
                int(center_y - half_size),
                int(40 * self.stage_scale),
                int(40 * self.stage_scale)
            )
            # 绘制小木条检测框
            pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, scaled_box, 2)
            # 绘制检测框中心点（绿色）
            pygame.draw.circle(self.screen, (0, 255, 0), (int(center_x), int(center_y)), 5, 2)
            self._draw_text("小木条检测框40x40", 10, DEV_COLLISION_COLOR, scaled_box.centerx, scaled_box.top - 10)

            # 显示点燃计时进度
            timer_data = self.interaction_manager.xiaomutiao_ignite_timer.get(-1, (None, None))
            start_time, _ = timer_data
            if start_time is not None:
                elapsed = pygame.time.get_ticks() - start_time
                progress = min(1.0, elapsed / self.interaction_manager.XIAOMUTIAO_IGNITE_DURATION)
                progress_percent = int(progress * 100)
                self._draw_text(f"点燃进度: {progress_percent}%", 12, DEV_COLLISION_COLOR, scaled_box.centerx, scaled_box.bottom + 15)

            # 绘制酒精灯的火焰检测框（用于双向检测可视化）
            for item in self.stage_items:
                cat_name, item_name, item_x, item_y = item
                if item_name == '酒精灯瓶' and self.interaction_manager.is_item_lit(self.stage_items.index(item)):
                    lamp_box = self.interaction_manager.get_alcohol_lamp_flame_box((item_x, item_y))
                    scaled_lamp_box = pygame.Rect(
                        int((lamp_box.x - self.camera_x) * self.stage_scale),
                        int((lamp_box.y - self.camera_y) * self.stage_scale),
                        int(lamp_box.width * self.stage_scale),
                        int(lamp_box.height * self.stage_scale)
                    )
                    pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, scaled_lamp_box, 2)
                    self._draw_text("酒精灯火焰框50x50", 10, DEV_COLLISION_COLOR, scaled_lamp_box.centerx, scaled_lamp_box.top - 10)
            
            # 绘制集气瓶带氧气瓶口检测框（用于双向检测可视化）
            for item in self.stage_items:
                cat_name, item_name, item_x, item_y = item
                if item_name in ('集气瓶带氧气', '集气瓶带氧气_旋转'):
                    is_rotated = (item_name == '集气瓶带氧气_旋转')
                    gas_jar_box = self.interaction_manager.get_gas_jar_oxygen_box((item_x, item_y), is_rotated)
                    scaled_gas_jar_box = pygame.Rect(
                        int((gas_jar_box.x - self.camera_x) * self.stage_scale),
                        int((gas_jar_box.y - self.camera_y) * self.stage_scale),
                        int(gas_jar_box.width * self.stage_scale),
                        int(gas_jar_box.height * self.stage_scale)
                    )
                    pygame.draw.rect(self.screen, (0, 200, 255), scaled_gas_jar_box, 2)
                    self._draw_text("集气瓶氧气框60x60", 10, (0, 200, 255), scaled_gas_jar_box.centerx, scaled_gas_jar_box.top - 10)
            
            # 如果是带火星的小木条，绘制它的检测框
            if self.interaction_manager.is_xiaomutiao_showing_sparks(-1):
                sparks_box = self.interaction_manager.get_sparks_xiaomutiao_box((x, y))
                scaled_sparks_box = pygame.Rect(
                    int((sparks_box.x - self.camera_x) * self.stage_scale),
                    int((sparks_box.y - self.camera_y) * self.stage_scale),
                    int(sparks_box.width * self.stage_scale),
                    int(sparks_box.height * self.stage_scale)
                )
                pygame.draw.rect(self.screen, (255, 100, 255), scaled_sparks_box, 2)
                self._draw_text("带火星小木条框50x50", 10, (255, 100, 255), scaled_sparks_box.centerx, scaled_sparks_box.top - 10)

        # 开发者模式：绘制实验1铁架台(2)试管部分左侧检测框（用于与酒精灯火焰双向检测）
        for item in self.stage_items:
            cat_name, item_name, x, y = item
            if item_name == '实验1铁架台(2)':
                # 使用世界坐标计算检测框位置，然后转换为屏幕坐标用于绘制
                config = self.TIEJIATAI_TUBE_LEFT_DETECTION
                box_size = config['size']
                offset_x = config['offset_x']
                offset_y = config['offset_y']
                
                # 世界坐标系下的检测框位置
                world_box_x = x + offset_x - box_size // 2
                world_box_y = y + offset_y - box_size // 2
                
                # 转换为屏幕坐标
                screen_box_x = int((world_box_x - self.camera_x) * self.stage_scale)
                screen_box_y = int((world_box_y - self.camera_y) * self.stage_scale)
                screen_box_size = int(box_size * self.stage_scale)
                
                tube_left_box = pygame.Rect(screen_box_x, screen_box_y, screen_box_size, screen_box_size)
                pygame.draw.rect(self.screen, (255, 165, 0), tube_left_box, 2)  # 橙色
                self._draw_text("试管左侧检测框50x50", 10, (255, 165, 0), tube_left_box.centerx, tube_left_box.top - 10)

        # 开发者模式：绘制酒精灯火焰特效检测框（用于双向检测可视化）
        for item in self.stage_items:
            cat_name, item_name, x, y = item
            if item_name == '酒精灯瓶' and self.interaction_manager.is_item_lit(self.stage_items.index(item)):
                # 获取火焰特效检测框（世界坐标）
                flame_effect_box = self.interaction_manager.get_alcohol_lamp_flame_effect_box((x, y))
                # 转换为屏幕坐标
                scaled_flame_box = pygame.Rect(
                    int((flame_effect_box.x - self.camera_x) * self.stage_scale),
                    int((flame_effect_box.y - self.camera_y) * self.stage_scale),
                    int(flame_effect_box.width * self.stage_scale),
                    int(flame_effect_box.height * self.stage_scale)
                )
                pygame.draw.rect(self.screen, (255, 100, 100), scaled_flame_box, 2)  # 粉红色
                self._draw_text("火焰特效检测框50x50", 10, (255, 100, 100), scaled_flame_box.centerx, scaled_flame_box.top - 10)

        # 开发者模式：绘制泡泡生成位置检测框（用于检测与集气瓶水_旋转的碰撞）
        if self.bubble_system.is_active:
            # 查找实验1铁架台(2)位置计算泡泡生成位置
            for item in self.stage_items:
                cat_name, item_name, x, y = item
                if item_name == '实验1铁架台(2)':
                    # 计算泡泡生成位置（与_update_animations中相同）
                    spawn_x = x + 112 + 15 + 360
                    spawn_y = y + 92 + 6 + 260
                    # 转换为屏幕坐标
                    screen_spawn_x = int((spawn_x - self.camera_x) * self.stage_scale)
                    screen_spawn_y = int((spawn_y - self.camera_y) * self.stage_scale)
                    screen_size = int(50 * self.stage_scale)
                    # 绘制检测框（50x50像素）
                    bubble_spawn_box = pygame.Rect(
                        screen_spawn_x - screen_size // 2,
                        screen_spawn_y - screen_size // 2,
                        screen_size,
                        screen_size
                    )
                    pygame.draw.rect(self.screen, (0, 255, 255), bubble_spawn_box, 2)  # 青色
                    self._draw_text("泡泡生成检测框50x50", 10, (0, 255, 255), bubble_spawn_box.centerx, bubble_spawn_box.top - 10)
                    break

        # 绘制瓶盖/玻璃片的吸附判定范围（在目标物品上）
        if self.dragged_item:
            _, dragged_name, dragged_x, dragged_y = self.dragged_item

            # 酒精灯盖/高锰酸钾盖的吸附判定范围 - 绘制在对应瓶子上
            if dragged_name in ('酒精灯盖', '高锰酸钾盖'):
                bottle_name = '酒精灯瓶' if dragged_name == '酒精灯盖' else '高锰酸钾瓶'
                for item in self.stage_items:
                    cat_name, item_name, bottle_x, bottle_y = item
                    if item_name == bottle_name:
                        # 应用相机偏移和舞台缩放
                        screen_bottle_x, screen_bottle_y = self._world_to_screen(bottle_x, bottle_y)
                        # 绘制矩形检测框（水平范围 x 垂直范围）
                        threshold_h = self.interaction_manager.LID_HORIZONTAL_THRESHOLD * self.stage_scale
                        threshold_v_max = self.interaction_manager.LID_VERTICAL_MAX * self.stage_scale
                        threshold_v_min = self.interaction_manager.LID_VERTICAL_MIN * self.stage_scale
                        rect_x = screen_bottle_x - threshold_h
                        rect_y = screen_bottle_y - threshold_v_max
                        rect_width = threshold_h * 2
                        rect_height = threshold_v_max - threshold_v_min
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR,
                                       (rect_x, rect_y, rect_width, rect_height), 2)
                        # 绘制检测框中心点
                        pygame.draw.circle(self.screen, DEV_COLLISION_COLOR, (int(screen_bottle_x), int(screen_bottle_y)), 3, 2)
                        self._draw_text(f"水平:{self.interaction_manager.LID_HORIZONTAL_THRESHOLD}px 垂直:{self.interaction_manager.LID_VERTICAL_MIN}-{self.interaction_manager.LID_VERTICAL_MAX}px",
                                      10, DEV_COLLISION_COLOR, screen_bottle_x, rect_y - 10)
                        # 显示世界坐标
                        self._draw_text(f"世界:({int(bottle_x)},{int(bottle_y)})", 9, DEV_TEXT_COLOR, screen_bottle_x, rect_y + rect_height + 10)

            # 蒸馏水盖的吸附判定范围 - 绘制在蒸馏水瓶上
            if dragged_name == '蒸馏水盖':
                for item in self.stage_items:
                    cat_name, item_name, bottle_x, bottle_y = item
                    if item_name == '蒸馏水瓶':
                        # 应用相机偏移和舞台缩放
                        screen_bottle_x, screen_bottle_y = self._world_to_screen(bottle_x, bottle_y)
                        # 绘制矩形检测框（水平范围 x 垂直范围）
                        threshold_h = self.interaction_manager.LID_HORIZONTAL_THRESHOLD * self.stage_scale
                        threshold_v_max = self.interaction_manager.LID_VERTICAL_MAX * self.stage_scale
                        threshold_v_min = self.interaction_manager.LID_VERTICAL_MIN * self.stage_scale
                        rect_x = screen_bottle_x - threshold_h
                        rect_y = screen_bottle_y - threshold_v_max
                        rect_width = threshold_h * 2
                        rect_height = threshold_v_max - threshold_v_min
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR,
                                       (rect_x, rect_y, rect_width, rect_height), 2)
                        self._draw_text(f"水平:{self.interaction_manager.LID_HORIZONTAL_THRESHOLD}px 垂直:{self.interaction_manager.LID_VERTICAL_MIN}-{self.interaction_manager.LID_VERTICAL_MAX}px",
                                      10, DEV_COLLISION_COLOR, screen_bottle_x, rect_y - 10)

            # 玻璃片的吸附判定范围 - 绘制在集气瓶和集气瓶水上
            if dragged_name in ('玻璃片', '玻璃片_旋转'):
                is_glass_rotated = dragged_name == '玻璃片_旋转'
                for item in self.stage_items:
                    cat_name, item_name, bottle_x, bottle_y = item
                    if item_name == '集气瓶':
                        # 应用相机偏移和舞台缩放
                        screen_bottle_x, screen_bottle_y = self._world_to_screen(bottle_x, bottle_y)
                        # 绘制矩形检测框（以集气瓶口为中心，向上偏移70px）
                        target_y = screen_bottle_y - 70 * self.stage_scale
                        threshold_h = self.interaction_manager.GLASS_HORIZONTAL_THRESHOLD * self.stage_scale
                        threshold_v = self.interaction_manager.GLASS_VERTICAL_THRESHOLD * self.stage_scale
                        rect_x = screen_bottle_x - threshold_h
                        rect_y = target_y - threshold_v
                        rect_width = threshold_h * 2
                        rect_height = threshold_v * 2
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR,
                                       (rect_x, rect_y, rect_width, rect_height), 2)
                        self._draw_text(f"集气瓶 水平:{self.interaction_manager.GLASS_HORIZONTAL_THRESHOLD}px 垂直:{self.interaction_manager.GLASS_VERTICAL_THRESHOLD}px",
                                      10, DEV_COLLISION_COLOR, screen_bottle_x, rect_y - 10)
                    elif item_name in ('集气瓶水', '集气瓶水_旋转'):
                        # 应用相机偏移和舞台缩放
                        screen_bottle_x, screen_bottle_y = self._world_to_screen(bottle_x, bottle_y)
                        is_rotated = item_name == '集气瓶水_旋转'
                        # 绘制矩形检测框（普通版本向上偏移70px，旋转版本向下偏移70px）
                        offset_y = 70 * self.stage_scale if is_rotated else -70 * self.stage_scale
                        target_y = screen_bottle_y + offset_y
                        threshold_h = self.interaction_manager.GLASS_HORIZONTAL_THRESHOLD * self.stage_scale
                        threshold_v = self.interaction_manager.GLASS_VERTICAL_THRESHOLD * self.stage_scale
                        rect_x = screen_bottle_x - threshold_h
                        rect_y = target_y - threshold_v
                        rect_width = threshold_h * 2
                        rect_height = threshold_v * 2
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR,
                                       (rect_x, rect_y, rect_width, rect_height), 2)
                        self._draw_text(f"集气瓶水{'(旋转)' if is_rotated else ''} 水平:{self.interaction_manager.GLASS_HORIZONTAL_THRESHOLD}px 垂直:{self.interaction_manager.GLASS_VERTICAL_THRESHOLD}px",
                                      10, DEV_COLLISION_COLOR, screen_bottle_x, rect_y - 10)

            # 镊子的检测框 - 绘制在镊子左下角（实际检测位置）
            if dragged_name == '镊子':
                # 检测框位于镊子左下角（向左偏移130像素，向下偏移60像素）
                box_x = dragged_x - 130 * self.stage_scale
                box_y = dragged_y + 60 * self.stage_scale
                box_size = 50 * self.stage_scale
                detection_rect = pygame.Rect(box_x, box_y, box_size, box_size)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, detection_rect, 2)
                # 根据是否有棉花显示不同的文字
                if self.interaction_manager.tweezers_has_cotton:
                    self._draw_text("镊子夹棉花检测框 50x50 (左下偏移-130,+60)", 10, DEV_COLLISION_COLOR, box_x + box_size // 2, box_y - 10)
                else:
                    self._draw_text("镊子检测框 50x50 (左下偏移-130,+60)", 10, DEV_COLLISION_COLOR, box_x + box_size // 2, box_y - 10)

            # 药匙的双向检测框 - 绘制药匙头部和高锰酸钾瓶顶端的检测框
            if dragged_name == '药匙':
                # 绘制药匙头部的检测框（50x50，向左偏移200像素）
                spoon_offset_x = 200 * self.stage_scale
                spoon_offset_y = 25 * self.stage_scale
                box_size = 50 * self.stage_scale
                spoon_detection_box = pygame.Rect(dragged_x - spoon_offset_x, dragged_y - spoon_offset_y, box_size, box_size)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, spoon_detection_box, 2)
                self._draw_text("药匙检测框 50x50 (头部)", 10, DEV_COLLISION_COLOR, dragged_x - spoon_offset_x + box_size // 2, dragged_y - spoon_offset_y - 10)

                # 绘制所有高锰酸钾瓶最顶部往上的检测框（50x50）
                for item in self.stage_items:
                    cat_name, item_name, bottle_x, bottle_y = item
                    if item_name == '高锰酸钾瓶':
                        # 应用相机偏移和舞台缩放
                        screen_bottle_x, screen_bottle_y = self._world_to_screen(bottle_x, bottle_y)
                        bottle_offset_y = 150 * self.stage_scale
                        bottle_detection_box = pygame.Rect(screen_bottle_x - box_size // 2, screen_bottle_y - bottle_offset_y, box_size, box_size)
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, bottle_detection_box, 2)
                        self._draw_text("高锰酸钾检测框 50x50 (顶往上-150)", 10, DEV_COLLISION_COLOR, screen_bottle_x, screen_bottle_y - bottle_offset_y - 10)

            # 镊子夹棉花与黑色试管的双向检测框
            if dragged_name == '镊子' and self.interaction_manager.tweezers_has_cotton:
                # 绘制镊子夹棉花的检测框（左下角，向左偏移130像素，向下偏移60像素）
                tweezers_offset_x = 130 * self.stage_scale
                tweezers_offset_y = 60 * self.stage_scale
                box_size = 50 * self.stage_scale
                tweezers_detection_box = pygame.Rect(dragged_x - tweezers_offset_x, dragged_y + tweezers_offset_y, box_size, box_size)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, tweezers_detection_box, 2)
                self._draw_text("镊子夹棉花检测框 50x50 (左下-130,+60)", 10, DEV_COLLISION_COLOR, dragged_x - tweezers_offset_x + box_size // 2, dragged_y + tweezers_offset_y - 10)

                # 绘制所有黑色试管最上方往下的检测框（50x50，向下偏移200像素）
                for item in self.stage_items:
                    cat_name, item_name, tube_x, tube_y = item
                    if item_name == '黑色试管':
                        # 应用相机偏移和舞台缩放
                        screen_tube_x, screen_tube_y = self._world_to_screen(tube_x, tube_y)
                        tube_offset_y = 200 * self.stage_scale
                        tube_detection_box = pygame.Rect(screen_tube_x - box_size // 2, screen_tube_y - tube_offset_y, box_size, box_size)
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, tube_detection_box, 2)
                        self._draw_text("黑色试管检测框 50x50 (顶往下-200)", 10, DEV_COLLISION_COLOR, screen_tube_x, screen_tube_y - tube_offset_y - 10)

            # 黑色药匙的双向检测框 - 绘制黑色药匙头部和试管口的检测框
            if dragged_name == '药匙_黑':
                # 绘制黑色药匙头部的检测框（50x50，向左偏移200像素）
                # 检测框偏移量只应用舞台缩放，与普通药匙保持一致
                yaochihei_offset_x = 200 * self.stage_scale
                yaochihei_offset_y = 25 * self.stage_scale
                box_size = 50 * self.stage_scale
                yaochihei_detection_box = pygame.Rect(dragged_x - yaochihei_offset_x, dragged_y - yaochihei_offset_y, box_size, box_size)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, yaochihei_detection_box, 2)
                self._draw_text("黑色药匙检测框 50x50 (头部)", 10, DEV_COLLISION_COLOR, dragged_x - yaochihei_offset_x + box_size // 2, dragged_y - yaochihei_offset_y - 10)

                # 绘制所有试管口的检测框（50x50）
                for item in self.stage_items:
                    cat_name, item_name, tube_x, tube_y = item
                    if item_name == '试管':
                        # 应用相机偏移和舞台缩放
                        screen_tube_x, screen_tube_y = self._world_to_screen(tube_x, tube_y)
                        tube_offset_y = 190 * self.stage_scale
                        tube_detection_box = pygame.Rect(screen_tube_x - box_size // 2, screen_tube_y - tube_offset_y, box_size, box_size)
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, tube_detection_box, 2)
                        self._draw_text("试管检测框 50x50 (口往上-190)", 10, DEV_COLLISION_COLOR, screen_tube_x, screen_tube_y - tube_offset_y - 10)

            # 橡胶塞与黑色试管棉花的双向检测框（只有拖动橡胶塞时显示）
            if dragged_name == '橡胶塞':
                # 绘制橡胶塞的检测框（50x50，以橡胶塞中心为基准）
                box_size = 50 * self.stage_scale
                stopper_detection_box = pygame.Rect(dragged_x - box_size // 2, dragged_y - box_size // 2, box_size, box_size)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, stopper_detection_box, 2)
                self._draw_text("橡胶塞检测框 50x50 (中心)", 10, DEV_COLLISION_COLOR, dragged_x, dragged_y - box_size // 2 - 10)

                # 绘制所有黑色试管棉花的检测框（50x50，向上偏移220像素）
                for item in self.stage_items:
                    cat_name, item_name, tube_x, tube_y = item
                    if item_name == '黑色试管棉花':
                        # 应用相机偏移和舞台缩放
                        screen_tube_x, screen_tube_y = self._world_to_screen(tube_x, tube_y)
                        heiteshiguanmianhua_offset_y = 220 * self.stage_scale
                        heiteshiguanmianhua_detection_box = pygame.Rect(screen_tube_x - box_size // 2, screen_tube_y - heiteshiguanmianhua_offset_y, box_size, box_size)
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, heiteshiguanmianhua_detection_box, 2)
                        self._draw_text("黑色试管棉花检测框 50x50 (上部-220)", 10, DEV_COLLISION_COLOR, screen_tube_x, screen_tube_y - heiteshiguanmianhua_offset_y - 10)

            # 实验1试管拖动时，绘制铁架台的检测框
            if dragged_name == '实验1试管':
                for item in self.stage_items:
                    cat_name, item_name, tiejiatai_x, tiejiatai_y = item
                    if item_name == '铁架台':
                        # 应用相机偏移和舞台缩放
                        screen_tiejiatai_x, screen_tiejiatai_y = self._world_to_screen(tiejiatai_x, tiejiatai_y)
                        # 获取检测框
                        detection_box = self._get_tiejiatai_tube_detection_box(
                            int(screen_tiejiatai_x), int(screen_tiejiatai_y), scale=self.stage_scale
                        )
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, detection_box, 2)
                        self._draw_text("铁架台-实验1试管检测框 50x50 (下10,左40)", 10, DEV_COLLISION_COLOR, detection_box.centerx, detection_box.top - 10)

            # 实验1铁架台拖动时，绘制与导管的双向检测框
            if dragged_name == '实验1铁架台':
                # 绘制实验1铁架台第三个碰撞箱右侧的检测框
                tiejiatai_box = self._get_tiejiatai_exp1_third_right_detection_box(
                    int(dragged_x), int(dragged_y), scale=self.stage_scale
                )
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, tiejiatai_box, 2)
                self._draw_text("实验1铁架台-导管检测框 50x50 (第三框右侧)", 10, DEV_COLLISION_COLOR, tiejiatai_box.centerx, tiejiatai_box.top - 10)

                # 绘制所有导管的检测框
                for item in self.stage_items:
                    cat_name, item_name, daoguan_x, daoguan_y = item
                    if item_name == '导管':
                        # 应用相机偏移和舞台缩放
                        screen_daoguan_x, screen_daoguan_y = self._world_to_screen(daoguan_x, daoguan_y)
                        # 获取导管的检测框
                        daoguan_box = self._get_daoguan_top_left_detection_box(
                            int(screen_daoguan_x), int(screen_daoguan_y), scale=self.stage_scale
                        )
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, daoguan_box, 2)
                        self._draw_text("导管-实验1铁架台检测框 20x20 (顶框左侧)", 10, DEV_COLLISION_COLOR, daoguan_box.centerx, daoguan_box.top - 10)

            # 导管拖动时，绘制与实验1铁架台的双向检测框
            if dragged_name == '导管':
                # 绘制导管第一个碰撞箱左侧的检测框
                daoguan_box = self._get_daoguan_top_left_detection_box(
                    int(dragged_x), int(dragged_y), scale=self.stage_scale
                )
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, daoguan_box, 2)
                self._draw_text("导管-实验1铁架台检测框 20x20 (顶框左侧)", 10, DEV_COLLISION_COLOR, daoguan_box.centerx, daoguan_box.top - 10)

                # 绘制所有实验1铁架台的检测框
                for item in self.stage_items:
                    cat_name, item_name, tiejiatai_x, tiejiatai_y = item
                    if item_name == '实验1铁架台':
                        # 应用相机偏移和舞台缩放
                        screen_tiejiatai_x, screen_tiejiatai_y = self._world_to_screen(tiejiatai_x, tiejiatai_y)
                        # 获取实验1铁架台的检测框
                        tiejiatai_box = self._get_tiejiatai_exp1_third_right_detection_box(
                            int(screen_tiejiatai_x), int(screen_tiejiatai_y), scale=self.stage_scale
                        )
                        pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, tiejiatai_box, 2)
                        self._draw_text("实验1铁架台-导管检测框 50x50 (第三框右侧)", 10, DEV_COLLISION_COLOR, tiejiatai_box.centerx, tiejiatai_box.top - 10)

            # 集气瓶带水加盖与水槽的碰撞检测框
            if dragged_name in ('集气瓶带水加盖', '集气瓶带水加盖_旋转'):
                # 绘制集气瓶带水加盖的碰撞箱（使用舞台缩放）
                dragged_rect = self._get_item_rect_at_pos('集气瓶带水加盖', int(dragged_x), int(dragged_y), scale=self.stage_scale)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, dragged_rect, 2)
                is_rotated = dragged_name == '集气瓶带水加盖_旋转'
                self._draw_text("集气瓶带水加盖碰撞箱" + ("(已旋转)" if is_rotated else ""), 10, DEV_COLLISION_COLOR, dragged_rect.centerx, dragged_rect.top - 10)
                
                # 绘制所有水槽的碰撞箱
                for item in self.stage_items:
                    cat_name, item_name, shuicao_x, shuicao_y = item
                    if item_name == '水槽':
                        screen_shuicao_x, screen_shuicao_y = self._world_to_screen(shuicao_x, shuicao_y)
                        # 使用舞台缩放绘制水槽碰撞箱
                        shuicao_scale = self.ITEM_SCALE_CONFIG.get('水槽', 1.0) * self.stage_scale
                        scaled_width = int(self.SHUICAO_COLLISION_WIDTH * shuicao_scale)
                        scaled_height = int(self.SHUICAO_COLLISION_HEIGHT * shuicao_scale)
                        shuicao_rect = pygame.Rect(
                            int(screen_shuicao_x - scaled_width // 2),
                            int(screen_shuicao_y - scaled_height // 2),
                            scaled_width,
                            scaled_height
                        )
                        # 检查是否碰撞，使用不同颜色显示
                        color = (0, 255, 0) if dragged_rect.colliderect(shuicao_rect) else DEV_COLLISION_COLOR
                        pygame.draw.rect(self.screen, color, shuicao_rect, 2)
                        self._draw_text("水槽碰撞箱" + ("(碰撞中)" if dragged_rect.colliderect(shuicao_rect) else ""), 
                                       10, color, shuicao_rect.centerx, shuicao_rect.top - 10)

            # 集气瓶水_旋转与水槽的碰撞检测框
            if dragged_name == '集气瓶水_旋转':
                # 绘制集气瓶水_旋转的碰撞箱（使用舞台缩放）
                dragged_rect = self._get_item_rect_at_pos('集气瓶水', int(dragged_x), int(dragged_y), scale=self.stage_scale)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, dragged_rect, 2)
                self._draw_text("集气瓶水碰撞箱(已旋转)", 10, DEV_COLLISION_COLOR, dragged_rect.centerx, dragged_rect.top - 10)
                
                # 绘制所有水槽的碰撞箱
                for item in self.stage_items:
                    cat_name, item_name, shuicao_x, shuicao_y = item
                    if item_name == '水槽':
                        screen_shuicao_x, screen_shuicao_y = self._world_to_screen(shuicao_x, shuicao_y)
                        # 使用舞台缩放绘制水槽碰撞箱
                        shuicao_scale = self.ITEM_SCALE_CONFIG.get('水槽', 1.0) * self.stage_scale
                        scaled_width = int(self.SHUICAO_COLLISION_WIDTH * shuicao_scale)
                        scaled_height = int(self.SHUICAO_COLLISION_HEIGHT * shuicao_scale)
                        shuicao_rect = pygame.Rect(
                            int(screen_shuicao_x - scaled_width // 2),
                            int(screen_shuicao_y - scaled_height // 2),
                            scaled_width,
                            scaled_height
                        )
                        # 检查是否碰撞，使用不同颜色显示
                        color = (0, 255, 0) if dragged_rect.colliderect(shuicao_rect) else DEV_COLLISION_COLOR
                        pygame.draw.rect(self.screen, color, shuicao_rect, 2)
                        self._draw_text("水槽碰撞箱" + ("(碰撞中)" if dragged_rect.colliderect(shuicao_rect) else ""), 
                                       10, color, shuicao_rect.centerx, shuicao_rect.top - 10)

            # 玻璃片_旋转与水槽的碰撞检测框
            if dragged_name == '玻璃片_旋转':
                # 绘制玻璃片_旋转的碰撞箱（使用舞台缩放）
                dragged_rect = self._get_item_rect_at_pos('玻璃片', int(dragged_x), int(dragged_y), scale=self.stage_scale)
                pygame.draw.rect(self.screen, DEV_COLLISION_COLOR, dragged_rect, 2)
                self._draw_text("玻璃片碰撞箱(已旋转)", 10, DEV_COLLISION_COLOR, dragged_rect.centerx, dragged_rect.top - 10)
                
                # 绘制所有水槽的碰撞箱
                for item in self.stage_items:
                    cat_name, item_name, shuicao_x, shuicao_y = item
                    if item_name == '水槽':
                        screen_shuicao_x, screen_shuicao_y = self._world_to_screen(shuicao_x, shuicao_y)
                        # 使用舞台缩放绘制水槽碰撞箱
                        shuicao_scale = self.ITEM_SCALE_CONFIG.get('水槽', 1.0) * self.stage_scale
                        scaled_width = int(self.SHUICAO_COLLISION_WIDTH * shuicao_scale)
                        scaled_height = int(self.SHUICAO_COLLISION_HEIGHT * shuicao_scale)
                        shuicao_rect = pygame.Rect(
                            int(screen_shuicao_x - scaled_width // 2),
                            int(screen_shuicao_y - scaled_height // 2),
                            scaled_width,
                            scaled_height
                        )
                        # 检查是否碰撞，使用不同颜色显示
                        color = (0, 255, 0) if dragged_rect.colliderect(shuicao_rect) else DEV_COLLISION_COLOR
                        pygame.draw.rect(self.screen, color, shuicao_rect, 2)
                        self._draw_text("水槽碰撞箱" + ("(碰撞中)" if dragged_rect.colliderect(shuicao_rect) else ""), 
                                       10, color, shuicao_rect.centerx, shuicao_rect.top - 10)

        # 开发者模式：绘制舞台上所有集气瓶带氧气的检测框
        for i, item in enumerate(self.stage_items):
            cat_name, item_name, x, y = item
            if item_name in ('集气瓶带氧气', '集气瓶带氧气_旋转'):
                is_rotated = (item_name == '集气瓶带氧气_旋转')
                gas_jar_box = self.interaction_manager.get_gas_jar_oxygen_box((x, y), is_rotated)
                scaled_gas_jar_box = pygame.Rect(
                    int((gas_jar_box.x - self.camera_x) * self.stage_scale),
                    int((gas_jar_box.y - self.camera_y) * self.stage_scale),
                    int(gas_jar_box.width * self.stage_scale),
                    int(gas_jar_box.height * self.stage_scale)
                )
                pygame.draw.rect(self.screen, (0, 200, 255), scaled_gas_jar_box, 2)
                self._draw_text("集气瓶氧气框60x60", 10, (0, 200, 255), scaled_gas_jar_box.centerx, scaled_gas_jar_box.top - 10)
        
        # 开发者模式：绘制舞台上所有带火星的小木条的检测框
        for i, item in enumerate(self.stage_items):
            cat_name, item_name, x, y = item
            if item_name == '小木条' and self.interaction_manager.is_xiaomutiao_showing_sparks(i):
                sparks_box = self.interaction_manager.get_sparks_xiaomutiao_box((x, y))
                scaled_sparks_box = pygame.Rect(
                    int((sparks_box.x - self.camera_x) * self.stage_scale),
                    int((sparks_box.y - self.camera_y) * self.stage_scale),
                    int(sparks_box.width * self.stage_scale),
                    int(sparks_box.height * self.stage_scale)
                )
                pygame.draw.rect(self.screen, (255, 100, 255), scaled_sparks_box, 2)
                self._draw_text("带火星小木条框50x50", 10, (255, 100, 255), scaled_sparks_box.centerx, scaled_sparks_box.top - 10)

        # 绘制垃圾桶的碰撞范围
        trash_can_x = self.trash_can_pos[0]
        trash_can_y = current_height - 80
        pygame.draw.circle(self.screen, DEV_COLLISION_COLOR, (trash_can_x, trash_can_y),
                         self.trash_can_radius, 2)
        self._draw_text("垃圾桶", 10, DEV_COLLISION_COLOR, trash_can_x,
                      trash_can_y - self.trash_can_radius - 10)

        # 绘制带火星的小木条的火焰（如果曾经碰撞过，火焰一直跟随）
        if self.sparks_xiaomutiao_has_collided:
            # 如果正在拖拽带火星的小木条，在拖拽的小木条底部绘制火焰
            if self.dragged_item and self.dragged_item[1] == '小木条' and self.interaction_manager.is_xiaomutiao_showing_sparks(-1):
                _, _, x, y = self.dragged_item
                self._draw_flame_effect(int(x), int(y) + 230 * self.stage_scale)
            else:
                # 否则在舞台上的带火星的小木条底部绘制火焰
                for i, item in enumerate(self.stage_items):
                    category_name, item_name, x, y = item
                    if item_name == '小木条' and self.interaction_manager.is_xiaomutiao_showing_sparks(i):
                        screen_x, screen_y = self._world_to_screen(x, y + 230)
                        self._draw_flame_effect(int(screen_x), int(screen_y))
        
        # 绘制开发者模式标识
        self._draw_text("【开发者模式】", 14, DEV_TEXT_COLOR, 60, 20)

    def _draw_distilled_water_rotation_point(self) -> None:
        """绘制蒸馏水瓶的旋转点（开发者模式）"""
        # 检查关联的蒸馏水瓶是否存在
        if self.distilled_water_popup_target_index < 0 or self.distilled_water_popup_target_index >= len(self.stage_items):
            return

        _, item_name, water_x, water_y = self.stage_items[self.distilled_water_popup_target_index]
        if item_name != '蒸馏水瓶':
            return

        # 计算旋转点位置（蒸馏水瓶顶部中心）
        # 旋转点在蒸馏水瓶的顶部，用于倾倒动画
        rotation_offset_x = -28  # 向左偏移28像素（世界坐标，原25+3）
        rotation_offset_y = -105  # 向上偏移105像素（世界坐标，原100+5）
        rotation_x = water_x + rotation_offset_x
        rotation_y = water_y + rotation_offset_y

        # 转换为屏幕坐标
        screen_x, screen_y = self._world_to_screen(rotation_x, rotation_y)
        screen_x, screen_y = int(screen_x), int(screen_y)

        # 绘制旋转点（红色圆圈）
        pygame.draw.circle(self.screen, (255, 0, 0), (screen_x, screen_y), 8, 2)
        # 绘制中心点
        pygame.draw.circle(self.screen, (255, 0, 0), (screen_x, screen_y), 3)
        # 绘制标签
        self._draw_text("旋转点", 10, (255, 0, 0), screen_x, screen_y - 15)

        # 绘制从蒸馏水瓶中心到旋转点的线
        water_screen_x, water_screen_y = self._world_to_screen(water_x, water_y)
        pygame.draw.line(self.screen, (255, 0, 0), 
                        (int(water_screen_x), int(water_screen_y)), 
                        (screen_x, screen_y), 1)

    # 动画类型列表（用于检查物品是否在动画中）
    _ANIMATION_TYPES = [
        AnimationManager.TYPE_MATCH,
        AnimationManager.TYPE_ALCOHOL_LAMP,
        AnimationManager.TYPE_KMNO4,
        AnimationManager.TYPE_DISTILLED_WATER,
        AnimationManager.TYPE_GAS_JAR,
        AnimationManager.TYPE_SPOON_KMNO4,
        AnimationManager.TYPE_YAOCHIHEI_SHIGUAN,
        AnimationManager.TYPE_DISTILLED_WATER_ROTATE,
        AnimationManager.TYPE_GAS_JAR_WATER,
        AnimationManager.TYPE_GAS_JAR_WATER_ROTATED,
        AnimationManager.TYPE_GAS_JAR_OXYGEN,
        AnimationManager.TYPE_GAS_JAR_OXYGEN_ROTATED,
    ]

    def _is_item_in_animation(self, item_index: int) -> bool:
        """检查物品是否正在动画中"""
        # 首先检查物品名称是否包含动画标记
        if item_index < len(self.stage_items):
            item_name = self.stage_items[item_index][1]
            if '_动画中' in item_name:
                return True

        # 检查动画管理器中的状态
        for anim_type in self._ANIMATION_TYPES:
            if self.anim_manager.is_animation_active(anim_type):
                # 检查是否是动画的主物品
                if item_index == self.anim_manager.get_stage_item_index(anim_type):
                    return True
                # 特殊处理：检查额外数据中的关联物品（如试管索引）
                extra_data = self.anim_manager.get_extra_data(anim_type)
                if extra_data and item_index == extra_data.get('tube_index', -1):
                    return True
                if extra_data and item_index == extra_data.get('bottle_index', -1):
                    return True
                if extra_data and item_index == extra_data.get('water_index', -1):
                    return True

        return False

    def _draw_text(self, text, font_size, color, x, y):
        """绘制文本"""
        try:
            font = pygame.font.Font(self.font_path, font_size)
            text_surface = font.render(text, True, color)
            text_rect = text_surface.get_rect(center=(x, y))
            self.screen.blit(text_surface, text_rect)
        except Exception as e:
            logger.error(f"文本渲染失败: {e}")

    def _get_category_rects(self, current_width, current_height):
        """获取分类矩形列表"""
        item_bar_width = self.ITEM_BAR_FIXED_WIDTH
        item_bar_x = current_width - item_bar_width
        start_y = 80
        rects = []
        for i, category in enumerate(ITEM_CATEGORIES):
            category_y = start_y + i * CATEGORY_SPACING
            # 分类区域包含图标(40px)和下方文字，高度约 60px
            rect = pygame.Rect(
                item_bar_x + 15,
                category_y - 5,
                CATEGORY_ICON_SIZE + 10,
                CATEGORY_ICON_SIZE + 25
            )
            rects.append(rect)
        return rects

    def _draw_categories(self, item_bar_x, current_height):
        """绘制分类"""
        start_y = 80
        for i, category in enumerate(ITEM_CATEGORIES):
            category_y = start_y + i * CATEGORY_SPACING

            icon_x = item_bar_x + 15
            icon_y = category_y

            if category['icon'] == 'flask':
                if i == self.selected_category:
                    pygame.draw.rect(self.screen, (0, 150, 255),
                                   (icon_x - 5, icon_y - 5, CATEGORY_ICON_SIZE + 10, CATEGORY_ICON_SIZE + 10),
                                   border_radius=5)
                pygame.draw.rect(self.screen, (200, 200, 200),
                               (icon_x + 10, icon_y + 15, CATEGORY_ICON_SIZE - 20, CATEGORY_ICON_SIZE - 15),
                               border_radius=2)
                pygame.draw.rect(self.screen, (200, 200, 200),
                               (icon_x + 15, icon_y + 5, CATEGORY_ICON_SIZE - 30, 10),
                               border_radius=2)
            elif category['icon'] == 'bunsen':
                if i == self.selected_category:
                    pygame.draw.rect(self.screen, (255, 150, 0),
                                   (icon_x - 5, icon_y - 5, CATEGORY_ICON_SIZE + 10, CATEGORY_ICON_SIZE + 10),
                                   border_radius=5)
                pygame.draw.rect(self.screen, (200, 200, 200),
                               (icon_x + 10, icon_y + 20, CATEGORY_ICON_SIZE - 20, CATEGORY_ICON_SIZE - 20),
                               border_radius=2)
                pygame.draw.rect(self.screen, (200, 200, 200),
                               (icon_x + 15, icon_y + 10, CATEGORY_ICON_SIZE - 30, 10),
                               border_radius=2)
                pygame.draw.circle(self.screen, (255, 100, 100),
                                 (icon_x + CATEGORY_ICON_SIZE // 2, icon_y + 15),
                                 5)
            elif category['icon'] == 'pill':
                if i == self.selected_category:
                    pygame.draw.rect(self.screen, (255, 100, 100),
                                   (icon_x - 5, icon_y - 5, CATEGORY_ICON_SIZE + 10, CATEGORY_ICON_SIZE + 10),
                                   border_radius=5)
                pygame.draw.rect(self.screen, (200, 200, 200),
                               (icon_x + 5, icon_y + 10, CATEGORY_ICON_SIZE - 10, CATEGORY_ICON_SIZE - 20),
                               border_radius=5)
                pygame.draw.rect(self.screen, (50, 50, 60),
                               (icon_x + CATEGORY_ICON_SIZE // 2 - 2, icon_y + 10, 4, CATEGORY_ICON_SIZE - 20))
            elif category['icon'] == 'drop':
                if i == self.selected_category:
                    pygame.draw.rect(self.screen, (100, 150, 255),
                                   (icon_x - 5, icon_y - 5, CATEGORY_ICON_SIZE + 10, CATEGORY_ICON_SIZE + 10),
                                   border_radius=5)
                pygame.draw.circle(self.screen, (200, 200, 200),
                                 (icon_x + CATEGORY_ICON_SIZE // 2, icon_y + CATEGORY_ICON_SIZE // 2),
                                 15)
            elif category['icon'] == 'cloud':
                if i == self.selected_category:
                    pygame.draw.rect(self.screen, (150, 150, 150),
                                   (icon_x - 5, icon_y - 5, CATEGORY_ICON_SIZE + 10, CATEGORY_ICON_SIZE + 10),
                                   border_radius=5)
                pygame.draw.ellipse(self.screen, (200, 200, 200),
                                 (icon_x + 5, icon_y + 15, CATEGORY_ICON_SIZE - 10, CATEGORY_ICON_SIZE - 25))
                pygame.draw.ellipse(self.screen, (200, 200, 200),
                                 (icon_x + 10, icon_y + 10, CATEGORY_ICON_SIZE - 20, CATEGORY_ICON_SIZE - 20))
                pygame.draw.ellipse(self.screen, (200, 200, 200),
                                 (icon_x + 15, icon_y + 15, CATEGORY_ICON_SIZE - 30, CATEGORY_ICON_SIZE - 25))

            # 文字放在图标下方
            self._draw_text(category['name'], 10, (200, 200, 200),
                           icon_x + CATEGORY_ICON_SIZE // 2,
                           icon_y + CATEGORY_ICON_SIZE + 12)

    def _get_item_display_rect(self, current_width, current_height):
        """获取物品展示区域矩形"""
        item_bar_width = self.ITEM_BAR_FIXED_WIDTH
        item_bar_x = current_width - item_bar_width
        # 分类区域宽度约 70px（图标40px + 文字间距）
        # 物品展示区域从分类右侧开始
        item_display_x = item_bar_x + 75
        item_display_y = 80

        # 展示区域宽度 = 物品栏宽度 - 左边距(75px) - 右边距(10px)
        display_width = item_bar_width - 85

        category_name = ITEM_CATEGORIES[self.selected_category]['name']
        items = ITEMS[category_name]
        if items and len(items) > 0:
            grid_cols = 2
            grid_rows = (len(items) + grid_cols - 1) // grid_cols
            # 固定格子大小为 130px（基于初始设计）
            item_box_size = 130
            item_spacing = 10
            item_height = item_box_size + item_spacing
            adaptive_height = grid_rows * item_height + 30
            display_height = max(adaptive_height, 200)
        else:
            display_height = 200
            item_box_size = 130

        return pygame.Rect(
            item_display_x,
            item_display_y,
            display_width,
            display_height
        ), item_box_size

    def _draw_item_display(self, item_bar_x, item_bar_width, current_height):
        """绘制物品展示区域"""
        # 获取动态计算的矩形和格子大小
        display_rect, item_box_size = self._get_item_display_rect(
            pygame.display.get_surface().get_width(),
            pygame.display.get_surface().get_height()
        )
        item_display_x = display_rect.x
        item_display_y = display_rect.y
        display_width = display_rect.width
        display_height = display_rect.height

        category_name = ITEM_CATEGORIES[self.selected_category]['name']
        items = ITEMS[category_name]

        pygame.draw.rect(self.screen, (50, 50, 60),
                       (item_display_x, item_display_y, display_width, display_height),
                       border_radius=5)

        if items and len(items) > 0:
            category_items = [(category_name, item) for item in items]
            self._draw_item_grid(item_display_x, item_display_y, category_items, item_box_size)
        else:
            self._draw_text('该分类下无物品', SUBTITLE_FONT_SIZE, (150, 150, 150),
                           item_display_x + display_width // 2,
                           item_display_y + display_height // 2)

    def _draw_item_grid(self, x, y, items, item_box_size=130):
        """网格布局显示物品"""
        grid_cols = 2
        grid_rows = (len(items) + grid_cols - 1) // grid_cols
        item_spacing = 10
        item_width = item_box_size + item_spacing
        item_height = item_box_size + item_spacing

        # 固定图标大小
        icon_size = 100

        for i, (category_name, item_name) in enumerate(items):
            col = i % grid_cols
            row = i // grid_cols
            item_x = x + 15 + col * item_width
            item_y = y + 15 + row * item_height

            pygame.draw.rect(self.screen, (60, 60, 70),
                           (item_x, item_y, item_box_size, item_box_size),
                           border_radius=5)

            icon_x = item_x + (item_box_size - icon_size) // 2
            icon_y = item_y + 10

            if item_name in self.item_images:
                image = pygame.transform.scale(self.item_images[item_name], (icon_size, icon_size))
                self.screen.blit(image, (icon_x, icon_y))
            else:
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)

            font_size = min(SUBTITLE_FONT_SIZE, int(item_height * 0.2))
            self._draw_text(item_name, font_size, (200, 200, 200),
                           item_x + (item_width - 10) // 2,
                           item_y + item_height - 15)

    def _draw_default_icon(self, category_name: str, icon_x: int, icon_y: int, icon_size: int = 80) -> None:
        """绘制默认分类图标"""
        if category_name == '反应容器':
            pygame.draw.ellipse(self.screen, (100, 150, 255),
                             (icon_x + icon_size * 0.25, icon_y + icon_size * 0.4,
                              icon_size * 0.5, icon_size * 0.6))
            pygame.draw.rect(self.screen, (100, 150, 255),
                           (icon_x + icon_size * 0.45, icon_y,
                            icon_size * 0.1, icon_size * 0.4))
        elif category_name == '辅助器材':
            pygame.draw.rect(self.screen, (200, 200, 200),
                           (icon_x + icon_size * 0.3, icon_y + icon_size * 0.5,
                            icon_size * 0.4, icon_size * 0.5),
                           border_radius=2)
            pygame.draw.rect(self.screen, (200, 200, 200),
                           (icon_x + icon_size * 0.35, icon_y + icon_size * 0.4,
                            icon_size * 0.3, icon_size * 0.1),
                           border_radius=2)
            pygame.draw.circle(self.screen, (255, 100, 100),
                             (icon_x + icon_size * 0.5, icon_y + icon_size * 0.45),
                             icon_size * 0.05)
        elif category_name == '固体药品':
            pygame.draw.rect(self.screen, (255, 100, 100),
                           (icon_x + icon_size * 0.25, icon_y + icon_size * 0.3,
                            icon_size * 0.5, icon_size * 0.6),
                           border_radius=5)
            pygame.draw.rect(self.screen, (50, 50, 60),
                           (icon_x + icon_size * 0.5 - 2, icon_y + icon_size * 0.3,
                            4, icon_size * 0.6))
        elif category_name == '液体药品':
            pygame.draw.circle(self.screen, (100, 150, 255),
                             (icon_x + icon_size * 0.5, icon_y + icon_size * 0.5),
                             icon_size * 0.3)
        elif category_name == '气体药品':
            pygame.draw.ellipse(self.screen, (150, 150, 150),
                             (icon_x + icon_size * 0.15, icon_y + icon_size * 0.35,
                              icon_size * 0.7, icon_size * 0.7))
            pygame.draw.ellipse(self.screen, (150, 150, 150),
                             (icon_x + icon_size * 0.25, icon_y + icon_size * 0.25,
                              icon_size * 0.5, icon_size * 0.5))
            pygame.draw.ellipse(self.screen, (150, 150, 150),
                             (icon_x + icon_size * 0.35, icon_y + icon_size * 0.35,
                              icon_size * 0.3, icon_size * 0.7))

    def _load_sounds(self):
        """加载所有音效"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
        sounds_dir = os.path.join(project_root, 'assets', 'sounds')

        # 初始化音效属性
        self.bubble_sound = None
        self.bubble_sound_playing = False
        self.fire_sound = None
        self.glass_stopper_sound = None
        self.put_in_water_sound = None

        # 加载气泡音效
        try:
            bubble_path = os.path.join(sounds_dir, 'bubbling.mp3')
            self.bubble_sound = pygame.mixer.Sound(bubble_path)
        except (pygame.error, FileNotFoundError):
            pass

        # 加载火柴划燃音效
        try:
            match_path = os.path.join(sounds_dir, 'match.mp3')
            self.fire_sound = pygame.mixer.Sound(match_path)
        except (pygame.error, FileNotFoundError):
            pass

        # 加载拔玻璃塞音效
        try:
            glass_path = os.path.join(sounds_dir, 'extractGlassStopper.mp3')
            self.glass_stopper_sound = pygame.mixer.Sound(glass_path)
        except (pygame.error, FileNotFoundError):
            pass

        # 加载倒水音效
        try:
            water_path = os.path.join(sounds_dir, 'putInWater.mp3')
            self.put_in_water_sound = pygame.mixer.Sound(water_path)
        except (pygame.error, FileNotFoundError):
            pass

    def _load_item_images(self):
        """加载物品图片"""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))

        for item_name, (rel_path, create_thumbnail) in self.ITEM_IMAGE_CONFIG.items():
            full_path = os.path.join(project_root, 'assets', 'image', rel_path)
            if not os.path.exists(full_path):
                continue
            try:
                image = pygame.image.load(full_path)
                if create_thumbnail:
                    self.item_images[f'{item_name}_stage'] = image
                    self.item_images[item_name] = pygame.transform.scale(image, (120, 120))
                else:
                    self.item_images[item_name] = image
                    if item_name == '火柴棍':
                        self.item_images['火柴棍_stage'] = image
            except pygame.error as e:
                logger.warning(f"加载图片失败 {full_path}: {e}")

        # 加载动画后的药匙图片（黑色药匙）
        try:
            spoon_black_path = os.path.join(project_root, 'assets', 'image', 'fuzhuqicai', 'yaochi', 'yaochi_hei.png')
            if os.path.exists(spoon_black_path):
                self.item_images['药匙_黑'] = pygame.image.load(spoon_black_path)
        except pygame.error:
            pass

    def _draw_item_image(self, item_name: str, x: int, y: int,
                         scale: float = 1.0, flame_effect: bool = False,
                         rotation: int = 0) -> None:
        """绘制物品图片（不考虑舞台缩放，用于UI元素）"""
        image_key = f'{item_name}_stage' if f'{item_name}_stage' in self.item_images else item_name
        if image_key not in self.item_images:
            return
        image = self.item_images[image_key]

        if scale != 1.0:
            new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
            image = pygame.transform.scale(image, new_size)

        if rotation != 0:
            image = pygame.transform.rotate(image, rotation)

        rect = image.get_rect(center=(x, y))
        self.screen.blit(image, rect)

        if flame_effect and item_name == '火柴棍':
            self._draw_flame_effect(x, y)

    def _draw_item_image_scaled(self, item_name: str, x: float, y: float,
                                 scale: float = 1.0, flame_effect: bool = False,
                                 rotation: int = 0) -> None:
        """绘制物品图片（应用舞台缩放）

        Args:
            item_name: 物品名称
            x, y: 屏幕坐标（已经应用相机偏移和舞台缩放）
            scale: 物品本身的缩放比例
            flame_effect: 是否绘制火焰效果
            rotation: 旋转角度
        """
        image_key = f'{item_name}_stage' if f'{item_name}_stage' in self.item_images else item_name
        if image_key not in self.item_images:
            return
        image = self.item_images[image_key]

        # 应用物品缩放和舞台缩放
        total_scale = scale * self.stage_scale
        if total_scale != 1.0:
            new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
            image = pygame.transform.scale(image, new_size)

        if rotation != 0:
            image = pygame.transform.rotate(image, rotation)

        rect = image.get_rect(center=(int(x), int(y)))
        self.screen.blit(image, rect)

        if flame_effect and item_name == '火柴棍':
            self._draw_flame_effect(int(x), int(y))

    def _draw_dragged_item(self):
        """绘制拖动物品"""
        if not self.dragged_item:
            return

        category_name, item_name, x, y = self.dragged_item

        # 如果药匙动画正在播放，不绘制拖动的药匙（动画中已绘制）
        if item_name == '药匙' and self.anim_manager.is_animation_active(AnimationManager.TYPE_SPOON_KMNO4):
            return

        # 如果黑色药匙-试管动画正在播放，不绘制拖动的黑色药匙（动画中已绘制）
        if item_name == '药匙_黑' and self.anim_manager.is_animation_active(AnimationManager.TYPE_YAOCHIHEI_SHIGUAN):
            return

        # 处理黑色药匙的拖动绘制
        if item_name == '药匙_黑':
            if '药匙_黑' in self.item_images:
                image = self.item_images['药匙_黑']
                # 获取原始药匙的缩放配置
                item_scale = self.ITEM_SCALE_CONFIG.get('药匙', 1.0)
                # 应用物品缩放和舞台缩放
                total_scale = item_scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(x), int(y)))
                self.screen.blit(image, rect)
            return

        # 处理集气瓶带水加盖_旋转的拖动绘制（保持旋转180°）
        if item_name == '集气瓶带水加盖_旋转':
            if '集气瓶带水加盖_旋转' in self.item_images:
                image = self.item_images['集气瓶带水加盖_旋转']
                # 使用集气瓶的缩放配置
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                # 应用物品缩放和舞台缩放
                total_scale = item_scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 保持旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(x), int(y)))
                self.screen.blit(image, rect)
            return

        # 处理集气瓶水_旋转的拖动绘制（保持旋转180°）
        if item_name == '集气瓶水_旋转':
            if '集气瓶水_旋转' in self.item_images:
                image = self.item_images['集气瓶水_旋转']
                # 使用集气瓶的缩放配置
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                # 应用物品缩放和舞台缩放
                total_scale = item_scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 保持旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(x), int(y)))
                self.screen.blit(image, rect)
            return

        # 处理玻璃片_旋转的拖动绘制（保持旋转180°）
        if item_name == '玻璃片_旋转':
            if '玻璃片_旋转' in self.item_images:
                image = self.item_images['玻璃片_旋转']
                # 应用舞台缩放
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 保持旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(x), int(y)))
                self.screen.blit(image, rect)
            return

        # 处理集气瓶带氧气加盖_旋转的拖动绘制（保持旋转180°）
        if item_name == '集气瓶带氧气加盖_旋转':
            if '集气瓶带氧气加盖_旋转' in self.item_images:
                image = self.item_images['集气瓶带氧气加盖_旋转']
                # 使用集气瓶的缩放配置
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                # 应用物品缩放和舞台缩放
                total_scale = item_scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 保持旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(x), int(y)))
                self.screen.blit(image, rect)
            return

        item_scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)

        display_item_name = item_name
        if item_name == '镊子' and self.interaction_manager.tweezers_has_cotton:
            display_item_name = '镊子夹棉花'

        # 处理小木条火星状态切换（拖拽时索引为-1）
        if item_name == '小木条':
            if self.interaction_manager.update_xiaomutiao_sparks_state(-1):
                display_item_name = '带火星的小木条'
            # 检测带火星的小木条与集气瓶带氧气的碰撞
            if self.interaction_manager.is_xiaomutiao_showing_sparks(-1):
                # 拖拽时的x,y是屏幕坐标，需要转换为世界坐标
                world_x = x / self.stage_scale + self.camera_x
                world_y = y / self.stage_scale + self.camera_y
                collision_pos = self.interaction_manager.check_sparks_xiaomutiao_gas_jar_oxygen_collision(
                    self.stage_items, -1, (world_x, world_y)
                )
                # 检测到碰撞时设置标志
                if collision_pos is not None:
                    self.sparks_xiaomutiao_has_collided = True

        if f'{display_item_name}_stage' in self.item_images or display_item_name in self.item_images:
            # 应用物品缩放和舞台缩放
            self._draw_item_image_scaled(display_item_name, x, y, scale=item_scale,
                                 flame_effect=(item_name == '火柴棍'))

            if item_name == '酒精灯瓶' and self.dragged_lit_bottle:
                self._draw_flame_effect(int(x) - 10 * self.stage_scale, int(y) - 80 * self.stage_scale)

            # 拖拽时如果小木条已点燃，在判定中心绘制火焰特效（仅在未切换为火星图片时显示）
            if item_name == '小木条' and self.interaction_manager.is_xiaomutiao_lit(-1):
                # 只有在未显示火星图片时才显示火焰
                if not self.interaction_manager.is_xiaomutiao_showing_sparks(-1):
                    self._draw_flame_effect(int(x), int(y) + 230 * self.stage_scale)
        else:
            # 应用舞台缩放
            icon_size = int(80 * item_scale * self.stage_scale)
            icon_x = int(x) - icon_size // 2
            icon_y = int(y) - icon_size // 2
            self._draw_default_icon(category_name, icon_x, icon_y, icon_size)

    def _draw_stage_items(self):
        """绘制舞台上的物品"""
        for i, item in enumerate(self.stage_items):
            if self._is_item_in_animation(i):
                # 特殊处理蒸馏水瓶旋转动画
                if item[1] == '蒸馏水瓶' and self.anim_manager.is_animation_active(AnimationManager.TYPE_DISTILLED_WATER_ROTATE):
                    self._draw_rotated_distilled_water(i, item)
                    continue
                continue

            self._draw_single_stage_item(i, item)

    def _draw_rotated_distilled_water(self, i: int, item: tuple) -> None:
        """绘制旋转中的蒸馏水瓶（以旋转点为中心）"""
        category_name, item_name, x, y = item

        # 获取动画信息
        anim = self.anim_manager._animations.get(AnimationManager.TYPE_DISTILLED_WATER_ROTATE)
        if not anim:
            return

        rotation = anim.get('rotation', 0)
        rotation_center = anim.get('rotation_center', (x - 28, y - 105))

        # 当旋转到90°时播放音效并切换集气瓶
        if rotation >= 89.5 and not anim.get('sound_played', False):
            anim['sound_played'] = True
            if hasattr(self, 'put_in_water_sound') and self.put_in_water_sound:
                self.put_in_water_sound.play()
            # 将集气瓶切换为集气瓶水
            self._switch_gas_jar_to_water()

        # 将旋转中心转换为屏幕坐标
        rot_center_screen_x, rot_center_screen_y = self._world_to_screen(rotation_center[0], rotation_center[1])

        # 获取蒸馏水瓶图片
        if '蒸馏水瓶' in self.item_images:
            image = self.item_images['蒸馏水瓶']
            scale = self.ITEM_SCALE_CONFIG.get('蒸馏水瓶', 1.0)
            total_scale = scale * self.stage_scale

            # 缩放图片
            if total_scale != 1.0:
                new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                image = pygame.transform.scale(image, new_size)

            # 旋转图片
            if rotation != 0:
                # 创建旋转后的图片
                rotated_image = pygame.transform.rotate(image, rotation)
                # 以旋转点为中心绘制
                # 计算图片相对于旋转中心的偏移
                img_rect = image.get_rect()
                # 蒸馏水瓶中心相对于旋转中心的偏移（世界坐标）
                offset_x_world = x - rotation_center[0]
                offset_y_world = y - rotation_center[1]
                # 转换为屏幕坐标偏移
                offset_x_screen = offset_x_world * self.stage_scale
                offset_y_screen = offset_y_world * self.stage_scale
                # 旋转后的偏移
                rad = math.radians(-rotation)  # Pygame旋转方向与数学相反
                new_offset_x = offset_x_screen * math.cos(rad) - offset_y_screen * math.sin(rad)
                new_offset_y = offset_x_screen * math.sin(rad) + offset_y_screen * math.cos(rad)
                # 计算绘制位置
                draw_x = rot_center_screen_x + new_offset_x
                draw_y = rot_center_screen_y + new_offset_y

                rect = rotated_image.get_rect(center=(int(draw_x), int(draw_y)))
                self.screen.blit(rotated_image, rect)
            else:
                # 不旋转时，以蒸馏水瓶中心绘制
                screen_x, screen_y = self._world_to_screen(x, y)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
        else:
            # 绘制默认图标
            item_scale = self.ITEM_SCALE_CONFIG.get('蒸馏水瓶', 1.0)
            icon_size = int(80 * item_scale * self.stage_scale)
            screen_x, screen_y = self._world_to_screen(x, y)
            icon_x = int(screen_x) - icon_size // 2
            icon_y = int(screen_y) - icon_size // 2
            self._draw_default_icon(category_name, icon_x, icon_y, icon_size)

    def _switch_gas_jar_to_water(self) -> None:
        """将舞台上的集气瓶切换为集气瓶水"""
        # 加载集气瓶水图片（如果尚未加载）
        if '集气瓶水' not in self.item_images:
            try:
                import os
                current_dir = os.path.dirname(os.path.abspath(__file__))
                project_root = os.path.abspath(os.path.join(current_dir, '..', '..'))
                gas_jar_water_path = os.path.join(project_root, 'assets', 'image', 'fanyingrongqi', 'jiqiping', 'jiqipingshui.png')
                if os.path.exists(gas_jar_water_path):
                    self.item_images['集气瓶水'] = pygame.image.load(gas_jar_water_path)
            except pygame.error:
                pass

        # 查找并替换集气瓶
        for i, item in enumerate(self.stage_items):
            category_name, item_name, x, y = item
            if item_name == '集气瓶':
                self.stage_items[i] = (category_name, '集气瓶水', x, y)
                break

    def _draw_single_stage_item(self, i: int, item: tuple) -> None:
        """绘制单个舞台物品"""
        category_name, item_name, x, y = item

        # 应用相机偏移和舞台缩放
        screen_x, screen_y = self._world_to_screen(x, y)

        # 处理集气瓶水的特殊绘制
        if item_name == '集气瓶水':
            if '集气瓶水' in self.item_images:
                image = self.item_images['集气瓶水']
                scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)  # 使用集气瓶的缩放配置
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            else:
                # 如果图片未加载，显示默认图标
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                icon_size = int(80 * item_scale * self.stage_scale)
                icon_x = int(screen_x) - icon_size // 2
                icon_y = int(screen_y) - icon_size // 2
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)
            return

        # 处理集气瓶水_旋转的特殊绘制（旋转180°）
        if item_name == '集气瓶水_旋转':
            if '集气瓶水_旋转' in self.item_images:
                image = self.item_images['集气瓶水_旋转']
                scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)  # 使用集气瓶的缩放配置
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            else:
                # 如果图片未加载，显示默认图标
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                icon_size = int(80 * item_scale * self.stage_scale)
                icon_x = int(screen_x) - icon_size // 2
                icon_y = int(screen_y) - icon_size // 2
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)
            return

        # 处理集气瓶带水加盖_旋转的特殊绘制（旋转180°）
        if item_name == '集气瓶带水加盖_旋转':
            if '集气瓶带水加盖_旋转' in self.item_images:
                image = self.item_images['集气瓶带水加盖_旋转']
                scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)  # 使用集气瓶的缩放配置
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            else:
                # 如果图片未加载，显示默认图标
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                icon_size = int(80 * item_scale * self.stage_scale)
                icon_x = int(screen_x) - icon_size // 2
                icon_y = int(screen_y) - icon_size // 2
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)
            return

        # 处理集气瓶带氧气_旋转的特殊绘制（旋转180°）
        if item_name == '集气瓶带氧气_旋转':
            if '集气瓶带氧气_旋转' in self.item_images:
                image = self.item_images['集气瓶带氧气_旋转']
                scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)  # 使用集气瓶的缩放配置
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            else:
                # 如果图片未加载，显示默认图标
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                icon_size = int(80 * item_scale * self.stage_scale)
                icon_x = int(screen_x) - icon_size // 2
                icon_y = int(screen_y) - icon_size // 2
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)
            return

        # 处理集气瓶带氧气加盖_旋转的特殊绘制（旋转180°）
        if item_name == '集气瓶带氧气加盖_旋转':
            if '集气瓶带氧气加盖_旋转' in self.item_images:
                image = self.item_images['集气瓶带氧气加盖_旋转']
                scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)  # 使用集气瓶的缩放配置
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            else:
                # 如果图片未加载，显示默认图标
                item_scale = self.ITEM_SCALE_CONFIG.get('集气瓶', 1.0)
                icon_size = int(80 * item_scale * self.stage_scale)
                icon_x = int(screen_x) - icon_size // 2
                icon_y = int(screen_y) - icon_size // 2
                self._draw_default_icon(category_name, icon_x, icon_y, icon_size)
            return

        # 处理黑色药匙的特殊绘制（动画后的药匙）
        if item_name == '药匙_黑':
            if '药匙_黑' in self.item_images:
                image = self.item_images['药匙_黑']
                # 获取药匙_黑的缩放配置
                scale = self.ITEM_SCALE_CONFIG.get('药匙_黑', 1.0)
                # 应用物品缩放和舞台缩放
                total_scale = scale * self.stage_scale
                if total_scale != 1.0:
                    new_size = (int(image.get_width() * total_scale), int(image.get_height() * total_scale))
                    image = pygame.transform.scale(image, new_size)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            return

        # 处理玻璃片_旋转的特殊绘制（旋转180°）
        if item_name == '玻璃片_旋转':
            if '玻璃片_旋转' in self.item_images:
                image = self.item_images['玻璃片_旋转']
                # 应用舞台缩放
                if self.stage_scale != 1.0:
                    new_size = (int(image.get_width() * self.stage_scale), int(image.get_height() * self.stage_scale))
                    image = pygame.transform.scale(image, new_size)
                # 旋转180°
                image = pygame.transform.rotate(image, 180)
                rect = image.get_rect(center=(int(screen_x), int(screen_y)))
                self.screen.blit(image, rect)
            return

        # 处理小木条火星状态切换
        display_item_name = item_name
        if item_name == '小木条' and i is not None:
            # 更新火星状态并检查是否应该显示火星图片
            if self.interaction_manager.update_xiaomutiao_sparks_state(i):
                display_item_name = '带火星的小木条'
            # 检测带火星的小木条与集气瓶带氧气的碰撞
            if self.interaction_manager.is_xiaomutiao_showing_sparks(i):
                collision_pos = self.interaction_manager.check_sparks_xiaomutiao_gas_jar_oxygen_collision(
                    self.stage_items, i, (x, y)
                )
                # 检测到碰撞时设置标志
                if collision_pos is not None:
                    self.sparks_xiaomutiao_has_collided = True

        if f'{display_item_name}_stage' in self.item_images or display_item_name in self.item_images:
            scale = self.ITEM_SCALE_CONFIG.get(item_name, 1.0)
            flame_effect = (item_name == '火柴棍')

            # 应用舞台缩放到绘制
            self._draw_item_image_scaled(display_item_name, screen_x, screen_y, scale=scale, flame_effect=flame_effect)

            # 火柴棍燃烧末期添加颜色变化（变暗/变灰）
            if item_name == '火柴棍':
                burn_progress = self.anim_manager.get_match_stick_burn_progress()
                if burn_progress > 0.5:  # 燃烧过半后开始变暗
                    self._draw_match_stick_burn_overlay(int(screen_x), int(screen_y), burn_progress)

            # 小木条点燃时在判定中心绘制火焰特效（仅在未切换为火星图片时显示）
            if item_name == '小木条' and self.interaction_manager.is_xiaomutiao_lit(i):
                # 只有在未显示火星图片时才显示火焰
                if not self.interaction_manager.is_xiaomutiao_showing_sparks(i):
                    # 小木条判定中心位置（y + 230像素，往下移动120像素）
                    self._draw_flame_effect(int(screen_x), int(screen_y) + 230 * self.stage_scale)

            if item_name == '酒精灯瓶' and self.interaction_manager.is_item_lit(i):
                self._draw_flame_effect(int(screen_x) - 10 * self.stage_scale, int(screen_y) - 80 * self.stage_scale)
        else:
            icon_size = int(80 * self.stage_scale)
            icon_x = int(screen_x) - icon_size // 2
            icon_y = int(screen_y) - icon_size // 2
            self._draw_default_icon(category_name, icon_x, icon_y, icon_size)

    def _draw_match_stick_burn_overlay(self, x: int, y: int, progress: float) -> None:
        """
        绘制火柴棍燃烧末期的颜色变化覆盖层
        从燃烧过半开始逐渐变暗、变灰，按照火柴形状绘制
        
        Args:
            x, y: 火柴棍位置
            progress: 燃烧进度 (0.5 - 1.0)
        """
        # 计算覆盖层的强度和颜色
        # progress 从 0.5 到 1.0，映射到 0 到 1
        intensity = (progress - 0.5) * 2  # 0.0 到 1.0

        # 获取火柴棍图片
        if '火柴棍_stage' in self.item_images:
            stick_image = self.item_images['火柴棍_stage']
        elif '火柴棍' in self.item_images:
            stick_image = self.item_images['火柴棍']
        else:
            return

        # 创建与火柴图片相同大小的覆盖层
        stick_width = stick_image.get_width()
        stick_height = stick_image.get_height()
        overlay = pygame.Surface((stick_width, stick_height), pygame.SRCALPHA)

        # 增强颜色变化效果
        gray_value = int(60 - 40 * intensity)  # 60 到 20，越来越深
        alpha = int(120 + 100 * intensity)  # 120 到 220，越来越不透明

        # 填充覆盖层
        overlay.fill((gray_value, gray_value, gray_value, alpha))

        # 使用火柴图片的遮罩，只保留火柴形状的部分
        # 创建火柴图片的副本用于生成遮罩
        stick_copy = stick_image.copy()
        # 将火柴图片转换为灰度作为遮罩（非透明部分为白色，透明部分为黑色）
        mask_surface = pygame.Surface((stick_width, stick_height), pygame.SRCALPHA)
        mask_surface.blit(stick_copy, (0, 0))
        
        # 使用 SRCALPHA 和 BLEND_RGBA_MULT 模式，只保留火柴形状
        overlay.blit(mask_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # 绘制覆盖层，位置与火柴棍图片对齐
        rect = overlay.get_rect(center=(x, y))
        self.screen.blit(overlay, rect)

    def _draw_flame_effect(self, x: int, y: int) -> None:
        """绘制火焰特效"""
        current_time = pygame.time.get_ticks()

        flame_colors = [
            (255, 255, 100),
            (255, 200, 50),
            (255, 150, 50),
            (255, 100, 50),
            (255, 50, 50),
        ]

        flame_base_x = x + 10
        flame_base_y = y + 10

        for i in range(5):
            size_variation = math.sin(current_time / 100 + i) * 5
            flame_size = 15 + size_variation + i * 3

            offset_x = math.sin(current_time / 150 + i * 0.5) * 3
            offset_y = math.cos(current_time / 120 + i * 0.3) * 3 - i * 5

            flame_x = flame_base_x + offset_x
            flame_y = flame_base_y + offset_y

            color = flame_colors[i % len(flame_colors)]
            pygame.draw.ellipse(self.screen, color,
                              (flame_x - flame_size // 2, flame_y - flame_size,
                               flame_size, flame_size * 1.5))

        pygame.draw.ellipse(self.screen, (255, 255, 200),
                          (flame_base_x - 5, flame_base_y - 15, 10, 15))

    def _draw_trash_can(self, current_height):
        """绘制垃圾桶"""
        trash_can_x = self.trash_can_pos[0]
        trash_can_y = current_height - 80

        pygame.draw.rect(self.screen, (80, 80, 90),
                       (trash_can_x - self.trash_can_radius, trash_can_y - self.trash_can_radius,
                        self.trash_can_radius * 2, self.trash_can_radius * 2),
                       border_radius=5)

        if self.trash_can_open:
            pygame.draw.rect(self.screen, (100, 100, 110),
                           (trash_can_x - self.trash_can_radius - 5, trash_can_y - self.trash_can_radius - 10,
                            self.trash_can_radius * 2 + 10, 15),
                           border_radius=3)
        else:
            pygame.draw.rect(self.screen, (100, 100, 110),
                           (trash_can_x - self.trash_can_radius, trash_can_y - self.trash_can_radius,
                            self.trash_can_radius * 2, 15),
                           border_radius=3)

        pygame.draw.line(self.screen, (150, 150, 150),
                       (trash_can_x - 15, trash_can_y - 10),
                       (trash_can_x + 15, trash_can_y - 10), 2)
        pygame.draw.line(self.screen, (150, 150, 150),
                       (trash_can_x - 10, trash_can_y - 5),
                       (trash_can_x - 10, trash_can_y + 15), 2)
        pygame.draw.line(self.screen, (150, 150, 150),
                       (trash_can_x + 10, trash_can_y - 5),
                       (trash_can_x + 10, trash_can_y + 15), 2)
        pygame.draw.line(self.screen, (150, 150, 150),
                       (trash_can_x - 10, trash_can_y + 15),
                       (trash_can_x + 10, trash_can_y + 15), 2)

    def _get_clicked_item(self, mouse_pos, item_display_rect, items):
        """获取点击的物品"""
        grid_cols = 2
        item_box_size = 130
        item_spacing = 10
        item_width = item_box_size + item_spacing
        item_height = item_width

        for i, (category_name, item_name) in enumerate(items):
            col = i % grid_cols
            row = i // grid_cols
            item_x = item_display_rect.x + 15 + col * item_width
            item_y = item_display_rect.y + 15 + row * item_height

            item_rect = pygame.Rect(
                item_x, item_y,
                item_box_size, item_box_size
            )

            if item_rect.collidepoint(mouse_pos):
                return (category_name, item_name)

        return None

    def save_experiment(self) -> dict:
        """保存当前实验状态"""
        return {
            'stage_items': self.stage_items.copy(),
            'camera_x': self.camera_x,
            'camera_y': self.camera_y,
            'spoon_on_kmno4_bottle': self.interaction_manager.spoon_on_kmno4_bottle.copy(),
            'lit_alcohol_lamp_bottles': self.interaction_manager.lit_alcohol_lamp_bottles.copy()
        }

    def load_experiment(self, saved_state: dict) -> None:
        """加载保存的实验状态"""
        self.stage_items = saved_state.get('stage_items', []).copy()
        self.camera_x = saved_state.get('camera_x', 0)
        self.camera_y = saved_state.get('camera_y', 0)
        self.interaction_manager.spoon_on_kmno4_bottle = saved_state.get('spoon_on_kmno4_bottle', {}).copy()
        self.interaction_manager.lit_alcohol_lamp_bottles = saved_state.get('lit_alcohol_lamp_bottles', []).copy()

    def clear_experiment(self) -> None:
        """清空实验状态"""
        self.stage_items = []
        self.camera_x = 0
        self.camera_y = 0
        self.interaction_manager.spoon_on_kmno4_bottle = {}
        self.interaction_manager.lit_alcohol_lamp_bottles = []
        # 重置其他状态
        self.interaction_manager.tweezers_has_cotton = False
        self.interaction_manager.tweezers_cotton_offset = (0, 0)
        self.interaction_manager.spoon_locked = False
        self.interaction_manager.spoon_locked_pos = None
        self.interaction_manager.spoon_attached_bottle_index = -1

    def _get_resource_path(self, relative_path: str) -> str:
        """获取资源文件的绝对路径（支持打包后的 exe）"""
        try:
            # PyInstaller 创建临时文件夹，将路径存储在 _MEIPASS 中
            base_path = sys._MEIPASS
        except Exception:
            # 正常的开发环境
            base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        return os.path.join(base_path, relative_path)

    def _load_template_images(self) -> None:
        """加载模板预览图片"""
        try:
            template_path = self._get_resource_path('assets/image/moban/Experiment1.png')
            if os.path.exists(template_path):
                image = pygame.image.load(template_path).convert_alpha()
                # 缩放为预览大小（200x150）
                self.template_images['Experiment1'] = pygame.transform.scale(image, (200, 150))
                logger.info(f"模板图片加载成功: {template_path}")
            else:
                logger.warning(f"模板图片不存在: {template_path}")
        except Exception as e:
            logger.warning(f"加载模板图片失败: {e}")

    def _draw_template_window(self) -> None:
        """绘制模板选择窗口"""
        if not self.show_template_window:
            return

        # 窗口尺寸和位置（居中）
        window_width = 500
        window_height = 400
        window_x = (self.screen.get_width() - window_width) // 2
        window_y = (self.screen.get_height() - window_height) // 2

        # 绘制窗口背景（半透明遮罩）
        overlay = pygame.Surface((self.screen.get_width(), self.screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        # 绘制窗口背景
        pygame.draw.rect(self.screen, (50, 50, 60),
                        (window_x, window_y, window_width, window_height),
                        border_radius=10)
        pygame.draw.rect(self.screen, (0, 150, 255),
                        (window_x, window_y, window_width, window_height),
                        width=2, border_radius=10)

        # 绘制标题
        self._draw_text('选择实验模板', 24, (0, 150, 255),
                       window_x + window_width // 2, window_y + 30)

        # 绘制模板1
        template_x = window_x + 50
        template_y = window_y + 80
        template_rect = pygame.Rect(template_x, template_y, 200, 150)

        # 绘制模板边框
        pygame.draw.rect(self.screen, (100, 100, 110), template_rect, border_radius=5)
        pygame.draw.rect(self.screen, (0, 150, 255), template_rect, width=2, border_radius=5)

        # 绘制模板预览图
        if 'Experiment1' in self.template_images:
            self.screen.blit(self.template_images['Experiment1'], template_rect)

        # 绘制模板名称
        self._draw_text('实验室制取氧气', 16, (200, 200, 200),
                       template_x + 100, template_y + 165)

        # 保存模板1的点击区域
        self.template1_rect = template_rect

        # 绘制关闭按钮
        close_btn_rect = pygame.Rect(window_x + window_width - 80, window_y + window_height - 50, 60, 30)
        pygame.draw.rect(self.screen, (100, 100, 110), close_btn_rect, border_radius=5)
        self._draw_text('关闭', 14, (200, 200, 200), close_btn_rect.centerx, close_btn_rect.centery)
        self.template_close_rect = close_btn_rect

    def _handle_template_click(self, mouse_pos: tuple) -> bool:
        """处理模板窗口的点击事件"""
        if not self.show_template_window:
            return False

        # 检查是否点击关闭按钮
        if hasattr(self, 'template_close_rect') and self.template_close_rect.collidepoint(mouse_pos):
            self.show_template_window = False
            return True

        # 检查是否点击模板1
        if hasattr(self, 'template1_rect') and self.template1_rect.collidepoint(mouse_pos):
            self._load_template_1()
            self.show_template_window = False
            return True

        return False

    def _load_template_1(self) -> None:
        """加载实验模板1的器材摆放"""
        # 清空当前实验
        self.clear_experiment()

        # 根据图片中的位置摆放器材（考虑物品缩放，避免重叠）
        # 左侧区域（铁架台和试管）
        # 铁架台 - 最左侧（缩放4.0，最大，宽度约480）
        self.stage_items.append(('辅助器材', '铁架台', 250, 400))
        # 试管 - 铁架台右侧（缩放1.5，宽度约180）
        self.stage_items.append(('反应容器', '试管', 520, 360))
        # 蒸馏水 - 放置在指定位置 (360, 388)
        self.stage_items.append(('液体药品', '蒸馏水', 360, 388))
        # 中上区域（棉花、高锰酸钾、药匙）
        # 棉花 - 左上（默认大小，宽度约120）
        self.stage_items.append(('辅助器材', '棉花', 650, 200))
        # 高锰酸钾瓶 - 中上（默认大小，宽度约120）
        self.stage_items.append(('固体药品', '高锰酸钾', 650, 420))
        # 药匙 - 右上（缩放1.5，较长，宽度约180）
        self.stage_items.append(('辅助器材', '药匙', 750, 80))

        # 中中区域（橡胶塞、导管、集气瓶、玻璃片、小木条）
        # 橡胶塞 - 左中（缩放0.6，很小，宽度约72）
        self.stage_items.append(('辅助器材', '橡胶塞', 520, 100))
        # 导管 - 中左（默认大小，宽度约120）
        self.stage_items.append(('辅助器材', '导管', 1250, 0))
        # 集气瓶 - 中中（默认大小，宽度约120）
        self.stage_items.append(('反应容器', '集气瓶', 870, 370))
        # 玻璃片 - 右中（默认大小，扁平，宽度约120）
        self.stage_items.append(('辅助器材', '玻璃片', 900, 550))
        # 小木条 - 右中（缩放2.0，较长，宽度约240）
        self.stage_items.append(('辅助器材', '小木条', 1075, 320))

        # 右上区域（热毛巾、镊子）
        # 镊子 - 右上
        self.stage_items.append(('辅助器材', '镊子', 1250, 200))
        # 热毛巾 - 右上（默认大小，宽度约120）
        self.stage_items.append(('辅助器材', '热毛巾', 1250, 400))

        # 下方区域（水槽、火柴、酒精灯）
        # 水槽 - 中下（缩放2.5，较大，宽度约300）
        self.stage_items.append(('辅助器材', '水槽', 790, 750))
        # 火柴 - 右下（默认大小，宽度约120）
        self.stage_items.append(('辅助器材', '火柴', 1250, 550))
        # 酒精灯 - 右下（默认大小，宽度约120）
        self.stage_items.append(('辅助器材', '酒精灯', 1250, 785))
