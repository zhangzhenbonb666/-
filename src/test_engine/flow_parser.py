"""流程解析器 - 对应原'读取预设流程.vi'"""
import json
import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TestEvent:
    """测试事件"""
    relative_time: float          # 相对时间(秒)
    exec_type: str                # 执行类型
    loop_label: str               # 循环标签
    event_label: str              # 事件标签
    next_step: str                # 下一步骤

    def __repr__(self):
        return (f"<Event '{self.event_label}' @ {self.relative_time}s "
                f"[{self.loop_label}] type={self.exec_type}>")


@dataclass
class TestFlow:
    """测试流程"""
    events: list[TestEvent] = field(default_factory=list)
    total_time: float = 0.0
    description: str = ""
    first_step: str = ""
    flow_name: str = ""

    def get_event_count(self) -> int:
        return len(self.events)

    def get_loop_labels(self) -> list[str]:
        """获取所有循环标签"""
        labels = []
        for e in self.events:
            if e.loop_label not in labels:
                labels.append(e.loop_label)
        return labels


class FlowParser:
    """测试流程解析器"""

    def __init__(self, flow_file: str = ""):
        self.flow_file = flow_file
        self._flow: Optional[TestFlow] = None

    def load(self, flow_file: str = "") -> TestFlow:
        """加载并解析流程文件"""
        filepath = flow_file or self.flow_file
        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"流程文件不存在: {filepath}")

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return self._parse_data(data, filepath)

    def _parse_data(self, data: dict, filepath: str = "") -> TestFlow:
        """解析流程数据"""
        flow = TestFlow()
        flow.flow_name = os.path.basename(filepath).replace('.txt', '').replace('.json', '')

        # 解析事件序列
        raw_events = data.get("事件序列", [])
        for raw_event in raw_events:
            event = TestEvent(
                relative_time=float(raw_event.get("相对时间", 0)),
                exec_type=raw_event.get("执行类型", ""),
                loop_label=raw_event.get("循环标签", ""),
                event_label=raw_event.get("事件标签", ""),
                next_step=raw_event.get("下一步骤", ""),
            )
            flow.events.append(event)

        # 流程信息
        flow.total_time = float(data.get("流程总时间", 0))
        flow.first_step = data.get("第一步骤", "")
        flow.description = data.get("流程说明", "")

        self._flow = flow
        return flow

    def validate(self, flow: TestFlow = None) -> list[str]:
        """验证流程的完整性"""
        f = flow or self._flow
        errors = []

        if not f:
            errors.append("流程为空")
            return errors

        if not f.events:
            errors.append("事件序列为空")
            return errors

        # 检查时间顺序
        for i in range(1, len(f.events)):
            if f.events[i].relative_time < f.events[i-1].relative_time:
                errors.append(
                    f"事件{i}的时间({f.events[i].relative_time}s) "
                    f"小于前一事件({f.events[i-1].relative_time}s)"
                )

        # 检查执行类型
        from src.core.constants import ALL_EXEC_TYPES
        for i, event in enumerate(f.events):
            if event.exec_type and event.exec_type not in ALL_EXEC_TYPES:
                # 允许 "设置支路X发射主放电流-YA" 格式 (动态生成)
                if not ("设置" in event.exec_type and "电流" in event.exec_type) \
                   and "打开串口" not in event.exec_type:
                    errors.append(f"事件{i}未知执行类型: {event.exec_type}")

        return errors

    def get_flow(self) -> Optional[TestFlow]:
        return self._flow
