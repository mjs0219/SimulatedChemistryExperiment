class Settings:
    def __init__(self):
        """初始化设置"""
        # 初始窗口大小
        self.WIDTH, self.HEIGHT = 1400, 900

        # 物品栏固定宽度（基于初始窗口大小的30%计算）
        self.ITEM_BAR_WIDTH = int(self.WIDTH * 0.3)

        # 默认设置
        self.fullscreen = False
        self.fps = 60
        self.sound = True
        self.dev_mode = False  # 开发者模式，默认关闭

    def toggle_fullscreen(self):
        """切换全屏模式"""
        self.fullscreen = not self.fullscreen

    def cycle_fps(self):
        """循环切换帧数"""
        if self.fps == 30:
            self.fps = 60
        elif self.fps == 60:
            self.fps = 120
        else:
            self.fps = 30

    def toggle_sound(self):
        """切换音效"""
        self.sound = not self.sound

    def toggle_dev_mode(self):
        """切换开发者模式"""
        self.dev_mode = not self.dev_mode

    def get_settings(self):
        """获取设置字典"""
        return {
            'fullscreen': self.fullscreen,
            'fps': self.fps,
            'sound': self.sound,
            'dev_mode': self.dev_mode
        }
