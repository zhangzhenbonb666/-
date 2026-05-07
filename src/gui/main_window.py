"""主窗口 - 对应原'主界面.vi'"""
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QDockWidget, QTextEdit, QStatusBar,
    QAction, QMenuBar, QToolBar, QMessageBox, QSplitter,
    QLabel, QGroupBox, QDialog, QDialogButtonBox,
)
from PyQt5.QtCore import Qt, pyqtSlot
from PyQt5.QtGui import QIcon

from src.gui.widgets.test_control_panel import TestControlPanel
from src.gui.widgets.real_time_plot import RealTimePlot
from src.gui.widgets.monitor_window import MonitorWindow
from src.gui.widgets.timer_display import TimerDisplay
from src.gui.widgets.config_editor import ConfigEditor
from src.core.logger import TestLogger
from src.core.global_vars import GlobalVars
from src.core.constants import TestState
from src.products import create_product
from src.test_engine.flow_parser import FlowParser
from src.test_engine.test_runner import TestRunner
from src.data.data_collector import DataCollector
from src.data.data_analyzer import DataAnalyzer
from src.data.jitter_analyzer import JitterAnalyzer
from src.report.report_generator import ReportGenerator
from src.report.chart_generator import ChartGenerator


class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self, instrument_manager=None, config_manager=None, logger=None):
        super().__init__()
        self.setWindowTitle("光放自动化测试系统 v2.0")
        self.setMinimumSize(1200, 800)

        self.globals = GlobalVars()
        self.instrument_manager = instrument_manager
        self.config_manager = config_manager
        self.logger = logger or TestLogger()

        # 测试运行时持有的引用
        self.product = None
        self.test_runner = None
        self.data_collector = None
        self.current_flow_path = ""

        self._setup_menubar()
        self._setup_toolbar()
        self._setup_central_widget()
        self._setup_docks()
        self._setup_statusbar()

    def _setup_menubar(self):
        menubar = self.menuBar()

        # 文件菜单
        file_menu = menubar.addMenu("文件")
        file_menu.addAction(self._create_action("打开流程...", self._open_flow))
        file_menu.addAction(self._create_action("加载数据...", self._load_data))
        file_menu.addSeparator()
        file_menu.addAction(self._create_action("导出报告...", self._export_report))
        file_menu.addSeparator()
        file_menu.addAction(self._create_action("退出", self.close))

        # 测试菜单
        test_menu = menubar.addMenu("测试")
        test_menu.addAction(self._create_action("开始测试", self._start_test))
        test_menu.addAction(self._create_action("暂停测试", self._pause_test))
        test_menu.addAction(self._create_action("停止测试", self._stop_test))
        test_menu.addSeparator()
        test_menu.addAction(self._create_action("跳过当前事件", self._skip_event))

        # 工具菜单
        tool_menu = menubar.addMenu("工具")
        tool_menu.addAction(self._create_action("仪器配置", self._show_instrument_config))
        tool_menu.addAction(self._create_action("检查连接", self._check_connections))
        tool_menu.addAction(self._create_action("数据分析", self._show_data_analysis))

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        help_menu.addAction(self._create_action("关于", self._show_about))

    def _setup_toolbar(self):
        toolbar = QToolBar("主工具栏")
        self.addToolBar(toolbar)

        toolbar.addAction(self._create_action("开始", self._start_test))
        toolbar.addAction(self._create_action("暂停", self._pause_test))
        toolbar.addAction(self._create_action("停止", self._stop_test))
        toolbar.addSeparator()
        toolbar.addAction(self._create_action("配置", self._show_instrument_config))
        toolbar.addAction(self._create_action("报告", self._export_report))

    def _setup_central_widget(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 主分割器
        splitter = QSplitter(Qt.Horizontal)

        # 左侧面板 - 测试控制
        self.test_control = TestControlPanel()
        self.test_control.start_clicked.connect(self._start_test)
        self.test_control.pause_clicked.connect(self._pause_test)
        self.test_control.resume_clicked.connect(self._resume_test)
        self.test_control.stop_clicked.connect(self._stop_test)
        self.test_control.skip_clicked.connect(self._skip_event)
        self.test_control.flow_selected.connect(self._on_flow_selected)
        self.test_control.product_selected.connect(self._on_product_selected)
        splitter.addWidget(self.test_control)

        # 右侧 - 选项卡
        right_tabs = QTabWidget()

        # 实时绘图
        self.real_time_plot = RealTimePlot()
        right_tabs.addTab(self.real_time_plot, "实时绘图")

        # 监测窗口
        self.monitor = MonitorWindow()
        right_tabs.addTab(self.monitor, "状态监测")

        # 计时器
        self.timer_display = TimerDisplay()
        right_tabs.addTab(self.timer_display, "计时显示")

        splitter.addWidget(right_tabs)
        splitter.setSizes([400, 800])

        layout.addWidget(splitter)

    def _setup_docks(self):
        # 日志停靠窗口
        log_dock = QDockWidget("运行日志", self)
        log_dock.setAllowedAreas(Qt.BottomDockWidgetArea | Qt.RightDockWidgetArea)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        log_dock.setWidget(self.log_text)
        self.addDockWidget(Qt.BottomDockWidgetArea, log_dock)

    def _setup_statusbar(self):
        statusbar = QStatusBar()
        self.setStatusBar(statusbar)

        self.status_label = QLabel("就绪")
        self.product_label = QLabel("产品: --")
        self.connection_label = QLabel("连接: --")

        statusbar.addWidget(self.status_label, 1)
        statusbar.addWidget(self.product_label)
        statusbar.addWidget(self.connection_label)

    def _create_action(self, text, slot, shortcut="") -> QAction:
        action = QAction(text, self)
        action.triggered.connect(slot)
        if shortcut:
            action.setShortcut(shortcut)
        return action

    # ========== 信号处理器 ==========

    def _on_flow_selected(self, filepath: str):
        """流程文件选择回调"""
        self.current_flow_path = filepath
        self.log_message(f"已选择流程: {filepath}")

    def _on_product_selected(self, product_type: str):
        """产品型号选择回调"""
        self.globals.current_product_type = product_type
        self.product_label.setText(f"产品: {product_type}")
        self.log_message(f"已选择产品型号: {product_type}")

    # ========== 槽函数 ==========

    def _start_test(self):
        """开始测试 - 创建产品、加载流程、启动TestRunner和DataCollector"""
        # 1. 校验前置条件
        if not self.current_flow_path:
            QMessageBox.warning(self, "提示", "请先选择流程文件")
            return

        product_type = self.test_control.get_selected_product()
        if not product_type:
            QMessageBox.warning(self, "提示", "请先选择产品型号")
            return

        try:
            # 2. 读取串口配置
            serial_cfg = self.config_manager.get("instrument_config", "product_serial", default={})
            port = serial_cfg.get("port", "COM3")
            baudrate = serial_cfg.get("baudrate", 115200)

            # 3. 创建产品并连接串口
            product = create_product(product_type, port, baudrate)
            if not product.connect():
                QMessageBox.warning(self, "警告", "产品串口连接失败，请检查连接后重试")
                return

            # 4. 加载并验证流程
            parser = FlowParser(self.current_flow_path)
            flow = parser.load()
            errors = parser.validate(flow)
            if errors:
                QMessageBox.warning(self, "流程验证失败", "\n".join(errors))
                return

            # 5-6. 创建 TestRunner 和 DataCollector
            test_runner = TestRunner(flow, product, self.instrument_manager, self.logger)
            data_collector = DataCollector(self.instrument_manager, product, self.logger)

            # 7. 连接 TestRunner 信号
            test_runner.event_started.connect(self.on_event_started)
            test_runner.event_completed.connect(self.on_event_completed)
            test_runner.data_updated.connect(self.on_data_updated)
            test_runner.status_changed.connect(self.on_status_changed)
            test_runner.error_occurred.connect(self.on_error_occurred)
            test_runner.test_finished.connect(self._on_test_finished)
            test_runner.progress_updated.connect(self.on_progress_updated)
            test_runner.countdown_updated.connect(self.on_countdown_updated)

            # 8. 连接 DataCollector 信号
            data_collector.data_collected.connect(self.on_data_updated)

            # 9. 保存引用
            self.product = product
            self.test_runner = test_runner
            self.data_collector = data_collector

            # 10. 启动采集和测试
            csv_path = f"data/csv/{datetime.now().strftime('%y%m%d%H%M%S')}-采集数据.csv"
            data_collector.start_collection(csv_path=csv_path)
            test_runner.start()

            # 11. 更新UI
            self.test_control.set_running_state(True, False)
            self.status_label.setText("运行中")
            self.log_message(f"测试开始: {flow.flow_name}")

        except Exception as e:
            QMessageBox.critical(self, "启动失败", f"测试启动异常:\n{e}")
            self.logger.error(f"测试启动异常: {e}")

    def _pause_test(self):
        """暂停测试"""
        if self.test_runner and self.test_runner.state == TestState.RUNNING:
            self.test_runner.pause()
            if self.data_collector:
                self.data_collector.stop_collection()
            self.test_control.set_running_state(False, True)
            self.status_label.setText("已暂停")
            self.log_message("测试已暂停")

    def _resume_test(self):
        """恢复测试"""
        if self.test_runner and self.test_runner.state == TestState.PAUSED:
            self.test_runner.resume()
            if self.data_collector:
                self.data_collector.start_collection(csv_path=self.data_collector._csv_path)
            self.test_control.set_running_state(True, False)
            self.status_label.setText("运行中")
            self.log_message("测试已恢复")

    def _stop_test(self):
        """停止测试"""
        if self.test_runner:
            self.test_runner.stop()
        if self.data_collector:
            self.data_collector.stop_collection()
        self.test_control.set_running_state(False, False)
        self.status_label.setText("已停止")
        self.log_message("测试已停止")

    def _skip_event(self):
        """跳过当前事件"""
        if self.test_runner:
            current = self.test_runner.scheduler.get_current_event()
            label = current.event_label if current else "未知"
            self.test_runner.skip_current_event()
            self.log_message(f"跳过事件: {label}")

    def _open_flow(self):
        from PyQt5.QtWidgets import QFileDialog
        filepath, _ = QFileDialog.getOpenFileName(
            self, "选择测试流程文件", "flows/",
            "JSON/TXT文件 (*.json *.txt);;所有文件 (*.*)"
        )
        if filepath:
            self.current_flow_path = filepath
            self.log_message(f"已加载流程: {filepath}")

    def _load_data(self):
        """加载历史CSV数据文件并输出统计摘要"""
        from PyQt5.QtWidgets import QFileDialog
        filepath, _ = QFileDialog.getOpenFileName(
            self, "加载数据文件", "data/csv/",
            "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        if not filepath:
            return

        self.log_message(f"已加载数据: {filepath}")

        try:
            analyzer = DataAnalyzer()
            analyzer.load_data(filepath)
            summary = analyzer.get_statistics_summary()

            if not summary:
                self.log_message("  数据为空或格式不正确")
                return

            for col_name in ['POWER', '主放LD1', '泵浦1温度']:
                if col_name in summary:
                    s = summary[col_name]
                    self.log_message(
                        f"  {col_name}: 均值={s['mean']:.4f}, "
                        f"最大={s['max']:.4f}, 最小={s['min']:.4f}, "
                        f"标准差={s['std']:.4f}"
                    )

            self.log_message(f"  共 {len(summary)} 个数据列加载完成")
        except Exception as e:
            self.log_message(f"  加载失败: {e}")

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
                "串口": (self.config_manager.get("instrument_config", "product_serial.port", "COM3")
                         if self.config_manager else "COM3"),
            }

            # 构建测试结果
            test_results = {}
            if csv_path and os.path.exists(csv_path):
                analyzer = DataAnalyzer()
                analyzer.load_data(csv_path)
                cols = analyzer.data.columns if analyzer.data is not None else []
                power_stats = analyzer.analyze_power('POWER') if 'POWER' in cols else {}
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

    def _show_instrument_config(self):
        """打开仪器配置对话框"""
        self.log_message("打开仪器配置")

        dialog = QDialog(self)
        dialog.setWindowTitle("仪器配置")
        dialog.setMinimumWidth(450)
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)

        editor = ConfigEditor(dialog)

        # 加载现有配置到编辑器
        inst_cfg = {}
        app_cfg = {}
        if self.config_manager:
            inst_cfg = self.config_manager.load_instrument_config()
            app_cfg = self.config_manager.load_app_config()

        serial_cfg = inst_cfg.get("product_serial", {})
        editor.port_combo.setCurrentText(serial_cfg.get("port", "COM3"))
        editor.baudrate_combo.setCurrentText(str(serial_cfg.get("baudrate", 115200)))
        editor.timeout_spin.setValue(serial_cfg.get("timeout", 2.0))

        interval = app_cfg.get("collection_interval", 0.5)
        if "collection_interval" in app_cfg:
            editor.interval_spin.setValue(interval)

        layout.addWidget(editor)

        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self._on_config_accepted(editor, dialog))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.exec_()

    def _on_config_accepted(self, editor: ConfigEditor, dialog: QDialog):
        """配置对话框点击确定"""
        if self.config_manager:
            # 更新 product_serial 配置
            self.config_manager.set(
                "instrument_config", "product_serial.port",
                editor.port_combo.currentText()
            )
            self.config_manager.set(
                "instrument_config", "product_serial.baudrate",
                int(editor.baudrate_combo.currentText())
            )
            self.config_manager.set(
                "instrument_config", "product_serial.timeout",
                editor.timeout_spin.value()
            )
            self.config_manager.save("instrument_config",
                                     self.config_manager.get("instrument_config"))

            # 更新采集间隔
            self.config_manager.set("app_config", "collection_interval",
                                    editor.interval_spin.value())
            self.config_manager.save("app_config",
                                     self.config_manager.get("app_config"))

            self.log_message("仪器配置已保存")

        dialog.accept()

    def _check_connections(self):
        self.log_message("检查仪器连接中...")
        if self.instrument_manager:
            results = self.instrument_manager.connect_all()
            for name, ok in results.items():
                status = "已连接" if ok else "连接失败"
                self.log_message(f"  {name}: {status}")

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

    def _show_about(self):
        QMessageBox.about(
            self, "关于",
            "光放自动化测试系统 v2.0\n\n"
            "卫星光纤放大器自动化测试平台\n"
            "Python版 - 由LabVIEW原版重构\n\n"
            "支持型号: XW/FGW/XXJH/XW1拖1"
        )

    def log_message(self, message: str):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
        self.test_control.add_log(message)
        self.logger.info(message)

    @pyqtSlot(dict)
    def on_data_updated(self, data: dict):
        """数据更新回调"""
        self.real_time_plot.add_data_point(data)
        self.monitor.update_data(data)

    @pyqtSlot(str, float)
    def on_event_started(self, label: str, time: float):
        """事件开始回调"""
        self.log_message(f"执行事件: {label}")
        self.test_control.update_event(label)

    @pyqtSlot(str, str)
    def on_event_completed(self, label: str, result: str):
        """事件完成回调"""
        self.log_message(f"事件完成: {label} ({result})")

    @pyqtSlot(float, float, float)
    def on_progress_updated(self, percent: float, elapsed: float, total: float):
        """进度更新回调"""
        self.test_control.update_progress(percent, elapsed, total)
        self.timer_display.set_elapsed(elapsed)
        self.timer_display.set_total(total)

    @pyqtSlot(float)
    def on_countdown_updated(self, seconds: float):
        """倒计时更新回调"""
        self.test_control.update_countdown(seconds)

    @pyqtSlot(str)
    def on_status_changed(self, status: str):
        """状态变更回调"""
        self.status_label.setText(status)

    @pyqtSlot(str, str)
    def on_error_occurred(self, event_label: str, error: str):
        """错误回调"""
        self.log_message(f"错误 [{event_label}]: {error}")

    def _on_test_finished(self):
        """测试完成回调"""
        if self.data_collector:
            self.data_collector.stop_collection()
        self.test_control.set_running_state(False, False)
        self.status_label.setText("测试完成")
        self.log_message("测试完成")
