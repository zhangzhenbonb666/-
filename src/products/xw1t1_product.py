"""XW1拖1(一代增强)产品控制器"""
import time
from src.products.base_product import BaseProduct
from src.instruments.instrument_manager import InstrumentManager


class XW1T1Product(BaseProduct):
    """XW一代增强光纤放大器产品控制器

    上电: 电源1 → 电源3 → 电源2 (不同顺序)
    下电: 电源2 → 电源3 → 电源1 (反序)
    """

    def __init__(self, serial_port: str, baudrate: int = 115200):
        super().__init__("XW1拖1", serial_port, baudrate)

    def power_on(self, instruments: InstrumentManager = None) -> bool:
        """XW1拖1上电: 电源1 → 电源3 → 电源2"""
        try:
            if instruments:
                # 电源1先上
                ps1 = instruments.get_power_supply("电源1")
                if ps1:
                    ps1.output_on(1)
                    time.sleep(0.5)
                    ps1.output_on(2)
                    time.sleep(0.5)

                # 电源3
                ps3 = instruments.get_power_supply("电源3")
                if ps3:
                    ps3.output_on(1)
                    time.sleep(0.5)
                    try:
                        ps3.output_on(2)
                    except Exception:
                        pass
                    time.sleep(0.5)

                # 电源2最后上
                ps2 = instruments.get_power_supply("电源2")
                if ps2:
                    ps2.output_on(1)
                    time.sleep(0.5)
                    ps2.output_on(2)
                    time.sleep(0.5)

            time.sleep(2)
            return True
        except Exception:
            return False

    def power_off(self, instruments: InstrumentManager = None) -> bool:
        """XW1拖1下电: 电源2 → 电源3 → 电源1 (反序)"""
        try:
            if instruments:
                for name in ["电源2", "电源3", "电源1"]:
                    ps = instruments.get_power_supply(name)
                    if ps:
                        ps.output_all_off()
                        time.sleep(0.3)
            time.sleep(1)
            return True
        except Exception:
            return False

    def startup(self, branch: str = "主", instruments: InstrumentManager = None) -> bool:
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
