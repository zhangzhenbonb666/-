"""CaiHuangPowerMeter 单元测试 (F06) - 使用 mock 替代真实串口"""
import struct
import pytest
from unittest.mock import MagicMock, patch
from src.instruments.power_meter import CaiHuangPowerMeter


def _make_meter(mock_serial=None):
    """创建 CaiHuangPowerMeter 实例，可选注入已连接的 mock 串口"""
    meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM5", baudrate=9600)
    if mock_serial is not None:
        meter._serial = mock_serial
        meter._is_connected = True
    return meter


class TestCaiHuangPowerMeterConnect:
    """F06: connect() 串口连接行为"""

    def test_connect_success(self):
        """串口打开成功时 connect() 返回 True"""
        mock_comm = MagicMock()
        mock_comm.open.return_value = True

        import sys
        fake_module = MagicMock()
        fake_module.SerialComm = MagicMock(return_value=mock_comm)
        original = sys.modules.get("src.communication.serial_comm")
        sys.modules["src.communication.serial_comm"] = fake_module

        try:
            meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM5", baudrate=9600)
            result = meter.connect()
        finally:
            if original is not None:
                sys.modules["src.communication.serial_comm"] = original
            else:
                del sys.modules["src.communication.serial_comm"]

        assert result is True
        assert meter._is_connected is True

    def test_connect_failure_returns_false(self):
        """串口打开失败时 connect() 返回 False 不抛异常"""
        mock_comm = MagicMock()
        mock_comm.open.return_value = False

        import sys
        fake_module = MagicMock()
        fake_module.SerialComm = MagicMock(return_value=mock_comm)
        original = sys.modules.get("src.communication.serial_comm")
        sys.modules["src.communication.serial_comm"] = fake_module

        try:
            meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM99", baudrate=9600)
            result = meter.connect()
        finally:
            if original is not None:
                sys.modules["src.communication.serial_comm"] = original
            else:
                del sys.modules["src.communication.serial_comm"]

        assert result is False
        assert meter._is_connected is False

    def test_connect_exception_returns_false(self):
        """SerialComm 构造抛出异常时 connect() 返回 False 不崩溃"""
        import sys
        fake_module = MagicMock()
        fake_module.SerialComm = MagicMock(side_effect=Exception("端口不存在"))
        original = sys.modules.get("src.communication.serial_comm")
        sys.modules["src.communication.serial_comm"] = fake_module

        try:
            meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM99", baudrate=9600)
            result = meter.connect()
        finally:
            if original is not None:
                sys.modules["src.communication.serial_comm"] = original
            else:
                del sys.modules["src.communication.serial_comm"]

        assert result is False

    def test_disconnect_closes_serial(self):
        """disconnect() 调用 serial.close() 并重置连接状态"""
        mock_comm = MagicMock()
        mock_comm.open.return_value = True

        import sys
        fake_module = MagicMock()
        fake_module.SerialComm = MagicMock(return_value=mock_comm)
        original = sys.modules.get("src.communication.serial_comm")
        sys.modules["src.communication.serial_comm"] = fake_module

        try:
            meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM5", baudrate=9600)
            meter.connect()
            meter.disconnect()
        finally:
            if original is not None:
                sys.modules["src.communication.serial_comm"] = original
            else:
                del sys.modules["src.communication.serial_comm"]

        mock_comm.close.assert_called_once()
        assert meter._is_connected is False


class TestCaiHuangPowerMeterReadPower:
    """read_power() 协议解析行为"""

    def test_read_power_returns_float(self):
        """read_power() 在有响应时返回正确 float"""
        mock_serial = MagicMock()
        # bytes[3:5] = 0x0BB8 = 3000 → 3000/1000 = 3.0 W
        response = b'\x01\x03\x04' + struct.pack('>H', 3000) + b'\x00\x00'
        mock_serial.send_and_receive.return_value = response

        meter = _make_meter(mock_serial)
        result = meter.read_power()

        assert isinstance(result, float)
        assert result == pytest.approx(3.0, abs=0.001)

    def test_read_power_no_serial_returns_zero(self):
        """未连接时 read_power() 返回 0.0 不崩溃"""
        meter = CaiHuangPowerMeter(name="彩煌功率计", port="COM5", baudrate=9600)
        assert meter.read_power() == 0.0

    def test_read_power_short_response_returns_zero(self):
        """响应字节不足时返回 0.0 不崩溃"""
        mock_serial = MagicMock()
        mock_serial.send_and_receive.return_value = b'\x01\x03'  # 只有2字节

        meter = _make_meter(mock_serial)
        assert meter.read_power() == 0.0

    def test_read_power_exception_returns_zero(self):
        """串口通信异常时返回 0.0 不崩溃"""
        mock_serial = MagicMock()
        mock_serial.send_and_receive.side_effect = Exception("通信超时")

        meter = _make_meter(mock_serial)
        assert meter.read_power() == 0.0
