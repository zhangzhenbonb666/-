"""TelemetryParser 单元测试"""
import struct
import pytest
from src.data.telemetry_parser import TelemetryParser


def _build_xw_telemetry() -> bytes:
    """构造一条合法的XW遥测帧数据"""
    data = bytearray()
    # 遥测发送计数 (2B, big-endian unsigned)
    data += struct.pack('>H', 100)
    # 接收指令计数 (2B)
    data += struct.pack('>H', 50)
    # 最后一条指令码 (2B)
    data += struct.pack('>H', 0x01)
    # 支路状态 (各1B, 共10字节)
    data += bytes([1, 1, 0, 0, 1, 1, 0, 0, 0, 0])
    # 能量监测 (6个 × 2B)
    for v in [1000, 2000, 3000, 1100, 2100, 3100]:
        data += struct.pack('>H', v)
    # 主放LD1-4电流 (4 × 2B, 单位mA)
    for v in [3500, 3500, 3500, 3500]:
        data += struct.pack('>H', v)
    # 预放LD1-4电流
    for v in [1200, 1200, 1200, 1200]:
        data += struct.pack('>H', v)
    # 温度 (6 × 2B, 有符号, 原始值×100)
    for v in [2500, 2600, 2700, 2400, 2300, 2200]:
        data += struct.pack('>h', v)
    return bytes(data)


class TestTelemetryParser:
    def setup_method(self):
        self.parser = TelemetryParser("XW")

    def test_parse_xw_basic(self):
        data = _build_xw_telemetry()
        result = self.parser.parse(data)
        assert result['遥测发送计数'] == 100
        assert result['接收指令计数'] == 50
        assert result['最后一条指令码'] == 0x01
        assert result['支路1指令执行状态'] == 1

    def test_parse_xw_ld_currents(self):
        data = _build_xw_telemetry()
        result = self.parser.parse(data)
        assert abs(result['主放LD1'] - 3.5) < 0.001
        assert abs(result['预放LD1'] - 1.2) < 0.001

    def test_parse_xw_temperatures(self):
        data = _build_xw_telemetry()
        result = self.parser.parse(data)
        assert abs(result['泵浦1温度'] - 25.0) < 0.01
        assert abs(result['泵浦2温度'] - 26.0) < 0.01

    def test_parse_xw_energy(self):
        data = _build_xw_telemetry()
        result = self.parser.parse(data)
        assert result['支路1种子能量监测'] == 1000
        assert result['支路2主放能量监测'] == 3100

    def test_parse_short_data_returns_empty(self):
        """数据不足50字节时返回空字典"""
        result = self.parser.parse(b'\x00' * 10)
        assert result == {}

    def test_parse_xw_group_star_uses_xw_format(self):
        """XW组网星应复用XW解析格式"""
        parser = TelemetryParser("XW组网星")
        data = _build_xw_telemetry()
        result = parser.parse(data)
        assert result['遥测发送计数'] == 100

    def test_parse_fgw_low_uses_generic(self):
        """FGW低轨使用通用格式(按XW解析)"""
        parser = TelemetryParser("FGW低轨")
        data = _build_xw_telemetry()
        result = parser.parse(data)
        assert result['遥测发送计数'] == 100

    # ===== F13: FGW低轨遥测字段完整性 =====

    def test_parse_fgw_low_complete_fields(self):
        """F13: FGW低轨遥测返回完整字段集"""
        parser = TelemetryParser("FGW低轨")
        data = _build_xw_telemetry()
        result = parser.parse(data)

        # LD电流字段
        for i in range(1, 5):
            assert f'主放LD{i}' in result, f"缺少字段: 主放LD{i}"
            assert f'预放LD{i}' in result, f"缺少字段: 预放LD{i}"
            assert result[f'主放LD{i}'] > 0, f"主放LD{i} 值不合理"

        # 温度字段
        for key in ['泵浦1温度', '泵浦2温度', '种子源温度', '预放LD温度']:
            assert key in result, f"缺少字段: {key}"

        # 能量监测字段
        for key in ['支路1种子能量监测', '支路1预放能量监测', '支路1主放能量监测',
                    '支路2种子能量监测', '支路2预放能量监测', '支路2主放能量监测']:
            assert key in result, f"缺少字段: {key}"

        # 遥测源码
        assert '遥测源码' in result
        assert len(result['遥测源码']) > 0

    def test_parse_fgw_low_ld_current_values(self):
        """F13: FGW低轨 LD电流值在合理范围内(0~10A)"""
        parser = TelemetryParser("FGW低轨")
        result = parser.parse(_build_xw_telemetry())
        for i in range(1, 5):
            assert 0 < result[f'主放LD{i}'] <= 10.0
            assert 0 < result[f'预放LD{i}'] <= 10.0

    def test_parse_fgw_low_temperature_values(self):
        """F13: FGW低轨温度值在合理范围内(-50~100℃)"""
        parser = TelemetryParser("FGW低轨")
        result = parser.parse(_build_xw_telemetry())
        for key in ['泵浦1温度', '泵浦2温度', '种子源温度']:
            assert -50 < result[key] < 100, f"{key}={result[key]} 超出合理范围"

    def test_parse_fgw_low_short_data_returns_empty(self):
        """F13: FGW低轨数据不足时返回空字典不崩溃"""
        parser = TelemetryParser("FGW低轨")
        assert parser.parse(b'\x00' * 10) == {}
        assert parser.parse(b'') == {}

    def test_parse_fgw_high_complete_fields(self):
        """FGW高轨遥测返回完整字段集"""
        parser = TelemetryParser("FGW高轨")
        result = parser.parse(_build_xw_telemetry())
        assert '主放LD1' in result
        assert '泵浦1温度' in result
        assert '遥测源码' in result

    def test_parse_xxjh_complete_fields(self):
        """XXJH遥测返回完整字段集"""
        parser = TelemetryParser("XXJH")
        result = parser.parse(_build_xw_telemetry())
        assert '主放LD1' in result
        assert '泵浦1温度' in result
        assert '遥测源码' in result

    def test_parse_xw1t1_complete_fields(self):
        """XW1拖1遥测返回完整字段集"""
        parser = TelemetryParser("XW1拖1")
        result = parser.parse(_build_xw_telemetry())
        assert '主放LD1' in result
        assert '泵浦1温度' in result
        assert '遥测源码' in result

    def test_parse_unknown_type_uses_generic(self):
        """未知型号使用通用格式"""
        parser = TelemetryParser("未知型号")
        data = _build_xw_telemetry()
        result = parser.parse(data)
        assert result['遥测发送计数'] == 100

    def test_decode_three_bytes(self):
        data = b'\x00\x01\x02\x03'
        val = TelemetryParser.decode_three_bytes(data, 0)
        assert val == 0x000102

    def test_decode_three_bytes_out_of_range(self):
        val = TelemetryParser.decode_three_bytes(b'\x01', 0)
        assert val == 0

    def test_decode_utf8_string(self):
        assert TelemetryParser.decode_utf8_string(b'hello') == 'hello'

    def test_decode_utf8_string_fallback(self):
        result = TelemetryParser.decode_utf8_string(b'\xff\xfe')
        assert result == 'fffe'
