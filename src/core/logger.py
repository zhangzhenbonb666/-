"""日志管理"""
import logging
import os
from datetime import datetime
from src.core.constants import DEFAULT_LOG_DIR


class TestLogger:
    """测试系统日志管理"""

    def __init__(self, log_dir: str = DEFAULT_LOG_DIR, level: int = logging.INFO):
        os.makedirs(log_dir, exist_ok=True)
        self.log_dir = log_dir

        # 生成日志文件名
        timestamp = datetime.now().strftime("%y%m%d%H%M%S")
        log_file = os.path.join(log_dir, f"log-{timestamp}.txt")

        # 配置logger
        self.logger = logging.getLogger("光放自动化测试")
        self.logger.setLevel(level)

        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)

        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)

        # 格式
        formatter = logging.Formatter(
            '%(asctime)s\t%(levelname)s\t%(message)s',
            datefmt='%Y/%m/%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

        self.logger.info("软件已初始化")
        self.logger.info("————————————————")

    def info(self, msg: str):
        self.logger.info(msg)

    def warning(self, msg: str):
        self.logger.warning(msg)

    def error(self, msg: str):
        self.logger.error(msg)

    def debug(self, msg: str):
        self.logger.debug(msg)

    def log_event(self, event_label: str, detail: str = ""):
        """记录测试事件"""
        msg = f"[事件] {event_label}"
        if detail:
            msg += f" - {detail}"
        self.logger.info(msg)

    def log_data(self, msg: str):
        """记录数据相关日志"""
        self.logger.info(f"[数据] {msg}")

    def log_instrument(self, instrument: str, msg: str):
        """记录仪器相关日志"""
        self.logger.info(f"[仪器:{instrument}] {msg}")

    def log_communication(self, msg: str):
        """记录通信相关日志"""
        self.logger.info(f"[通信] {msg}")
