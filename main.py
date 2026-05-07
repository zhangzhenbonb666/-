"""光放自动化测试系统 - 程序入口"""
import sys
import os

# 确保src目录在Python路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def ensure_dirs():
    """确保必要目录存在"""
    dirs = [
        'data/csv', 'data/logs', 'data/reports', 'config', 'flows',
        'flows/FGW低轨', 'flows/FGW高轨', 'flows/XW', 'flows/XW组网星',
        'flows/XXJH', 'flows/一代增强',
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def create_default_configs():
    """创建默认配置文件"""
    from src.core.config_manager import ConfigManager

    cm = ConfigManager("config")

    # 应用配置
    if not os.path.exists("config/app_config.json"):
        cm.save("app_config", {
            "app_name": "光放自动化测试系统",
            "version": "2.0.0",
            "data_dir": "data",
            "log_level": "INFO",
            "collection_interval": 0.5,
            "auto_save_interval": 60,
            "email_notification": False,
        })

    # 仪器配置
    if not os.path.exists("config/instrument_config.json"):
        cm.save("instrument_config", {
            "power_supplies": [
                {"name": "电源1", "category": "power_supply", "model": "GPD",
                 "resource": "", "channels": [1, 2]},
                {"name": "电源2", "category": "power_supply", "model": "GPD",
                 "resource": "", "channels": [1, 2]},
                {"name": "电源3", "category": "power_supply", "model": "GPD",
                 "resource": "", "channels": [1, 2]},
            ],
            "power_meters": [
                {"name": "功率计1", "category": "power_meter", "model": "PM100D",
                 "resource": "", "wavelength": 1550},
                {"name": "功率计2", "category": "power_meter", "model": "PM100D",
                 "resource": "", "wavelength": 1550},
            ],
            "product_serial": {"port": "COM3", "baudrate": 115200, "timeout": 2.0},
            "temp_chamber": {"category": "temp_chamber", "port": "COM4", "baudrate": 9600},
        })


def main():
    """主函数"""
    ensure_dirs()
    create_default_configs()

    # 在导入 GUI 模块之前设置 matplotlib 中文字体，避免 DejaVu Sans 缺少 CJK 字形警告
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']
    plt.rcParams['axes.unicode_minus'] = False

    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import QFile, QTextStream
    from src.gui.main_window import MainWindow
    from src.instruments.instrument_manager import InstrumentManager
    from src.core.config_manager import ConfigManager
    from src.core.logger import TestLogger

    app = QApplication(sys.argv)
    app.setApplicationName("光放自动化测试系统")
    app.setApplicationVersion("2.0.0")

    # 加载样式表
    style_path = os.path.join(os.path.dirname(__file__), 'src/gui/styles/main_style.qss')
    if os.path.exists(style_path):
        with open(style_path, 'r', encoding='utf-8') as f:
            app.setStyleSheet(f.read())

    # 创建核心组件
    logger = TestLogger()
    config_manager = ConfigManager("config")
    instrument_manager = InstrumentManager()

    # 从配置创建仪器
    inst_config = config_manager.load_instrument_config()
    for ps_cfg in inst_config.get("power_supplies", []):
        instrument_manager.create_instrument(ps_cfg)
    for pm_cfg in inst_config.get("power_meters", []):
        instrument_manager.create_instrument(pm_cfg)

    # 创建温箱 (单对象配置, 非数组)
    tc_cfg = inst_config.get("temp_chamber", {})
    if tc_cfg:
        instrument_manager.create_instrument(tc_cfg)

    # 创建主窗口
    window = MainWindow(
        instrument_manager=instrument_manager,
        config_manager=config_manager,
        logger=logger,
    )
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
