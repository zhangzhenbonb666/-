"""实时绘图组件 - 对应原'实时绘图.vi'"""
from collections import deque
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel, QFileDialog
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class RealTimePlot(QWidget):
    """实时数据绘图组件"""

    MAX_POINTS = 1000  # 最大数据点数

    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_buffers: dict[str, deque] = {}
        self._time_buffer = deque(maxlen=self.MAX_POINTS)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # 控制栏
        ctrl_layout = QHBoxLayout()
        self.param_combo = QComboBox()
        self.param_combo.addItems([
            'POWER', '温箱温度', '主放LD1', '泵浦1温度',
            '电源1电流1', '支路1种子能量监测',
        ])
        self.param_combo.currentTextChanged.connect(self._on_param_changed)

        self.clear_btn = QPushButton("清除数据")
        self.clear_btn.clicked.connect(self.clear_data)

        self.export_btn = QPushButton("导出图片")
        self.export_btn.clicked.connect(self._export_image)

        ctrl_layout.addWidget(QLabel("参数:"))
        ctrl_layout.addWidget(self.param_combo)
        ctrl_layout.addWidget(self.clear_btn)
        ctrl_layout.addWidget(self.export_btn)
        ctrl_layout.addStretch()
        layout.addLayout(ctrl_layout)

        # Matplotlib画布
        self.figure = Figure(figsize=(10, 5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_xlabel('时间')
        self.ax.set_ylabel('数值')
        self.ax.grid(True, alpha=0.3)
        self._line, = self.ax.plot([], [], 'b-', linewidth=0.8)
        layout.addWidget(self.canvas)

    def add_data_point(self, data: dict):
        """添加一个数据点"""
        timestamp = data.get('时间戳', 0)
        self._time_buffer.append(timestamp)

        for key, value in data.items():
            if key == '时间戳':
                continue
            if key not in self._data_buffers:
                self._data_buffers[key] = deque(maxlen=self.MAX_POINTS)
            try:
                self._data_buffers[key].append(float(value) if value else 0)
            except (ValueError, TypeError):
                self._data_buffers[key].append(0)

        self._update_plot()

    def _update_plot(self):
        """更新绘图"""
        param = self.param_combo.currentText()
        if param in self._data_buffers and self._data_buffers[param]:
            data = list(self._data_buffers[param])
            time_data = list(self._time_buffer)[:len(data)]

            self._line.set_data(range(len(data)), data)
            self.ax.relim()
            self.ax.autoscale_view()
            self.canvas.draw_idle()

    def _on_param_changed(self, param: str):
        """参数切换"""
        self.ax.set_ylabel(param)
        self._update_plot()

    def clear_data(self):
        """清除所有数据"""
        self._time_buffer.clear()
        self._data_buffers.clear()
        self._line.set_data([], [])
        self.ax.relim()
        self.ax.autoscale_view()
        self.canvas.draw_idle()

    def _export_image(self):
        """导出图片"""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "保存图片", "", "PNG图片 (*.png);;所有文件 (*.*)"
        )
        if filepath:
            self.figure.savefig(filepath, dpi=150)
