"""JSON生成与解析 - 对应原'JSON生成与解析.vi'"""
import json
from typing import Any


class JsonHandler:
    """JSON数据的生成与解析"""

    @staticmethod
    def generate(data: dict, indent: int = 2) -> str:
        """将字典转为JSON字符串"""
        return json.dumps(data, ensure_ascii=False, indent=indent)

    @staticmethod
    def parse(json_str: str) -> dict:
        """将JSON字符串解析为字典"""
        return json.loads(json_str)

    @staticmethod
    def save_to_file(data: dict, filepath: str, indent: int = 2):
        """保存为JSON文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)

    @staticmethod
    def load_from_file(filepath: str) -> dict:
        """从JSON文件加载"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    @staticmethod
    def merge(base: dict, override: dict) -> dict:
        """合并两个字典(深层合并)"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = JsonHandler.merge(result[key], value)
            else:
                result[key] = value
        return result
