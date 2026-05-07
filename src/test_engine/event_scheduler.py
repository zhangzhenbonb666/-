"""事件调度器"""
import time
from src.test_engine.flow_parser import TestEvent, TestFlow


class EventScheduler:
    """基于时间的事件调度器

    管理长时间测试流程中的事件时间线
    """

    def __init__(self, flow: TestFlow):
        self.flow = flow
        self._current_index: int = 0
        self._start_time: float = 0.0
        self._paused_elapsed: float = 0.0
        self._is_paused: bool = False

    def start(self):
        """开始调度"""
        self._start_time = time.time()
        self._current_index = 0
        self._is_paused = False
        self._paused_elapsed = 0.0

    def pause(self):
        """暂停调度"""
        if not self._is_paused:
            self._paused_elapsed = self.get_elapsed_time()
            self._is_paused = True

    def resume(self):
        """恢复调度"""
        if self._is_paused:
            self._start_time = time.time() - self._paused_elapsed
            self._is_paused = False

    def get_elapsed_time(self) -> float:
        """获取已运行时间(秒)"""
        if self._is_paused:
            return self._paused_elapsed
        return time.time() - self._start_time

    def get_current_event(self) -> TestEvent | None:
        """获取当前事件"""
        if 0 <= self._current_index < len(self.flow.events):
            return self.flow.events[self._current_index]
        return None

    def get_next_event(self) -> TestEvent | None:
        """获取下一个事件"""
        next_idx = self._current_index + 1
        if next_idx < len(self.flow.events):
            return self.flow.events[next_idx]
        return None

    def advance(self):
        """推进到下一个事件"""
        self._current_index += 1

    def skip_current(self):
        """跳过当前事件"""
        self.advance()

    def get_time_until_next(self) -> float:
        """获取距离下一个事件的时间(秒)"""
        current = self.get_current_event()
        if current is None:
            return 0.0

        elapsed = self.get_elapsed_time()
        remaining = current.relative_time - elapsed
        return max(0.0, remaining)

    def get_remaining_time(self) -> float:
        """获取剩余总时间(秒)"""
        return max(0.0, self.flow.total_time - self.get_elapsed_time())

    def get_progress_percent(self) -> float:
        """获取进度百分比"""
        if self.flow.total_time <= 0:
            return 0.0
        elapsed = self.get_elapsed_time()
        return min(100.0, (elapsed / self.flow.total_time) * 100.0)

    def get_event_progress(self) -> dict:
        """获取事件进度信息"""
        return {
            'current_index': self._current_index,
            'total_events': len(self.flow.events),
            'elapsed_time': self.get_elapsed_time(),
            'total_time': self.flow.total_time,
            'remaining_time': self.get_remaining_time(),
            'progress_percent': self.get_progress_percent(),
            'current_event': self.get_current_event(),
            'is_paused': self._is_paused,
        }

    def is_time_for_current_event(self) -> bool:
        """当前事件是否到时间了"""
        current = self.get_current_event()
        if current is None:
            return False
        return self.get_elapsed_time() >= current.relative_time

    def is_finished(self) -> bool:
        """是否所有事件已完成"""
        return self._current_index >= len(self.flow.events)
