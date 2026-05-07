"""系统常量定义"""

# ========== 产品型号 ==========
PRODUCT_XW = "XW"
PRODUCT_XW_GROUP = "XW组网星"
PRODUCT_FGW_LOW = "FGW低轨"
PRODUCT_FGW_HIGH = "FGW高轨"
PRODUCT_XXJH = "XXJH"
PRODUCT_XW1T1 = "XW1拖1"

PRODUCT_TYPES = [
    PRODUCT_XW, PRODUCT_XW_GROUP, PRODUCT_FGW_LOW,
    PRODUCT_FGW_HIGH, PRODUCT_XXJH, PRODUCT_XW1T1,
]

# ========== 执行类型 ==========
# 上电
POWER_ON_TYPES = {
    "XW上电": PRODUCT_XW,
    "XW组网星上电": PRODUCT_XW_GROUP,
    "FGW低轨上电": PRODUCT_FGW_LOW,
    "FGW高轨上电": PRODUCT_FGW_HIGH,
    "XXJH上电": PRODUCT_XXJH,
    "XW1拖1上电": PRODUCT_XW1T1,
}

# 下电
POWER_OFF_TYPES = {
    "XW下电": PRODUCT_XW,
    "XW组网星下电": PRODUCT_XW_GROUP,
    "FGW低轨下电": PRODUCT_FGW_LOW,
    "FGW高轨下电": PRODUCT_FGW_HIGH,
    "XXJH下电": PRODUCT_XXJH,
    "XW1拖1下电": PRODUCT_XW1T1,
}

# 开机
STARTUP_TYPES = {}
for _prod in PRODUCT_TYPES:
    for _branch in ["主", "备"]:
        STARTUP_TYPES[f"{_prod}开机-{_branch}"] = (_prod, _branch)

# 关机
SHUTDOWN_TYPES = {
    "XW关机": PRODUCT_XW,
    "XW组网星关机": PRODUCT_XW_GROUP,
    "FGW低轨关机": PRODUCT_FGW_LOW,
    "FGW高轨关机": PRODUCT_FGW_HIGH,
    "XXJH关机": PRODUCT_XXJH,
    "XW1拖1关机": PRODUCT_XW1T1,
}

# 冷热启动
COLD_HOT_STARTUP_TYPES = {}
for _prod in PRODUCT_TYPES:
    for _branch in ["主", "备"]:
        COLD_HOT_STARTUP_TYPES[f"{_prod}冷热启动-{_branch}"] = (_prod, _branch)

# 所有执行类型
ALL_EXEC_TYPES = set()
ALL_EXEC_TYPES.update(POWER_ON_TYPES.keys())
ALL_EXEC_TYPES.update(POWER_OFF_TYPES.keys())
ALL_EXEC_TYPES.update(STARTUP_TYPES.keys())
ALL_EXEC_TYPES.update(SHUTDOWN_TYPES.keys())
ALL_EXEC_TYPES.update(COLD_HOT_STARTUP_TYPES.keys())

# ========== 422帧协议常量 ==========
FRAME_HEADER = 0xEB90          # 帧头标识
FRAME_HEADER_BYTES = b'\xEB\x90'
CHECKSUM_POLY = 0x1021         # CRC-16-CCITT

# 指令码定义 (通用)
CMD_POWER_ON = 0x01            # 开机指令
CMD_POWER_OFF = 0x02           # 关机指令
CMD_QUERY_STATUS = 0x03        # 状态查询
CMD_SET_CURRENT = 0x04         # 设置电流
CMD_SWITCH_BRANCH = 0x05       # 切换支路
CMD_COLD_START = 0x06          # 冷启动
CMD_HOT_START = 0x07           # 热启动

# 遥测帧类型
TELEMETRY_FRAME_TYPE = 0x80    # 遥测帧标识

# ========== 采集数据列名 ==========
COLLECTION_COLUMNS = [
    "时间戳", "温箱温度", "转换后时间",
    "功率计1/3读数", "功率计2/4读数",
    "电源1电流1", "电源1电流2",
    "电源2电流1", "电源2电流2",
    "电源3电流1", "电源3电流2",
    "遥测源码", "遥测发送计数", "接收指令计数", "最后一条指令码",
    "支路1指令执行状态", "支路2指令执行状态",
    "支路1放大支路选择", "支路2放大支路选择",
    "支路1放大支路状态", "支路2放大支路状态",
    "支路1放大关闭状态", "支路2放大关闭状态",
    "支路1放大关闭原因", "支路2放大关闭原因",
    "支路1种子能量监测", "支路1预放能量监测", "支路1主放能量监测",
    "支路2种子能量监测", "支路2预放能量监测", "支路2主放能量监测",
    "主放LD1", "主放LD2", "主放LD3", "主放LD4",
    "预放LD1", "预放LD2", "预放LD3", "预放LD4",
    "泵浦1温度", "泵浦2温度", "种子源温度", "预放LD温度",
    "输出模块温度", "输入模块温度", "软件版本号",
    "SMSR", "PK LEVEL", "POWER",
]

# ========== 测试状态 ==========
class TestState:
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    COMPLETED = "completed"
    ERROR = "error"

# ========== 仪器类型 ==========
class InstrumentType:
    POWER_SUPPLY = "power_supply"
    POWER_METER = "power_meter"
    OSCILLOSCOPE = "oscilloscope"
    TEMP_CHAMBER = "temp_chamber"
    WAVELENGTH_METER = "wavelength_meter"

# ========== 默认路径 ==========
DEFAULT_CONFIG_DIR = "config"
DEFAULT_FLOW_DIR = "flows"
DEFAULT_DATA_DIR = "data"
DEFAULT_TEMPLATE_DIR = "templates"
DEFAULT_CSV_DIR = "data/csv"
DEFAULT_LOG_DIR = "data/logs"
DEFAULT_REPORT_DIR = "data/reports"
