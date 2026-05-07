"""全局变量/状态管理 - 对应原'全局变量.vi'"""
import threading
from dataclasses import dataclass, field
from typing import Optional, Any
from src.core.constants import TestState


@dataclass
class InstrumentState:
    """仪器连接状态"""
    name: str
    connected: bool = False
    resource: str = ""
    last_error: str = ""
    last_communication: float = 0.0


@dataclass
class TestStatus:
    """测试运行状态"""
    state: str = TestState.IDLE
    flow_name: str = ""
    product_type: str = ""
    current_event_label: str = ""
    current_loop_label: str = ""
    elapsed_time: float = 0.0
    total_time: float = 0.0
    progress_percent: float = 0.0
    event_index: int = 0
    total_events: int = 0
    start_time: float = 0.0
    error_message: str = ""


class GlobalVars:
    """全局变量单例，管理整个系统的共享状态"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        # 测试状态
        self.test_status = TestStatus()

        # 仪器状态字典
        self.instruments: dict[str, InstrumentState] = {}

        # 产品串口配置
        self.product_serial_port: str = "COM3"
        self.product_serial_baudrate: int = 115200

        # 当前产品型号
        self.current_product_type: str = ""

        # 采集间隔(秒)
        self.collection_interval: float = 0.5

        # 当前数据 (最新一帧采集数据)
        self.current_data: dict[str, Any] = {}

        # 报警阈值
        self.alarm_thresholds: dict[str, float] = {
            "max_temperature": 85.0,
            "min_temperature": -40.0,
            "max_current": 5.0,
            "min_power": -50.0,
        }

        # 数据输出目录
        self.data_dir: str = "data"
        self.csv_dir: str = "data/csv"
        self.log_dir: str = "data/logs"
        self.report_dir: str = "data/reports"

        # 当前CSV文件路径
        self.current_csv_path: str = ""

        # 线程锁
        self._data_lock = threading.Lock()

    def update_test_state(self, state: str, **kwargs):
        """更新测试状态"""
        with self._data_lock:
            self.test_status.state = state
            for key, value in kwargs.items():
                if hasattr(self.test_status, key):
                    setattr(self.test_status, key, value)

    def get_test_state(self) -> str:
        """获取当前测试状态"""
        return self.test_status.state

    def update_instrument_state(self, name: str, connected: bool, error: str = ""):
        """更新仪器状态"""
        with self._data_lock:
            if name not in self.instruments:
                self.instruments[name] = InstrumentState(name=name)
            self.instruments[name].connected = connected
            self.instruments[name].last_error = error

    def update_current_data(self, data: dict):
        """更新当前采集数据"""
        with self._data_lock:
            self.current_data = data.copy()

    def get_current_data(self) -> dict:
        """获取当前采集数据"""
        with self._data_lock:
            return self.current_data.copy()

    def is_test_running(self) -> bool:
        return self.test_status.state == TestState.RUNNING

    def is_test_paused(self) -> bool:
        return self.test_status.state == TestState.PAUSED
