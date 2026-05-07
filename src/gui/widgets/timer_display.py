"""计时显示 - 对应原'计时显示.vi'"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
from src.utils.format_utils import time_format_seconds


class TimerDisplay(QWidget):
    """计时显示组件"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._elapsed = 0.0
        self._total = 0.0
        self._running = False
        self._setup_ui()

        # 定时器每秒更新
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # 已运行时间
        self.elapsed_label = QLabel("00:00:00")
        self.elapsed_label.setFont(QFont("Consolas", 24, QFont.Bold))
        self.elapsed_label.setAlignment(Qt.AlignCenter)
        self.elapsed_label.setStyleSheet("color: #0066cc;")

        # 总时间
        self.total_label = QLabel("/ 00:00:00")
        self.total_label.setFont(QFont("Consolas", 14))
        self.total_label.setAlignment(Qt.AlignCenter)
        self.total_label.setStyleSheet("color: #666666;")

        # 进度
        self.progress_label = QLabel("0.0%")
        self.progress_label.setFont(QFont("", 12))
        self.progress_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(QLabel("已运行时间"))
        layout.addWidget(self.elapsed_label)
        layout.addWidget(self.total_label)
        layout.addWidget(self.progress_label)

    def start(self, total_time: float = 0):
        """开始计时"""
        self._elapsed = 0
        self._total = total_time
        self._running = True
        self._timer.start(1000)

    def stop(self):
        """停止计时"""
        self._running = False
        self._timer.stop()

    def set_elapsed(self, seconds: float):
        """设置已运行时间"""
        self._elapsed = seconds
        self._update_display()

    def set_total(self, seconds: float):
        """设置总时间"""
        self._total = seconds
        self._update_display()

    def _tick(self):
        if self._running:
            self._elapsed += 1
            self._update_display()

    def _update_display(self):
        self.elapsed_label.setText(self._format_time(self._elapsed))
        self.total_label.setText(f"/ {self._format_time(self._total)}")
        if self._total > 0:
            pct = min(100.0, (self._elapsed / self._total) * 100)
            self.progress_label.setText(f"{pct:.1f}%")
        else:
            self.progress_label.setText("--%")

    @staticmethod
    def _format_time(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
