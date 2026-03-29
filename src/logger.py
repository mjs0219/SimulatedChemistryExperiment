# 日志系统 - 统一的日志管理模块

import logging
import os
import sys
from datetime import datetime


class Logger:
    """日志管理器 - 单例模式"""

    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name='化学实验模拟', log_level=logging.DEBUG, log_to_file=True):
        """初始化日志管理器

        Args:
            name: 日志器名称
            log_level: 日志级别，默认为 DEBUG
            log_to_file: 是否写入日志文件，默认为 True
        """
        # 避免重复初始化
        if Logger._initialized:
            return

        self.logger = logging.getLogger(name)
        self.logger.setLevel(log_level)

        # 清除已有的处理器（避免重复添加）
        self.logger.handlers.clear()

        # 创建格式化器
        self.formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # 添加控制台处理器
        self._add_console_handler(log_level)

        # 添加文件处理器
        if log_to_file:
            self._add_file_handler(log_level)

        Logger._initialized = True

    def _add_console_handler(self, log_level):
        """添加控制台处理器"""
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(self.formatter)
        self.logger.addHandler(console_handler)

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

    def _add_file_handler(self, log_level):
        """添加文件处理器"""
        try:
            # 获取日志目录
            log_dir = self._get_logs_dir()
            os.makedirs(log_dir, exist_ok=True)

            # 生成日志文件名（按日期）
            log_file = os.path.join(
                log_dir,
                f"app_{datetime.now().strftime('%Y-%m-%d')}.log"
            )

            # 创建文件处理器
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(log_level)
            file_handler.setFormatter(self.formatter)
            self.logger.addHandler(file_handler)

            self.logger.info(f"日志文件路径: {log_file}")

        except Exception as e:
            # 如果文件日志创建失败，至少保留控制台日志
            self.logger.warning(f"无法创建日志文件: {e}")

    def debug(self, message):
        """记录调试信息"""
        self.logger.debug(message)

    def info(self, message):
        """记录一般信息"""
        self.logger.info(message)

    def warning(self, message):
        """记录警告信息"""
        self.logger.warning(message)

    def error(self, message):
        """记录错误信息"""
        self.logger.error(message)

    def critical(self, message):
        """记录严重错误信息"""
        self.logger.critical(message)

    def exception(self, message):
        """记录异常信息（包含堆栈跟踪）"""
        self.logger.exception(message)


# 创建全局日志实例
logger = Logger()


# 便捷函数，可以直接导入使用
def debug(message):
    """记录调试信息"""
    logger.debug(message)


def info(message):
    """记录一般信息"""
    logger.info(message)


def warning(message):
    """记录警告信息"""
    logger.warning(message)


def error(message):
    """记录错误信息"""
    logger.error(message)


def critical(message):
    """记录严重错误信息"""
    logger.critical(message)


def exception(message):
    """记录异常信息（包含堆栈跟踪）"""
    logger.exception(message)
