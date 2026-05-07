"""测试运行器 - 对应原'执行预设流程.vi'和'运行配置流程.vi'"""
import time
import threading
from typing import Optional
from PyQt5.QtCore import QObject, pyqtSignal

from src.test_engine.flow_parser import TestFlow, TestEvent
from src.test_engine.event_scheduler import EventScheduler
from src.products.base_product import BaseProduct
from src.instruments.instrument_manager import InstrumentManager
from src.core.constants import (
    TestState, POWER_ON_TYPES, POWER_OFF_TYPES,
    STARTUP_TYPES, SHUTDOWN_TYPES, COLD_HOT_STARTUP_TYPES,
)
from src.core.logger import TestLogger
from src.core.global_vars import GlobalVars


class TestRunner(QObject):
    """测试运行引擎

    负责按时间线执行测试流程中的每个事件
    """

    # Qt信号
    event_started = pyqtSignal(str, float)       # (事件标签, 相对时间)
    event_completed = pyqtSignal(str, str)        # (事件标签, 执行结果)
    data_updated = pyqtSignal(dict)               # 数据更新
    status_changed = pyqtSignal(str)              # 状态变更
    error_occurred = pyqtSignal(str, str)         # (事件标签, 错误信息)
    test_finished = pyqtSignal()                  # 测试完成
    progress_updated = pyqtSignal(float, float, float)  # (进度%, 已过时间, 总时间)
    countdown_updated = pyqtSignal(float)          # 距下一事件倒计时

    def __init__(self, flow: TestFlow, product: BaseProduct,
                 instruments: InstrumentManager, logger: TestLogger):
        super().__init__()
        self.flow = flow
        self.product = product
        self.instruments = instruments
        self.logger = logger
        self.scheduler = EventScheduler(flow)
        self.globals = GlobalVars()

        self._state = TestState.IDLE
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()

    def _set_state(self, state: str):
        """设置状态并同步到 GlobalVars"""
        self._state = state
        self.globals.update_test_state(state)

    @property
    def state(self) -> str:
        return self._state

    def start(self):
        """启动测试"""
        if self._state in (TestState.RUNNING, TestState.PAUSED):
            return

        self._stop_event.clear()
        self._set_state(TestState.RUNNING)
        self.scheduler.start()
        self.status_changed.emit(TestState.RUNNING)

        self.logger.info(f"测试开始: {self.flow.flow_name}")
        self.logger.info(f"流程总时间: {self.flow.total_time}s")

        # 在后台线程运行
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def pause(self):
        """暂停测试"""
        if self._state == TestState.RUNNING:
            self._set_state(TestState.PAUSED)
            self.scheduler.pause()
            self.status_changed.emit(TestState.PAUSED)
            self.logger.info("测试已暂停")

    def resume(self):
        """恢复测试"""
        if self._state == TestState.PAUSED:
            self._set_state(TestState.RUNNING)
            self.scheduler.resume()
            self.status_changed.emit(TestState.RUNNING)
            self.logger.info("测试已恢复")

    def stop(self):
        """停止测试"""
        self._stop_event.set()
        self._set_state(TestState.STOPPED)
        self.status_changed.emit(TestState.STOPPED)
        self.logger.info("测试已停止")

    def skip_current_event(self):
        """跳过当前事件"""
        if self._state == TestState.RUNNING:
            current = self.scheduler.get_current_event()
            if current:
                self.logger.info(f"跳过事件: {current.event_label}")
            self.scheduler.skip_current()

    def get_progress(self) -> dict:
        """获取进度信息"""
        return self.scheduler.get_event_progress()

    def _run_loop(self):
        """测试运行主循环"""
        try:
            while not self._stop_event.is_set():
                # 检查暂停状态
                if self._state == TestState.PAUSED:
                    time.sleep(0.1)
                    continue

                # 检查是否完成
                if self.scheduler.is_finished():
                    self._set_state(TestState.COMPLETED)
                    self.status_changed.emit(TestState.COMPLETED)
                    self.test_finished.emit()
                    self.logger.info("测试完成")
                    break

                # 获取当前事件
                event = self.scheduler.get_current_event()
                if event is None:
                    break

                # 等待事件时间到达
                wait_time = self.scheduler.get_time_until_next()
                if wait_time > 0:
                    # 发送倒计时更新
                    self.countdown_updated.emit(wait_time)

                    # 分段等待,以便能响应停止/暂停
                    wait_end = time.time() + wait_time
                    while time.time() < wait_end and not self._stop_event.is_set():
                        if self._state == TestState.PAUSED:
                            break
                        remaining = wait_end - time.time()
                        self.countdown_updated.emit(max(0, remaining))
                        time.sleep(min(0.5, max(0.01, remaining)))
                    continue

                # 执行事件
                self._execute_event(event)

                # 更新进度
                self.progress_updated.emit(
                    self.scheduler.get_progress_percent(),
                    self.scheduler.get_elapsed_time(),
                    self.flow.total_time,
                )

                # 推进到下一事件
                self.scheduler.advance()

        except Exception as e:
            self._set_state(TestState.ERROR)
            self.status_changed.emit(TestState.ERROR)
            self.logger.error(f"测试运行异常: {e}")

    def _execute_event(self, event: TestEvent):
        """执行单个事件"""
        self.event_started.emit(event.event_label, event.relative_time)
        self.logger.log_event(event.event_label, f"类型: {event.exec_type}")

        try:
            action = self._resolve_action(event.exec_type)
            if action:
                result = action()
                self.event_completed.emit(event.event_label, str(result))
            else:
                self.logger.warning(f"未识别的执行类型: {event.exec_type}")
                self.event_completed.emit(event.event_label, "skipped")
        except Exception as e:
            self.logger.error(f"事件执行失败 [{event.event_label}]: {e}")
            self.error_occurred.emit(event.event_label, str(e))
            self.event_completed.emit(event.event_label, f"error: {e}")

    def _resolve_action(self, exec_type: str):
        """解析执行类型, 返回对应的可调用操作"""
        # 上电
        if exec_type in POWER_ON_TYPES:
            return lambda: self.product.power_on(instruments=self.instruments)

        # 下电
        if exec_type in POWER_OFF_TYPES:
            return lambda: self.product.power_off(instruments=self.instruments)

        # 开机
        if exec_type in STARTUP_TYPES:
            _, branch = STARTUP_TYPES[exec_type]
            return lambda: self.product.startup(branch=branch, instruments=self.instruments)

        # 关机
        if exec_type in SHUTDOWN_TYPES:
            return lambda: self.product.shutdown(instruments=self.instruments)

        # 冷热启动
        if exec_type in COLD_HOT_STARTUP_TYPES:
            _, branch = COLD_HOT_STARTUP_TYPES[exec_type]
            return lambda: self.product.cold_hot_startup(branch=branch)

        # 带设置电流的关机 (如 "设置支路1发射主放电流-0A")
        if "设置" in exec_type and "电流" in exec_type:
            return lambda: self._handle_set_current(exec_type)

        # 打开串口
        if "打开串口" in exec_type:
            return lambda: self.product.connect()

        return None

    def _handle_set_current(self, exec_type: str):
        """处理设置电流指令"""
        # 解析 "设置支路X发射主放电流-YA" 格式
        try:
            if "支路1" in exec_type:
                branch = 1
            elif "支路2" in exec_type:
                branch = 2
            else:
                branch = 1

            # 提取电流值
            import re
            match = re.search(r'(\d+(?:\.\d+)?)A', exec_type)
            if match:
                current = float(match.group(1))
            else:
                current = 0.0

            for ld in range(1, 5):
                self.product.set_main_amp_current(branch, ld, current)
                time.sleep(0.05)
            return True
        except Exception:
            return False
