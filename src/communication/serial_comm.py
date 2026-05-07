"""串口通信封装"""
import serial
import serial.tools.list_ports
import threading
import time
from typing import Optional


class SerialComm:
    """线程安全的串口通信封装"""

    def __init__(self, port: str = "", baudrate: int = 115200,
                 bytesize: int = 8, parity: str = 'N',
                 stopbits: int = 1, timeout: float = 2.0):
        self.port = port
        self.baudrate = baudrate
        self.bytesize = bytesize
        self.parity = parity
        self.stopbits = stopbits
        self.timeout = timeout
        self._serial: Optional[serial.Serial] = None
        self._lock = threading.Lock()
        self._is_open = False

    @staticmethod
    def list_ports() -> list[str]:
        """列出所有可用串口"""
        return [p.device for p in serial.tools.list_ports.comports()]

    def open(self) -> bool:
        """打开串口"""
        try:
            self._serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=self.bytesize,
                parity=self.parity,
                stopbits=self.stopbits,
                timeout=self.timeout,
            )
            self._is_open = True
            return True
        except serial.SerialException as e:
            self._is_open = False
            return False

    def close(self):
        """关闭串口"""
        with self._lock:
            if self._serial and self._serial.is_open:
                self._serial.close()
            self._is_open = False

    def is_open(self) -> bool:
        return self._is_open and self._serial is not None and self._serial.is_open

    def send(self, data: bytes) -> int:
        """发送数据"""
        with self._lock:
            if not self.is_open():
                raise ConnectionError("串口未打开")
            return self._serial.write(data)

    def receive(self, size: int = 0, timeout: float = None) -> bytes:
        """接收数据"""
        with self._lock:
            if not self.is_open():
                raise ConnectionError("串口未打开")
            if timeout is not None:
                self._serial.timeout = timeout
            if size > 0:
                return self._serial.read(size)
            else:
                return self._serial.read_until()

    def send_and_receive(self, data: bytes, expect_size: int = 0,
                         timeout: float = 2.0) -> bytes:
        """发送并接收"""
        with self._lock:
            if not self.is_open():
                raise ConnectionError("串口未打开")
            self._serial.reset_input_buffer()
            self._serial.write(data)
            time.sleep(0.05)  # 等待响应
            if expect_size > 0:
                return self._serial.read(expect_size)
            else:
                self._serial.timeout = timeout
                return self._serial.read(self._serial.in_waiting or 1)

    def read_until(self, expected: bytes = b'\n', timeout: float = None) -> bytes:
        """读取直到指定字节"""
        with self._lock:
            if not self.is_open():
                raise ConnectionError("串口未打开")
            if timeout is not None:
                self._serial.timeout = timeout
            return self._serial.read_until(expected)

    def flush(self):
        """清空缓冲区"""
        with self._lock:
            if self.is_open():
                self._serial.reset_input_buffer()
                self._serial.reset_output_buffer()

    @property
    def in_waiting(self) -> int:
        """等待读取的字节数"""
        with self._lock:
            if self.is_open():
                return self._serial.in_waiting
            return 0

    def reconfigure(self, **kwargs):
        """重新配置串口参数"""
        with self._lock:
            for key, value in kwargs.items():
                if hasattr(self, key):
                    setattr(self, key, value)
            if self.is_open():
                self.close()
                self.open()
