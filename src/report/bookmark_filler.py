"""书签填充 - 对应原'生成对应书签列表.vi'"""
from docx import Document
from docx.shared import Pt
from typing import Optional


class BookmarkFiller:
    """Word文档书签数据填充"""

    def fill(self, doc: Document, bookmark_data: dict):
        """填充书签数据

        Args:
            doc: Word文档对象
            bookmark_data: {书签名: 填充内容}
        """
        for bookmark_name, content in bookmark_data.items():
            self._fill_bookmark(doc, bookmark_name, content)

    def _fill_bookmark(self, doc: Document, name: str, content):
        """填充单个书签"""
        # 查找书签
        bookmarks = doc.element.findall(
            './/' + '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}bookmarkStart'
        )

        for bookmark_start in bookmarks:
            bookmark_name = bookmark_start.get(
                '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}name'
            )
            if bookmark_name == name:
                # 获取书签所在段落
                parent = bookmark_start.getparent()
                if parent is not None:
                    # 清空并写入新内容
                    for child in list(parent):
                        if child.tag.endswith('}r'):  # run元素
                            parent.remove(child)

                    # 添加新内容
                    from docx.oxml.ns import qn
                    new_run = parent.makeelement(qn('w:r'), {})
                    text_elem = new_run.makeelement(qn('w:t'), {})
                    text_elem.text = str(content)
                    new_run.append(text_elem)
                    parent.append(new_run)
                break

    def fill_product_info(self, doc: Document, info: dict):
        """填充产品信息

        Args:
            info: {产品编号, 产品名称, 测试日期, 测试人员, ...}
        """
        bookmark_map = {
            '产品编号': info.get('product_id', ''),
            '产品名称': info.get('product_name', ''),
            '测试日期': info.get('test_date', ''),
            '测试人员': info.get('tester', ''),
            '产品型号': info.get('model', ''),
            '序列号': info.get('serial_number', ''),
        }
        self.fill(doc, bookmark_map)

    def fill_test_data(self, doc: Document, data: dict):
        """填充测试数据"""
        self.fill(doc, data)

    def insert_table_at_bookmark(self, doc: Document, bookmark_name: str,
                                  headers: list, rows: list):
        """在书签位置插入表格"""
        # 查找书签位置并插入表格
        for i, paragraph in enumerate(doc.paragraphs):
            if bookmark_name in paragraph.text:
                # 在段落后面插入表格
                table = doc.add_table(rows=1 + len(rows), cols=len(headers))
                table.style = 'Table Grid'

                # 设置表头
                for j, header in enumerate(headers):
                    table.rows[0].cells[j].text = header

                # 设置数据行
                for row_idx, row_data in enumerate(rows, 1):
                    for col_idx, cell_data in enumerate(row_data):
                        table.rows[row_idx].cells[col_idx].text = str(cell_data)
                break

    @staticmethod
    def get_bookmark_list(test_type: str) -> list:
        """获取书签对应表 - 对应原'生成对应书签列表.vi'

        根据测试类型生成需要填充的书签列表
        """
        common_bookmarks = [
            '产品编号', '产品名称', '产品型号', '序列号',
            '测试日期', '测试人员', '测试类型', '测试结论',
        ]

        test_specific = {
            '热循环': [
                '循环次数', '高温温度', '低温温度', '保持时间',
                '升温速率', '降温速率', '功率抖动',
            ],
            '热真空': [
                '真空度', '高温温度', '低温温度', '保持时间',
                '升温速率', '降温速率',
            ],
            '常温测试': [
                '测试时长', '功率均值', '功率稳定性',
            ],
        }

        return common_bookmarks + test_specific.get(test_type, [])
