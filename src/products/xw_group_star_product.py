"""XW组网星产品控制器 - 独立通信协议"""
import time
from src.products.base_product import BaseProduct
from src.instruments.instrument_manager import InstrumentManager


class XWGroupStarProduct(BaseProduct):
    """XW组网星光纤放大器产品控制器

    使用XW组网通信协议, 与XW(上光通信)协议不同:
    - 指令帧格式有差异
    - 遥测数据字段布局不同
    - 上电/下电时序不同
    - 工作电流参数不同
    """

    def __init__(self, serial_port: str, baudrate: int = 115200):
        super().__init__("XW组网星", serial_port, baudrate)

    def power_on(self, instruments: InstrumentManager = None) -> bool:
        """XW组网星上电

        上电顺序: 电源1 → 延时1s → 电源2 → 延时1s → 电源3
        (与XW不同的延时和顺序)
        """
        try:
            if instruments:
                # 先上电源1
                ps1 = instruments.get_power_supply("电源1")
                if ps1:
                    ps1.output_on(1)
                    time.sleep(1.0)
                    ps1.output_on(2)
                    time.sleep(0.5)

                # 再上电源2
                ps2 = instruments.get_power_supply("电源2")
                if ps2:
                    ps2.output_on(1)
                    time.sleep(1.0)
                    ps2.output_on(2)
                    time.sleep(0.5)

                # 最后上电源3
                ps3 = instruments.get_power_supply("电源3")
                if ps3:
                    ps3.output_on(1)
                    time.sleep(0.5)
                    ps3.output_on(2)
                    time.sleep(0.5)

            time.sleep(3)  # 等待电源稳定
            return True
        except Exception:
            return False

    def power_off(self, instruments: InstrumentManager = None) -> bool:
        """XW组网星下电

        下电顺序: 电源3 → 电源2 → 电源1 (反序)
        """
        try:
            if instruments:
                for name in ["电源3", "电源2", "电源1"]:
                    ps = instruments.get_power_supply(name)
                    if ps:
                        ps.output_all_off()
                        time.sleep(0.5)
            time.sleep(1)
            return True
        except Exception:
            return False

    def startup(self, branch: str = "主", instruments: InstrumentManager = None) -> bool:
        """XW组网星开机"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(0.5)

            branch_num = 1 if branch == "主" else 2
            for ld, current in self.work_currents.items():
                self.set_main_amp_current(branch_num, ld, current)
                time.sleep(0.15)

            time.sleep(1.5)
            return True
        except Exception:
            return False

    def shutdown(self, instruments: InstrumentManager = None) -> bool:
        """XW组网星关机"""
        try:
            # 先将电流清零再发关机指令
            self.set_branch_current_zero(1)
            self.set_branch_current_zero(2)
            time.sleep(0.5)
            cmd = self.protocol.build_power_off_cmd()
            self.protocol.send_and_receive(cmd, timeout=3.0)
            time.sleep(1)
            return True
        except Exception:
            return False

    def cold_startup(self, branch: str = "主") -> dict:
        """XW组网星冷启动 - 分步预热"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(1)

            branch_num = 1 if branch == "主" else 2
            # 冷启动分步电流
            steps = self.cold_startup_steps
            for step in steps:
                for ld in range(1, 5):
                    self.set_main_amp_current(branch_num, ld, step)
                    time.sleep(0.1)
                time.sleep(self.cold_startup_wait)

            telemetry = self.read_telemetry()
            return {'success': True, 'branch': branch, 'telemetry': telemetry}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def hot_startup(self, branch: str = "主") -> dict:
        """XW组网星热启动"""
        try:
            if not self.is_connected():
                self.connect()
            time.sleep(0.5)

            branch_num = 1 if branch == "主" else 2
            for ld in range(1, 5):
                current = self.work_currents.get(ld, 3.8)
                self.set_main_amp_current(branch_num, ld, current)
                time.sleep(0.1)

            time.sleep(self.hot_startup_wait)
            telemetry = self.read_telemetry()
            return {'success': True, 'branch': branch, 'telemetry': telemetry}
        except Exception as e:
            return {'success': False, 'error': str(e)}
