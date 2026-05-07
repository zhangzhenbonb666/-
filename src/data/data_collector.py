"""数据采集器 - 对应原'采集数据.vi'"""
import time
import threading
from datetime import datetime
from typing import Optional
from PyQt5.QtCore import QObject, pyqtSignal

from src.products.base_product import BaseProduct
from src.instruments.instrument_manager import InstrumentManager
from src.data.csv_manager import CSVManager
from src.core.constants import DEFAULT_CSV_DIR
from src.core.logger import TestLogger


class DataCollector(QObject):
    """定时数据采集器

    按固定间隔采集所有仪器和产品数据, 委托 CSVManager 写入CSV
    """

    data_collected = pyqtSignal(dict)  # 采集完成信号

    def __init__(self, instruments: InstrumentManager,
                 product: BaseProduct, logger: TestLogger,
                 interval: float = 0.5, csv_dir: str = DEFAULT_CSV_DIR):
        super().__init__()
        self.instruments = instruments
        self.product = product
        self.logger = logger
        self.interval = interval

        # 使用 CSVManager 统一管理 CSV 文件
        self.csv_manager = CSVManager(output_dir=csv_dir)

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._csv_path: str = ""
        self._data_lock = threading.Lock()
        self._current_data: dict = {}

    def start_collection(self, csv_path: str = "", test_name: str = ""):
        """开始采集

        Args:
            csv_path: 指定CSV文件路径 (优先)
            test_name: 测试名称 (自动生成文件路径)
        """
        if self._running:
            return

        self._stop_event.clear()
        self._running = True

        # 通过 CSVManager 创建文件
        if csv_path:
            self._csv_path = csv_path
        else:
            self._csv_path = self.csv_manager.create_file(test_name)

        self.logger.info(f"数据采集已启动, 文件: {self._csv_path}")

        # 启动采集线程
        self._thread = threading.Thread(target=self._collection_loop, daemon=True)
        self._thread.start()

    def stop_collection(self):
        """停止采集"""
        self._stop_event.set()
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
        self.logger.info("数据采集已停止")

    def collect_once(self) -> dict:
        """单次采集 (用于非循环场景)"""
        return self._collect_all()

    def get_current_data(self) -> dict:
        """获取最新采集数据"""
        with self._data_lock:
            return self._current_data.copy()

    @property
    def csv_path(self) -> str:
        """当前CSV文件路径"""
        return self._csv_path

    def _collection_loop(self):
        """采集主循环"""
        while not self._stop_event.is_set():
            try:
                data = self._collect_all()
                with self._data_lock:
                    self._current_data = data

                # 委托 CSVManager 写入
                if self._csv_path:
                    self.csv_manager.append_row(self._csv_path, data)

                # 发射信号
                self.data_collected.emit(data)

            except Exception as e:
                self.logger.error(f"数据采集异常: {e}")

            # 等待下一个采集周期
            self._stop_event.wait(self.interval)

    def _collect_all(self) -> dict:
        """采集所有数据"""
        now = datetime.now()
        data = {
            '时间戳': time.time(),
            '温箱温度': 0.0,
            '转换后时间': now.strftime("%y年%m月%d日 %H:%M:%S"),
        }

        # 采集电源数据
        for i, name in enumerate(["电源1", "电源2", "电源3"], 1):
            ps = self.instruments.get_power_supply(name)
            if ps and ps.is_connected():
                try:
                    data[f'电源{i}电流1'] = ps.get_current(1)
                    try:
                        data[f'电源{i}电流2'] = ps.get_current(2)
                    except Exception:
                        data[f'电源{i}电流2'] = None
                except Exception:
                    data[f'电源{i}电流1'] = None
                    data[f'电源{i}电流2'] = None
            else:
                data[f'电源{i}电流1'] = None
                data[f'电源{i}电流2'] = None

        # 采集功率计数据
        for i, name in enumerate(["功率计1", "功率计2"], 1):
            pm = self.instruments.get_power_meter(name)
            if pm and pm.is_connected():
                try:
                    key = '功率计1/3读数' if i == 1 else '功率计2/4读数'
                    data[key] = pm.read_power()
                except Exception:
                    data[key] = None
            else:
                data['功率计1/3读数' if i == 1 else '功率计2/4读数'] = None

        # 采集温箱温度
        tc = self.instruments.get_temp_chamber()
        if tc:
            try:
                data['温箱温度'] = tc.get_temperature()
            except Exception:
                pass

        # 采集产品遥测
        if self.product.is_connected():
            telemetry = self.product.read_telemetry()
            data.update(telemetry)

        return data
