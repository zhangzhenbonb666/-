"""图表生成"""
import io
import os
import matplotlib
matplotlib.use('Agg')  # 非交互式后端
import matplotlib.pyplot as plt
import pandas as pd
from typing import Optional


# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
plt.rcParams['axes.unicode_minus'] = False


class ChartGenerator:
    """数据图表生成

    所有 generate_* 方法:
    - 有 output_path 时保存到文件并返回文件路径 (str)
    - 无 output_path 时返回 PNG 图片的 bytes
    """

    def _save_or_return(self, fig, output_path: str = "") -> str | bytes:
        """通用保存/返回逻辑"""
        if output_path:
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            fig.savefig(output_path, dpi=150)
            plt.close(fig)
            return output_path

        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150)
        plt.close(fig)
        return buf.getvalue()

    def generate_power_vs_time(self, data: pd.DataFrame,
                                power_col: str = 'POWER',
                                time_col: str = '转换后时间',
                                output_path: str = "") -> str | bytes:
        """生成功率-时间图"""
        fig, ax = plt.subplots(figsize=(10, 5))
        if power_col in data.columns and time_col in data.columns:
            ax.plot(data[time_col], data[power_col], 'b-', linewidth=0.8)
            ax.set_xlabel('时间')
            ax.set_ylabel('功率')
            ax.set_title('功率随时间变化')
            ax.grid(True, alpha=0.3)
        plt.tight_layout()
        return self._save_or_return(fig, output_path)

    def generate_temperature_vs_time(self, data: pd.DataFrame,
                                      temp_col: str = '温箱温度',
                                      time_col: str = '转换后时间',
                                      output_path: str = "") -> str | bytes:
        """生成温度-时间图"""
        fig, ax = plt.subplots(figsize=(10, 5))
        if temp_col in data.columns:
            ax.plot(data.index, data[temp_col], 'r-', linewidth=0.8)
            ax.set_xlabel('采样点')
            ax.set_ylabel('温度(℃)')
            ax.set_title('温箱温度变化')
            ax.grid(True, alpha=0.3)
        plt.tight_layout()
        return self._save_or_return(fig, output_path)

    def generate_current_vs_time(self, data: pd.DataFrame,
                                  output_path: str = "") -> str | bytes:
        """生成电流-时间图"""
        fig, axes = plt.subplots(3, 1, figsize=(10, 10), sharex=True)

        for i, ax in enumerate(axes, 1):
            col1 = f'电源{i}电流1'
            col2 = f'电源{i}电流2'
            if col1 in data.columns:
                ax.plot(data.index, data[col1], label=f'通道1', linewidth=0.8)
            if col2 in data.columns:
                ax.plot(data.index, data[col2], label=f'通道2', linewidth=0.8)
            ax.set_ylabel('电流(A)')
            ax.set_title(f'电源{i}电流')
            ax.legend()
            ax.grid(True, alpha=0.3)

        axes[-1].set_xlabel('采样点')
        plt.tight_layout()
        return self._save_or_return(fig, output_path)

    def generate_multi_parameter_chart(self, data: pd.DataFrame,
                                        columns: list = None,
                                        output_path: str = "") -> str | bytes:
        """生成多参数综合图"""
        if columns is None:
            columns = ['POWER', '温箱温度', '主放LD1', '泵浦1温度']

        available = [c for c in columns if c in data.columns]
        if not available:
            return b''

        fig, axes = plt.subplots(len(available), 1, figsize=(12, 3 * len(available)),
                                  sharex=True)
        if len(available) == 1:
            axes = [axes]

        for ax, col in zip(axes, available):
            ax.plot(data.index, data[col], linewidth=0.8)
            ax.set_ylabel(col)
            ax.grid(True, alpha=0.3)

        axes[-1].set_xlabel('采样点')
        plt.tight_layout()
        return self._save_or_return(fig, output_path)

    def generate_jitter_chart(self, data: pd.DataFrame,
                               power_col: str = 'POWER',
                               output_path: str = "") -> str | bytes:
        """生成抖动分析图"""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

        if power_col in data.columns:
            power = data[power_col].dropna()

            ax1.plot(power.index, power.values, 'b-', linewidth=0.8)
            ax1.axhline(y=power.mean(), color='r', linestyle='--', label='均值')
            ax1.set_ylabel('功率')
            ax1.set_title('功率抖动分析')
            ax1.legend()
            ax1.grid(True, alpha=0.3)

            diff = power.diff().dropna()
            ax2.plot(diff.index, diff.values, 'g-', linewidth=0.8)
            ax2.set_xlabel('采样点')
            ax2.set_ylabel('功率变化')
            ax2.set_title('功率变化率')
            ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        return self._save_or_return(fig, output_path)
