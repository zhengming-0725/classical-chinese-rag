# -*- coding: utf-8 -*-
import sys
from docx import Document

path = r"D:\2 期末课程论文模版.docx"
doc = Document(path)

print("=== 段落 ===")
for i, p in enumerate(doc.paragraphs):
    txt = p.text.strip()
    style = p.style.name if p.style else ""
    if txt or style.startswith("Heading"):
        # 取首个 run 字体信息
        fname = fsize = bold = ""
        if p.runs:
            r = p.runs[0]
            fname = r.font.name or ""
            fsize = r.font.size.pt if r.font.size else ""
            bold = r.font.bold
        print(f"[{i}] style={style!r} font={fname} size={fsize} bold={bold} | {txt[:80]}")

print("\n=== 表格 ===")
for ti, t in enumerate(doc.tables):
    print(f"table {ti}: {len(t.rows)} rows x {len(t.columns)} cols")
    for ri, row in enumerate(t.rows):
        cells = [c.text.strip() for c in row.cells]
        print("  ", ri, cells)

print("\n=== 节/页面 ===")
for s in doc.sections:
    print("page", s.page_width, s.page_height, "margins", s.left_margin, s.right_margin)
