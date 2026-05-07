"""抖动分析 - 对应原'分析抖动.vi'和'高低温变化抖动.vi'"""
import numpy as np
import pandas as pd


class JitterAnalyzer:
    """高低温变化抖动分析"""

    def __init__(self, data: pd.DataFrame = None):
        self.data = data

    def set_data(self, data: pd.DataFrame):
        self.data = data

    def analyze_jitter(self, power_column: str = 'POWER',
                       time_column: str = '时间戳') -> dict:
        """分析功率抖动

        Args:
            power_column: 功率数据列名
            time_column: 时间戳列名

        Returns:
            抖动分析结果
        """
        if self.data is None or power_column not in self.data.columns:
            return {}

        power = self.data[power_column].dropna()
        if power.empty:
            return {}

        # 计算相邻数据点的差值
        diff = power.diff().dropna()

        # 抖动 = 功率变化的峰峰值
        jitter_pp = float(power.max() - power.min())

        # 计算标准差抖动
        jitter_std = float(power.std())

        # 最大单步变化
        max_step = float(diff.abs().max())

        # 计算移动平均偏差
        window = min(10, len(power))
        if window > 1:
            rolling_mean = power.rolling(window=window).mean()
            deviation = (power - rolling_mean).dropna()
            max_deviation = float(deviation.abs().max())
        else:
            max_deviation = 0.0

        return {
            'jitter_pp': jitter_pp,
            'jitter_std': jitter_std,
            'max_step': max_step,
            'max_deviation': max_deviation,
            'mean': float(power.mean()),
            'count': len(power),
        }

    def analyze_temp_change_jitter(self, power_column: str = 'POWER',
                                    temp_column: str = '温箱温度') -> dict:
        """高低温变化抖动分析 - 对应原'高低温变化抖动.vi'

        分析温度变化过程中功率的抖动情况
        """
        if self.data is None:
            return {}

        if power_column not in self.data.columns or temp_column not in self.data.columns:
            return {}

        power = self.data[power_column].dropna()
        temp = self.data[temp_column].dropna()

        if power.empty or temp.empty:
            return {}

        # 温度变化阶段的识别
        temp_diff = temp.diff().dropna()

        # 升温阶段
        warming_mask = temp_diff > 0.1  # 温度上升超过0.1度
        # 降温阶段
        cooling_mask = temp_diff < -0.1  # 温度下降超过0.1度
        # 温度稳定阶段
        stable_mask = temp_diff.abs() <= 0.1

        result = {
            'overall': self.analyze_jitter(power_column),
        }

        # 对齐索引
        common_idx = power.index.intersection(temp_diff.index)
        if not common_idx.empty:
            aligned_power = power.loc[common_idx]
            aligned_diff = temp_diff.loc[common_idx]

            # 升温抖动
            warming_idx = aligned_diff[aligned_diff > 0.1].index
            if len(warming_idx) > 0:
                warming_power = aligned_power.loc[warming_idx]
                result['warming'] = {
                    'jitter_pp': float(warming_power.max() - warming_power.min()),
                    'jitter_std': float(warming_power.std()),
                    'mean': float(warming_power.mean()),
                    'count': len(warming_power),
                }

            # 降温抖动
            cooling_idx = aligned_diff[aligned_diff < -0.1].index
            if len(cooling_idx) > 0:
                cooling_power = aligned_power.loc[cooling_idx]
                result['cooling'] = {
                    'jitter_pp': float(cooling_power.max() - cooling_power.min()),
                    'jitter_std': float(cooling_power.std()),
                    'mean': float(cooling_power.mean()),
                    'count': len(cooling_power),
                }

            # 稳定阶段抖动
            stable_idx = aligned_diff[aligned_diff.abs() <= 0.1].index
            if len(stable_idx) > 0:
                stable_power = aligned_power.loc[stable_idx]
                result['stable'] = {
                    'jitter_pp': float(stable_power.max() - stable_power.min()),
                    'jitter_std': float(stable_power.std()),
                    'mean': float(stable_power.mean()),
                    'count': len(stable_power),
                }

        return result

    def generate_jitter_report(self, power_column: str = 'POWER',
                                temp_column: str = '温箱温度') -> dict:
        """生成抖动分析报告"""
        jitter = self.analyze_jitter(power_column)
        temp_jitter = self.analyze_temp_change_jitter(power_column, temp_column)

        report = {
            'power_jitter': jitter,
            'temperature_dependent': temp_jitter,
            'summary': {
                'overall_jitter_pp': jitter.get('jitter_pp', 0),
                'overall_jitter_std': jitter.get('jitter_std', 0),
            }
        }

        # 添加温度区间分析
        if self.data is not None and temp_column in self.data.columns:
            temp = self.data[temp_column].dropna()
            power = self.data[power_column].dropna()
            if not temp.empty and not power.empty:
                common_idx = temp.index.intersection(power.index)
                temp_aligned = temp.loc[common_idx]
                power_aligned = power.loc[common_idx]

                # 按温度区间分组
                temp_ranges = [(-40, -20), (-20, 0), (0, 20), (20, 40), (40, 60), (60, 80)]
                range_analysis = {}
                for low, high in temp_ranges:
                    mask = (temp_aligned >= low) & (temp_aligned < high)
                    if mask.any():
                        range_power = power_aligned.loc[mask]
                        range_analysis[f"{low}~{high}℃"] = {
                            'mean': float(range_power.mean()),
                            'std': float(range_power.std()),
                            'jitter_pp': float(range_power.max() - range_power.min()),
                            'count': len(range_power),
                        }
                report['temperature_range_analysis'] = range_analysis

        return report
