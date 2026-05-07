"""配置编辑器 - 仪器和产品配置编辑"""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QLineEdit, QComboBox, QPushButton,
    QSpinBox, QDoubleSpinBox, QTabWidget, QFormLayout,
)
from PyQt5.QtCore import pyqtSignal

from src.communication.serial_comm import SerialComm
from src.communication.visa_comm import VisaComm


class ConfigEditor(QWidget):
    """仪器和产品配置编辑"""

    config_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        tabs = QTabWidget()

        # 串口配置页
        tabs.addTab(self._create_serial_tab(), "串口配置")
        # VISA配置页
        tabs.addTab(self._create_visa_tab(), "VISA仪器")
        # 采集配置页
        tabs.addTab(self._create_collection_tab(), "采集设置")

        layout.addWidget(tabs)

    def _create_serial_tab(self) -> QWidget:
        widget = QWidget()
        layout = QFormLayout(widget)

        self.port_combo = QComboBox()
        self.port_combo.setEditable(True)
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self._refresh_ports)
        port_layout = QHBoxLayout()
        port_layout.addWidget(self.port_combo)
        port_layout.addWidget(refresh_btn)

        self.baudrate_combo = QComboBox()
        self.baudrate_combo.addItems(["9600", "19200", "38400", "57600", "115200", "230400", "460800"])
        self.baudrate_combo.setCurrentText("115200")

        self.timeout_spin = QDoubleSpinBox()
        self.timeout_spin.setRange(0.1, 30.0)
        self.timeout_spin.setValue(2.0)
        self.timeout_spin.setSuffix(" s")

        layout.addRow("串口:", port_layout)
        layout.addRow("波特率:", self.baudrate_combo)
        layout.addRow("超时:", self.timeout_spin)

        return widget

    def _create_visa_tab(self) -> QWidget:
        widget = QWidget()
        layout = QFormLayout(widget)

        self.visa_resource_combo = QComboBox()
        self.visa_resource_combo.setEditable(True)
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self._refresh_visa)
        visa_layout = QHBoxLayout()
        visa_layout.addWidget(self.visa_resource_combo)
        visa_layout.addWidget(refresh_btn)

        layout.addRow("VISA资源:", visa_layout)

        return widget

    def _create_collection_tab(self) -> QWidget:
        widget = QWidget()
        layout = QFormLayout(widget)

        self.interval_spin = QDoubleSpinBox()
        self.interval_spin.setRange(0.1, 60.0)
        self.interval_spin.setValue(0.5)
        self.interval_spin.setSuffix(" s")

        self.product_combo = QComboBox()
        from src.core.constants import PRODUCT_TYPES
        self.product_combo.addItems(PRODUCT_TYPES)

        layout.addRow("采集间隔:", self.interval_spin)
        layout.addRow("产品型号:", self.product_combo)

        return widget

    def _refresh_ports(self):
        ports = SerialComm.list_ports()
        self.port_combo.clear()
        self.port_combo.addItems(ports)

    def _refresh_visa(self):
        resources = VisaComm.list_resources()
        self.visa_resource_combo.clear()
        self.visa_resource_combo.addItems(resources)

    def get_config(self) -> dict:
        return {
            "serial": {
                "port": self.port_combo.currentText(),
                "baudrate": int(self.baudrate_combo.currentText()),
                "timeout": self.timeout_spin.value(),
            },
            "visa_resource": self.visa_resource_combo.currentText(),
            "collection_interval": self.interval_spin.value(),
            "product_type": self.product_combo.currentText(),
        }

    def load_config(self, config: dict):
        serial_cfg = config.get("serial", {})
        if "port" in serial_cfg:
            self.port_combo.setCurrentText(serial_cfg["port"])
        if "baudrate" in serial_cfg:
            self.baudrate_combo.setCurrentText(str(serial_cfg["baudrate"]))
        if "timeout" in serial_cfg:
            self.timeout_spin.setValue(serial_cfg["timeout"])
        if "collection_interval" in config:
            self.interval_spin.setValue(config["collection_interval"])
        if "product_type" in config:
            self.product_combo.setCurrentText(config["product_type"])
