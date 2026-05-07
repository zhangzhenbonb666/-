"""格式转换工具 - 对应原'格式函数'目录"""
import struct


def string_to_array(data: str, separator: str = ',') -> list:
    """字符串转数组 - 对应原'字符串转数组.vi'"""
    return data.split(separator)


def array_to_string(arr: list, separator: str = ',') -> str:
    """数组转字符串 - 对应原'数组转字符串.vi'"""
    return separator.join(str(x) for x in arr)


def filter_extension(filename: str, extensions: list) -> bool:
    """拓展名过滤 - 对应原'拓展名过滤.vi'"""
    import os
    _, ext = os.path.splitext(filename)
    return ext.lower() in [e.lower() for e in extensions]


def utf8_encode(text: str) -> bytes:
    """UTF-8编码 - 对应原'UTF8编码互转.vi'"""
    return text.encode('utf-8')


def utf8_decode(data: bytes) -> str:
    """UTF-8解码"""
    return data.decode('utf-8', errors='replace')


def split_three_bytes(data: bytes, start: int = 0) -> int:
    """拆分三字节 - 对应原'拆分三字节.vi'

    将3个字节解析为一个24位无符号整数
    """
    if start + 3 <= len(data):
        return struct.unpack('>I', b'\x00' + data[start:start+3])[0]
    return 0


def fgw_high_code_to_temp(code: int) -> float:
    """FGW高轨码值转温度 - 对应原'FGW高轨码值-T.vi'

    将ADC原始码值转换为温度值
    """
    # 线性转换: 温度 = (码值 - 偏移) * 系数
    # 具体参数需根据实际标定数据调整
    offset = 0x8000
    coefficient = 0.01
    return (code - offset) * coefficient


def parse_display_conversion(raw_value: float, unit: str = '') -> str:
    """解析数据显示转换 - 对应原'解析数据显示转换.vi'

    将原始数值转换为带单位的显示字符串
    """
    if unit == 'A':
        if abs(raw_value) < 0.001:
            return f"{raw_value * 1000000:.1f}μA"
        elif abs(raw_value) < 1.0:
            return f"{raw_value * 1000:.2f}mA"
        else:
            return f"{raw_value:.4f}A"
    elif unit == 'W':
        if abs(raw_value) < 0.001:
            return f"{raw_value * 1000000:.1f}μW"
        elif abs(raw_value) < 1.0:
            return f"{raw_value * 1000:.2f}mW"
        else:
            return f"{raw_value:.4f}W"
    elif unit == '℃':
        return f"{raw_value:.1f}℃"
    else:
        return f"{raw_value:.4f}"


def telemetry_display_panel(data: dict) -> dict:
    """遥测显示面板 - 对应原'遥测显示面板.vi'

    将原始遥测数据转换为显示格式
    """
    display = {}
    for key, value in data.items():
        if '电流' in key or 'LD' in key:
            display[key] = parse_display_conversion(value, 'A')
        elif '温度' in key:
            display[key] = parse_display_conversion(value, '℃')
        elif '功率' in key or '能量' in key:
            display[key] = parse_display_conversion(value, 'W')
        else:
            display[key] = str(value)
    return display


def time_format_seconds(seconds: float) -> str:
    """将秒数格式化为可读时间"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        mins = int(seconds // 60)
        secs = seconds % 60
        return f"{mins}m{secs:.0f}s"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        return f"{hours}h{mins}m"
    else:
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        return f"{days}d{hours}h"
