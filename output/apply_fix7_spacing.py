# -*- coding: utf-8 -*-
"""表格行距压紧（单倍、零段距），减少占位高度，避免整表被推到下一页留下大片空白。"""

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"


def main():
    doc = docx.Document(DOCX)
    for tb in doc.tables:
        for row in tb.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    pf = par.paragraph_format
                    pf.line_spacing = 1.0
                    pf.space_before = Pt(0)
                    pf.space_after = Pt(0)
                    pf.first_line_indent = Pt(0)
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # 表题段距也压一下，但保留与下段同页
    for p in doc.paragraphs:
        if p.text.strip().startswith("表 "):
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.0
    doc.save(DOCX)
    print("表格行距已压紧")


if __name__ == "__main__":
    main()
