"""DataAnalyzer 单元测试"""
import pytest
import numpy as np
import pandas as pd
from src.data.data_analyzer import DataAnalyzer


def _make_sample_df() -> pd.DataFrame:
    """构造示例数据DataFrame"""
    n = 20
    data = {
        '时间戳': [1000.0 + i * 0.5 for i in range(n)],
        'POWER': [1.0 + 0.01 * i for i in range(n)],
        '电源1电流1': [3.5] * n,
        '电源1电流2': [3.5] * n,
        '电源2电流1': [3.0] * n,
        '电源2电流2': [3.0] * n,
        '电源3电流1': [2.5] * n,
        '电源3电流2': [2.5] * n,
        '主放LD1': [3.5] * n,
        '预放LD1': [1.2] * n,
        '支路1种子能量监测': [1000 + i for i in range(n)],
        '泵浦1温度': [25.0] * n,
        '温箱温度': [25.0 + 0.1 * i for i in range(n)],
    }
    return pd.DataFrame(data)


class TestDataAnalyzer:
    def setup_method(self):
        self.df = _make_sample_df()
        self.analyzer = DataAnalyzer(self.df)

    def test_analyze_power(self):
        result = self.analyzer.analyze_power('POWER')
        assert 'mean' in result
        assert 'max' in result
        assert 'min' in result
        assert 'std' in result
        assert result['count'] == 20
        assert result['max'] >= result['min']

    def test_analyze_power_missing_column(self):
        result = self.analyzer.analyze_power('NONEXISTENT')
        assert result == {}

    def test_analyze_power_none_data(self):
        analyzer = DataAnalyzer(None)
        assert analyzer.analyze_power('POWER') == {}

    def test_analyze_startup_mean(self):
        result = self.analyzer.analyze_startup_mean(1002.0, 'POWER')
        assert 'mean' in result
        assert result['count'] <= 20

    def test_analyze_startup_mean_no_data(self):
        analyzer = DataAnalyzer(None)
        assert analyzer.analyze_startup_mean(0) == {}

    def test_get_time_range_subset(self):
        subset = self.analyzer.get_time_range_subset(1002.0, 1005.0)
        assert len(subset) > 0
        assert subset['时间戳'].min() >= 1002.0
        assert subset['时间戳'].max() <= 1005.0

    def test_get_time_range_subset_empty(self):
        subset = self.analyzer.get_time_range_subset(9999.0, 10000.0)
        assert len(subset) == 0

    def test_calculate_full_power_array(self):
        result = self.analyzer.calculate_full_power_array('POWER')
        assert isinstance(result, list)
        assert len(result) > 0

    def test_calculate_full_power_array_missing(self):
        result = self.analyzer.calculate_full_power_array('NONEXISTENT')
        assert result == []

    def test_calculate_total_power_consumption(self):
        total = self.analyzer.calculate_total_power_consumption()
        assert total > 0  # 6 channels × mean current × 5V

    def test_calculate_total_power_none(self):
        analyzer = DataAnalyzer(None)
        assert analyzer.calculate_total_power_consumption() == 0.0

    def test_calculate_telemetry_current(self):
        result = self.analyzer.calculate_telemetry_current()
        assert '主放LD1' in result
        assert 'mean' in result['主放LD1']

    def test_calculate_telemetry_energy_power(self):
        result = self.analyzer.calculate_telemetry_energy_power()
        assert '支路1种子能量监测' in result
        assert 'mean' in result['支路1种子能量监测']

    def test_analyze_temperature(self):
        result = self.analyzer.analyze_temperature()
        assert '泵浦1温度' in result
        assert 'range' in result['泵浦1温度']

    def test_get_statistics_summary(self):
        summary = self.analyzer.get_statistics_summary()
        assert 'POWER' in summary
        assert 'mean' in summary['POWER']

    def test_get_statistics_summary_none(self):
        analyzer = DataAnalyzer(None)
        assert analyzer.get_statistics_summary() == {}
