"""示波器驱动 - 支持DS1000Z/MDO4000"""
from src.instruments.base_instrument import BaseInstrument
from src.core.constants import InstrumentType


class Oscilloscope(BaseInstrument):
    """通用示波器基类"""

    @property
    def instrument_type(self) -> str:
        return InstrumentType.OSCILLOSCOPE

    def set_channel(self, channel: int):
        """设置活动通道"""
        self.write(f"CHAN{channel}:DISP ON")

    def set_timebase(self, scale: float):
        """设置时基(s/div)"""
        self.write(f"TIM:SCAL {scale:.6f}")

    def set_trigger_level(self, level: float, source: str = "CHAN1"):
        """设置触发电平"""
        self.write(f"TRIG:EDGE:SOUR {source}")
        self.write(f"TRIG:EDGE:LEV {level:.3f}")

    def set_trigger_mode(self, mode: str = "AUTO"):
        """设置触发模式 AUTO/NORMAL/SINGLE"""
        self.write(f"TRIG:SWE {mode}")

    def capture_screenshot(self) -> bytes:
        """截取屏幕图像"""
        self.write("HCOP:FORM PNG")
        self.write("HCOP:DATA?")
        return self.read_raw()

    def run(self):
        """开始采集"""
        self.write("RUN")

    def stop(self):
        """停止采集"""
        self.write("STOP")

    def single(self):
        """单次触发"""
        self.write("SING")

    def measure(self, parameter: str, source: str = "CHAN1") -> float:
        """测量参数
        parameter: VMAX/VMIN/VPP/VRMS/FREQ/PERIOD/RISE/FALL/PWIDTH/NWIDTH
        """
        resp = self.query(f"MEAS:{parameter}? {source}")
        return float(resp.strip())

    def get_waveform_data(self, source: str = "CHAN1") -> list:
        """获取波形数据"""
        self.write(f"WAV:SOUR {source}")
        self.write("WAV:FORM BYTE")
        self.write("WAV:DATA?")
        return self.query_binary_values("WAV:DATA?", datatype='B')


class DS1000Z(Oscilloscope):
    """DS1000Z-E系列示波器驱动"""

    def set_memory_depth(self, depth: int):
        """设置存储深度"""
        self.write(f"ACQ:MDEP {depth}")

    def set_sample_rate(self, rate: float):
        """设置采样率"""
        self.write(f"ACQ:SRAT {rate:.0f}")


class MDO4000(Oscilloscope):
    """MDO4000系列示波器驱动"""

    def set_bandwidth(self, bw: float, channel: int = 1):
        """设置带宽限制"""
        self.write(f"CH{channel}:BANDWIDTH {bw:.0f}")

    def set_vertical_scale(self, scale: float, channel: int = 1):
        """设置垂直刻度(V/div)"""
        self.write(f"CH{channel}:SCA {scale:.3f}")

    def set_vertical_offset(self, offset: float, channel: int = 1):
        """设置垂直偏移"""
        self.write(f"CH{channel}:OFFS {offset:.3f}")
