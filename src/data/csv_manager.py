"""CSV数据管理"""
import os
import csv
from datetime import datetime
from typing import Optional
import pandas as pd

from src.core.constants import COLLECTION_COLUMNS, DEFAULT_CSV_DIR


class CSVManager:
    """CSV数据文件读写管理"""

    def __init__(self, output_dir: str = DEFAULT_CSV_DIR):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def create_file(self, test_name: str = "") -> str:
        """创建新的CSV数据文件

        Args:
            test_name: 测试名称

        Returns:
            CSV文件路径
        """
        timestamp = datetime.now().strftime("%y%m%d%H%M%S")
        filename = f"采集数据-{timestamp}"
        if test_name:
            filename += f"-{test_name}"
        filepath = os.path.join(self.output_dir, f"{filename}.csv")

        with open(filepath, 'w', newline='', encoding='gb18030') as f:
            writer = csv.writer(f)
            writer.writerow(COLLECTION_COLUMNS)

        return filepath

    def read_file(self, filepath: str) -> pd.DataFrame:
        """读取CSV数据文件

        Args:
            filepath: CSV文件路径

        Returns:
            pandas DataFrame
        """
        # 尝试多种编码
        for encoding in ['gb18030', 'gbk', 'gb2312', 'utf-8']:
            try:
                df = pd.read_csv(filepath, encoding=encoding)
                return df
            except (UnicodeDecodeError, UnicodeError):
                continue
        raise ValueError(f"无法解码文件: {filepath}")

    def read_all_files(self, directory: str = "") -> pd.DataFrame:
        """读取目录下所有CSV文件并合并"""
        dir_path = directory or self.output_dir
        all_dfs = []
        for filename in os.listdir(dir_path):
            if filename.endswith('.csv'):
                filepath = os.path.join(dir_path, filename)
                try:
                    df = self.read_file(filepath)
                    df['_source_file'] = filename
                    all_dfs.append(df)
                except Exception:
                    continue
        if all_dfs:
            return pd.concat(all_dfs, ignore_index=True)
        return pd.DataFrame()

    def append_row(self, filepath: str, data: dict):
        """追加一行数据"""
        with open(filepath, 'a', newline='', encoding='gb18030') as f:
            writer = csv.writer(f)
            row = [data.get(col, '') for col in COLLECTION_COLUMNS]
            writer.writerow(row)

    def get_column_names(self) -> list[str]:
        """获取列名"""
        return COLLECTION_COLUMNS.copy()

    @staticmethod
    def format_time_for_filename(dt: datetime = None) -> str:
        """格式化时间用于文件名"""
        if dt is None:
            dt = datetime.now()
        return dt.strftime("%y%m%d%H%M%S")
