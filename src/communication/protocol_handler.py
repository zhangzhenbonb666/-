"""协议处理/指令库 - 对应原'指令库.vi'"""
import struct
import time
from typing import Optional
from src.communication.frame_422 import Frame422
from src.communication.serial_comm import SerialComm
from src.core.constants import (
    CMD_POWER_ON, CMD_POWER_OFF, CMD_QUERY_STATUS,
    CMD_SET_CURRENT, CMD_SWITCH_BRANCH, CMD_COLD_START, CMD_HOT_START,
)


class ProtocolHandler:
    """产品通信协议处理器

    负责构建各种控制指令帧、发送指令、接收并解析响应
    """

    def __init__(self, product_type: str, serial_comm: SerialComm):
        self.product_type = product_type
        self.serial = serial_comm
        self._last_cmd_count = 0
        self._last_telemetry_count = 0

    def send_and_receive(self, cmd_bytes: bytes,
                         timeout: float = 2.0,
                         expect_size: int = 64) -> Optional[dict]:
        """发送指令并接收响应 - 对应原'单次发收.vi'

        Args:
            cmd_bytes: 完整的422帧指令
            timeout: 超时时间
            expect_size: 期望接收字节数

        Returns:
            解析后的响应字典, 失败返回None
        """
        try:
            raw = self.serial.send_and_receive(
                cmd_bytes, expect_size=expect_size, timeout=timeout
            )
            if raw and len(raw) >= 8:
                frame = Frame422.parse_frame(raw)
                if frame.valid:
                    return {
                        'cmd_code': frame.cmd_code,
                        'data': frame.data,
                        'raw': raw,
                        'valid': True,
                    }
            return {'valid': False, 'raw': raw}
        except Exception as e:
            return {'valid': False, 'error': str(e)}

    def build_power_on_cmd(self, branch: int = 1) -> bytes:
        """构建开机指令"""
        data = struct.pack('>B', branch)
        return Frame422.build_frame(CMD_POWER_ON, data)

    def build_power_off_cmd(self, branch: int = 1) -> bytes:
        """构建关机指令"""
        data = struct.pack('>B', branch)
        return Frame422.build_frame(CMD_POWER_OFF, data)

    def build_query_status_cmd(self) -> bytes:
        """构建状态查询指令"""
        return Frame422.build_frame(CMD_QUERY_STATUS)

    def build_set_current_cmd(self, branch: int, ld_index: int,
                               current_ma: float) -> bytes:
        """构建设置电流指令"""
        data = struct.pack('>BBf', branch, ld_index, current_ma)
        return Frame422.build_frame(CMD_SET_CURRENT, data)

    def build_switch_branch_cmd(self, branch: int) -> bytes:
        """构建切换支路指令"""
        data = struct.pack('>B', branch)
        return Frame422.build_frame(CMD_SWITCH_BRANCH, data)

    def build_set_main_amp_current_cmd(self, branch: int, ld: int,
                                        current_a: float) -> bytes:
        """设置主放电流 (对应流程中 '设置支路1发射主放电流-0A')"""
        return self.build_set_current_cmd(branch, ld, current_a * 1000)

    def query_telemetry(self, timeout: float = 2.0) -> Optional[dict]:
        """发送状态查询并返回遥测数据 (由调方使用 TelemetryParser 解析)"""
        cmd = self.build_query_status_cmd()
        return self.send_and_receive(cmd, timeout=timeout)

    def build_safe_write(self, cmd_bytes: bytes) -> Optional[dict]:
        """安全写入 - 对应原'安全VISA写入.vi' (串口版本)
        带重试和错误处理的发送
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                result = self.send_and_receive(cmd_bytes, timeout=2.0)
                if result and result.get('valid'):
                    return result
            except Exception:
                time.sleep(0.5)
        return None
