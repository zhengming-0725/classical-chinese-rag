# -*- coding: utf-8 -*-
"""表 2 改为双行表头（单跳/多跳分组），彻底避免表头折行。"""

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


def set_cell(cell, text, size=9, bold=False):
    for extra in cell.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)
    par = cell.paragraphs[0]
    for r in list(par.runs):
        r._element.getparent().remove(r._element)
    par.add_run(text)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = par.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Pt(0)
    for r in par.runs:
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = "Times New Roman"
        rpr = r._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = rpr.makeelement(qn("w:rFonts"), {})
            rpr.append(rfonts)
        rfonts.set(qn("w:eastAsia"), "宋体")


def borders(tb, header_row_idx=1):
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

    for cell in tb.rows[header_row_idx].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        old_tc = tcPr.find(qn("w:tcBorders"))
        if old_tc is not None:
            tcPr.remove(old_tc)
        tcb = _el("w:tcBorders")
        tcb.append(_el("w:bottom", **{"w:val": "single", "w:sz": 8, "w:space": 0, "w:color": "000000"}))
        tcPr.append(tcb)


def main():
    doc = docx.Document(DOCX)
    with open(EVAL, "r", encoding="utf-8") as f:
        res = json.load(f)

    variants = ["bm25", "vector", "hybrid", "full", "no_calib", "no_path"]
    new = doc.add_table(rows=2 + len(variants), cols=7)
    new.alignment = 1

    # 表头两行
    h = new.cell(0, 0).merge(new.cell(1, 0))
    set_cell(h, "方法", bold=True)
    s = new.cell(0, 1).merge(new.cell(0, 3))
    set_cell(s, "单跳（10 题）", bold=True)
    m = new.cell(0, 4).merge(new.cell(0, 6))
    set_cell(m, "多跳（6 题）", bold=True)
    for c_i, txt in zip((1, 2, 3, 4, 5, 6), ["R@5", "MRR", "NDCG@5"] * 2):
        set_cell(new.cell(1, c_i), txt, bold=True)

    for r_i, v in enumerate(variants, start=2):
        sh = res["by_type"]["single_hop"][v]
        mh = res["by_type"]["multi_hop"][v]
        vals = [v, f'{sh["recall@k"]:.4f}', f'{sh["mrr"]:.4f}', f'{sh["ndcg@k"]:.4f}',
                f'{mh["recall@k"]:.4f}', f'{mh["mrr"]:.4f}', f'{mh["ndcg@k"]:.4f}']
        for c_i, val in enumerate(vals):
            set_cell(new.cell(r_i, c_i), val)

    rows = list(new.rows)
    for i, row in enumerate(rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(_el("w:cantSplit"))
        for cell in row.cells:
            for par in cell.paragraphs:
                par.paragraph_format.keep_with_next = (i < len(rows) - 1)

    new_el = new._tbl
    new_el.getparent().remove(new_el)
    borders(new, header_row_idx=1)

    old_el = doc.tables[1]._tbl
    old_el.addprevious(new_el)
    old_el.getparent().remove(old_el)

    doc.save(DOCX)
    print("表 2 已重建为双行表头，共", len(doc.tables), "张表")


if __name__ == "__main__":
    main()
