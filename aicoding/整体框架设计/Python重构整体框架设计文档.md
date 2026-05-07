# 光放自动化测试系统 - Python重构整体框架设计文档

## 1. 项目概述

### 1.1 背景
本项目是将现有的LabVIEW编写的卫星光纤放大器（光放）自动化测试系统重构为Python版本。原系统用于对多种型号的星载光纤放大器产品进行自动化环境试验测试，包括热循环、热真空、高低温等试验场景。

### 1.2 支持的产品型号
| 型号代号 | 产品名称 | 通信协议 |
|---------|---------|---------|
| XW | 星网光纤放大器 | XW光放和处理机通信协议-上光通信 |
| XW组网星 | 星网组网星光纤放大器 | XW组网通信协议 |
| FGW低轨 | FGW低轨光纤放大器 | FGW低轨通信协议 |
| FGW高轨 | FGW高轨光纤放大器 | FGW高轨通信协议 |
| XXJH | XXJH光源模块 | XXJH通信协议 |
| XW1拖1 | XW一代增强光纤放大器 | XW一代增强通信协议 |

### 1.3 核心功能
1. **自动化测试流程控制**：根据JSON配置文件自动执行长时间（数天）的测试流程
2. **仪器通信控制**：串口/VISA/GPIB控制电源、功率计、示波器、温箱等仪器
3. **产品通信**：通过422串口与光纤放大器进行指令收发和遥测数据解析
4. **实时数据采集**：定时采集电压、电流、功率、温度等参数
5. **数据存储与分析**：CSV数据保存、抖动分析、功率分析
6. **报告生成**：自动生成Word格式的环境试验总结报告
7. **GUI界面**：基于PyQt5的图形用户界面

### 1.4 技术栈
- **语言**：Python 3.10+
- **GUI框架**：PyQt5
- **串口通信**：pyserial
- **仪器控制**：PyVISA
- **数据处理**：pandas, numpy
- **绘图**：matplotlib (嵌入PyQt5)
- **报告生成**：python-docx
- **Excel处理**：openpyxl
- **邮件**：smtplib
- **加密**：cryptography

---

## 2. 系统架构

### 2.1 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                    GUI 表示层 (View)                      │
│  主窗口 / 测试控制面板 / 实时绘图 / 监测窗口 / 配置管理   │
├─────────────────────────────────────────────────────────┤
│                   业务逻辑层 (Controller)                  │
│  测试引擎 / 流程调度器 / 产品控制 / 数据分析 / 报告生成   │
├─────────────────────────────────────────────────────────┤
│                   数据访问层 (Model)                       │
│  配置管理器 / 数据存储 / 日志管理 / 全局状态               │
├─────────────────────────────────────────────────────────┤
│                   通信驱动层 (Driver)                      │
│  串口通信 / VISA控制 / 422协议栈 / 仪器驱动               │
├─────────────────────────────────────────────────────────┤
│                   硬件抽象层 (HAL)                         │
│  电源 / 功率计 / 示波器 / 温箱 / 波长计 / 产品            │
└─────────────────────────────────────────────────────────┘
```

### 2.2 模块依赖关系

```
main.py (入口)
  └── app (GUI应用)
       ├── test_engine (测试引擎)
       │    ├── flow_parser (流程解析)
       │    ├── product_controllers (产品控制器)
       │    │    ├── xw_controller
       │    │    ├── fgw_low_controller
       │    │    ├── fgw_high_controller
       │    │    ├── xxjh_controller
       │    │    └── xw1t1_controller
       │    ├── instrument_manager (仪器管理)
       │    │    ├── power_supply
       │    │    ├── power_meter
       │    │    ├── oscilloscope
       │    │    └── temp_chamber
       │    └── data_collector (数据采集)
       ├── report_generator (报告生成)
       ├── data_analyzer (数据分析)
       └── config_manager (配置管理)
```

---

## 3. 目录结构

```
光放自动化测试系统/
├── main.py                          # 程序入口
├── requirements.txt                 # 依赖清单
├── config/
│   ├── app_config.json              # 应用配置
│   ├── instrument_config.json       # 仪器连接配置
│   └── product_config.json          # 产品型号配置
├── flows/                           # 测试流程配置 (JSON)
│   ├── FGW低轨/
│   ├── FGW高轨/
│   ├── XW/
│   ├── XW组网星/
│   ├── XXJH/
│   └── 一代增强/
├── templates/                       # 报告模板
│   └── 环境试验总结报告模板.docx
├── data/                            # 数据输出目录
│   ├── csv/                         # CSV采集数据
│   ├── logs/                        # 日志文件
│   └── reports/                     # 生成的报告
├── src/
│   ├── __init__.py
│   ├── core/                        # 核心模块
│   │   ├── __init__.py
│   │   ├── constants.py             # 常量定义
│   │   ├── global_vars.py           # 全局变量/状态管理
│   │   ├── config_manager.py        # 配置管理器
│   │   └── logger.py                # 日志管理
│   ├── communication/               # 通信驱动层
│   │   ├── __init__.py
│   │   ├── serial_comm.py           # 串口通信
│   │   ├── visa_comm.py             # VISA仪器通信
│   │   ├── frame_422.py             # 422帧生成与解析
│   │   └── protocol_handler.py      # 协议处理（指令库）
│   ├── instruments/                 # 仪器驱动
│   │   ├── __init__.py
│   │   ├── base_instrument.py       # 仪器基类
│   │   ├── power_supply.py          # 电源驱动 (GPD/GPP/PSW)
│   │   ├── power_meter.py           # 功率计驱动 (PM100D/Ophir/思仪)
│   │   ├── oscilloscope.py          # 示波器驱动 (DS1000Z/MDO4000)
│   │   ├── temp_chamber.py          # 温箱控制
│   │   └── wavelength_meter.py      # 波长计驱动
│   ├── products/                    # 产品控制器
│   │   ├── __init__.py
│   │   ├── base_product.py          # 产品基类
│   │   ├── xw_product.py            # XW产品
│   │   ├── xw_group_star_product.py # XW组网星产品
│   │   ├── fgw_low_product.py       # FGW低轨产品
│   │   ├── fgw_high_product.py      # FGW高轨产品
│   │   ├── xxjh_product.py          # XXJH产品
│   │   └── xw1t1_product.py         # XW1拖1产品
│   ├── test_engine/                 # 测试引擎
│   │   ├── __init__.py
│   │   ├── flow_parser.py           # 流程解析器
│   │   ├── test_runner.py           # 测试运行器
│   │   ├── event_scheduler.py       # 事件调度器
│   │   └── cold_hot_startup.py      # 冷热启动控制
│   ├── data/                        # 数据处理
│   │   ├── __init__.py
│   │   ├── data_collector.py        # 数据采集器
│   │   ├── data_analyzer.py         # 数据分析
│   │   ├── jitter_analyzer.py       # 抖动分析
│   │   ├── csv_manager.py           # CSV数据管理
│   │   └── telemetry_parser.py      # 遥测数据解析
│   ├── report/                      # 报告生成
│   │   ├── __init__.py
│   │   ├── report_generator.py      # 报告生成器
│   │   ├── chart_generator.py       # 图表生成
│   │   └── bookmark_filler.py       # 书签填充
│   ├── utils/                       # 工具函数
│   │   ├── __init__.py
│   │   ├── format_utils.py          # 格式转换工具
│   │   ├── encryption.py            # 加解密
│   │   ├── email_sender.py          # 邮件发送
│   │   └── software_updater.py      # 软件更新
│   └── gui/                         # GUI界面
│       ├── __init__.py
│       ├── main_window.py           # 主窗口
│       ├── widgets/
│       │   ├── test_control_panel.py    # 测试控制面板
│       │   ├── real_time_plot.py        # 实时绘图组件
│       │   ├── monitor_window.py        # 监测窗口
│       │   ├── config_editor.py         # 配置编辑器
│       │   ├── loading_window.py        # 加载中窗口
│       │   └── timer_display.py         # 计时显示
│       └── styles/
│           └── main_style.qss           # 样式表
└── tests/                           # 单元测试
    ├── test_frame_422.py
    ├── test_flow_parser.py
    ├── test_telemetry_parser.py
    └── test_data_analyzer.py
```

---

## 4. 各层详细设计

### 4.1 硬件抽象层 (HAL) - instruments/

#### 4.1.1 BaseInstrument (仪器基类)
```python
class BaseInstrument(ABC):
    """所有仪器驱动的基类"""
    def __init__(self, resource_name: str, **kwargs)
    def connect(self) -> bool
    def disconnect(self)
    def query(self, command: str) -> str
    def write(self, command: str)
    def read(self) -> str
    def is_connected(self) -> bool
    @property
    def instrument_type(self) -> str
```

#### 4.1.2 电源驱动 (PowerSupply)
支持：GPD系列、GPP系列、PSW系列
- `set_voltage(channel, voltage)` - 设置电压
- `set_current(channel, current)` - 设置电流
- `get_voltage(channel) -> float` - 读取电压
- `get_current(channel) -> float` - 读取电流
- `output_on(channel)` / `output_off(channel)` - 输出开关
- `measure_power(channel) -> float` - 测量功率

#### 4.1.3 功率计驱动 (PowerMeter)
支持：PM100D、Ophir、思仪、JW8102A/8103A、彩煌
- `read_power() -> float` - 读取功率值
- `read_power_dbm() -> float` - 读取dBm值
- `set_wavelength(nm)` - 设置波长
- `set_average_count(n)` - 设置平均次数

#### 4.1.4 示波器驱动 (Oscilloscope)
支持：DS1000Z-E、MDO4000
- `set_channel(channel)` - 设置通道
- `set_timebase(scale)` - 设置时基
- `set_trigger(level, source)` - 设置触发
- `capture_screenshot() -> bytes` - 截图
- `measure(parameter) -> float` - 测量参数

#### 4.1.5 温箱控制 (TempChamber)
- `get_temperature() -> float` - 获取当前温度
- `set_program(program_name)` - 设置温变曲线
- `start_program()` / `stop_program()` - 启停程序

#### 4.1.6 波长计驱动 (WavelengthMeter)
支持：IMAQ6370C
- `read_wavelength() -> float` - 读取波长
- `read_smsr() -> float` - 读取边模抑制比

#### 4.1.7 InstrumentManager (仪器管理器)
```python
class InstrumentManager:
    """统一管理所有仪器实例的创建、连接和访问"""
    INSTRUMENT_CLASS_MAP: dict           # 二维映射: category -> model -> class

    def create_instrument(self, config: dict) -> BaseInstrument  # 从配置创建仪器
    def get_instrument(self, name: str) -> Optional[BaseInstrument]  # 按名称获取
    def get_by_category(self, category: str) -> list[BaseInstrument] # 按类别获取
    def connect_all(self) -> dict[str, bool]                       # 连接全部
    def disconnect_all()                                           # 断开全部
```
> InstrumentManager 通过 `INSTRUMENT_CLASS_MAP` (二维映射: category → model → class) 和自动生成的 `_MODEL_INDEX` (model → category 反向索引) 支持两种配置格式：`{"category":"power_supply","model":"GPD"}` 和 `{"type":"GPD"}`。

---

### 4.2 通信驱动层 (communication/)

#### 4.2.1 SerialComm (串口通信)
```python
class SerialComm:
    """封装pyserial，提供线程安全的串口通信"""
    def __init__(self, port: str, baudrate: int, **kwargs)
    def open(self) -> bool
    def close()
    def send(self, data: bytes) -> int
    def receive(self, timeout: float) -> bytes
    def send_and_receive(self, data: bytes, timeout: float) -> bytes
```

#### 4.2.2 VisaComm (VISA通信)
```python
class VisaComm:
    """封装PyVISA，提供VISA/GPIB/USB通信"""
    def __init__(self, resource_name: str)
    def list_resources() -> list[str]
    def connect(self) -> bool
    def disconnect()
    def query(self, cmd: str) -> str
    def write(self, cmd: str)
    def read(self) -> str
```

#### 4.2.3 Frame422 (422帧协议)
```python
class Frame422:
    """422帧生成与解析"""
    @staticmethod
    def build_frame(cmd_code: int, data: bytes) -> bytes
        # 帧结构: 帧头(2B) + 长度(2B) + 指令码(2B) + 数据(NB) + 校验(2B)

    @staticmethod
    def parse_frame(raw: bytes) -> dict
        # 返回: {帧头, 长度, 指令码, 数据, 校验, 有效标志}

    @staticmethod
    def calc_checksum(data: bytes) -> int

    @staticmethod
    def encode_422_frame(cmd: int, params: dict) -> bytes

    @staticmethod
    def decode_422_frame(frame: bytes) -> dict
```

#### 4.2.4 ProtocolHandler (协议处理/指令库)
```python
class ProtocolHandler:
    """产品通信协议处理，对应原'指令库.vi'"""
    def __init__(self, product_type: str, serial_comm: SerialComm)
    def build_power_on_cmd(self, branch: int) -> bytes      # 开机指令
    def build_power_off_cmd(self, branch: int) -> bytes     # 关机指令
    def build_set_current_cmd(self, branch, ld, current) -> bytes  # 设置电流
    def build_query_status_cmd(self) -> bytes               # 查询状态
    def build_switch_branch_cmd(self, branch: int) -> bytes # 切换支路
    def query_telemetry(self, timeout: float) -> dict       # 查询遥测(返回原始数据)
    def parse_response(self, data: bytes) -> dict           # 解析响应
    def send_and_receive(self, cmd: bytes, timeout: float, expect_size: int) -> Optional[dict]  # 单次发收
```
> 注意: 遥测解析统一由 `TelemetryParser` 负责，ProtocolHandler 只负责通信和帧收发。

---

### 4.3 产品控制器层 (products/)

#### 4.3.1 BaseProduct (产品基类)
```python
class BaseProduct(ABC):
    """产品控制器基类"""
    def __init__(self, product_type: str, serial_port: str, baudrate: int = 115200)
    def connect(self) -> bool                               # 打开串口连接
    def disconnect(self)                                    # 断开连接
    def power_on(self, instruments=None) -> bool            # 上电
    def power_off(self, instruments=None) -> bool           # 下电
    def startup(self, branch: str = "主", instruments=None) -> bool  # 开机
    def shutdown(self, instruments=None) -> bool            # 关机
    def cold_startup(self, branch="主", instruments=None) -> dict    # 冷启动
    def hot_startup(self, branch="主", instruments=None) -> dict     # 热启动
    def set_main_amp_current(self, branch, ld, current) -> bool
    def read_telemetry(self) -> dict                         # 读取遥测
    def check_connection(self) -> bool                       # 检查连接
    def check_product_status(self) -> dict                   # 检查产品状态
```
> 注意: `instruments` 参数传入仪器管理器实例，供上电/下电时控制电源输出。产品内部自动创建 `SerialComm` 和 `ProtocolHandler`，遥测解析委托 `TelemetryParser`。

#### 4.3.2 产品类型实现
每种产品型号继承BaseProduct，实现各自的：
- 上电/下电序列（不同电源开关顺序和延时）
- 开机/关机序列（不同电流设置步骤）
- 冷热启动流程（不同温度下的启动参数）
- 遥测数据解析格式

| 产品类 | 关键差异 |
|--------|---------|
| XWProduct | 3路电源顺序上电(0.5s延时)，双支路放大，工作电流3.5A |
| XWGroupStarProduct | 组网星独立协议，1s延时上电，反序下电，工作电流3.8A |
| FGWLowProduct | 低轨特有协议，1s延时，反序下电，工作电流3.0A |
| FGWHighProduct | 高轨特有协议，电源3先上，同时下电，工作电流4.0A |
| XXJHProduct | XXJH特有指令集，电源2先上，工作电流2.5A |
| XW1T1Product | 一代增强流程，电源1→3→2顺序，反序下电，工作电流3.2A |

---

### 4.4 测试引擎层 (test_engine/)

#### 4.4.1 FlowParser (流程解析器)
```python
class FlowParser:
    """解析JSON格式的测试流程配置文件，对应原'读取预设流程.vi'"""
    def __init__(self, flow_file: str)
    def load(self) -> TestFlow
    def validate(self) -> list[str]       # 返回验证错误列表

class TestFlow:
    events: list[TestEvent]              # 事件序列
    total_time: float                    # 流程总时间(s)
    description: str                     # 流程说明
    first_step: str                      # 第一步骤

class TestEvent:
    relative_time: float                 # 相对时间(s)
    exec_type: str                       # 执行类型 (如"XW上电", "XW开机-主")
    loop_label: str                      # 循环标签
    event_label: str                     # 事件标签
    next_step: str                       # 下一步骤
```

#### 4.4.2 TestRunner (测试运行器)
```python
class TestRunner(QObject):
    """测试运行引擎，对应原'执行预设流程.vi'和'运行配置流程.vi'"""
    # Qt信号
    event_started = pyqtSignal(str, float)    # 事件开始
    event_completed = pyqtSignal(str)         # 事件完成
    data_updated = pyqtSignal(dict)           # 数据更新
    status_changed = pyqtSignal(str)          # 状态变更
    error_occurred = pyqtSignal(str)          # 错误发生
    test_finished = pyqtSignal()              # 测试完成

    def __init__(self, flow: TestFlow, product: BaseProduct, instruments: dict)
    def start(self)                          # 启动测试
    def pause(self)                          # 暂停
    def resume(self)                         # 恢复
    def stop(self)                           # 停止
    def skip_current_event(self)             # 跳过当前事件
    def get_progress(self) -> dict           # 获取进度
    def get_current_event(self) -> TestEvent
```

#### 4.4.3 EventScheduler (事件调度器)
```python
class EventScheduler:
    """基于时间的事件调度，管理长时间测试的时间线"""
    def __init__(self, events: list[TestEvent])
    def get_next_event(self) -> TestEvent
    def get_time_until_next(self) -> float
    def get_elapsed_time(self) -> float
    def get_remaining_time(self) -> float
    def get_progress_percent(self) -> float
```

#### 4.4.4 ColdHotStartup (冷热启动控制)
```python
class ColdHotStartup:
    """冷热启动测试流程控制，对应原各型号冷热启动VI"""
    def __init__(self, product: BaseProduct)
    def cold_startup(self, branch: str, data_collector) -> dict
        # 冷启动流程：上电 → 等待稳定 → 采集基线数据 → 开机 → 采集数据
    def hot_startup(self, branch: str, data_collector) -> dict
        # 热启动流程：关机 → 等待 → 重新开机 → 采集数据
```

---

### 4.5 数据处理层 (data/)

#### 4.5.1 DataCollector (数据采集器)
```python
class DataCollector(QObject):
    """定时采集所有仪器和产品数据，对应原'采集数据.vi'"""
    data_collected = pyqtSignal(dict)

    def __init__(self, instruments: InstrumentManager, product: BaseProduct,
                 logger: TestLogger, interval: float = 0.5, csv_dir: str = DEFAULT_CSV_DIR)
    def start_collection(self)
    def stop_collection(self)
    def get_current_data(self) -> dict
    # 采集字段: 时间戳, 温箱温度, 转换后时间, 功率计1/3读数, 功率计2/4读数,
    #           电源1~3电流1/2, 遥测源码, 遥测发送计数, 支路状态, LD电流, 温度, SMSR/POWER
```
> DataCollector 内部委托 `CSVManager` 进行文件创建和行追加，不再直接操作 csv 模块。

#### 4.5.2 TelemetryParser (遥测数据解析)
```python
class TelemetryParser:
    """解析422遥测帧数据，对应各'解析数据.ctl'"""
    def __init__(self, product_type: str)
    def parse(self, raw_data: bytes) -> dict
    # 解析内容:
    # - 遥测发送计数
    # - 接收指令计数
    # - 最后一条指令码
    # - 支路1/2指令执行状态
    # - 支路1/2放大支路选择/状态
    # - 支路1/2放大关闭状态/原因
    # - 种子/预放/主放能量监测
    # - 主放LD1-4电流
    # - 预放LD1-4电流
    # - 各组件温度
    # - 软件版本号
```

#### 4.5.3 CSVManager (CSV数据管理)
```python
class CSVManager:
    """CSV数据文件读写管理"""
    def __init__(self, output_dir: str)
    def create_file(self, test_name: str) -> str    # 创建CSV文件
    def append_row(self, data: dict)                # 追加一行数据
    def read_file(self, filepath: str) -> pd.DataFrame
    def get_column_names(self) -> list[str]
    # 列名: 时间戳, 温箱温度, 转换后时间, 功率计1/3读数, 功率计2/4读数,
    #        电源1电流1, 电源1电流2, 电源2电流1, ..., 支路状态, LD电流, 温度, ...
```

#### 4.5.4 DataAnalyzer (数据分析)
```python
class DataAnalyzer:
    """数据分析功能，对应原'分析数据文件夹.vi'、'主放功率分析.vi'等"""
    def __init__(self, data: pd.DataFrame)
    def analyze_power(self, column: str) -> dict         # 功率分析
    def analyze_startup_mean(self, startup_time: float) -> dict  # 开机均值
    def get_time_range_subset(self, start: float, end: float) -> pd.DataFrame
    def calculate_full_power_array(self) -> list          # 计算满功率数组
    def calculate_total_power_consumption(self) -> float  # 计算整机功耗
    def calculate_telemetry_current(self) -> dict         # 计算遥测电流
    def calculate_telemetry_energy_power(self) -> dict    # 计算遥测能量与功率
```

#### 4.5.5 JitterAnalyzer (抖动分析)
```python
class JitterAnalyzer:
    """高低温变化抖动分析，对应原'分析抖动.vi'和'高低温变化抖动.vi'"""
    def __init__(self, data: pd.DataFrame)
    def analyze_jitter(self, power_column: str, temp_column: str) -> dict
    def analyze_temp_change_jitter(self, temp_ranges: list) -> dict
    def generate_jitter_report(self) -> dict
```

---

### 4.6 报告生成层 (report/)

#### 4.6.1 ReportGenerator (报告生成器)
```python
class ReportGenerator:
    """Word报告生成，对应原'创建报表.vi'、'导出报表.vi'"""
    def __init__(self, template_path: str)
    def generate(self, test_data: dict, bookmarks: dict) -> str
    def fill_bookmarks(self, bookmarks: dict)             # 填充书签
    def insert_chart(self, bookmark: str, chart_data)     # 插入图表
    def insert_table(self, bookmark: str, table_data)     # 插入表格
    def save(self, output_path: str) -> str
```

#### 4.6.2 BookmarkFiller (书签填充)
```python
class BookmarkFiller:
    """书签对应填充，对应原'生成对应书签列表.vi'"""
    def __init__(self, bookmark_mapping: dict)
    def get_bookmark_list(self, test_type: str) -> list
    def fill_product_info(self, doc, info: dict)
    def fill_test_data(self, doc, data: dict)
    def fill_jitter_data(self, doc, jitter: dict)
    def fill_images(self, doc, images: list)
```

#### 4.6.3 ChartGenerator (图表生成)
```python
class ChartGenerator:
    """数据图表生成

    所有 generate_* 方法:
    - 有 output_path 时保存到文件并返回文件路径 (str)
    - 无 output_path 时返回 PNG 图片的 bytes
    """
    def generate_power_vs_time(self, data, power_col, time_col, output_path="") -> str | bytes
    def generate_temperature_vs_time(self, data, temp_col, time_col, output_path="") -> str | bytes
    def generate_current_vs_time(self, data, current_cols, time_col, output_path="") -> str | bytes
    def generate_jitter_chart(self, data, output_path="") -> str | bytes
    def generate_comparison_chart(self, datasets, output_path="") -> str | bytes
```

---

### 4.7 GUI层 (gui/)

#### 4.7.1 MainWindow (主窗口)
```python
class MainWindow(QMainWindow):
    """主界面，对应原'主界面.vi'"""
    def __init__(self)
    def setup_ui(self)
    # 主要组件:
    # - 菜单栏: 文件 / 测试 / 工具 / 帮助
    # - 工具栏: 开始/暂停/停止/配置
    # - 左侧面板: 产品型号选择 + 仪器连接状态
    # - 中央区域: 测试控制 + 实时绘图 (QTabWidget)
    # - 右侧面板: 测试进度 + 事件列表
    # - 底部: 日志输出 + 状态栏
```

#### 4.7.2 TestControlPanel (测试控制面板)
```python
class TestControlPanel(QWidget):
    """测试控制面板"""
    # - 流程文件选择
    # - 开始/暂停/停止按钮
    # - 当前事件显示
    # - 倒计时显示
    # - 循环进度显示
    # - 事件跳过按钮
```

#### 4.7.3 RealTimePlot (实时绘图)
```python
class RealTimePlot(QWidget):
    """实时数据绘图，对应原'实时绘图.vi'"""
    # - 嵌入matplotlib画布
    # - 多曲线显示 (功率/电流/温度)
    # - 自动滚动时间轴
    # - 图例/缩放/导出
```

#### 4.7.4 MonitorWindow (监测窗口)
```python
class MonitorWindow(QWidget):
    """产品状态监测窗口，对应原'监测窗口.vi'"""
    # - 实时遥测参数显示
    # - 支路状态指示灯
    # - 能量监测数值
    # - 温度显示
    # - 报警阈值指示
```

#### 4.7.5 ConfigEditor (配置编辑器)
```python
class ConfigEditor(QWidget):
    """仪器和产品配置编辑"""
    # - 串口参数配置
    # - VISA资源选择
    # - 产品型号选择
    # - 采集间隔设置
    # - 报告生成设置
```

---

## 5. 关键数据结构

### 5.1 采集数据字段 (CSV列)
```python
COLLECTION_FIELDS = [
    "时间戳",                    # Unix时间戳(秒)
    "温箱温度",                  # 温箱当前温度(℃)
    "转换后时间",                # 格式化时间字符串
    "功率计1/3读数",             # 功率计通道1/3(W)
    "功率计2/4读数",             # 功率计通道2/4(W)
    "电源1电流1",                # 电源1通道1电流(A)
    "电源1电流2",                # 电源1通道2电流(A)
    "电源2电流1",                # 电源2通道1电流(A)
    "电源2电流2",                # 电源2通道2电流(A)
    "电源3电流1",                # 电源3通道1电流(A)
    "电源3电流2",                # 电源3通道2电流(A)
    "遥测源码",                  # 原始遥测数据(hex)
    "遥测发送计数",              # 遥测帧计数
    "接收指令计数",              # 指令接收计数
    "最后一条指令码",            # 最近执行的指令
    "支路1指令执行状态",         # 支路1执行结果
    "支路2指令执行状态",         # 支路2执行结果
    "支路1放大支路选择",         # 支路1选择状态
    "支路2放大支路选择",         # 支路2选择状态
    "支路1放大支路状态",         # 支路1工作状态
    "支路2放大支路状态",         # 支路2工作状态
    "支路1放大关闭状态",         # 支路1关闭标志
    "支路2放大关闭状态",         # 支路2关闭标志
    "支路1放大关闭原因",         # 支路1关闭原因
    "支路2放大关闭原因",         # 支路2关闭原因
    "支路1种子能量监测",         # 支路1种子激光能量
    "支路1预放能量监测",         # 支路1预放能量
    "支路1主放能量监测",         # 支路1主放能量
    "支路2种子能量监测",         # 支路2种子激光能量
    "支路2预放能量监测",         # 支路2预放能量
    "支路2主放能量监测",         # 支路2主放能量
    "主放LD1",                   # 主放激光器1电流(A)
    "主放LD2",                   # 主放激光器2电流(A)
    "主放LD3",                   # 主放激光器3电流(A)
    "主放LD4",                   # 主放激光器4电流(A)
    "预放LD1",                   # 预放激光器1电流(A)
    "预放LD2",                   # 预放激光器2电流(A)
    "预放LD3",                   # 预放激光器3电流(A)
    "预放LD4",                   # 预放激光器4电流(A)
    "泵浦1温度",                 # 泵浦激光器1温度(℃)
    "泵浦2温度",                 # 泵浦激光器2温度(℃)
    "种子源温度",                # 种子激光器温度(℃)
    "预放LD温度",                # 预放温度(℃)
    "输出模块温度",              # 输出模块温度(℃)
    "输入模块温度",              # 输入模块温度(℃)
    "软件版本号",                # 固件版本
    "SMSR",                      # 边模抑制比(dB)
    "PK LEVEL",                  # 峰值功率
    "POWER",                     # 输出功率
]
```

### 5.2 执行类型枚举
```python
EXEC_TYPES = {
    # 上电
    "XW上电": XWProduct.power_on,
    "FGW低轨上电": FGWLowProduct.power_on,
    "FGW高轨上电": FGWHighProduct.power_on,
    "XXJH上电": XXJHProduct.power_on,
    "XW1拖1上电": XW1T1Product.power_on,
    # 下电
    "XW下电": XWProduct.power_off,
    "FGW低轨下电": FGWLowProduct.power_off,
    "FGW高轨下电": FGWHighProduct.power_off,
    "XXJH下电": XXJHProduct.power_off,
    "XW1拖1下电": XW1T1Product.power_off,
    # 开机-主
    "XW开机-主": lambda p: p.startup("主"),
    "FGW低轨开机-主": lambda p: p.startup("主"),
    "FGW高轨开机-主": lambda p: p.startup("主"),
    "XXJH开机-主": lambda p: p.startup("主"),
    "XW1拖1开机-主": lambda p: p.startup("主"),
    # 开机-备
    "XW开机-备": lambda p: p.startup("备"),
    "FGW低轨开机-备": lambda p: p.startup("备"),
    "FGW高轨开机-备": lambda p: p.startup("备"),
    "XXJH开机-备": lambda p: p.startup("备"),
    "XW1拖1开机-备": lambda p: p.startup("备"),
    # 关机
    "XW关机": XWProduct.shutdown,
    "FGW低轨关机": FGWLowProduct.shutdown,
    "FGW高轨关机": FGWHighProduct.shutdown,
    "XXJH关机": XXJHProduct.shutdown,
    "XW1拖1关机": XW1T1Product.shutdown,
    # 冷热启动
    "XW冷热启动-主": lambda p: p.cold_hot_startup("主"),
    "XW冷热启动-备": lambda p: p.cold_hot_startup("备"),
    "FGW低轨冷热启动-主": lambda p: p.cold_hot_startup("主"),
    "FGW低轨冷热启动-备": lambda p: p.cold_hot_startup("备"),
    "FGW高轨冷热启动-主": lambda p: p.cold_hot_startup("主"),
    "FGW高轨冷热启动-备": lambda p: p.cold_hot_startup("备"),
    "XXJH冷热启动-主": lambda p: p.cold_hot_startup("主"),
    "XXJH冷热启动-备": lambda p: p.cold_hot_startup("备"),
    "XW1拖1冷热启动-主": lambda p: p.cold_hot_startup("主"),
    "XW1拖1冷热启动-备": lambda p: p.cold_hot_startup("备"),
}
```

---

## 6. 流程控制设计

### 6.1 测试流程执行状态机

```
         ┌──────────┐
         │  IDLE    │
         └────┬─────┘
              │ start()
         ┌────▼─────┐
         │ RUNNING  │◄──── resume()
         └────┬─────┘
              │ pause()
         ┌────▼─────┐     stop()
         │ PAUSED   ├────────────┐
         └────┬─────┘            │
              │ resume()    ┌────▼─────┐
         ┌────┘             │ STOPPED  │
         │                  └──────────┘
    ┌────▼─────┐
    │ EVENT    │  执行当前事件
    │ EXECUTING│  ├─ 上电/下电
    └────┬─────┘  ├─ 开机/关机
         │        ├─ 冷热启动
         │        └─ 等待
    ┌────▼─────┐
    │ WAITING  │  等待下一事件时间
    │ FOR NEXT │
    └────┬─────┘
         │ 所有事件完成
    ┌────▼─────┐
    │COMPLETED │
    └──────────┘
```

### 6.2 事件执行流程
1. 从EventScheduler获取下一个事件
2. 等待直到事件的相对时间到达
3. 解析执行类型字符串，映射到对应的产品操作
4. 执行产品操作（上电/下电/开机/关机/冷热启动）
5. 操作完成后触发数据采集
6. 记录日志事件
7. 更新GUI进度
8. 获取下一个事件，重复

### 6.3 数据采集线程
数据采集运行在独立线程中，按固定间隔（默认0.5秒）采集：
1. 读取所有电源的电压/电流
2. 读取所有功率计的功率值
3. 读取温箱温度
4. 读取产品遥测数据
5. 解析遥测数据
6. 将数据写入CSV
7. 发射data_updated信号通知GUI更新

---

## 7. 配置文件格式

### 7.1 应用配置 (app_config.json)
```json
{
    "app_name": "光放自动化测试系统",
    "version": "2.0.0",
    "data_dir": "./data",
    "log_level": "INFO",
    "collection_interval": 0.5,
    "auto_save_interval": 60,
    "email_notification": false,
    "email_config": {
        "smtp_server": "",
        "smtp_port": 587,
        "sender": "",
        "recipients": []
    }
}
```

### 7.2 仪器配置 (instrument_config.json)
```json
{
    "power_supplies": [
        {
            "name": "电源1",
            "type": "GPD",
            "connection": "VISA",
            "resource": "USB0::0x0957::0x0F07::MY50001234::INSTR",
            "channels": [1, 2],
            "default_voltage": 5.0,
            "default_current_limit": 3.0
        }
    ],
    "power_meters": [
        {
            "name": "功率计1",
            "type": "PM100D",
            "connection": "VISA",
            "resource": "USB0::0x1313::0x8078::P0012345::INSTR",
            "wavelength": 1550
        }
    ],
    "product_serial": {
        "port": "COM3",
        "baudrate": 115200,
        "timeout": 2.0
    },
    "temp_chamber": {
        "connection": "Serial",
        "port": "COM4",
        "baudrate": 9600
    }
}
```

---

## 8. 错误处理策略

### 8.1 通信错误
- 串口通信失败：重试3次，间隔1秒，失败后记录错误日志并通知GUI
- VISA通信失败：重试2次，失败后标记仪器为离线状态
- 422帧校验失败：丢弃当前帧，等待下一帧

### 8.2 测试流程错误
- 指令执行超时：记录警告，继续执行下一步
- 产品无响应：暂停测试，弹窗提示操作员
- 仪器断连：暂停测试，尝试自动重连

### 8.3 数据错误
- 遥测数据异常：标记为NaN，继续采集
- CSV写入失败：切换到备份文件，记录错误

---

## 9. 线程模型

```
主线程 (GUI)
  ├── 测试执行线程 (TestRunner)
  │    └── 事件调度器循环
  ├── 数据采集线程 (DataCollector)
  │    └── 定时采集循环
  ├── 串口监听线程
  │    └── 422帧接收循环
  └── 定时器线程
       └── 倒计时/进度更新
```

所有耗时操作使用QThread或concurrent.futures.ThreadPoolExecutor在后台线程执行，通过Qt信号与主线程通信。

---

## 10. 实现优先级

| 阶段 | 内容 | 优先级 |
|------|------|--------|
| P0 | 项目结构 + 核心模块 + 通信层 | 最高 |
| P1 | 仪器驱动 + 产品控制器 + 流程解析 | 高 |
| P2 | 测试引擎 + 数据采集 + CSV存储 | 高 |
| P3 | 数据分析 + 报告生成 | 中 |
| P4 | GUI主界面 + 实时绘图 | 中 |
| P5 | 监测窗口 + 配置编辑 + 邮件通知 | 低 |
