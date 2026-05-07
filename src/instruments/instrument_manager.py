"""仪器管理器 - 统一管理所有仪器实例"""
from typing import Optional
from src.instruments.base_instrument import BaseInstrument
from src.instruments.power_supply import PowerSupply, GPDPowerSupply, GPPPowerSupply, PSWPowerSupply
from src.instruments.power_meter import PowerMeter, PM100DPowerMeter, OphirPowerMeter, SiYiPowerMeter
from src.instruments.oscilloscope import Oscilloscope, DS1000Z, MDO4000
from src.instruments.temp_chamber import TempChamber
from src.instruments.wavelength_meter import WavelengthMeter, IMAQ6370C


# 类别 -> 模型 -> 类 映射 (二维)
INSTRUMENT_CLASS_MAP = {
    "power_supply": {
        "GPD": GPDPowerSupply, "GPP": GPPPowerSupply, "PSW": PSWPowerSupply,
        "default": PowerSupply,
    },
    "power_meter": {
        "PM100D": PM100DPowerMeter, "Ophir": OphirPowerMeter, "思仪": SiYiPowerMeter,
        "default": PowerMeter,
    },
    "oscilloscope": {
        "DS1000Z": DS1000Z, "MDO4000": MDO4000,
        "default": Oscilloscope,
    },
    "temp_chamber": {"default": TempChamber},
    "wavelength_meter": {
        "IMAQ6370C": IMAQ6370C,
        "default": WavelengthMeter,
    },
}

# 模型名 -> (类别, 类) 反向索引, 由 _build_model_index() 自动生成
_MODEL_INDEX: dict[str, tuple[str, type]] = {}


def _build_model_index():
    """构建模型名反向索引, 用于通过模型名直接查找类别和类"""
    for category, models in INSTRUMENT_CLASS_MAP.items():
        for model_name, cls in models.items():
            if model_name != "default":
                _MODEL_INDEX[model_name] = (category, cls)


_build_model_index()


class InstrumentManager:
    """仪器管理器"""

    def __init__(self):
        self._instruments: dict[str, BaseInstrument] = {}

    def create_instrument(self, config: dict) -> Optional[BaseInstrument]:
        """根据配置创建仪器实例

        支持两种配置格式:
        1. {"category": "power_supply", "model": "GPD", "name": "电源1", "resource": "..."}
        2. {"type": "GPD", "name": "电源1", "resource": "..."}  (自动推断类别)

        优先使用 category+model；若只有 type，则通过 model 索引推断类别。
        """
        inst_name = config.get("name", "")
        inst_model = config.get("model", "")
        inst_category = config.get("category", "")
        inst_type = config.get("type", "")
        resource = config.get("resource", "")

        # 如果同时提供了 category 和 model, 直接查二维映射
        if inst_category and inst_model:
            type_map = INSTRUMENT_CLASS_MAP.get(inst_category, {})
            cls = type_map.get(inst_model) or type_map.get("default")
        # 如果提供了 type (实际是模型名, 如 "GPD"), 通过反向索引推断
        elif inst_type or inst_model:
            model_name = inst_type or inst_model
            if model_name in _MODEL_INDEX:
                category, cls = _MODEL_INDEX[model_name]
            else:
                # 尝试在所有类别中查找
                cls = None
                for cat_map in INSTRUMENT_CLASS_MAP.values():
                    if model_name in cat_map:
                        cls = cat_map[model_name]
                        break
                if cls is None:
                    return None
        # 只有 category, 用 default
        elif inst_category:
            type_map = INSTRUMENT_CLASS_MAP.get(inst_category, {})
            cls = type_map.get("default")
        else:
            return None

        if cls is None:
            return None

        instrument = cls(name=inst_name, resource_name=resource)
        self._instruments[inst_name] = instrument
        return instrument

    def create_from_config_list(self, configs: list[dict]) -> dict[str, Optional[BaseInstrument]]:
        """批量从配置列表创建仪器"""
        results = {}
        for config in configs:
            name = config.get("name", "")
            results[name] = self.create_instrument(config)
        return results

    def add_instrument(self, name: str, instrument: BaseInstrument):
        """添加仪器"""
        self._instruments[name] = instrument

    def get_instrument(self, name: str) -> Optional[BaseInstrument]:
        """获取仪器"""
        return self._instruments.get(name)

    def get_by_category(self, category: str, name: str = "") -> Optional[BaseInstrument]:
        """按类别获取仪器"""
        base_class = {
            "power_supply": PowerSupply,
            "power_meter": PowerMeter,
            "oscilloscope": Oscilloscope,
            "temp_chamber": TempChamber,
            "wavelength_meter": WavelengthMeter,
        }.get(category)
        if base_class is None:
            return None
        for n, inst in self._instruments.items():
            if isinstance(inst, base_class):
                if not name or n == name:
                    return inst
        return None

    def get_power_supply(self, name: str = "") -> Optional[PowerSupply]:
        """获取电源"""
        for n, inst in self._instruments.items():
            if isinstance(inst, PowerSupply):
                if not name or n == name:
                    return inst
        return None

    def get_power_meter(self, name: str = "") -> Optional[PowerMeter]:
        """获取功率计"""
        for n, inst in self._instruments.items():
            if isinstance(inst, PowerMeter):
                if not name or n == name:
                    return inst
        return None

    def get_temp_chamber(self) -> Optional[TempChamber]:
        """获取温箱"""
        for inst in self._instruments.values():
            if isinstance(inst, TempChamber):
                return inst
        return None

    def connect_all(self) -> dict[str, bool]:
        """连接所有仪器"""
        results = {}
        for name, inst in self._instruments.items():
            results[name] = inst.connect()
        return results

    def disconnect_all(self):
        """断开所有仪器"""
        for inst in self._instruments.values():
            inst.disconnect()

    def get_all_instruments(self) -> dict[str, BaseInstrument]:
        return self._instruments.copy()

    def get_connection_status(self) -> dict[str, bool]:
        """获取所有仪器连接状态"""
        return {name: inst.is_connected() for name, inst in self._instruments.items()}
