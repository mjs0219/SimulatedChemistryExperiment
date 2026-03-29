import pygame
import sys
import ctypes
import os
import subprocess
from .ui import Button, TextRenderer
from .settings import Settings
from .constants import WHITE, BLACK, GRAY, LIGHT_GRAY, BLUE, RED
from .components.lab import LabPage
from .logger import logger

class ChemicalExperimentSimulator:
    def __init__(self):
        # 初始化pygame
        pygame.init()
        # 初始化音频模块
        try:
            pygame.mixer.init()
        except Exception:
            pass
        
        # 配置中文显示
        self._setup_chinese_font()
        
        # 初始化设置
        self.settings = Settings()
        
        # 页面状态
        self.current_page = 'main'  # main, settings, about, lab
        
        # 退出确认弹窗状态
        self.show_exit_confirm = False

        # 保存实验确认弹窗状态
        self.show_save_confirm = False
        
        # 保存的实验状态
        self.saved_experiment = None
        
        # 创建窗口
        self.screen = pygame.display.set_mode(
            (self.settings.WIDTH, self.settings.HEIGHT),
            pygame.RESIZABLE
        )
        pygame.display.set_caption('化学实验模拟')

        # 设置窗口图标
        self._setup_window_icon()
        
        # 时钟
        self.clock = pygame.time.Clock()
        
        # 文本渲染器
        self.text_renderer = TextRenderer(self.font_path)
        
        # 按钮列表
        self.main_buttons = []
        self.settings_buttons = []
        self.about_buttons = []
        self.lab_buttons = []
        
        # 初始化实验室页面
        self.lab_page = LabPage(self.screen, self.font_path)
        
        # 初始化
        self._adjust_buttons()
    
    def _setup_chinese_font(self):
        """设置中文字体"""
        pygame.font.init()
        try:
            # 尝试加载黑体
            self.font_path = pygame.font.match_font('simhei')
            if not self.font_path:
                # 如果没有黑体，使用默认字体
                self.font_path = pygame.font.get_default_font()
        except Exception as e:
            logger.warning(f"字体加载失败: {e}")
            self.font_path = pygame.font.get_default_font()

    def _setup_window_icon(self):
        """设置窗口图标"""
        try:
            # 获取图标路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.abspath(os.path.join(current_dir, '..'))
            icon_path = os.path.join(project_root, 'assets', 'icon', 'icon.ico')

            # 如果 .ico 文件不存在，尝试使用 .png
            if not os.path.exists(icon_path):
                icon_path = os.path.join(project_root, 'assets', 'icon', 'icon.png')

            if os.path.exists(icon_path):
                # 加载图标
                icon = pygame.image.load(icon_path)
                # 设置窗口图标
                pygame.display.set_icon(icon)

                # 使用 Windows API 设置任务栏图标（解决 Windows 上 pygame 图标不显示的问题）
                self._set_windows_taskbar_icon(icon_path)

                logger.info(f"窗口图标设置成功: {icon_path}")
            else:
                logger.warning(f"图标文件不存在: {icon_path}")
        except Exception as e:
            logger.warning(f"设置窗口图标失败: {e}")

    def _set_windows_taskbar_icon(self, icon_path):
        """使用 Windows API 设置任务栏图标"""
        try:
            # 获取窗口句柄
            hwnd = pygame.display.get_wm_info()['window']

            # 加载图标
            hicon = ctypes.windll.user32.LoadImageW(
                None,
                icon_path,
                1,  # IMAGE_ICON
                0,
                0,
                0x00000010  # LR_LOADFROMFILE
            )

            if hicon:
                # 设置窗口大图标和小图标
                ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 1, hicon)  # WM_SETICON, ICON_BIG
                ctypes.windll.user32.SendMessageW(hwnd, 0x0080, 0, hicon)  # WM_SETICON, ICON_SMALL
                logger.info("Windows 任务栏图标设置成功")
        except Exception as e:
            logger.warning(f"设置 Windows 任务栏图标失败: {e}")

    def _adjust_buttons(self):
        """根据当前窗口大小调整按钮位置和大小"""
        current_width, current_height = self.screen.get_size()
        
        # 主页面按钮
        self.main_buttons = [
            Button(current_width * 0.375, current_height * 0.333, current_width * 0.25, current_height * 0.1, 
                  '进入实验室', BLUE, (0, 0, 200), WHITE, self.font_path),
            Button(current_width * 0.1875, current_height * 0.5, current_width * 0.1875, current_height * 0.083, 
                  '设置', GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button(current_width * 0.40625, current_height * 0.5, current_width * 0.1875, current_height * 0.083, 
                  '关于', GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button(current_width * 0.625, current_height * 0.5, current_width * 0.1875, current_height * 0.083, 
                  '退出', RED, (200, 0, 0), WHITE, self.font_path)
        ]
        
        # 设置页面按钮
        button_width = current_width * 0.25
        button_height = current_height * 0.083

        self.settings_buttons = [
            Button(current_width * 0.0625, current_height * 0.083, current_width * 0.0625, current_height * 0.083,
                  '←', GRAY, LIGHT_GRAY, BLACK, self.font_path),  # 返回按钮
            Button((current_width - button_width) // 2, current_height * 0.2, button_width, button_height,
                  f'窗口显示: {"全屏" if self.settings.fullscreen else "窗口"}',
                  GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button((current_width - button_width) // 2, current_height * 0.32, button_width, button_height,
                  f'帧数: {self.settings.fps}',
                  GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button((current_width - button_width) // 2, current_height * 0.44, button_width, button_height,
                  f'音效: {"开启" if self.settings.sound else "关闭"}',
                  GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button((current_width - button_width) // 2, current_height * 0.56, button_width, button_height,
                  f'开发者模式: {"开启" if self.settings.dev_mode else "关闭"}',
                  GRAY, LIGHT_GRAY, BLACK, self.font_path),
            Button((current_width - button_width) // 2, current_height * 0.68, button_width, button_height,
                  '打开日志文件夹',
                  GRAY, LIGHT_GRAY, BLACK, self.font_path)
        ]
        
        # 关于页面按钮
        self.about_buttons = [
            Button(current_width * 0.0625, current_height * 0.083, current_width * 0.0625, current_height * 0.083, 
                  '←', GRAY, LIGHT_GRAY, BLACK, self.font_path)  # 返回按钮
        ]
        
        # 实验室页面按钮
        self.lab_buttons = [
            Button(current_width * 0.0625, current_height * 0.083, current_width * 0.0625, current_height * 0.083, 
                  '←', GRAY, LIGHT_GRAY, BLACK, self.font_path)  # 返回按钮
        ]
    
    def _handle_events(self):
        """处理事件"""
        current_width, current_height = self.screen.get_size()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.show_exit_confirm = True
                self._play_system_beep()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.current_page == 'main':
                        self.show_exit_confirm = True
                        self._play_system_beep()
                    elif self.current_page in ('settings', 'about'):
                        self.current_page = 'main'
                    elif self.current_page == 'lab':
                        # 实验室页面按ESC返回主界面
                        if len(self.lab_page.stage_items) > 0:
                            self.show_save_confirm = True
                            self._play_system_beep()
                        else:
                            self.current_page = 'main'
                elif event.key == pygame.K_F11:
                    # 切换全屏/窗口模式
                    self.settings.toggle_fullscreen()
                    self._apply_fullscreen_setting()
                # 将键盘事件传递给实验室页面（用于Alt键检测）
                if self.current_page == 'lab':
                    self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.KEYUP:
                # 将键盘释放事件传递给实验室页面（用于Alt键检测）
                if self.current_page == 'lab':
                    self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    mouse_pos = pygame.mouse.get_pos()
                    
                    # 处理退出确认弹窗
                    if self.show_exit_confirm:
                        # 计算弹窗按钮位置
                        popup_width = min(current_width * 0.4, 400)
                        popup_height = min(current_height * 0.3, 200)
                        popup_x = (current_width - popup_width) // 2
                        popup_y = (current_height - popup_height) // 2
                        button_width = popup_width * 0.3
                        button_height = popup_height * 0.25
                        button_y = popup_y + popup_height * 0.6
                        
                        # 创建临时按钮用于检测点击
                        confirm_button = Button(
                            popup_x + popup_width * 0.2, button_y, button_width, button_height, 
                            '确认', RED, (200, 0, 0), WHITE, self.font_path
                        )
                        cancel_button = Button(
                            popup_x + popup_width * 0.5, button_y, button_width, button_height, 
                            '取消', GRAY, LIGHT_GRAY, BLACK, self.font_path
                        )
                        
                        if confirm_button.is_clicked(mouse_pos):
                            return False
                        elif cancel_button.is_clicked(mouse_pos):
                            self.show_exit_confirm = False
                    # 处理保存实验确认弹窗
                    elif self.show_save_confirm:
                        # 计算弹窗按钮位置
                        popup_width = min(current_width * 0.5, 500)
                        popup_height = min(current_height * 0.35, 250)
                        popup_x = (current_width - popup_width) // 2
                        popup_y = (current_height - popup_height) // 2
                        button_width = popup_width * 0.25
                        button_height = popup_height * 0.2
                        button_y = popup_y + popup_height * 0.65
                        
                        # 创建临时按钮用于检测点击
                        save_button = Button(
                            popup_x + popup_width * 0.15, button_y, button_width, button_height, 
                            '保存', BLUE, (0, 0, 200), WHITE, self.font_path
                        )
                        no_save_button = Button(
                            popup_x + popup_width * 0.425, button_y, button_width, button_height, 
                            '不保存', GRAY, LIGHT_GRAY, BLACK, self.font_path
                        )
                        cancel_button = Button(
                            popup_x + popup_width * 0.7, button_y, button_width, button_height, 
                            '取消', GRAY, LIGHT_GRAY, BLACK, self.font_path
                        )
                        
                        if save_button.is_clicked(mouse_pos):
                            # 保存实验状态
                            self.saved_experiment = self.lab_page.save_experiment()
                            self.show_save_confirm = False
                            self.current_page = 'main'
                        elif no_save_button.is_clicked(mouse_pos):
                            # 不保存，清空实验状态
                            self.saved_experiment = None
                            self.lab_page.clear_experiment()
                            self.show_save_confirm = False
                            self.current_page = 'main'
                        elif cancel_button.is_clicked(mouse_pos):
                            # 取消返回
                            self.show_save_confirm = False
                    # 处理主页面按钮
                    elif self.current_page == 'main':
                        for button in self.main_buttons:
                            if button.is_clicked(mouse_pos):
                                if button.text == '进入实验室':
                                    self.current_page = 'lab'
                                    # 如果有保存的实验状态，恢复它
                                    if self.saved_experiment is not None:
                                        self.lab_page.load_experiment(self.saved_experiment)
                                elif button.text == '设置':
                                    self.current_page = 'settings'
                                    # 更新设置按钮文本
                                    self._adjust_buttons()
                                elif button.text == '关于':
                                    self.current_page = 'about'
                                elif button.text == '退出':
                                    self.show_exit_confirm = True
                                    self._play_system_beep()
                    # 处理设置页面按钮
                    elif self.current_page == 'settings':
                        for button in self.settings_buttons:
                            if button.is_clicked(mouse_pos):
                                if button.text == '←':
                                    self.current_page = 'main'
                                elif button.text.startswith('窗口显示:'):
                                    self.settings.toggle_fullscreen()
                                    self._apply_fullscreen_setting()
                                elif button.text.startswith('帧数:'):
                                    # 循环切换帧数
                                    self.settings.cycle_fps()
                                    self._adjust_buttons()
                                elif button.text.startswith('音效:'):
                                    self.settings.toggle_sound()
                                    self._adjust_buttons()
                                elif button.text.startswith('开发者模式:'):
                                    self.settings.toggle_dev_mode()
                                    self._adjust_buttons()
                                elif button.text == '打开日志文件夹':
                                    self._open_logs_folder()
                    # 处理关于页面按钮
                    elif self.current_page == 'about':
                        for button in self.about_buttons:
                            if button.is_clicked(mouse_pos):
                                if button.text == '←':
                                    self.current_page = 'main'
                    elif self.current_page == 'lab':
                        # 处理实验室页面按钮
                        for button in self.lab_buttons:
                            if button.is_clicked(mouse_pos):
                                if button.text == '←':
                                    # 如果有物品在场景中，显示保存确认弹窗
                                    if len(self.lab_page.stage_items) > 0:
                                        self.show_save_confirm = True
                                        self._play_system_beep()
                                    else:
                                        self.current_page = 'main'
                        
                        # 处理实验室页面其他事件
                        if not self.show_save_confirm:
                            self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.MOUSEMOTION:
                # 处理鼠标移动事件
                if self.current_page == 'lab':
                    self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.MOUSEBUTTONUP:
                # 处理鼠标释放事件
                if self.current_page == 'lab':
                    self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.MOUSEWHEEL:
                # 处理滚轮事件（用于舞台缩放）
                if self.current_page == 'lab':
                    self.lab_page.handle_events(event, current_width, current_height)
            elif event.type == pygame.VIDEORESIZE:
                # 窗口大小改变时重新调整按钮位置
                self._adjust_buttons()
        return True
    
    def _apply_fullscreen_setting(self):
        """应用全屏设置"""
        if self.settings.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(
                (self.settings.WIDTH, self.settings.HEIGHT), 
                pygame.RESIZABLE
            )
        # 调整按钮
        self._adjust_buttons()

    def _play_system_beep(self):
        """播放Windows系统提示音"""
        try:
            ctypes.windll.user32.MessageBeep(0xFFFFFFFF)
        except Exception:
            pass

    def _get_logs_dir(self):
        """获取日志目录路径（支持打包后的 exe）"""
        try:
            # 如果是 PyInstaller 打包的 exe
            if getattr(sys, 'frozen', False):
                # exe 所在目录
                exe_dir = os.path.dirname(sys.executable)
                return os.path.join(exe_dir, 'logs')
            else:
                # 开发环境：项目根目录
                current_dir = os.path.dirname(os.path.abspath(__file__))
                return os.path.abspath(os.path.join(current_dir, '..', 'logs'))
        except Exception:
            # 备用方案：当前工作目录
            return os.path.join(os.getcwd(), 'logs')

    def _open_logs_folder(self):
        """打开日志文件夹"""
        try:
            # 获取日志文件夹路径
            logs_dir = self._get_logs_dir()

            # 如果日志文件夹不存在，创建它
            if not os.path.exists(logs_dir):
                os.makedirs(logs_dir, exist_ok=True)

            # 使用资源管理器打开文件夹
            subprocess.Popen(f'explorer "{logs_dir}"')
            logger.info(f"打开日志文件夹: {logs_dir}")
        except Exception as e:
            logger.error(f"打开日志文件夹失败: {e}")

    def _draw_current_page(self):
        """绘制当前页面"""
        current_width, current_height = self.screen.get_size()
        
        if self.current_page == 'main':
            # 绘制标题
            self.text_renderer.render('化学实验模拟', int(current_height * 0.08), BLUE, 
                           current_width // 2, int(current_height * 0.167), self.screen)
            # 绘制按钮
            for button in self.main_buttons:
                button.draw(self.screen)
        elif self.current_page == 'settings':
            # 绘制标题
            self.text_renderer.render('设置', int(current_height * 0.06), BLACK, 
                           current_width // 2, int(current_height * 0.167), self.screen)
            # 绘制按钮
            for button in self.settings_buttons:
                button.draw(self.screen)
        elif self.current_page == 'about':
            # 绘制标题
            self.text_renderer.render('关于', int(current_height * 0.06), BLACK, 
                           current_width // 2, int(current_height * 0.167), self.screen)
            # 绘制作者信息
            self.text_renderer.render('作者信息:', int(current_height * 0.04), BLACK, 
                           current_width // 2, int(current_height * 0.333), self.screen)
            self.text_renderer.render('708班马嘉胜', int(current_height * 0.033), BLACK, 
                           current_width // 2, int(current_height * 0.4), self.screen)
            self.text_renderer.render('AI: Trae IDE Assistant', int(current_height * 0.033), BLACK, 
                           current_width // 2, int(current_height * 0.45), self.screen)
            # 绘制GitHub链接
            self.text_renderer.render('GitHub链接:', int(current_height * 0.04), BLACK,
                           current_width // 2, int(current_height * 0.533), self.screen)
            self.text_renderer.render('https://github.com/mjs0219/SimulatedChemistryExperiment', int(current_height * 0.033), BLUE,
                           current_width // 2, int(current_height * 0.583), self.screen)
            # 绘制版本信息
            self.text_renderer.render('版本信息:', int(current_height * 0.04), BLACK, 
                           current_width // 2, int(current_height * 0.667), self.screen)
            self.text_renderer.render('当前版本: 1.0', int(current_height * 0.033), BLACK, 
                           current_width // 2, int(current_height * 0.717), self.screen)
            # 绘制返回按钮
            for button in self.about_buttons:
                button.draw(self.screen)
        elif self.current_page == 'lab':
            # 绘制实验室页面
            self.lab_page.draw(current_width, current_height, self.settings.dev_mode)

            # 绘制返回按钮
            for button in self.lab_buttons:
                button.draw(self.screen)
    
    def _create_popup_button(self, x, y, width, height, text, color, hover_color, text_color):
        """创建弹窗按钮"""
        return Button(x, y, width, height, text, color, hover_color, text_color, self.font_path)

    def _draw_popup(self, title, buttons_config, popup_width_ratio=0.4, popup_height_ratio=0.3,
                    max_width=400, max_height=200, title_height_ratio=0.2):
        """绘制通用弹窗
        
        Args:
            title: 弹窗标题文本
            buttons_config: 按钮配置列表，每项为 (text, color, hover_color, text_color, x_offset_ratio)
            popup_width_ratio: 弹窗宽度占屏幕比例
            popup_height_ratio: 弹窗高度占屏幕比例
            max_width: 弹窗最大宽度
            max_height: 弹窗最大高度
            title_height_ratio: 标题位置占弹窗高度比例
        """
        current_width, current_height = self.screen.get_size()

        # 绘制半透明背景
        overlay = pygame.Surface((current_width, current_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        # 计算弹窗尺寸和位置
        popup_width = min(current_width * popup_width_ratio, max_width)
        popup_height = min(current_height * popup_height_ratio, max_height)
        popup_x = (current_width - popup_width) // 2
        popup_y = (current_height - popup_height) // 2

        # 绘制弹窗背景
        pygame.draw.rect(self.screen, WHITE, (popup_x, popup_y, popup_width, popup_height), border_radius=10)

        # 绘制标题
        try:
            font = pygame.font.Font(self.font_path, int(popup_height * title_height_ratio))
            text_surface = font.render(title, True, BLACK)
            text_rect = text_surface.get_rect(center=(popup_x + popup_width // 2, popup_y + popup_height // 3))
            self.screen.blit(text_surface, text_rect)
        except Exception as e:
            logger.error(f"弹窗文本渲染失败: {e}")

        # 绘制按钮
        button_width = popup_width * 0.3
        button_height = popup_height * 0.25
        button_y = popup_y + popup_height * 0.6

        for text, color, hover_color, text_color, x_offset_ratio in buttons_config:
            button = self._create_popup_button(
                popup_x + popup_width * x_offset_ratio, button_y,
                button_width, button_height, text, color, hover_color, text_color
            )
            button.draw(self.screen)

        return popup_x, popup_y, popup_width, popup_height, button_width, button_height, button_y

    def _draw_exit_confirm(self):
        """绘制退出确认弹窗"""
        buttons_config = [
            ('确认', RED, (200, 0, 0), WHITE, 0.2),
            ('取消', GRAY, LIGHT_GRAY, BLACK, 0.5)
        ]
        self._draw_popup('确定要退出吗？', buttons_config)

    def _draw_save_confirm(self):
        """绘制保存实验确认弹窗"""
        current_width, current_height = self.screen.get_size()

        # 绘制半透明背景
        overlay = pygame.Surface((current_width, current_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        # 计算弹窗尺寸和位置
        popup_width = min(current_width * 0.5, 500)
        popup_height = min(current_height * 0.35, 250)
        popup_x = (current_width - popup_width) // 2
        popup_y = (current_height - popup_height) // 2

        # 绘制弹窗背景
        pygame.draw.rect(self.screen, WHITE, (popup_x, popup_y, popup_width, popup_height), border_radius=10)

        # 绘制弹窗标题
        try:
            font = pygame.font.Font(self.font_path, int(popup_height * 0.18))
            text_surface = font.render('是否保存当前实验？', True, BLACK)
            text_rect = text_surface.get_rect(center=(popup_x + popup_width // 2, popup_y + popup_height // 4))
            self.screen.blit(text_surface, text_rect)
        except Exception as e:
            logger.error(f"弹窗文本渲染失败: {e}")

        # 绘制说明文本
        try:
            font_small = pygame.font.Font(self.font_path, int(popup_height * 0.12))
            hint_surface = font_small.render('保存后下次进入实验室可继续实验', True, GRAY)
            hint_rect = hint_surface.get_rect(center=(popup_x + popup_width // 2, popup_y + popup_height // 2))
            self.screen.blit(hint_surface, hint_rect)
        except Exception as e:
            logger.error(f"弹窗提示文本渲染失败: {e}")

        # 绘制弹窗按钮
        button_width = popup_width * 0.25
        button_height = popup_height * 0.2
        button_y = popup_y + popup_height * 0.65

        # 使用通用方法创建按钮
        buttons_config = [
            ('保存', BLUE, (0, 0, 200), WHITE, 0.15),
            ('不保存', GRAY, LIGHT_GRAY, BLACK, 0.425),
            ('取消', GRAY, LIGHT_GRAY, BLACK, 0.7)
        ]

        for text, color, hover_color, text_color, x_offset_ratio in buttons_config:
            button = self._create_popup_button(
                popup_x + popup_width * x_offset_ratio, button_y,
                button_width, button_height, text, color, hover_color, text_color
            )
            button.draw(self.screen)

    def run(self):
        """主运行循环"""
        running = True
        while running:
            # 处理事件
            running = self._handle_events()
            
            # 填充背景
            self.screen.fill(WHITE)
            
            # 绘制当前页面
            self._draw_current_page()
            
            # 绘制退出确认弹窗
            if self.show_exit_confirm:
                self._draw_exit_confirm()
            
            # 绘制保存实验确认弹窗
            if self.show_save_confirm:
                self._draw_save_confirm()
            
            # 更新显示
            pygame.display.flip()
            
            # 控制帧率
            self.clock.tick(self.settings.fps)
        
        # 退出pygame
        pygame.quit()
        sys.exit()
