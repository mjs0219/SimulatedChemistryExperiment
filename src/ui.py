import pygame


class TextRenderer:
    """文本渲染器 - 统一处理字体渲染"""

    def __init__(self, font_path):
        """初始化文本渲染器"""
        self.font_path = font_path

    def render(self, text, font_size, color, x, y, surface):
        """渲染文本，带后备字体处理

        Args:
            text: 文本内容
            font_size: 字体大小
            color: 文本颜色
            x: 文本中心x坐标
            y: 文本中心y坐标
            surface: 绘制表面
        """
        try:
            font = pygame.font.Font(self.font_path, font_size)
            text_surface = font.render(text, True, color)
        except (pygame.error, OSError):
            # 字体加载失败，使用系统默认字体
            try:
                font = pygame.font.SysFont('simhei', font_size)
                text_surface = font.render(text, True, color)
            except:
                # 如果系统字体也失败，使用pygame默认字体
                font = pygame.font.Font(None, font_size)
                text_surface = font.render(text, True, color)

        text_rect = text_surface.get_rect(center=(x, y))
        surface.blit(text_surface, text_rect)


class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color, font_path):
        """初始化按钮"""
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        # 根据按钮高度动态调整字体大小
        self.font_size = int(height * 0.5)
        # 使用统一的文本渲染器
        self._text_renderer = TextRenderer(font_path)

    def draw(self, surface):
        """绘制按钮"""
        # 检查鼠标是否悬停
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            pygame.draw.rect(surface, self.hover_color, self.rect, border_radius=5)
        else:
            pygame.draw.rect(surface, self.color, self.rect, border_radius=5)

        # 使用文本渲染器绘制文本
        self._text_renderer.render(self.text, self.font_size, self.text_color,
                                   self.rect.centerx, self.rect.centery, surface)

    def is_clicked(self, pos):
        """检查按钮是否被点击"""
        return self.rect.collidepoint(pos)
