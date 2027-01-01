# -*- coding: utf-8 -*-
"""收尾微调：表 1 表题口径、4.2 补充说明措辞、删掉表格后多余空段（用户要求正文无空行）。"""

import docx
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


def main():
    doc = docx.Document(DOCX)
    body = doc.element.body
    children = list(body.iterchildren())

    # 1. 表 1 表题口径修正
    for p in doc.paragraphs:
        if p.text.strip().startswith("表 1  六种方法"):
            set_text(p, "表 1  六种方法的整体指标（检索指标为单跳 10 题与多跳 6 题，"
                        "误召率另含 4 题低相关）")
            break

    # 2. 4.2 段末补充说明措辞
    for p in doc.paragraphs:
        if p.text.strip().startswith("1. 检索指标"):
            set_text(p, p.text.replace("。3. Precision@K 的分母固定为 K=5",
                                       "。另需说明：Precision@K 的分母固定为 K=5"))
            break

    # 3. 删除紧跟在表格后的空段落，改为给后续段落加 6pt 段前距
    removed = 0
    for idx, ch in enumerate(children):
        if ch.tag != qn("w:p"):
            continue
        txt = "".join(t.text or "" for t in ch.iter(qn("w:t"))).strip()
        if txt:
            continue
        prev = ch.getprevious()
        if prev is not None and prev.tag == qn("w:tbl"):
            nxt = ch.getnext()
            body.remove(ch)
            removed += 1
            if nxt is not None and nxt.tag == qn("w:p"):
                nxt_p = Paragraph(nxt, body)
                nxt_p.paragraph_format.space_before = Pt(6)

    doc.save(DOCX)
    print("已修正表题与措辞，删除表后空段", removed, "个")


if __name__ == "__main__":
    main()
