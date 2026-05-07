# TestRunner 接通 — 代码编程步骤

## 概述

当前 `main_window.py` 的测试控制方法（`_start_test`, `_pause_test` 等）是空壳桩代码，点击按钮仅更新UI状态不执行任何测试逻辑。需将 `TestRunner`、`DataCollector`、产品实例、流程解析器与GUI信号/槽完整接通。

**涉及文件**: `main.py`, `src/gui/main_window.py`

---

## 步骤 1: main.py — 传递核心组件给 MainWindow

**文件**: `main.py`  
**位置**: `main()` 函数末尾

当前代码:
```python
window = MainWindow()
window.show()
```

修改为:
```python
window = MainWindow(
    instrument_manager=instrument_manager,
    config_manager=config_manager,
    logger=logger,
)
window.show()
```

目的: MainWindow 需要持有 InstrumentManager、ConfigManager、Logger 的引用，以便在用户点击"开始测试"时创建产品实例和 TestRunner。

---

## 步骤 2: main_window.py — 修改 __init__ 签名，接收核心组件

**文件**: `src/gui/main_window.py`  
**位置**: `MainWindow.__init__` 方法

当前代码:
```python
def __init__(self):
    super().__init__()
    self.setWindowTitle("光放自动化测试系统 v2.0")
    self.setMinimumSize(1200, 800)
    self.globals = GlobalVars()
    self.logger = TestLogger()
```

修改为:
```python
def __init__(self, instrument_manager=None, config_manager=None, logger=None):
    super().__init__()
    self.setWindowTitle("光放自动化测试系统 v2.0")
    self.setMinimumSize(1200, 800)
    self.globals = GlobalVars()
    self.instrument_manager = instrument_manager
    self.config_manager = config_manager
    self.logger = logger or TestLogger()
```

并在 `__init__` 末尾添加成员变量初始化:
```python
    self.product = None           # 当前产品实例
    self.test_runner = None       # 测试运行器
    self.data_collector = None    # 数据采集器
    self.current_flow_path = ""   # 当前流程文件路径
```

---

## 步骤 3: main_window.py — 连接 TestControlPanel 信号到新逻辑

**文件**: `src/gui/main_window.py`  
**位置**: `_setup_central_widget` 方法中，创建 `self.test_control` 之后的信号连接

当前代码:
```python
self.test_control.start_clicked.connect(self._start_test)
self.test_control.pause_clicked.connect(self._pause_test)
self.test_control.stop_clicked.connect(self._stop_test)
self.test_control.skip_clicked.connect(self._skip_event)
```

这些连接保持不变。但需要**额外**连接流程选择和产品选择信号:
```python
self.test_control.flow_selected.connect(self._on_flow_selected)
self.test_control.product_selected.connect(self._on_product_selected)
```

---

## 步骤 4: main_window.py — 添加信号处理器方法

**文件**: `src/gui/main_window.py`  
**位置**: 在现有槽函数区域（`_open_flow` 之前）

添加以下方法:

```python
def _on_flow_selected(self, filepath: str):
    """流程文件选择回调"""
    self.current_flow_path = filepath
    self.log_message(f"已选择流程: {filepath}")

def _on_product_selected(self, product_type: str):
    """产品型号选择回调"""
    self.globals.current_product_type = product_type
    self.product_label.setText(f"产品: {product_type}")
    self.log_message(f"已选择产品型号: {product_type}")
```

---

## 步骤 5: main_window.py — 重写 _start_test 方法

**文件**: `src/gui/main_window.py`  
**位置**: `_start_test` 方法

**完整替换**当前的空壳实现。新逻辑:

1. 校验前置条件（是否已选择流程文件和产品型号）
2. 获取串口配置参数
3. 通过 `create_product()` 工厂方法创建产品实例并连接串口
4. 通过 `FlowParser` 加载并验证流程文件
5. 创建 `TestRunner`（传入 flow, product, instruments, logger）
6. 创建 `DataCollector`（传入 instruments, product, logger）
7. 连接 TestRunner 的8个信号到 MainWindow 对应槽函数
8. 连接 DataCollector 的信号
9. 调用 `test_runner.start()`
10. 调用 `data_collector.start_collection()`
11. 更新UI状态为运行中

伪代码:
```
def _start_test(self):
    # 1. 校验
    if not current_flow_path → 弹窗提示"请先选择流程文件"
    if not product_type → 弹窗提示"请先选择产品型号"

    # 2. 读取串口配置
    serial_cfg = config_manager.get("instrument_config", "product_serial")
    port = serial_cfg.get("port", "COM3")
    baudrate = serial_cfg.get("baudrate", 115200)

    # 3. 创建产品
    product = create_product(product_type, port, baudrate)
    if not product.connect() → 弹窗警告"产品串口连接失败"

    # 4. 加载流程
    parser = FlowParser(current_flow_path)
    flow = parser.load()
    errors = parser.validate(flow)
    if errors → 弹窗显示错误列表

    # 5-6. 创建 TestRunner 和 DataCollector
    test_runner = TestRunner(flow, product, instrument_manager, logger)
    data_collector = DataCollector(instrument_manager, product, logger)

    # 7-8. 连接信号
    连接 test_runner 的 8 个信号到对应槽函数
    连接 data_collector.data_collected 到 on_data_updated

    # 9-10. 保存引用并启动
    self.product = product
    self.test_runner = test_runner
    self.data_collector = data_collector

    csv_path = f"data/csv/{datetime.now().strftime('%y%m%d%H%M%S')}-采集数据.csv"
    data_collector.start_collection(csv_path=csv_path)
    test_runner.start()

    # 11. 更新UI
    self.test_control.set_running_state(True, False)
    self.status_label.setText("运行中")
    self.log_message(f"测试开始: {flow.flow_name}")
```

---

## 步骤 6: main_window.py — 连接 TestRunner 信号

**文件**: `src/gui/main_window.py`  
**位置**: `_start_test` 方法内部，创建 TestRunner 之后

需要连接的8个信号 → 槽函数:

| TestRunner 信号 | 槽函数 |
|---|---|
| `event_started(str, float)` | `self.on_event_started` |
| `event_completed(str, str)` | `self.on_event_completed` |
| `data_updated(dict)` | `self.on_data_updated` |
| `status_changed(str)` | `self.on_status_changed` |
| `error_occurred(str, str)` | `self.on_error_occurred` |
| `test_finished()` | `self._on_test_finished` |
| `progress_updated(float, float, float)` | `self.on_progress_updated` |
| `countdown_updated(float)` | `self.on_countdown_updated` |

---

## 步骤 7: main_window.py — 重写 _pause_test / _stop_test / _skip_event

**文件**: `src/gui/main_window.py`

各自修改为不再只是"写日志+改UI状态"，而是实际调用 TestRunner 方法:

```
_pause_test:
    if test_runner and test_runner.state == RUNNING:
        test_runner.pause()
        data_collector.stop_collection()
        test_control.set_running_state(False, True)
        status_label.setText("已暂停")

_resume_test (新增，连接到 resume_clicked 信号):
    if test_runner and test_runner.state == PAUSED:
        test_runner.resume()
        data_collector.start_collection(csv_path=data_collector.csv_path)
        test_control.set_running_state(True, False)
        status_label.setText("运行中")

_stop_test:
    if test_runner:
        test_runner.stop()
    if data_collector:
        data_collector.stop_collection()
    test_control.set_running_state(False, False)
    status_label.setText("已停止")

_skip_event:
    if test_runner:
        test_runner.skip_current_event()
```

注意: TestControlPanel 有 `resume_clicked` 信号但 MainWindow 当前未连接它，需要在步骤3中补充连接:
```python
self.test_control.resume_clicked.connect(self._resume_test)
```

---

## 步骤 8: main_window.py — 添加 _on_test_finished 槽函数

**文件**: `src/gui/main_window.py`

```python
def _on_test_finished(self):
    """测试完成回调"""
    if self.data_collector:
        self.data_collector.stop_collection()
    self.test_control.set_running_state(False, False)
    self.status_label.setText("测试完成")
    self.log_message("测试完成")
```

---

## 步骤 9: main_window.py — 导入缺失的模块

**文件**: `src/gui/main_window.py`  
**位置**: 文件头部 import 区域

当前缺少的 import:
```python
from src.products import create_product
from src.test_engine.flow_parser import FlowParser
from src.test_engine.test_runner import TestRunner
from src.data.data_collector import DataCollector
from datetime import datetime
```

---

## 改动汇总

| 文件 | 改动类型 | 改动量 |
|------|---------|--------|
| `main.py` | 修改1行 | MainWindow 构造传参 |
| `src/gui/main_window.py` | 修改构造函数签名 | +3参数 |
| `src/gui/main_window.py` | 新增import | +5行 |
| `src/gui/main_window.py` | 新增成员变量 | +4行 |
| `src/gui/main_window.py` | 新增信号连接 | +3行 |
| `src/gui/main_window.py` | 新增槽函数 | _on_flow_selected, _on_product_selected, _resume_test, _on_test_finished |
| `src/gui/main_window.py` | 重写 _start_test | 约60行 |
| `src/gui/main_window.py` | 重写 _pause_test | 约8行 |
| `src/gui/main_window.py` | 重写 _stop_test | 约8行 |
| `src/gui/main_window.py` | 重写 _skip_event | 约4行 |
