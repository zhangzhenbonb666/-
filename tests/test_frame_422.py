"""422帧协议单元测试"""
import unittest
import struct
from src.communication.frame_422 import Frame422, Frame422Data


class TestFrame422(unittest.TestCase):
    """422帧测试"""

    def test_build_frame(self):
        """测试帧构建"""
        cmd = 0x01
        data = b'\x01\x02\x03'
        frame = Frame422.build_frame(cmd, data)

        # 检查帧头
        self.assertEqual(frame[:2], b'\xEB\x90')
        # 检查长度
        length = struct.unpack('>H', frame[2:4])[0]
        self.assertEqual(length, 2 + len(data) + 2)  # cmd + data + checksum
        # 检查指令码
        self.assertEqual(struct.unpack('>H', frame[4:6])[0], cmd)
        # 检查数据
        self.assertEqual(frame[6:6+len(data)], data)

    def test_parse_frame(self):
        """测试帧解析"""
        # 构建帧
        original = Frame422.build_frame(0x01, b'\xAA\xBB')
        # 解析帧
        result = Frame422.parse_frame(original)
        self.assertTrue(result.valid)
        self.assertEqual(result.cmd_code, 0x01)
        self.assertEqual(result.data, b'\xAA\xBB')

    def test_parse_invalid_frame(self):
        """测试无效帧解析"""
        result = Frame422.parse_frame(b'\x00\x00\x00\x00')
        self.assertFalse(result.valid)

    def test_checksum(self):
        """测试校验计算"""
        data = b'\xEB\x90\x00\x04\x01\xAA'
        checksum = Frame422.calc_checksum(data)
        self.assertIsInstance(checksum, int)
        self.assertGreaterEqual(checksum, 0)
        self.assertLessEqual(checksum, 0xFFFF)

    def test_roundtrip(self):
        """测试构建-解析往返"""
        for cmd in [0x01, 0x02, 0xFF, 0x1234]:
            for data in [b'', b'\x01', b'\x01\x02\x03\x04\x05']:
                frame = Frame422.build_frame(cmd, data)
                result = Frame422.parse_frame(frame)
                self.assertTrue(result.valid, f"cmd={cmd}, data={data.hex()}")
                self.assertEqual(result.cmd_code, cmd)
                self.assertEqual(result.data, data)


if __name__ == '__main__':
    unittest.main()
