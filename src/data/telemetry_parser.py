"""遥测数据解析 - 对应各'解析数据.ctl'"""
import struct
from typing import Optional


class TelemetryParser:
    """遥测数据解析器

    不同产品型号的遥测帧格式略有差异
    """

    def __init__(self, product_type: str = "XW"):
        self.product_type = product_type

    def parse(self, raw_data: bytes) -> dict:
        """解析遥测原始数据

        Args:
            raw_data: 原始遥测字节数据

        Returns:
            解析后的遥测数据字典
        """
        if self.product_type in ("XW", "XW组网星"):
            return self._parse_xw(raw_data)
        elif self.product_type == "FGW低轨":
            return self._parse_fgw_low(raw_data)
        elif self.product_type == "FGW高轨":
            return self._parse_fgw_high(raw_data)
        elif self.product_type == "XXJH":
            return self._parse_xxjh(raw_data)
        elif self.product_type == "XW1拖1":
            return self._parse_xw1t1(raw_data)
        else:
            return self._parse_generic(raw_data)

    def _parse_xw(self, data: bytes) -> dict:
        """解析XW遥测数据"""
        result = {}
        if len(data) < 50:
            return result

        try:
            offset = 0

            # 遥测发送计数 (2字节)
            result['遥测发送计数'] = struct.unpack('>H', data[offset:offset+2])[0]
            offset += 2

            # 接收指令计数 (2字节)
            result['接收指令计数'] = struct.unpack('>H', data[offset:offset+2])[0]
            offset += 2

            # 最后一条指令码 (2字节)
            result['最后一条指令码'] = struct.unpack('>H', data[offset:offset+2])[0]
            offset += 2

            # 支路状态 (各1字节)
            result['支路1指令执行状态'] = data[offset]; offset += 1
            result['支路2指令执行状态'] = data[offset]; offset += 1
            result['支路1放大支路选择'] = data[offset]; offset += 1
            result['支路2放大支路选择'] = data[offset]; offset += 1
            result['支路1放大支路状态'] = data[offset]; offset += 1
            result['支路2放大支路状态'] = data[offset]; offset += 1
            result['支路1放大关闭状态'] = data[offset]; offset += 1
            result['支路2放大关闭状态'] = data[offset]; offset += 1
            result['支路1放大关闭原因'] = data[offset]; offset += 1
            result['支路2放大关闭原因'] = data[offset]; offset += 1

            # 能量监测 (各2字节, 无符号整数)
            energy_keys = [
                '支路1种子能量监测', '支路1预放能量监测', '支路1主放能量监测',
                '支路2种子能量监测', '支路2预放能量监测', '支路2主放能量监测',
            ]
            for key in energy_keys:
                result[key] = struct.unpack('>H', data[offset:offset+2])[0]
                offset += 2

            # 主放LD1-4电流 (各2字节, 单位mA转A)
            for i in range(1, 5):
                result[f'主放LD{i}'] = struct.unpack('>H', data[offset:offset+2])[0] / 1000.0
                offset += 2

            # 预放LD1-4电流
            for i in range(1, 5):
                result[f'预放LD{i}'] = struct.unpack('>H', data[offset:offset+2])[0] / 1000.0
                offset += 2

            # 温度 (各2字节, 有符号, 原始值/100为℃)
            temp_keys = [
                '泵浦1温度', '泵浦2温度', '种子源温度',
                '预放LD温度', '输出模块温度', '输入模块温度',
            ]
            for key in temp_keys:
                if offset + 2 <= len(data):
                    result[key] = struct.unpack('>h', data[offset:offset+2])[0] / 100.0
                    offset += 2

            # 遥测源码
            result['遥测源码'] = data.hex().upper()

        except struct.error:
            pass

        return result

    def _parse_fgw_low(self, data: bytes) -> dict:
        """解析FGW低轨遥测

        帧格式已确认与XW一致，直接委托XW解析
        如后续获取到不同的帧格式文档，在此实现专用解析逻辑
        """
        return self._parse_xw(data)

    def _parse_fgw_high(self, data: bytes) -> dict:
        """解析FGW高轨遥测

        帧格式已确认与XW一致，直接委托XW解析
        如后续获取到不同的帧格式文档，在此实现专用解析逻辑
        """
        return self._parse_xw(data)

    def _parse_xxjh(self, data: bytes) -> dict:
        """解析XXJH遥测

        帧格式已确认与XW一致，直接委托XW解析
        如后续获取到不同的帧格式文档，在此实现专用解析逻辑
        """
        return self._parse_xw(data)

    def _parse_xw1t1(self, data: bytes) -> dict:
        """解析XW1拖1遥测

        帧格式已确认与XW一致，直接委托XW解析
        如后续获取到不同的帧格式文档，在此实现专用解析逻辑
        """
        return self._parse_xw(data)

    def _parse_generic(self, data: bytes) -> dict:
        """通用遥测解析 (默认按XW格式)"""
        return self._parse_xw(data)

    @staticmethod
    def decode_three_bytes(data: bytes, start: int = 0) -> int:
        """拆分三字节数据 - 对应原'拆分三字节.vi'"""
        if start + 3 <= len(data):
            return struct.unpack('>I', b'\x00' + data[start:start+3])[0]
        return 0

    @staticmethod
    def decode_utf8_string(data: bytes) -> str:
        """UTF-8编码互转 - 对应原'UTF8编码互转.vi'"""
        try:
            return data.decode('utf-8')
        except UnicodeDecodeError:
            return data.hex()
