"""监测窗口 - 对应原'监测窗口.vi'"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QGroupBox, QFrame,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class MonitorWindow(QWidget):
    """产品状态监测窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._indicators: dict[str, QLabel] = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # === 支路状态组 ===
        branch_group = QGroupBox("支路状态")
        branch_layout = QGridLayout(branch_group)

        headers = ["参数", "支路1", "支路2"]
        for i, h in enumerate(headers):
            label = QLabel(h)
            label.setFont(QFont("", 10, QFont.Bold))
            branch_layout.addWidget(label, 0, i)

        status_rows = [
            "放大支路选择", "放大支路状态", "放大关闭状态", "放大关闭原因",
            "指令执行状态",
        ]
        for row, name in enumerate(status_rows, 1):
            branch_layout.addWidget(QLabel(name), row, 0)
            for col in [1, 2]:
                indicator = QLabel("--")
                indicator.setAlignment(Qt.AlignCenter)
                indicator.setFrameStyle(QFrame.Box)
                indicator.setMinimumWidth(60)
                key = f"支路{col}{name}"
                self._indicators[key] = indicator
                branch_layout.addWidget(indicator, row, col)

        layout.addWidget(branch_group)

        # === 能量监测组 ===
        energy_group = QGroupBox("能量监测")
        energy_layout = QGridLayout(energy_group)

        energy_headers = ["参数", "支路1", "支路2"]
        for i, h in enumerate(energy_headers):
            label = QLabel(h)
            label.setFont(QFont("", 10, QFont.Bold))
            energy_layout.addWidget(label, 0, i)

        energy_rows = ["种子能量", "预放能量", "主放能量"]
        for row, name in enumerate(energy_rows, 1):
            energy_layout.addWidget(QLabel(name), row, 0)
            for col in [1, 2]:
                indicator = QLabel("--")
                indicator.setAlignment(Qt.AlignCenter)
                key = f"支路{col}{name}监测"
                self._indicators[key] = indicator
                energy_layout.addWidget(indicator, row, col)

        layout.addWidget(energy_group)

        # === 温度监测组 ===
        temp_group = QGroupBox("温度监测")
        temp_layout = QGridLayout(temp_group)

        temp_params = [
            "泵浦1温度", "泵浦2温度", "种子源温度",
            "预放LD温度", "输出模块温度", "输入模块温度", "温箱温度",
        ]
        for i, name in enumerate(temp_params):
            row = i // 3
            col = (i % 3) * 2
            label = QLabel(name)
            temp_layout.addWidget(label, row, col)
            indicator = QLabel("--℃")
            indicator.setAlignment(Qt.AlignCenter)
            self._indicators[name] = indicator
            temp_layout.addWidget(indicator, row, col + 1)

        layout.addWidget(temp_group)

        # === LD电流组 ===
        ld_group = QGroupBox("LD电流")
        ld_layout = QGridLayout(ld_group)

        for branch in ["主放", "预放"]:
            for i in range(1, 5):
                key = f"{branch}LD{i}"
                row = (i - 1) // 4
                col = ((0 if branch == "主放" else 4) + (i - 1) % 4) * 2
                label = QLabel(key)
                ld_layout.addWidget(label, row, col)
                indicator = QLabel("--A")
                indicator.setAlignment(Qt.AlignCenter)
                self._indicators[key] = indicator
                ld_layout.addWidget(indicator, row, col + 1)

        layout.addWidget(ld_group)

        # === 遥测信息组 ===
        tele_group = QGroupBox("遥测信息")
        tele_layout = QGridLayout(tele_group)

        tele_params = [
            "遥测发送计数", "接收指令计数", "最后一条指令码", "软件版本号",
        ]
        for i, name in enumerate(tele_params):
            row = i // 2
            col = (i % 2) * 2
            tele_layout.addWidget(QLabel(name), row, col)
            indicator = QLabel("--")
            self._indicators[name] = indicator
            tele_layout.addWidget(indicator, row, col + 1)

        layout.addWidget(tele_group)
        layout.addStretch()

    def update_data(self, data: dict):
        """更新监测数据"""
        for key, indicator in self._indicators.items():
            if key in data:
                value = data[key]
                if '温度' in key:
                    try:
                        indicator.setText(f"{float(value):.1f}℃")
                    except (ValueError, TypeError):
                        indicator.setText(str(value))
                elif '电流' in key or 'LD' in key:
                    try:
                        indicator.setText(f"{float(value):.4f}A")
                    except (ValueError, TypeError):
                        indicator.setText(str(value))
                elif '能量' in key:
                    try:
                        indicator.setText(f"{float(value):.2f}")
                    except (ValueError, TypeError):
                        indicator.setText(str(value))
                elif '状态' in key:
                    status_map = {0: "正常", 1: "异常", 2: "关闭"}
                    indicator.setText(status_map.get(int(value) if str(value).isdigit() else -1, str(value)))
                else:
                    indicator.setText(str(value))
