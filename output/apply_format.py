# -*- coding: utf-8 -*-
"""增量排版：统一正文字体/字号/行距/缩进，删除多余空段，保留封面版式。"""
import re
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

OUT = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
doc = Document(OUT)

H1_PREFIX = ("一、", "二、", "三、", "四、", "五、", "六、")
H2_RE = re.compile(r"^\d+\.\d+")
TITLE = "面向低资源古代汉语的检索增强推理系统"
INFO_KEYS = ("学    院", "专    业", "姓    名", "学    号", "指导教师",
             "Github网址", "拟投期刊", "提交日期")


def set_run_font(run, cn="宋体", en="Times New Roman", size=10.5, bold=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), cn)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)


def set_first_line_indent(p, chars=2):
    pPr = p._p.get_or_add_pPr()
    ind = pPr.get_or_add_ind()
    ind.set(qn("w:firstLineChars"), str(chars * 100))
    ind.set(qn("w:firstLine"), str(int(10.5 * chars * 20)))


def clear_indent(p):
    pPr = p._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is not None:
        pPr.remove(ind)


def is_empty(p):
    return p.text.strip().replace("\xa0", "").strip() == ""


paras = doc.paragraphs
note_idx = next(i for i, p in enumerate(paras) if p.text.startswith("注意："))

# 1. 删除空段：正文区全删；封面区仅保留段首与“《人工智能》”标题后一处
empty_idx = []
for i, p in enumerate(paras):
    if not is_empty(p):
        continue
    if i < note_idx:
        keep = (i == 0) or any(paras[j].text.startswith("《人工智能》")
                               for j in range(max(0, i - 1), i))
        if not keep:
            empty_idx.append(i)
    else:
        empty_idx.append(i)

for i in sorted(empty_idx, reverse=True):
    el = paras[i]._element
    el.getparent().remove(el)

# 2. 重新遍历排版
paras = doc.paragraphs
note_idx = next(i for i, p in enumerate(paras) if p.text.startswith("注意："))

for i, p in enumerate(paras):
    text = p.text.strip()
    if not text:
        continue
    in_cover = i < note_idx

    # 封面信息行：保留 15pt 加粗宋体
    if any(text.startswith(k) for k in INFO_KEYS):
        for r in p.runs:
            set_run_font(r, cn="宋体", en="Times New Roman", size=15, bold=True)
        continue

    # 《人工智能》大标题
    if text.startswith("《人工智能》"):
        for r in p.runs:
            set_run_font(r, cn="黑体", en="Times New Roman", size=24, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        continue

    # 论文题目：封面 22pt / 正文 18pt
    if text == TITLE:
        size = 22 if in_cover else 18
        for r in p.runs:
            set_run_font(r, cn="黑体", en="Times New Roman", size=size, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        continue

    if in_cover:
        continue

    # 作者行
    if text.startswith("【姓名】"):
        for r in p.runs:
            set_run_font(r, cn="宋体", en="Times New Roman", size=12, bold=False)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        continue

    # 摘要标题
    if text == "摘 要":
        for r in p.runs:
            set_run_font(r, cn="黑体", en="Times New Roman", size=10.5, bold=True)
        clear_indent(p)
        continue

    # 一级标题
    if text.startswith(H1_PREFIX) or text == "参 考 文 献":
        for r in p.runs:
            set_run_font(r, cn="黑体", en="Times New Roman", size=12, bold=True)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        clear_indent(p)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        continue

    # 二级标题
    if H2_RE.match(text):
        for r in p.runs:
            set_run_font(r, cn="宋体", en="Times New Roman", size=10.5, bold=True)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        clear_indent(p)
        continue

    # 正文
    for r in p.runs:
        set_run_font(r, cn="宋体", en="Times New Roman", size=10.5, bold=False)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    set_first_line_indent(p, 2)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

doc.save(OUT)
print("formatted, deleted empties:", len(empty_idx))
