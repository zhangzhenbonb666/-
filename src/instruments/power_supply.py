"""电源驱动 - 支持GPD/GPP/PSW系列"""
from src.instruments.base_instrument import BaseInstrument
from src.core.constants import InstrumentType


class PowerSupply(BaseInstrument):
    """通用程控电源驱动"""

    @property
    def instrument_type(self) -> str:
        return InstrumentType.POWER_SUPPLY

    def set_voltage(self, channel: int, voltage: float):
        """设置通道电压(V)"""
        self.write(f"INST:SEL CH{channel}")
        self.write(f"VOLT {voltage:.3f}")

    def set_current(self, channel: int, current: float):
        """设置通道电流(A)"""
        self.write(f"INST:SEL CH{channel}")
        self.write(f"CURR {current:.4f}")

    def get_voltage(self, channel: int) -> float:
        """读取实际电压"""
        self.write(f"INST:SEL CH{channel}")
        return float(self.query("MEAS:VOLT?"))

    def get_current(self, channel: int) -> float:
        """读取实际电流"""
        self.write(f"INST:SEL CH{channel}")
        return float(self.query("MEAS:CURR?"))

    def get_power(self, channel: int) -> float:
        """读取功率(W)"""
        v = self.get_voltage(channel)
        i = self.get_current(channel)
        return v * i

    def output_on(self, channel: int):
        """打开输出"""
        self.write(f"INST:SEL CH{channel}")
        self.write("OUTP ON")

    def output_off(self, channel: int):
        """关闭输出"""
        self.write(f"INST:SEL CH{channel}")
        self.write("OUTP OFF")

    def output_all_on(self):
        """打开所有通道"""
        self.write("OUTPut:ALL ON")

    def output_all_off(self):
        """关闭所有通道"""
        self.write("OUTPut:ALL OFF")

    def is_output_on(self, channel: int) -> bool:
        """查询输出状态"""
        self.write(f"INST:SEL CH{channel}")
        resp = self.query("OUTP?")
        return resp.strip() == "1"

    def set_over_voltage_protection(self, channel: int, voltage: float):
        """设置过压保护"""
        self.write(f"INST:SEL CH{channel}")
        self.write(f"VOLT:PROT {voltage:.2f}")

    def set_over_current_protection(self, channel: int, current: float):
        """设置过流保护"""
        self.write(f"INST:SEL CH{channel}")
        self.write(f"CURR:PROT {current:.3f}")

    def clear_protection(self, channel: int):
        """清除保护"""
        self.write(f"INST:SEL CH{channel}")
        self.write("OUTP:PROT:CLE")


class GPDPowerSupply(PowerSupply):
    """GPD系列电源 (GPIB接口)

    TODO: 需获取GPD系列SCPI编程手册确认命令集是否与父类一致
    当前假设SCPI命令完全兼容PowerSupply父类, 如有差异需覆写对应方法
    """

    def __init__(self, gpib_address: int = 1, **kwargs):
        super().__init__(**kwargs)
        self._gpib_address = gpib_address
        self._resource_str = f"GPIB0::{gpib_address}::INSTR"


class GPPPowerSupply(PowerSupply):
    """GPP系列电源

    TODO: 需获取GPP系列SCPI编程手册确认是否有电池测试/负载等额外模式
    当前假设SCPI命令完全兼容PowerSupply父类
    """
    pass


class PSWPowerSupply(PowerSupply):
    """PSW系列电源"""

    def set_voltage_current(self, channel: int, voltage: float, current: float):
        """同时设置电压和电流"""
        self.write(f"INST:SEL CH{channel}")
        self.write(f"VOLT {voltage:.3f}")
        self.write(f"CURR {current:.4f}")
