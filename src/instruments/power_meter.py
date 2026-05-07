"""功率计驱动 - 支持PM100D/Ophir/思仪/JW/彩煌"""
from src.instruments.base_instrument import BaseInstrument
from src.core.constants import InstrumentType


class PowerMeter(BaseInstrument):
    """通用功率计基类"""

    @property
    def instrument_type(self) -> str:
        return InstrumentType.POWER_METER

    def read_power(self) -> float:
        """读取功率值(W)"""
        resp = self.query("MEAS:POW?")
        return float(resp.strip())

    def read_power_dbm(self) -> float:
        """读取功率值(dBm)"""
        resp = self.query("MEAS:POW:DBM?")
        return float(resp.strip())

    def set_wavelength(self, wavelength_nm: float):
        """设置波长(nm)"""
        self.write(f"SENS:POW:WAV {wavelength_nm:.1f}NM")

    def get_wavelength(self) -> float:
        """获取当前波长设置"""
        resp = self.query("SENS:POW:WAV?")
        return float(resp.strip())

    def set_average_count(self, count: int):
        """设置平均次数"""
        self.write(f"SENS:AVER:COUN {count}")

    def set_range(self, range_w: float):
        """设置量程(W)"""
        self.write(f"SENS:POW:RANG {range_w:.6f}W")

    def auto_range(self, enable: bool = True):
        """自动量程"""
        self.write(f"SENS:POW:RANG:AUTO {'ON' if enable else 'OFF'}")


class PM100DPowerMeter(PowerMeter):
    """PM100D功率计驱动"""

    def read_energy(self) -> float:
        """读取能量值(J)"""
        resp = self.query("MEAS:ENER?")
        return float(resp.strip())

    def set_averaging(self, count: int):
        """设置平均采样数"""
        self.write(f"SENS:AVER:COUN {count}")


class OphirPowerMeter(PowerMeter):
    """Ophir功率计驱动"""

    def select_sensor(self, sensor_index: int = 0):
        """选择传感器"""
        self.write(f"SENS{sensor_index}:FUNC 'POW:DC'")

    def get_range(self) -> int:
        """获取当前量程"""
        resp = self.query("SENS:POW:RANG?")
        return int(float(resp.strip()))


class SiYiPowerMeter(PowerMeter):
    """思仪功率计驱动 - 对应原'思仪功率计读数.vi'"""

    def read_power_averaged(self, samples: int = 10) -> float:
        """多次采样取平均"""
        self.set_average_count(samples)
        return self.read_power()

    def set_measurement_speed(self, speed: str = "MEDIUM"):
        """设置测量速度 SLOW/MEDIUM/FAST"""
        self.write(f"SENS:POW:APER:ENAB ON")
        speed_map = {"SLOW": 1.0, "MEDIUM": 0.1, "FAST": 0.01}
        t = speed_map.get(speed, 0.1)
        self.write(f"SENS:POW:APER {t}")


class JWPowerMeter(PowerMeter):
    """JW8102A/8103A功率计驱动

    TODO: 需获取JW8102A/8103A SCPI手册确认命令格式是否与父类一致
    当前假设SCPI命令完全兼容PowerMeter父类
    """
    pass


class CaiHuangPowerMeter(PowerMeter):
    """彩煌热电功率计驱动

    使用串口自定义协议通信, 非VISA/GPIB
    TODO: 根据彩煌协议文档替换以下字节帧格式
    """

    def __init__(self, port: str = "", baudrate: int = 9600, **kwargs):
        super().__init__(**kwargs)
        self._port = port
        self._baudrate = baudrate
        self._serial = None

    def connect(self) -> bool:
        """通过串口连接彩煌功率计"""
        try:
            from src.communication.serial_comm import SerialComm
            self._serial = SerialComm(port=self._port, baudrate=self._baudrate)
            self._is_connected = self._serial.open()
            return self._is_connected
        except Exception:
            return False

    def disconnect(self):
        if self._serial:
            self._serial.close()
        self._is_connected = False

    def read_power(self) -> float:
        """读取功率值(W)

        TODO: 根据彩煌协议文档替换请求帧和响应解析字节
        当前使用占位帧格式: 发送查询指令, 接收ASCII功率值
        """
        if not self._serial:
            return 0.0
        try:
            # TODO: 替换为实际协议帧
            cmd = b'\x01\x03\x00\x00\x00\x02\xC4\x0B'  # 占位Modbus查询帧
            raw = self._serial.send_and_receive(cmd, expect_size=7, timeout=2.0)
            if raw and len(raw) >= 5:
                # TODO: 替换为实际解析逻辑
                import struct
                value = struct.unpack('>H', raw[3:5])[0]
                return value / 1000.0  # 假设单位mW转W
            return 0.0
        except Exception:
            return 0.0

    def read_power_dbm(self) -> float:
        """读取功率值(dBm)"""
        power_w = self.read_power()
        if power_w > 0:
            import math
            return 10 * math.log10(power_w * 1000)  # W转dBm
        return -99.0
