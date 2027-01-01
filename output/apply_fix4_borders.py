# -*- coding: utf-8 -*-
"""给三张结果表套学术三线表线型（模板里没有 Table Grid 样式，样式为空，需手写边框）。"""

import copy

import docx
from docx.oxml.ns import qn

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"


def _el(tag, **attrs):
    e = docx.oxml.OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


def apply_three_line(table):
    tbl = table._tbl
    pr = tbl.tblPr
    # 表级边框：只留上下横线，去掉竖线与内部横线
    old = pr.find(qn("w:tblBorders"))
    if old is not None:
        pr.remove(old)
    borders = _el("w:tblBorders")
    borders.append(_el("w:top", **{"w:val": "single", "w:sz": 12, "w:space": 0, "w:color": "000000"}))
    borders.append(_el("w:left", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    borders.append(_el("w:bottom", **{"w:val": "single", "w:sz": 12, "w:space": 0, "w:color": "000000"}))
    borders.append(_el("w:right", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    borders.append(_el("w:insideH", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    borders.append(_el("w:insideV", **{"w:val": "none", "w:sz": 0, "w:space": 0, "w:color": "auto"}))
    pr.append(borders)

    # 表头行下加一条 0.75pt 细线
    head = table.rows[0]
    for cell in head.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        old_tc = tcPr.find(qn("w:tcBorders"))
        if old_tc is not None:
            tcPr.remove(old_tc)
        tcb = _el("w:tcBorders")
        tcb.append(_el("w:bottom", **{"w:val": "single", "w:sz": 8, "w:space": 0, "w:color": "000000"}))
        tcPr.append(tcb)


def main():
    doc = docx.Document(DOCX)
    for t in doc.tables:
        apply_three_line(t)
    doc.save(DOCX)
    print("已为", len(doc.tables), "张表设置三线表边框")


if __name__ == "__main__":
    main()
