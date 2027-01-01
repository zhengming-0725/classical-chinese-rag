# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt

d = Document(r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx")
for i, p in enumerate(d.paragraphs):
    pf = p.paragraph_format
    r = p.runs[0] if p.runs else None
    sz = r.font.size.pt if (r and r.font.size) else "-"
    bold = r.font.bold if r else "-"
    fn = r.font.name if r else "-"
    empty = "EMPTY" if not p.text.strip() else ""
    print(f"[{i}] {p.style.name:12s} align={p.alignment} ls={pf.line_spacing} sz={sz} b={bold} fn={fn} {empty} | {p.text[:50]!r}")
