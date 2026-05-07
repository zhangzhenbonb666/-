"""波长计驱动 - IMAQ6370C"""
from src.instruments.base_instrument import BaseInstrument
from src.core.constants import InstrumentType


class WavelengthMeter(BaseInstrument):
    """波长计驱动"""

    @property
    def instrument_type(self) -> str:
        return InstrumentType.WAVELENGTH_METER

    def read_wavelength(self) -> float:
        """读取波长(nm)"""
        resp = self.query("MEAS:WAV?")
        return float(resp.strip())

    def read_smsr(self) -> float:
        """读取边模抑制比(dB)"""
        resp = self.query("MEAS:SMSR?")
        return float(resp.strip())

    def read_power(self) -> float:
        """读取光功率(dBm)"""
        resp = self.query("MEAS:POW?")
        return float(resp.strip())

    def set_wavelength_range(self, min_nm: float, max_nm: float):
        """设置波长测量范围"""
        self.write(f"SENS:WAV:MIN {min_nm:.3f}NM")
        self.write(f"SENS:WAV:MAX {max_nm:.3f}NM")


class IMAQ6370C(WavelengthMeter):
    """IMAQ6370C波长计驱动

    TODO: 需获取IMAQ6370C SCPI手册确认是否有额外的扫描和SMSR测量命令
    当前假设SCPI命令完全兼容WavelengthMeter父类
    """
    pass
