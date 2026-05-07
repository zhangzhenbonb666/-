"""数据分析 - 对应原'分析数据文件夹.vi'、'主放功率分析.vi'等"""
import numpy as np
import pandas as pd
from typing import Optional


class DataAnalyzer:
    """测试数据分析功能"""

    def __init__(self, data: pd.DataFrame = None):
        self.data = data

    def load_data(self, filepath: str):
        """加载CSV数据"""
        from src.data.csv_manager import CSVManager
        manager = CSVManager()
        self.data = manager.read_file(filepath)

    def set_data(self, data: pd.DataFrame):
        """设置数据"""
        self.data = data

    def analyze_power(self, column: str = 'POWER') -> dict:
        """功率分析 - 对应原'主放功率分析.vi'

        Args:
            column: 功率数据列名

        Returns:
            功率统计字典
        """
        if self.data is None or column not in self.data.columns:
            return {}

        series = self.data[column].dropna()
        if series.empty:
            return {}

        return {
            'mean': float(series.mean()),
            'max': float(series.max()),
            'min': float(series.min()),
            'std': float(series.std()),
            'range': float(series.max() - series.min()),
            'count': len(series),
            'first': float(series.iloc[0]),
            'last': float(series.iloc[-1]),
        }

    def analyze_startup_mean(self, startup_time: float,
                              column: str = 'POWER') -> dict:
        """取开机时某数据均值 - 对应原'取开机时某数据均值.vi'

        Args:
            startup_time: 开机时间戳
            column: 要分析的数据列

        Returns:
            开机后数据的统计信息
        """
        if self.data is None:
            return {}

        # 筛选开机后的数据
        if '时间戳' in self.data.columns:
            mask = self.data['时间戳'] >= startup_time
            subset = self.data.loc[mask, column].dropna()
            if subset.empty:
                return {}

            # 取开机后前N个数据点的均值
            n_points = min(20, len(subset))
            early_data = subset.iloc[:n_points]

            return {
                'mean': float(early_data.mean()),
                'std': float(early_data.std()),
                'count': n_points,
                'time_range': f"{startup_time} ~ {startup_time + n_points * 0.5}s",
            }
        return {}

    def get_time_range_subset(self, start: float, end: float,
                               time_column: str = '时间戳') -> pd.DataFrame:
        """取某数组在时间范围内的子集 - 对应原'取某数组在时间范围内的子集.vi'

        Args:
            start: 起始时间
            end: 结束时间
            time_column: 时间列名

        Returns:
            时间范围内的数据子集
        """
        if self.data is None or time_column not in self.data.columns:
            return pd.DataFrame()

        mask = (self.data[time_column] >= start) & (self.data[time_column] <= end)
        return self.data.loc[mask].copy()

    def calculate_full_power_array(self, power_column: str = 'POWER') -> list:
        """计算满功率数组 - 对应原'计算满功率数组.vi'"""
        if self.data is None or power_column not in self.data.columns:
            return []

        series = self.data[power_column].dropna()
        # 筛选功率达到满功率的数据点 (大于均值的90%)
        threshold = series.mean() * 0.9
        return series[series >= threshold].tolist()

    def calculate_total_power_consumption(self) -> float:
        """计算整机功耗 - 对应原'计算整机功耗.vi'"""
        if self.data is None:
            return 0.0

        total = 0.0
        for i in range(1, 4):
            for ch in [1, 2]:
                col = f'电源{i}电流{ch}'
                if col in self.data.columns:
                    series = self.data[col].dropna()
                    if not series.empty:
                        # 假设电压为5V
                        total += series.mean() * 5.0
        return total

    def calculate_telemetry_current(self) -> dict:
        """计算遥测量(电流) - 对应原'计算遥测量（电流）.vi'"""
        result = {}
        if self.data is None:
            return result

        for i in range(1, 5):
            for prefix in ['主放LD', '预放LD']:
                col = f'{prefix}{i}'
                if col in self.data.columns:
                    series = self.data[col].dropna()
                    if not series.empty:
                        result[col] = {
                            'mean': float(series.mean()),
                            'max': float(series.max()),
                            'min': float(series.min()),
                        }
        return result

    def calculate_telemetry_energy_power(self) -> dict:
        """计算遥测量(能量与功率) - 对应原'计算遥测量（能量与功率）.vi'"""
        result = {}
        if self.data is None:
            return result

        energy_keys = [
            '支路1种子能量监测', '支路1预放能量监测', '支路1主放能量监测',
            '支路2种子能量监测', '支路2预放能量监测', '支路2主放能量监测',
        ]

        for key in energy_keys:
            if key in self.data.columns:
                series = self.data[key].dropna()
                if not series.empty:
                    result[key] = {
                        'mean': float(series.mean()),
                        'max': float(series.max()),
                        'min': float(series.min()),
                    }
        return result

    def analyze_temperature(self) -> dict:
        """温度分析"""
        result = {}
        if self.data is None:
            return result

        temp_keys = [
            '泵浦1温度', '泵浦2温度', '种子源温度',
            '预放LD温度', '输出模块温度', '输入模块温度', '温箱温度',
        ]

        for key in temp_keys:
            if key in self.data.columns:
                series = self.data[key].dropna()
                if not series.empty:
                    result[key] = {
                        'mean': float(series.mean()),
                        'max': float(series.max()),
                        'min': float(series.min()),
                        'range': float(series.max() - series.min()),
                    }
        return result

    def get_statistics_summary(self) -> dict:
        """获取数据统计摘要"""
        if self.data is None:
            return {}

        summary = {}
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            series = self.data[col].dropna()
            if not series.empty:
                summary[col] = {
                    'mean': float(series.mean()),
                    'std': float(series.std()),
                    'min': float(series.min()),
                    'max': float(series.max()),
                }
        return summary
