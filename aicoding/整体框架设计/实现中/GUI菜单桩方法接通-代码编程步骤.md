# GUI菜单桩方法接通 — 代码编程步骤

## 概述

`main_window.py` 中 3 个菜单/工具栏动作方法是空壳桩代码，只弹出文件对话框或记录日志，不执行任何实际逻辑：

| 方法 | 菜单路径 | 当前行为 | 期望行为 |
|------|---------|---------|---------|
| `_load_data` | 文件→加载数据 | 选文件 + 打日志 | 加载CSV → DataAnalyzer → 输出统计摘要 |
| `_export_report` | 文件→导出报告 / 工具栏→报告 | 选路径 + 打日志 | 收集数据 → ReportGenerator → 生成Word文档 |
| `_show_data_analysis` | 工具→数据分析 | 仅打日志 | 弹出数据分析对话框展示结果 |

所有依赖类（DataAnalyzer、JitterAnalyzer、ReportGenerator、CSVManager）均已开发完成，仅需在 MainWindow 中调用。

**涉及文件**: `src/gui/main_window.py`

---

## 步骤 1: main_window.py — 新增 import

**文件**: `src/gui/main_window.py`
**位置**: 文件头部 import 区域（第 12-22 行）

当前已有的 import 无需修改。但需要用到的类尚未导入，需追加：

```python
from src.data.data_analyzer import DataAnalyzer
from src.data.jitter_analyzer import JitterAnalyzer
from src.report.report_generator import ReportGenerator
from src.report.chart_generator import ChartGenerator
```

---

## 步骤 2: main_window.py — 重写 _load_data 方法

**文件**: `src/gui/main_window.py`
**位置**: `_load_data` 方法（第 291-298 行）

**完整替换**当前实现。新逻辑：
1. 弹出文件对话框选择 CSV
2. 创建 DataAnalyzer，调用 `load_data(filepath)` 加载数据
3. 调用 `get_statistics_summary()` 获取统计摘要
4. 输出关键指标到日志

实现代码：

```python
def _load_data(self):
    """加载历史CSV数据文件并输出统计摘要"""
    from PyQt5.QtWidgets import QFileDialog
    filepath, _ = QFileDialog.getOpenFileName(
        self, "加载数据文件", "data/csv/",
        "CSV文件 (*.csv);;所有文件 (*.*)"
    )
    if filepath:
        self.log_message(f"已加载数据: {filepath}")

        try:
            analyzer = DataAnalyzer()
            analyzer.load_data(filepath)
            summary = analyzer.get_statistics_summary()

            if not summary:
                self.log_message("  数据为空或格式不正确")
                return

            # 输出关键统计信息
            for col_name in ['POWER', '主放LD1', '泵浦1温度']:
                if col_name in summary:
                    s = summary[col_name]
                    self.log_message(
                        f"  {col_name}: 均值={s['mean']:.4f}, "
                        f"最大={s['max']:.4f}, 最小={s['min']:.4f}, "
                        f"标准差={s['std']:.4f}"
                    )

            total_cols = len(summary)
            self.log_message(f"  共 {total_cols} 个数据列加载完成")
        except Exception as e:
            self.log_message(f"  加载失败: {e}")
```

---

## 步骤 3: main_window.py — 重写 _export_report 方法

**文件**: `src/gui/main_window.py`
**位置**: `_export_report` 方法（第 300-307 行）

**完整替换**当前实现。新逻辑：
1. 弹出保存文件对话框选择输出路径
2. 从 `self.data_collector` 获取最新 CSV 文件路径
3. 如果无采集数据，尝试加载 CSV 做基本报告
4. 创建 ReportGenerator，填入产品信息和测试数据
5. 生成图表并插入报告
6. 保存 Word 文档

实现代码：

```python
def _export_report(self):
    """导出Word测试报告"""
    from PyQt5.QtWidgets import QFileDialog
    filepath, _ = QFileDialog.getSaveFileName(
        self, "导出报告", "data/reports/",
        "Word文档 (*.docx);;所有文件 (*.*)"
    )
    if not filepath:
        return

    self.log_message(f"正在生成报告: {filepath}")

    try:
        # 获取测试数据
        csv_path = ""
        if self.data_collector:
            csv_path = self.data_collector.csv_path

        # 构建产品信息
        product_info = {
            "产品型号": self.globals.current_product_type or "未选择",
            "测试时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "串口": self.config_manager.get("instrument_config", "product_serial.port",
                                            "COM3") if self.config_manager else "COM3",
        }

        # 构建测试结果
        test_results = {}
        if csv_path and os.path.exists(csv_path):
            analyzer = DataAnalyzer()
            analyzer.load_data(csv_path)
            power_stats = analyzer.analyze_power('POWER') if 'POWER' in (
                analyzer.data.columns if analyzer.data is not None else []
            ) else {}
            temp_stats = analyzer.analyze_temperature()
            telemetry_stats = analyzer.calculate_telemetry_current()
            total_power = analyzer.calculate_total_power_consumption()

            test_results = {
                "功率统计": power_stats,
                "温度统计": temp_stats,
                "遥测电流": telemetry_stats,
                "整机功耗": f"{total_power:.2f} W",
            }

        # 生成报告
        report_gen = ReportGenerator()
        test_data = {
            "product_info": product_info,
            "test_results": test_results,
        }
        output = report_gen.generate(test_data, output_path=filepath)

        if output:
            self.log_message(f"报告已导出: {output}")
        else:
            self.log_message("报告生成失败")
    except Exception as e:
        self.log_message(f"导出报告失败: {e}")
```

需要在文件头部追加 `import os`（如果尚未导入）。检查第 2 行附近是否有 `import os`，若无则添加。

---

## 步骤 4: main_window.py — 重写 _show_data_analysis 方法

**文件**: `src/gui/main_window.py`
**位置**: `_show_data_analysis` 方法（第 387-388 行）

**完整替换**当前实现。新逻辑：
1. 检查是否有数据源（采集器当前CSV）
2. 创建 DataAnalyzer 和 JitterAnalyzer 并加载数据
3. 执行功率分析、抖动分析、温度分析
4. 将分析结果格式化输出到日志
5. 可选：弹出 QMessageBox 展示核心结果

实现代码：

```python
def _show_data_analysis(self):
    """打开数据分析 - 分析当前测试数据并输出结果"""
    self.log_message("打开数据分析")

    csv_path = ""
    if self.data_collector:
        csv_path = self.data_collector.csv_path

    if not csv_path or not os.path.exists(csv_path):
        QMessageBox.information(
            self, "数据分析",
            "暂无测试数据。\n请先运行测试采集数据，或通过"
            " 文件→加载数据 加载历史CSV文件。"
        )
        return

    try:
        # 初始化分析器
        data_analyzer = DataAnalyzer()
        data_analyzer.load_data(csv_path)
        jitter_analyzer = JitterAnalyzer(data_analyzer.data)

        # 功率分析
        power_stats = data_analyzer.analyze_power('POWER')
        if power_stats:
            self.log_message(
                f"功率分析: 均值={power_stats['mean']:.4f}, "
                f"峰峰值={power_stats['range']:.4f}, "
                f"标准差={power_stats['std']:.4f}"
            )

        # 抖动分析
        jitter_result = jitter_analyzer.analyze_jitter('POWER')
        if jitter_result:
            self.log_message(
                f"抖动分析: 峰峰抖动={jitter_result['jitter_pp']:.4f}, "
                f"标准差抖动={jitter_result['jitter_std']:.4f}, "
                f"最大步长={jitter_result['max_step']:.4f}"
            )

        # 高低温变化抖动
        temp_jitter = jitter_analyzer.analyze_temp_change_jitter('POWER', '温箱温度')
        if temp_jitter.get('overall'):
            self.log_message("温度抖动分析:")
            for phase in ['warming', 'cooling', 'stable']:
                if phase in temp_jitter:
                    j = temp_jitter[phase]
                    self.log_message(
                        f"  {phase}: 均值={j['mean']:.4f}, "
                        f"抖动PP={j['jitter_pp']:.4f}, "
                        f"点数={j['count']}"
                    )

        # 温度分析
        temp_stats = data_analyzer.analyze_temperature()
        if temp_stats:
            for key, stats in list(temp_stats.items())[:3]:
                self.log_message(
                    f"{key}: 均值={stats['mean']:.2f}℃, "
                    f"范围={stats['range']:.2f}℃"
                )

        # 整机功耗
        total_power = data_analyzer.calculate_total_power_consumption()
        self.log_message(f"整机功耗估算: {total_power:.2f} W")

        # 统计摘要
        summary = data_analyzer.get_statistics_summary()
        self.log_message(f"数据分析完成, 共 {len(summary)} 个指标")

    except Exception as e:
        self.log_message(f"数据分析失败: {e}")
```

需要在文件头部检查 `import os` 是否存在。

---

## 步骤 5: main_window.py — 补充缺失的 import

**文件**: `src/gui/main_window.py`
**位置**: 文件头部（第 1-22 行）

检查以下 import 是否缺失，缺失则添加：

```python
import os
```

以及第 20-22 行附近追加：

```python
from src.data.data_analyzer import DataAnalyzer
from src.data.jitter_analyzer import JitterAnalyzer
from src.report.report_generator import ReportGenerator
from src.report.chart_generator import ChartGenerator
```

---

## 改动汇总

| 文件 | 改动类型 | 改动量 |
|------|---------|--------|
| `src/gui/main_window.py` | import 追加 `os`（如缺失） | 最多 +1 行 |
| `src/gui/main_window.py` | import 追加 DataAnalyzer/JitterAnalyzer/ReportGenerator/ChartGenerator | +4 行 |
| `src/gui/main_window.py` | 重写 `_load_data` | 约 30 行 |
| `src/gui/main_window.py` | 重写 `_export_report` | 约 45 行 |
| `src/gui/main_window.py` | 重写 `_show_data_analysis` | 约 60 行 |

**总计**: 1 个文件，约 140 行新增/修改。所有依赖类均已就绪。
