"""流程解析器单元测试"""
import unittest
import json
import os
import tempfile
from src.test_engine.flow_parser import FlowParser, TestFlow, TestEvent


class TestFlowParser(unittest.TestCase):
    """流程解析器测试"""

    def setUp(self):
        """创建测试用流程文件"""
        self.flow_data = {
            "事件序列": [
                {
                    "相对时间": 60,
                    "执行类型": "XW上电",
                    "循环标签": "循环1",
                    "事件标签": "产品上电",
                    "下一步骤": "开机"
                },
                {
                    "相对时间": 3960,
                    "执行类型": "XW开机-主",
                    "循环标签": "循环1",
                    "事件标签": "开机",
                    "下一步骤": "关机"
                },
                {
                    "相对时间": 7920,
                    "执行类型": "XW关机",
                    "循环标签": "循环1",
                    "事件标签": "关机",
                    "下一步骤": ""
                }
            ],
            "流程说明": "测试流程",
            "流程总时间": 7920,
            "第一步骤": "产品上电"
        }

        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False, encoding='utf-8'
        )
        json.dump(self.flow_data, self.temp_file, ensure_ascii=False)
        self.temp_file.close()

    def tearDown(self):
        os.unlink(self.temp_file.name)

    def test_load(self):
        """测试加载流程"""
        parser = FlowParser(self.temp_file.name)
        flow = parser.load()
        self.assertIsInstance(flow, TestFlow)
        self.assertEqual(len(flow.events), 3)
        self.assertEqual(flow.total_time, 7920)

    def test_parse_events(self):
        """测试事件解析"""
        parser = FlowParser(self.temp_file.name)
        flow = parser.load()

        event = flow.events[0]
        self.assertIsInstance(event, TestEvent)
        self.assertEqual(event.relative_time, 60)
        self.assertEqual(event.exec_type, "XW上电")
        self.assertEqual(event.loop_label, "循环1")
        self.assertEqual(event.event_label, "产品上电")

    def test_validate(self):
        """测试流程验证"""
        parser = FlowParser(self.temp_file.name)
        flow = parser.load()
        errors = parser.validate(flow)
        self.assertIsInstance(errors, list)

    def test_get_loop_labels(self):
        """测试获取循环标签"""
        parser = FlowParser(self.temp_file.name)
        flow = parser.load()
        labels = flow.get_loop_labels()
        self.assertIn("循环1", labels)


if __name__ == '__main__':
    unittest.main()
