# -*- coding: utf-8 -*-
"""表 2 改为转置布局（7 行 × 7 列，单页可容），并修参考文献缩进。"""

import json

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
EVAL = r"E:\Three\人工智能\期末论文\rag_low_resource\output\auto_eval_result.json"


def _el(tag, **attrs):
    e = docx.oxml.OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


def style_cell(par, size=9, bold=False):
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Pt(0)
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


def three_line(tb, keep_together=True):
    pr = tb._tbl.tblPr
    old = pr.find(qn("w:tblBorders"))
    if old is not None:
        pr.remove(old)
    b = _el("w:tblBorders")
    b.append(_el("w:top", **{"w:val": "single", "w:sz": 12, "w:space": 0, "w:color": "000000"}))
    b.append(_el("w:left", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    b.append(_el("w:bottom", **{"w:val": "single", "w:sz": 12, "w:space": 0, "w:color": "000000"}))
    b.append(_el("w:right", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    b.append(_el("w:insideH", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    b.append(_el("w:insideV", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    pr.append(b)

    for row in tb.rows[0].cells:
        tcPr = row._tc.get_or_add_tcPr()
        old_tc = tcPr.find(qn("w:tcBorders"))
        if old_tc is not None:
            tcPr.remove(old_tc)
        tcb = _el("w:tcBorders")
        tcb.append(_el("w:bottom", **{"w:val": "single", "w:sz": 8, "w:space": 0, "w:color": "000000"}))
        tcPr.append(tcb)

    rows = list(tb.rows)
    for i, row in enumerate(rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(_el("w:cantSplit"))
        for cell in row.cells:
            for par in cell.paragraphs:
                style_cell(par, bold=(i == 0))
                if keep_together and i < len(rows) - 1:
                    par.paragraph_format.keep_with_next = True
                elif not keep_together and i < len(rows) - 1:
                    par.paragraph_format.keep_with_next = True


def main():
    doc = docx.Document(DOCX)
    with open(EVAL, "r", encoding="utf-8") as f:
        res = json.load(f)

    variants = ["bm25", "vector", "hybrid", "full", "no_calib", "no_path"]
    data = [["方法", "单跳 R@5", "单跳 MRR", "单跳 NDCG@5", "多跳 R@5", "多跳 MRR", "多跳 NDCG@5"]]
    for v in variants:
        s = res["by_type"]["single_hop"][v]
        m = res["by_type"]["multi_hop"][v]
        data.append([v, f'{s["recall@k"]:.4f}', f'{s["mrr"]:.4f}', f'{s["ndcg@k"]:.4f}',
                     f'{m["recall@k"]:.4f}', f'{m["mrr"]:.4f}', f'{m["ndcg@k"]:.4f}'])

    old = doc.tables[1]._tbl
    new = doc.add_table(rows=0, cols=7)
    new.alignment = 1
    for r_i, row in enumerate(data):
        cells = new.add_row().cells
        for c_i, val in enumerate(row):
            cells[c_i].text = str(val)
            for par in cells[c_i].paragraphs:
                style_cell(par, bold=(r_i == 0))
    new_el = new._tbl
    new_el.getparent().remove(new_el)
    three_line(new, keep_together=True)
    old.addprevious(new_el)
    old.getparent().remove(old)

    # 参考文献缩进归零
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("[") and "]" in t[:6]:
            p.paragraph_format.left_indent = Pt(0)
            p.paragraph_format.first_line_indent = Pt(0)

    doc.save(DOCX)
    print("表 2 已改为转置布局，共", len(doc.tables), "张表")


if __name__ == "__main__":
    main()
