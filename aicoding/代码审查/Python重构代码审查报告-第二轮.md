# 光放自动化测试系统 - Python重构代码审查报告（第二轮）

## 审查概况
- **审查日期**: 2026-05-07
- **依据**: 第一轮审查报告 `Python重构代码审查报告.md`
- **修改范围**: 21个.py文件修改 + 6个新文件创建 + 1个配置文件更新

---

## 一、第一轮问题修复验证

### 严重问题

| # | 原问题 | 状态 | 说明 |
|---|--------|------|------|
| 1.1 | InstrumentManager.create_instrument 类型映射错误 | ✅ 已修复 | 新增 `_MODEL_INDEX` 反向索引 + `create_from_config_list` 批量方法 + 兼容 `{category,model}` 和 `{type}` 两种格式 |
| 1.2 | XW组网星使用错误的产品类 | ✅ 已修复 | 新建 `xw_group_star_product.py`，独立实现 `XWGroupStarProduct`，有差异化的上电/下电顺序、工作电流、冷启动步数 |
| 1.3 | DataCollector 未使用 CSVManager | ✅ 已修复 | 移除内嵌的 `_init_csv/_write_csv_row/_close_csv`，改为委托 `CSVManager.create_file()` 和 `append_row()` |
| 1.4 | TelemetryParser 与 ProtocolHandler 遥测解析重复 | ✅ 已修复 | `ProtocolHandler.parse_telemetry()` 已移除；`BaseProduct` 引入 `TelemetryParser` 实例；`read_telemetry()` 和 `check_product_status()` 统一调用 `telemetry_parser.parse()` |

### 中等问题

| # | 原问题 | 状态 | 说明 |
|---|--------|------|------|
| 2.1 | BaseProduct 方法签名偏离设计 | ⚠️ 改善 | 从 `**kwargs` 改为明确的 `instruments=None` 参数，可读性大幅提升。但与设计文档的 `branch="主"` 签名仍有差异 |
| 2.2 | ChartGenerator 返回类型不一致 | ✅ 已修复 | 新增 `_save_or_return()` 统一返回 `str \| bytes`（调用 `buf.getvalue()` 返回真正的 bytes） |
| 2.3 | 所有产品 power_on/power_off 完全相同 | ✅ 已修复 | 6种产品各有差异化的上电/下电时序和顺序 |
| 2.4 | TestRunner 与 GlobalVars 状态不同步 | ✅ 已修复 | 新增 `_set_state()` 方法，通过 `GlobalVars().update_test_state()` 双向同步 |

### 轻度问题

| # | 原问题 | 状态 | 说明 |
|---|--------|------|------|
| 3.1 | 缺失9个文件 | ✅ 大部分已修复 | `product_config.json`, `loading_window.py`, `config_editor.py`, `main_style.qss`, `software_updater.py`, `flows/`子目录均已创建。**但仍缺**: `test_telemetry_parser.py`, `test_data_analyzer.py` |
| 3.2 | hasattr 无意义检查 | ✅ 已修复 | XWProduct 中已移除 `hasattr(ps, 'output_on')` |
| 3.3 | RealTimePlot 底部异常导入 | ✅ 已修复 | `QLabel`, `QFileDialog` 已移至文件头部导入 |
| 3.4 | FlowParser.validate 冗余前缀检查 | ✅ 已修复 | 改为精确匹配"设置"+"电流"和"打开串口"两种动态格式 |
| 3.5 | main.py 未连接组件 | ⚠️ 半修复 | 新增了 InstrumentManager、ConfigManager、样式表加载。但**仍未**创建 FlowParser、产品实例、TestRunner 并连接信号/槽 |
| 3.6 | ReportGenerator.insert_chart 空实现 | ✅ 已修复 | 现在通过 `qn('w:bookmarkStart')` 查找书签并插入图片 |
| 3.7 | 产品 work_currents 硬编码 | ⚠️ 半修复 | 创建了 `product_config.json` 包含完整参数，但**产品类未实际加载该配置**，仍是类常量硬编码 |

---

## 二、本轮新发现的问题

### 2.1 （新）product_config.json 未被产品类加载
**文件**: `config/product_config.json` vs 各产品类
**问题**: `product_config.json` 包含 6 种产品的完整配置（工作电流、上电顺序、延时、冷启动步数），但 `XWProduct`, `FGWLowProduct` 等类依然使用类常量 `WORK_CURRENTS = {...}` 硬编码。配置文件是孤立的。
**建议**: 在 `BaseProduct.__init__()` 或工厂方法 `create_product()` 中加载 `product_config.json`，传递给子类使用。

### 2.2 （新）main.py 未创建温箱仪器
**文件**: `main.py:88-92`
**问题**: `instrument_config.json` 中的 `temp_chamber` 配置项是单对象（非数组），而 `main.py` 只遍历 `power_supplies` 和 `power_meters` 数组调用 `create_instrument`，温箱不会被创建。
```python
# 缺失: temp_chamber 配置的创建
tc_cfg = inst_config.get("temp_chamber", {})
if tc_cfg:
    instrument_manager.create_instrument(tc_cfg)
```

### 2.3 （新）XWGroupStarProduct.power_on 中残留无意义 try/except
**文件**: `src/products/xw_group_star_product.py:49-52`
**问题**: 其他产品类的 `power_on` 已统一移除了对 `output_on(2)` 的 try/except 保护，但 `XWGroupStarProduct.power_on()` 在电源3的通道2上仍保留：
```python
try:
    ps3.output_on(2)
except Exception:
    pass
```
与同文件内电源1和电源2的处理方式不一致（它们直接调用 `output_on(2)` 无保护）。

### 2.4 （新）ProtocolHandler.query_telemetry 方法未被使用
**文件**: `src/communication/protocol_handler.py:85-88`
**问题**: 新增的 `query_telemetry()` 方法是 `build_query_status_cmd() + send_and_receive()` 的便利封装，但整个代码库中无任何调用者。`BaseProduct.read_telemetry()` 仍然手动调用 `build_query_status_cmd()` 和 `send_and_receive()`。
**建议**: 要么让 `BaseProduct` 使用 `query_telemetry()` 简化代码，要么删除该方法避免死代码。

### 2.5 （新）ProductConfig JSON key 格式与代码不一致
**文件**: `config/product_config.json` vs 各产品类
**问题**: JSON 中工作电流 key 为字符串 `"LD1"` ~ `"LD4"`，但产品类中 `WORK_CURRENTS` 的 key 是 int `1` ~ `4`。如果后续接入配置加载，会出现 key 不匹配。
```json
// JSON:
"work_currents": {"LD1": 3.5, "LD2": 3.5, "LD3": 3.5, "LD4": 3.5}

// Python:
WORK_CURRENTS = {1: 3.5, 2: 3.5, 3: 3.5, 4: 3.5}
```

### 2.6 （新）测试文件仍然缺失
| 设计文档要求 | 状态 |
|-------------|------|
| `tests/test_telemetry_parser.py` | 仍未创建 |
| `tests/test_data_analyzer.py` | 仍未创建 |

---

## 三、总结

**第一轮 17 个问题**: 完全修复 12 个，改善（半修复）3 个，未处理 2 个。

**本轮新发现**: 6 个问题，其中：
- `product_config.json` 未被实际加载使用是最大的遗留架构问题
- `main.py` 漏创建温箱是功能性缺陷
- 其余为代码一致性和死代码问题

整体来看，第一轮审查中的**严重和中等问题已全部修复或显著改善**。剩余工作主要集中在：配置驱动化（让产品类真正从 JSON 加载参数）和补齐缺失的测试文件。
