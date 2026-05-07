"""测试控制面板"""
import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QComboBox, QGroupBox, QProgressBar,
    QFileDialog, QTextEdit, QSpinBox, QDoubleSpinBox,
)
from PyQt5.QtCore import pyqtSignal, Qt
from src.utils.format_utils import time_format_seconds


class TestControlPanel(QWidget):
    """测试控制面板"""

    # 信号
    start_clicked = pyqtSignal()
    pause_clicked = pyqtSignal()
    resume_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    skip_clicked = pyqtSignal()
    flow_selected = pyqtSignal(str)
    product_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # === 流程选择组 ===
        flow_group = QGroupBox("测试流程")
        flow_layout = QVBoxLayout(flow_group)

        flow_select_layout = QHBoxLayout()
        self.flow_combo = QComboBox()
        self.flow_combo.setMinimumWidth(300)
        self.flow_browse_btn = QPushButton("浏览...")
        self.flow_browse_btn.clicked.connect(self._browse_flow)
        flow_select_layout.addWidget(QLabel("流程文件:"))
        flow_select_layout.addWidget(self.flow_combo)
        flow_select_layout.addWidget(self.flow_browse_btn)
        flow_layout.addLayout(flow_select_layout)

        # 产品型号
        product_layout = QHBoxLayout()
        self.product_combo = QComboBox()
        from src.core.constants import PRODUCT_TYPES
        self.product_combo.addItems(PRODUCT_TYPES)
        self.product_combo.currentTextChanged.connect(self.product_selected.emit)
        product_layout.addWidget(QLabel("产品型号:"))
        product_layout.addWidget(self.product_combo)
        flow_layout.addLayout(product_layout)

        layout.addWidget(flow_group)

        # === 控制按钮组 ===
        control_group = QGroupBox("测试控制")
        control_layout = QHBoxLayout(control_group)

        self.start_btn = QPushButton("开始测试")
        self.start_btn.clicked.connect(self.start_clicked.emit)

        self.pause_btn = QPushButton("暂停")
        self.pause_btn.clicked.connect(self.pause_clicked.emit)
        self.pause_btn.setEnabled(False)

        self.resume_btn = QPushButton("恢复")
        self.resume_btn.clicked.connect(self.resume_clicked.emit)
        self.resume_btn.setEnabled(False)

        self.stop_btn = QPushButton("停止")
        self.stop_btn.clicked.connect(self.stop_clicked.emit)
        self.stop_btn.setEnabled(False)

        self.skip_btn = QPushButton("跳过当前事件")
        self.skip_btn.clicked.connect(self.skip_clicked.emit)
        self.skip_btn.setEnabled(False)

        for btn in [self.start_btn, self.pause_btn, self.resume_btn,
                    self.stop_btn, self.skip_btn]:
            control_layout.addWidget(btn)

        layout.addWidget(control_group)

        # === 进度显示组 ===
        progress_group = QGroupBox("测试进度")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 1000)
        progress_layout.addWidget(self.progress_bar)

        info_layout = QHBoxLayout()
        self.elapsed_label = QLabel("已运行: 0s")
        self.remaining_label = QLabel("剩余: 0s")
        self.event_label = QLabel("当前事件: --")
        self.loop_label = QLabel("当前循环: --")
        info_layout.addWidget(self.elapsed_label)
        info_layout.addWidget(self.remaining_label)
        info_layout.addWidget(self.event_label)
        info_layout.addWidget(self.loop_label)
        progress_layout.addLayout(info_layout)

        # 倒计时
        self.countdown_label = QLabel("距下一事件: --")
        self.countdown_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #0066cc;")
        progress_layout.addWidget(self.countdown_label)

        layout.addWidget(progress_group)

        # === 状态日志 ===
        log_group = QGroupBox("运行日志")
        log_layout = QVBoxLayout(log_group)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)

        layout.addWidget(log_group)
        layout.addStretch()

    def _browse_flow(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "选择测试流程文件", "flows/",
            "JSON文件 (*.json *.txt);;所有文件 (*.*)"
        )
        if filepath:
            self.flow_combo.addItem(filepath)
            self.flow_combo.setCurrentText(filepath)
            self.flow_selected.emit(filepath)

    def get_selected_flow(self) -> str:
        return self.flow_combo.currentText()

    def get_selected_product(self) -> str:
        return self.product_combo.currentText()

    def update_progress(self, percent: float, elapsed: float, total: float):
        self.progress_bar.setValue(int(percent * 10))
        self.elapsed_label.setText(f"已运行: {time_format_seconds(elapsed)}")
        self.remaining_label.setText(f"剩余: {time_format_seconds(total - elapsed)}")

    def update_countdown(self, seconds: float):
        self.countdown_label.setText(f"距下一事件: {seconds:.1f}s")

    def update_event(self, label: str, loop_label: str = ""):
        self.event_label.setText(f"当前事件: {label}")
        if loop_label:
            self.loop_label.setText(f"当前循环: {loop_label}")

    def set_running_state(self, running: bool, paused: bool = False):
        self.start_btn.setEnabled(not running and not paused)
        self.pause_btn.setEnabled(running and not paused)
        self.resume_btn.setEnabled(paused)
        self.stop_btn.setEnabled(running or paused)
        self.skip_btn.setEnabled(running)

    def add_log(self, message: str):
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
