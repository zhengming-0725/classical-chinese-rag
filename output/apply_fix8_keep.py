# -*- coding: utf-8 -*-
"""解掉表格末行的“与下段同页”，让表 1 能在 4.3 正文下方就位；表 2 表头去掉空格防折行。"""

import docx
from docx.shared import Pt

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"


def main():
    doc = docx.Document(DOCX)

    for tb in doc.tables:
        rows = list(tb.rows)
        for i, row in enumerate(rows):
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.keep_with_next = (i < len(rows) - 1)

    # 表 2 表头紧凑化
    t2 = doc.tables[1]
    headers = ["方法", "单跳R@5", "单跳MRR", "单跳NDCG@5", "多跳R@5", "多跳MRR", "多跳NDCG@5"]
    for c_i, text in enumerate(headers):
        cell = t2.rows[0].cells[c_i]
        par = cell.paragraphs[0]
        for r in list(par.runs):
            r._element.getparent().remove(r._element)
        par.add_run(text)
        for r in par.runs:
            r.font.size = Pt(9)
            r.font.bold = True
            r.font.name = "Times New Roman"
            r._element.get_or_add_rPr()

    doc.save(DOCX)
    print("表格末行 keepNext 已解除，表 2 表头已紧凑")


if __name__ == "__main__":
    main()
