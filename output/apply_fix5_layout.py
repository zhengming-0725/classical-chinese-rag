# -*- coding: utf-8 -*-
"""表格排版收尾：跨页保护、首列合并、字体（西文 Times New Roman + 中文宋体）、
表题与表格不分离；参考文献去掉自动编号（避免出现 "1. [1]" 双编号）。"""

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph


DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def style_runs(par, size=9, bold=False):
    for r in par.runs:
        r.font.size = Pt(size)
        r.font.name = "Times New Roman"
        r.font.bold = bold
        rpr = r._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = rpr.makeelement(qn("w:rFonts"), {})
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), "宋体")


def main():
    doc = docx.Document(DOCX)

    # ---------- 1. 表 1 表题缩短，避免折行 ----------
    for p in doc.paragraphs:
        if p.text.strip().startswith("表 1  六种方法"):
            set_text(p, "表 1  六种方法的整体指标（检索 16 题，误召率含 4 题低相关）")

    # ---------- 2. 表 2 首列合并 ----------
    t2 = doc.tables[1]
    if len(t2.rows) == 13:
        a = t2.cell(1, 0).merge(t2.cell(6, 0))
        b = t2.cell(7, 0).merge(t2.cell(12, 0))
        for cell, text in ((a, "单跳（10 题）"), (b, "多跳（6 题）")):
            for i, par in enumerate(cell.paragraphs):
                if i == 0:
                    for r in list(par.runs):
                        r._element.getparent().remove(r._element)
                    par.add_run(text)
                    style_runs(par)
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ---------- 3. 所有表格：字体、行不拆分、整表尽量同页 ----------
    for tb in doc.tables:
        for row in tb.rows:
            trPr = row._tr.get_or_add_trPr()
            if trPr.find(qn("w:cantSplit")) is None:
                trPr.append(docx.oxml.OxmlElement("w:cantSplit"))
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    par.paragraph_format.first_line_indent = Pt(0)
                    par.paragraph_format.keep_with_next = True
                    is_head = row is tb.rows[0]
                    style_runs(par, bold=is_head)

    # ---------- 4. 表题与表格同页 ----------
    for p in doc.paragraphs:
        if p.text.strip().startswith("表 "):
            p.paragraph_format.keep_with_next = True

    # ---------- 5. 参考文献去掉自动编号 ----------
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("[") and "]" in t[:6]:
            pPr = p._p.get_or_add_pPr()
            numPr = pPr.find(qn("w:numPr"))
            if numPr is not None:
                pPr.remove(numPr)
            p.paragraph_format.first_line_indent = Pt(0)

    doc.save(DOCX)
    print("表格与参考文献排版已调整")


if __name__ == "__main__":
    main()
