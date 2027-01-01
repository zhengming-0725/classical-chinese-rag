# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt

path = r"D:\2 期末课程论文模版.docx"
doc = Document(path)

for i, p in enumerate(doc.paragraphs):
    txt = p.text
    style = p.style.name if p.style else ""
    align = p.alignment
    pf = p.paragraph_format
    info = f"[{i}] style={style!r} align={align} line={pf.line_spacing} first={pf.first_line_indent}"
    if p.runs:
        r = p.runs[0]
        info += f" | run font={r.font.name} size={r.font.size.pt if r.font.size else ''} bold={r.font.bold} east={r._element.rPr.rFonts.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia') if r._element.rPr is not None and r._element.rPr.rFonts is not None else ''}"
    print(info)
    print("    TXT:", repr(txt))
