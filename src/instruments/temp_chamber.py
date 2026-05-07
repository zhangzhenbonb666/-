"""温箱控制驱动"""
from src.communication.serial_comm import SerialComm
from src.instruments.base_instrument import BaseInstrument
from src.core.constants import InstrumentType


class TempChamber(BaseInstrument):
    """温箱控制器驱动"""

    def __init__(self, name: str = "温箱", resource_name: str = "",
                 serial_port: str = "", baudrate: int = 9600):
        super().__init__(name, resource_name)
        self._serial: SerialComm | None = None
        if serial_port:
            self._serial = SerialComm(port=serial_port, baudrate=baudrate)

    @property
    def instrument_type(self) -> str:
        return InstrumentType.TEMP_CHAMBER

    def connect(self) -> bool:
        """连接温箱"""
        if self._serial:
            return self._serial.open()
        return super().connect()

    def disconnect(self):
        """断开温箱连接"""
        if self._serial:
            self._serial.close()
        else:
            super().disconnect()

    def get_temperature(self) -> float:
        """获取当前温度(℃)"""
        if self._serial:
            # 发送查询指令 (具体指令取决于温箱型号)
            cmd = b'\x01\x03\x00\x00\x00\x02'  # Modbus RTU示例
            resp = self._serial.send_and_receive(cmd, expect_size=9, timeout=2.0)
            if resp and len(resp) >= 7:
                import struct
                raw = struct.unpack('>h', resp[3:5])[0]
                return raw / 10.0
            return 0.0
        else:
            resp = self.query("TEMP?")
            return float(resp.strip())

    def get_temperature_setpoint(self) -> float:
        """获取设定温度"""
        if self._serial:
            cmd = b'\x01\x03\x00\x01\x00\x02'
            resp = self._serial.send_and_receive(cmd, expect_size=9, timeout=2.0)
            if resp and len(resp) >= 7:
                import struct
                raw = struct.unpack('>h', resp[3:5])[0]
                return raw / 10.0
            return 0.0
        else:
            resp = self.query("TEMP:SET?")
            return float(resp.strip())

    def set_temperature(self, temp: float):
        """设定目标温度"""
        if self._serial:
            import struct
            raw = int(temp * 10)
            data = struct.pack('>Hh', 0x0001, raw)
            cmd = b'\x01\x10' + struct.pack('>HH', 0x0001, 0x0002) + bytes([4]) + data
            self._serial.send(cmd)
        else:
            self.write(f"TEMP:SET {temp:.1f}")

    def set_program(self, program_name: str):
        """设置温变曲线程序"""
        self.write(f"PROG:SEL '{program_name}'")

    def start_program(self):
        """启动温变程序"""
        self.write("PROG:RUN")

    def stop_program(self):
        """停止温变程序"""
        self.write("PROG:STOP")

    def pause_program(self):
        """暂停温变程序"""
        self.write("PROG:PAUS")

    def get_program_status(self) -> str:
        """获取程序运行状态"""
        resp = self.query("PROG:STAT?")
        return resp.strip()

    def is_running(self) -> bool:
        """判断程序是否在运行"""
        status = self.get_program_status()
        return "RUN" in status.upper()
