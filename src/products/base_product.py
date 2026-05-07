"""产品基类"""
import json
import os
import time
from abc import ABC, abstractmethod
from typing import Optional
from src.communication.serial_comm import SerialComm
from src.communication.protocol_handler import ProtocolHandler
from src.data.telemetry_parser import TelemetryParser


# product_config.json 默认值 (文件不存在时使用)
_DEFAULT_PRODUCT_CONFIG = {
    "XW": {
        "work_currents": {"1": 3.5, "2": 3.5, "3": 3.5, "4": 3.5},
        "cold_startup_steps": [1.0, 2.0, 3.0, 3.5],
        "cold_startup_wait": 5,
        "hot_startup_wait": 3,
    },
    "XW组网星": {
        "work_currents": {"1": 3.8, "2": 3.8, "3": 3.8, "4": 3.8},
        "cold_startup_steps": [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 3.8],
        "cold_startup_wait": 3,
        "hot_startup_wait": 3,
    },
    "FGW低轨": {
        "work_currents": {"1": 3.0, "2": 3.0, "3": 3.0, "4": 3.0},
        "cold_startup_steps": [1.0, 2.0, 3.0],
        "cold_startup_wait": 5,
        "hot_startup_wait": 3,
    },
    "FGW高轨": {
        "work_currents": {"1": 4.0, "2": 4.0, "3": 4.0, "4": 4.0},
        "cold_startup_steps": [1.0, 2.0, 3.0, 4.0],
        "cold_startup_wait": 5,
        "hot_startup_wait": 3,
    },
    "XXJH": {
        "work_currents": {"1": 2.5, "2": 2.5, "3": 2.5, "4": 2.5},
        "cold_startup_steps": [0.5, 1.0, 1.5, 2.0, 2.5],
        "cold_startup_wait": 5,
        "hot_startup_wait": 3,
    },
    "XW1拖1": {
        "work_currents": {"1": 3.2, "2": 3.2, "3": 3.2, "4": 3.2},
        "cold_startup_steps": [1.0, 2.0, 3.2],
        "cold_startup_wait": 5,
        "hot_startup_wait": 3,
    },
}


def _load_all_product_configs() -> dict:
    """加载 product_config.json, 文件不存在则使用默认值"""
    config_path = os.path.join("config", "product_config.json")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return _DEFAULT_PRODUCT_CONFIG


class BaseProduct(ABC):
    """产品控制器基类"""

    def __init__(self, product_type: str, serial_port: str, baudrate: int = 115200):
        self.product_type = product_type
        self.serial = SerialComm(port=serial_port, baudrate=baudrate)
        self.protocol = ProtocolHandler(product_type, self.serial)
        self.telemetry_parser = TelemetryParser(product_type)
        self._is_connected = False

        # 从 product_config.json 加载产品参数
        cfg = _load_all_product_configs().get(product_type, {})

        # work_currents: JSON key "LD1"~"LD4" → int 1~4
        raw_currents = cfg.get("work_currents", {})
        self.work_currents: dict[int, float] = {
            int(k.replace("LD", "")) if isinstance(k, str) and k.startswith("LD") else int(k): v
            for k, v in raw_currents.items()
        }

        self.cold_startup_steps: list[float] = cfg.get("cold_startup_steps", [])
        self.cold_startup_wait: float = cfg.get("cold_startup_wait", 5)
        self.hot_startup_wait: float = cfg.get("hot_startup_wait", 3)

        # 保留其他配置字段以备后续使用
        self.power_on_sequence: list[str] = cfg.get("power_on_sequence", [])
        self.power_on_delay: float = cfg.get("power_on_delay", 0.5)
        self.power_off_sequence: list[str] = cfg.get("power_off_sequence", [])
        self._product_config: dict = cfg

    def connect(self) -> bool:
        """连接产品(打开串口)"""
        self._is_connected = self.serial.open()
        return self._is_connected

    def disconnect(self):
        """断开连接"""
        self.serial.close()
        self._is_connected = False

    def is_connected(self) -> bool:
        return self._is_connected and self.serial.is_open()

    def check_connection(self) -> bool:
        """检查产品连接 - 对应原'检查连接.vi'"""
        if not self.is_connected():
            return False
        try:
            cmd = self.protocol.build_query_status_cmd()
            result = self.protocol.send_and_receive(cmd, timeout=1.0)
            return result is not None and result.get('valid', False)
        except Exception:
            return False

    def check_product_status(self) -> dict:
        """检查产品状态 - 对应原'检查产品状态.vi'"""
        try:
            result = self.protocol.query_telemetry(timeout=2.0)
            if result and result.get('valid'):
                telemetry = self.telemetry_parser.parse(result['data'])
                return {'connected': True, 'status': 'normal', 'telemetry': telemetry}
            return {'connected': True, 'status': 'no_response'}
        except Exception as e:
            return {'connected': False, 'status': 'error', 'error': str(e)}

    def read_telemetry(self) -> dict:
        """读取遥测数据 - 通过 TelemetryParser 统一解析"""
        try:
            result = self.protocol.query_telemetry(timeout=2.0)
            if result and result.get('valid'):
                return self.telemetry_parser.parse(result['data'])
            return {}
        except Exception:
            return {}

    @abstractmethod
    def power_on(self, instruments=None) -> bool:
        """上电操作

        Args:
            instruments: InstrumentManager 实例
        """
        pass

    @abstractmethod
    def power_off(self, instruments=None) -> bool:
        """下电操作

        Args:
            instruments: InstrumentManager 实例
        """
        pass

    @abstractmethod
    def startup(self, branch: str = "主", instruments=None) -> bool:
        """开机操作

        Args:
            branch: "主"或"备"
            instruments: InstrumentManager 实例
        """
        pass

    @abstractmethod
    def shutdown(self, instruments=None) -> bool:
        """关机操作

        Args:
            instruments: InstrumentManager 实例
        """
        pass

    @abstractmethod
    def cold_startup(self, branch: str = "主") -> dict:
        """冷启动操作

        Args:
            branch: "主"或"备"
        """
        pass

    @abstractmethod
    def hot_startup(self, branch: str = "主") -> dict:
        """热启动操作

        Args:
            branch: "主"或"备"
        """
        pass

    def cold_hot_startup(self, branch: str = "主") -> dict:
        """冷热启动 (先冷后热)"""
        cold_result = self.cold_startup(branch)
        time.sleep(2)
        hot_result = self.hot_startup(branch)
        return {'cold': cold_result, 'hot': hot_result}

    def set_main_amp_current(self, branch: int, ld: int, current: float) -> bool:
        """设置主放电流"""
        try:
            cmd = self.protocol.build_set_main_amp_current_cmd(branch, ld, current)
            result = self.protocol.send_and_receive(cmd, timeout=2.0)
            return result is not None and result.get('valid', False)
        except Exception:
            return False

    def set_branch_current_zero(self, branch: int):
        """设置支路主放电流为0A (关机前操作)"""
        for ld in range(1, 5):
            self.set_main_amp_current(branch, ld, 0.0)
