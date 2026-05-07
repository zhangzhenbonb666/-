"""422帧生成与解析 - 对应原'422帧生成.vi'和'422帧解析.vi'"""
import struct
from dataclasses import dataclass
from typing import Optional
from src.core.constants import FRAME_HEADER, FRAME_HEADER_BYTES


@dataclass
class Frame422Data:
    """422帧数据结构"""
    header: int = FRAME_HEADER
    length: int = 0
    cmd_code: int = 0
    data: bytes = b''
    checksum: int = 0
    valid: bool = False


class Frame422:
    """422通信帧的生成与解析

    帧格式:
    +--------+--------+--------+----------+--------+
    | 帧头   | 长度   | 指令码 | 数据     | 校验   |
    | 2字节  | 2字节  | 2字节  | N字节    | 2字节  |
    +--------+--------+--------+----------+--------+
    """

    @staticmethod
    def calc_checksum(data: bytes) -> int:
        """计算CRC-16-CCITT校验"""
        crc = 0xFFFF
        for byte in data:
            crc ^= byte << 8
            for _ in range(8):
                if crc & 0x8000:
                    crc = (crc << 1) ^ 0x1021
                else:
                    crc = crc << 1
                crc &= 0xFFFF
        return crc

    @staticmethod
    def build_frame(cmd_code: int, data: bytes = b'') -> bytes:
        """构建422帧

        Args:
            cmd_code: 指令码
            data: 数据域

        Returns:
            完整的422帧字节串
        """
        # 长度 = 指令码(2) + 数据(N) + 校验(2)
        payload = struct.pack('>H', cmd_code) + data
        length = len(payload) + 2  # +2 for checksum

        # 组装帧 (不含校验)
        frame_without_checksum = (
            FRAME_HEADER_BYTES +
            struct.pack('>H', length) +
            payload
        )

        # 计算校验
        checksum = Frame422.calc_checksum(frame_without_checksum)

        return frame_without_checksum + struct.pack('>H', checksum)

    @staticmethod
    def parse_frame(raw: bytes) -> Frame422Data:
        """解析422帧

        Args:
            raw: 原始字节数据

        Returns:
            Frame422Data 解析结果
        """
        result = Frame422Data()

        if len(raw) < 8:  # 最小帧长度
            return result

        # 检查帧头
        header = struct.unpack('>H', raw[:2])[0]
        if header != FRAME_HEADER:
            return result

        # 读取长度
        length = struct.unpack('>H', raw[2:4])[0]

        # 检查数据完整性
        if len(raw) < 4 + length:
            return result

        # 读取指令码
        cmd_code = struct.unpack('>H', raw[4:6])[0]

        # 读取数据域
        data = raw[6:4 + length - 2]  # 减去校验的2字节

        # 读取校验
        checksum = struct.unpack('>H', raw[4 + length - 2:4 + length])[0]

        # 校验验证
        frame_for_check = raw[:4 + length - 2]
        expected_checksum = Frame422.calc_checksum(frame_for_check)

        result.header = header
        result.length = length
        result.cmd_code = cmd_code
        result.data = data
        result.checksum = checksum
        result.valid = (checksum == expected_checksum)

        return result

    @staticmethod
    def find_frame(data: bytes) -> tuple[Optional[Frame422Data], int]:
        """从数据流中找到第一个有效帧

        Args:
            data: 原始数据流

        Returns:
            (帧数据, 帧结束位置) 或 (None, 0)
        """
        idx = 0
        while idx <= len(data) - 2:
            # 查找帧头
            header_pos = data.find(FRAME_HEADER_BYTES, idx)
            if header_pos == -1:
                return None, 0

            if header_pos + 4 > len(data):
                return None, header_pos

            # 读取长度
            length = struct.unpack('>H', data[header_pos + 2:header_pos + 4])[0]
            frame_end = header_pos + 4 + length

            if frame_end > len(data):
                # 数据不完整，等待更多数据
                return None, header_pos

            # 尝试解析
            frame_data = data[header_pos:frame_end]
            result = Frame422.parse_frame(frame_data)
            if result.valid:
                return result, frame_end
            else:
                idx = header_pos + 2  # 跳过当前帧头继续查找

        return None, 0

    @staticmethod
    def encode_params(params: dict, fmt: str = '') -> bytes:
        """编码参数为字节数据

        Args:
            params: 参数字典
            fmt: struct格式字符串，如'>HHf'表示2字节无符号+2字节无符号+浮点

        Returns:
            编码后的字节串
        """
        if fmt:
            values = list(params.values())
            return struct.pack(fmt, *values)
        else:
            # 默认将所有值转为字节
            result = b''
            for v in params.values():
                if isinstance(v, int):
                    result += struct.pack('>H', v & 0xFFFF)
                elif isinstance(v, float):
                    result += struct.pack('>f', v)
                elif isinstance(v, bytes):
                    result += v
            return result
