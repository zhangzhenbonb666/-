"""VISA仪器通信封装"""
import pyvisa
from typing import Optional


class VisaComm:
    """VISA/GPIB/USB仪器通信封装"""

    _rm: Optional[pyvisa.ResourceManager] = None

    @classmethod
    def get_resource_manager(cls) -> pyvisa.ResourceManager:
        """获取VISA资源管理器(单例)"""
        if cls._rm is None:
            cls._rm = pyvisa.ResourceManager()
        return cls._rm

    def __init__(self, resource_name: str = ""):
        self.resource_name = resource_name
        self._instrument: Optional[pyvisa.resources.MessageBasedResource] = None
        self._is_connected = False

    @staticmethod
    def list_resources() -> list[str]:
        """列出所有可用VISA资源"""
        try:
            rm = VisaComm.get_resource_manager()
            return list(rm.list_resources())
        except Exception:
            return []

    def connect(self) -> bool:
        """连接仪器"""
        try:
            rm = self.get_resource_manager()
            self._instrument = rm.open_resource(self.resource_name)
            self._instrument.timeout = 5000  # 5秒超时
            self._is_connected = True
            return True
        except Exception:
            self._is_connected = False
            return False

    def disconnect(self):
        """断开连接"""
        if self._instrument:
            try:
                self._instrument.close()
            except Exception:
                pass
        self._is_connected = False

    def is_connected(self) -> bool:
        return self._is_connected and self._instrument is not None

    def query(self, command: str) -> str:
        """发送查询指令并返回响应"""
        if not self.is_connected():
            raise ConnectionError("仪器未连接")
        return self._instrument.query(command)

    def write(self, command: str):
        """发送写入指令"""
        if not self.is_connected():
            raise ConnectionError("仪器未连接")
        self._instrument.write(command)

    def read(self) -> str:
        """读取仪器响应"""
        if not self.is_connected():
            raise ConnectionError("仪器未连接")
        return self._instrument.read()

    def read_raw(self) -> bytes:
        """读取原始数据"""
        if not self.is_connected():
            raise ConnectionError("仪器未连接")
        return self._instrument.read_raw()

    def query_binary_values(self, command: str, datatype='f',
                            container=list) -> list:
        """查询二进制数据"""
        if not self.is_connected():
            raise ConnectionError("仪器未连接")
        return self._instrument.query_binary_values(
            command, datatype=datatype, container=container
        )

    def set_timeout(self, timeout_ms: int):
        """设置超时时间(毫秒)"""
        if self._instrument:
            self._instrument.timeout = timeout_ms

    def get_idn(self) -> str:
        """获取仪器标识"""
        return self.query("*IDN?")
