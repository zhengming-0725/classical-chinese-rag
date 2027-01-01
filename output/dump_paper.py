# -*- coding: utf-8 -*-
from docx import Document
d = Document(r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx")
for i, p in enumerate(d.paragraphs):
    print(f"[{i}] ({p.style.name}) {p.text[:70]!r}")
