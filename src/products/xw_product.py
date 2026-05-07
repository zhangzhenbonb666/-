"""XW产品控制器"""
import time
from src.products.base_product import BaseProduct
from src.instruments.instrument_manager import InstrumentManager


class XWProduct(BaseProduct):
    """星网(XW)光纤放大器产品控制器

    上电: 电源1 → 电源2 → 电源3 (各延时0.5s)
    下电: 同时关闭所有电源
    """

    def __init__(self, serial_port: str, baudrate: int = 115200):
        super().__init__("XW", serial_port, baudrate)

    def power_on(self, instruments: InstrumentManager = None) -> bool:
        """XW上电: 电源1 → 电源2 → 电源3 依次上电, 各延时0.5s"""
        try:
            if instruments:
                for name in ["电源1", "电源2", "电源3"]:
                    ps = instruments.get_power_supply(name)
                    if ps:
                        ps.output_on(1)
                        time.sleep(0.5)
                        ps.output_on(2)
                        time.sleep(0.5)
            time.sleep(2)
            return True
        except Exception:
            return False

    def power_off(self, instruments: InstrumentManager = None) -> bool:
        """XW下电: 同时关闭所有电源"""
        try:
            if instruments:
                for name in ["电源1", "电源2", "电源3"]:
                    ps = instruments.get_power_supply(name)
                    if ps:
                        ps.output_all_off()
                        time.sleep(0.3)
            time.sleep(1)
            return True
        except Exception:
            return False

    def startup(self, branch: str = "主", instruments: InstrumentManager = None) -> bool:
        """XW开机: 打开串口 → 设置主放电流"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(0.5)

            branch_num = 1 if branch == "主" else 2
            for ld, current in self.work_currents.items():
                self.set_main_amp_current(branch_num, ld, current)
                time.sleep(0.1)

            time.sleep(1)
            return True
        except Exception:
            return False

    def shutdown(self, instruments: InstrumentManager = None) -> bool:
        """XW关机: 电流清零 → 发送关机指令"""
        try:
            self.set_branch_current_zero(1)
            self.set_branch_current_zero(2)
            time.sleep(0.5)
            cmd = self.protocol.build_power_off_cmd()
            self.protocol.send_and_receive(cmd, timeout=2.0)
            time.sleep(1)
            return True
        except Exception:
            return False

    def cold_startup(self, branch: str = "主") -> dict:
        """XW冷启动: 分步预热电流"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(1)

            branch_num = 1 if branch == "主" else 2
            for step in self.cold_startup_steps:
                for ld in range(1, 5):
                    self.set_main_amp_current(branch_num, ld, step)
                    time.sleep(0.1)
                time.sleep(self.cold_startup_wait)

            telemetry = self.read_telemetry()
            return {'success': True, 'branch': branch, 'telemetry': telemetry}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def hot_startup(self, branch: str = "主") -> dict:
        """XW热启动: 直接设置工作电流"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(0.5)

            branch_num = 1 if branch == "主" else 2
            for ld, current in self.work_currents.items():
                self.set_main_amp_current(branch_num, ld, current)
                time.sleep(0.1)

            time.sleep(self.hot_startup_wait)
            telemetry = self.read_telemetry()
            return {'success': True, 'branch': branch, 'telemetry': telemetry}
        except Exception as e:
            return {'success': False, 'error': str(e)}
