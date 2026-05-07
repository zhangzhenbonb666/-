"""冷热启动控制 - 对应各型号冷热启动VI"""
import time
from typing import Optional
from src.products.base_product import BaseProduct
from src.data.data_collector import DataCollector


class ColdHotStartup:
    """冷热启动测试流程控制"""

    def __init__(self, product: BaseProduct, data_collector: Optional[DataCollector] = None):
        self.product = product
        self.data_collector = data_collector

    def cold_startup(self, branch: str = "主", wait_time: float = 10.0) -> dict:
        """冷启动流程

        低温环境下的开机流程:
        1. 确保产品已上电
        2. 逐步预热电流
        3. 等待温度稳定
        4. 提升到工作电流
        5. 采集基线数据

        Args:
            branch: "主"或"备"
            wait_time: 预热等待时间(秒)

        Returns:
            执行结果字典
        """
        start_time = time.time()
        result = {'type': 'cold_startup', 'branch': branch, 'success': False}

        try:
            # 确保串口已连接
            if not self.product.is_connected():
                self.product.connect()

            # 读取初始状态
            initial_telemetry = self.product.read_telemetry()
            result['initial_telemetry'] = initial_telemetry

            # 调用产品的冷启动方法
            startup_result = self.product.cold_startup(branch=branch)
            result.update(startup_result)

            # 采集冷启动后数据
            if self.data_collector:
                post_data = self.data_collector.collect_once()
                result['post_startup_data'] = post_data

            result['success'] = True
            result['duration'] = time.time() - start_time

        except Exception as e:
            result['error'] = str(e)
            result['duration'] = time.time() - start_time

        return result

    def hot_startup(self, branch: str = "主") -> dict:
        """热启动流程

        正常温度下的开机流程:
        1. 确保产品已上电
        2. 直接设置工作电流
        3. 等待稳定
        4. 采集数据

        Args:
            branch: "主"或"备"

        Returns:
            执行结果字典
        """
        start_time = time.time()
        result = {'type': 'hot_startup', 'branch': branch, 'success': False}

        try:
            if not self.product.is_connected():
                self.product.connect()

            initial_telemetry = self.product.read_telemetry()
            result['initial_telemetry'] = initial_telemetry

            startup_result = self.product.hot_startup(branch=branch)
            result.update(startup_result)

            if self.data_collector:
                post_data = self.data_collector.collect_once()
                result['post_startup_data'] = post_data

            result['success'] = True
            result['duration'] = time.time() - start_time

        except Exception as e:
            result['error'] = str(e)
            result['duration'] = time.time() - start_time

        return result

    def cold_hot_startup_sequence(self, branch: str = "主") -> dict:
        """完整冷热启动序列 (首循环和末循环使用)

        首循环: 先热启动 → 后冷启动
        末循环: 先冷启动 → 后热启动
        """
        cold_result = self.cold_startup(branch)
        time.sleep(2)
        hot_result = self.hot_startup(branch)

        return {
            'cold': cold_result,
            'hot': hot_result,
            'success': cold_result.get('success') and hot_result.get('success'),
        }
