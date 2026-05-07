"""报告生成器 - 对应原'创建报表.vi'、'导出报表.vi'、'保存报表.vi'"""
import os
from datetime import datetime
from typing import Optional
from docx import Document
from docx.shared import Inches

from src.report.chart_generator import ChartGenerator
from src.report.bookmark_filler import BookmarkFiller


class ReportGenerator:
    """Word报告生成器"""

    def __init__(self, template_path: str = ""):
        self.template_path = template_path
        self.doc: Optional[Document] = None
        self.chart_gen = ChartGenerator()
        self.bookmark_filler = BookmarkFiller()

    def create_from_template(self, template_path: str = "") -> Document:
        """从模板创建文档"""
        path = template_path or self.template_path
        if path and os.path.exists(path):
            self.doc = Document(path)
        else:
            self.doc = Document()
        return self.doc

    def create_new(self) -> Document:
        """创建新文档"""
        self.doc = Document()
        return self.doc

    def fill_bookmarks(self, bookmark_data: dict):
        """填充书签数据 - 对应原'生成对应书签列表.vi'

        Args:
            bookmark_data: {书签名: 填充内容}
        """
        if self.doc:
            self.bookmark_filler.fill(self.doc, bookmark_data)

    def fill_product_info(self, info: dict):
        """填充产品信息"""
        if self.doc:
            self.bookmark_filler.fill_product_info(self.doc, info)

    def fill_test_data(self, data: dict):
        """填充测试数据"""
        if self.doc:
            self.bookmark_filler.fill_test_data(self.doc, data)

    def insert_chart(self, bookmark_name: str, chart_image_path: str,
                     width_inches: float = 5.0):
        """在书签位置插入图表

        查找指定书签, 在其所在段落后插入图片
        """
        if not self.doc or not os.path.exists(chart_image_path):
            return

        from docx.shared import Inches
        from docx.oxml.ns import qn

        # 查找包含该书签名的段落
        bookmarks = self.doc.element.findall(
            './/' + qn('w:bookmarkStart')
        )
        for bm_start in bookmarks:
            name_attr = bm_start.get(qn('w:name'), '')
            if name_attr == bookmark_name:
                parent = bm_start.getparent()
                if parent is not None:
                    # 在书签所在段落后插入新段落并添加图片
                    para = self.doc.add_paragraph()
                    para.alignment = 1  # 居中
                    run = para.add_run()
                    run.add_picture(chart_image_path, width=Inches(width_inches))
                break

    def insert_table(self, bookmark_name: str, headers: list, rows: list):
        """在书签位置插入表格"""
        if self.doc:
            self.bookmark_filler.insert_table_at_bookmark(
                self.doc, bookmark_name, headers, rows
            )

    def add_title(self, title: str):
        """添加标题"""
        if self.doc:
            self.doc.add_heading(title, level=0)

    def add_paragraph(self, text: str):
        """添加段落"""
        if self.doc:
            self.doc.add_paragraph(text)

    def add_image(self, image_path: str, width_inches: float = 5.0):
        """添加图片"""
        if self.doc and os.path.exists(image_path):
            self.doc.add_picture(image_path, width=Inches(width_inches))

    def save(self, output_path: str) -> str:
        """保存报告

        Args:
            output_path: 输出文件路径

        Returns:
            保存的文件路径
        """
        if self.doc:
            os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
            self.doc.save(output_path)
            return output_path
        return ""

    def generate(self, test_data: dict, output_path: str = "",
                  template_path: str = "") -> str:
        """生成完整报告

        Args:
            test_data: 测试数据字典
            output_path: 输出路径
            template_path: 模板路径

        Returns:
            生成的报告文件路径
        """
        # 创建文档
        self.create_from_template(template_path)

        # 填充数据
        if 'product_info' in test_data:
            self.fill_product_info(test_data['product_info'])

        if 'test_results' in test_data:
            self.fill_test_data(test_data['test_results'])

        if 'bookmarks' in test_data:
            self.fill_bookmarks(test_data['bookmarks'])

        # 保存
        if not output_path:
            timestamp = datetime.now().strftime("%y%m%d%H%M%S")
            output_path = f"data/reports/测试报告-{timestamp}.docx"

        return self.save(output_path)
