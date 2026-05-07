"""仪器基类"""
from abc import ABC, abstractmethod
from typing import Optional
from src.communication.visa_comm import VisaComm


class BaseInstrument(ABC):
    """所有仪器驱动的基类"""

    def __init__(self, name: str, resource_name: str = "", **kwargs):
        self.name = name
        self.resource_name = resource_name
        self.visa: Optional[VisaComm] = None
        self._is_connected = False

    def connect(self) -> bool:
        """连接仪器"""
        if self.resource_name:
            self.visa = VisaComm(self.resource_name)
            self._is_connected = self.visa.connect()
        return self._is_connected

    def disconnect(self):
        """断开连接"""
        if self.visa:
            self.visa.disconnect()
        self._is_connected = False

    def is_connected(self) -> bool:
        return self._is_connected and self.visa is not None and self.visa.is_connected()

    def query(self, command: str) -> str:
        """发送查询"""
        if self.visa:
            return self.visa.query(command)
        raise ConnectionError(f"仪器 {self.name} 未连接")

    def write(self, command: str):
        """发送写入"""
        if self.visa:
            self.visa.write(command)
        else:
            raise ConnectionError(f"仪器 {self.name} 未连接")

    def read(self) -> str:
        """读取响应"""
        if self.visa:
            return self.visa.read()
        raise ConnectionError(f"仪器 {self.name} 未连接")

    def get_idn(self) -> str:
        """获取仪器标识"""
        return self.query("*IDN?")

    def reset(self):
        """重置仪器"""
        self.write("*RST")

    @property
    @abstractmethod
    def instrument_type(self) -> str:
        pass

    def __repr__(self):
        status = "已连接" if self._is_connected else "未连接"
        return f"<{self.__class__.__name__} '{self.name}' {status}>"
