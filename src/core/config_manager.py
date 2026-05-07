"""配置管理器"""
import json
import os
from typing import Any, Optional
from src.core.constants import DEFAULT_CONFIG_DIR


class ConfigManager:
    """配置文件读写管理"""

    def __init__(self, config_dir: str = DEFAULT_CONFIG_DIR):
        self.config_dir = config_dir
        self._configs: dict[str, dict] = {}
        os.makedirs(config_dir, exist_ok=True)

    def load(self, name: str) -> dict:
        """加载配置文件"""
        filepath = os.path.join(self.config_dir, f"{name}.json")
        if not os.path.exists(filepath):
            return {}
        with open(filepath, 'r', encoding='utf-8') as f:
            self._configs[name] = json.load(f)
        return self._configs[name]

    def save(self, name: str, data: dict):
        """保存配置文件"""
        filepath = os.path.join(self.config_dir, f"{name}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self._configs[name] = data

    def get(self, name: str, key: str = None, default: Any = None) -> Any:
        """获取配置值"""
        if name not in self._configs:
            self.load(name)
        config = self._configs.get(name, {})
        if key is None:
            return config
        keys = key.split('.')
        value = config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, name: str, key: str, value: Any):
        """设置配置值"""
        if name not in self._configs:
            self._configs[name] = {}
        keys = key.split('.')
        config = self._configs[name]
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def load_app_config(self) -> dict:
        """加载应用配置"""
        return self.load("app_config")

    def load_instrument_config(self) -> dict:
        """加载仪器配置"""
        return self.load("instrument_config")

    def load_product_config(self) -> dict:
        """加载产品配置"""
        return self.load("product_config")
