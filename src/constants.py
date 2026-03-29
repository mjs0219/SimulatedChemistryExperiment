# 常量定义

# 颜色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
LIGHT_GRAY = (230, 230, 230)
BLUE = (0, 0, 255)
RED = (255, 0, 0)

# 物品栏
ITEM_BAR_WIDTH_RATIO = 0.3
SEARCH_BOX_WIDTH = 200
SEARCH_BOX_HEIGHT = 30
CATEGORY_ICON_SIZE = 40
CATEGORY_SPACING = 70

# 物品展示
ITEM_DISPLAY_WIDTH = 300
ITEM_DISPLAY_HEIGHT = 450
ITEM_ICON_SIZE = 120

# 垃圾桶
TRASH_CAN_RADIUS = 30
TRASH_CAN_X = 50

# 字体大小
TITLE_FONT_SIZE = 24
SUBTITLE_FONT_SIZE = 14
TEXT_FONT_SIZE = 12

# 页面状态
PAGE_MAIN = 'main'
PAGE_SETTINGS = 'settings'
PAGE_ABOUT = 'about'
PAGE_LAB = 'lab'

# 物品分类
ITEM_CATEGORIES = [
    {'name': '反应容器', 'icon': 'flask'},
    {'name': '辅助器材', 'icon': 'bunsen'},
    {'name': '固体药品', 'icon': 'pill'},
    {'name': '液体药品', 'icon': 'drop'},
    {'name': '气体药品', 'icon': 'cloud'}
]

# 物品列表
ITEMS = {
    '反应容器': ['烧杯', '试管', '烧瓶', '量筒100ml', '量筒50ml', '集气瓶'],
    '辅助器材': ['镊子', '酒精灯', '导管', '火柴', '药匙', '玻璃片', '铁架台', '橡胶塞', '棉花', '水槽', '小木条', '热毛巾', '胶头滴管'],
    '固体药品': ['高锰酸钾', '氯酸钾', '铁粉', '氧化铜'],
    '液体药品': ['蒸馏水', '稀盐酸'],
    '气体药品': ['氧气', '二氧化碳']
}

# 开发者模式 - 设置为 True 开启碰撞箱可视化
DEV_MODE = False

# 开发者模式颜色
DEV_HITBOX_COLOR = (0, 255, 0)  # 绿色 - 物品碰撞箱
DEV_COLLISION_COLOR = (255, 0, 0)  # 红色 - 碰撞检测范围
DEV_TEXT_COLOR = (255, 255, 0)  # 黄色 - 调试文字
