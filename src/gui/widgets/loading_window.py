"""加载中窗口 - 对应原'加载中窗口.vi'"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt5.QtCore import Qt, QTimer


class LoadingWindow(QWidget):
    """加载/等待提示窗口"""

    def __init__(self, message: str = "加载中...", parent=None):
        super().__init__(parent)
        self.setWindowTitle("请稍候")
        self.setFixedSize(300, 120)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.message_label = QLabel(message)
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)  # 无限进度条
        layout.addWidget(self.progress)

    def set_message(self, message: str):
        self.message_label.setText(message)
