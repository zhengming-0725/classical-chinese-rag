# -*- coding: utf-8 -*-
from docx import Document

OUT = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
doc = Document(OUT)
P = doc.paragraphs


def set_text(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)


def delete(p):
    p._element.getparent().remove(p._element)


# 1. 摘要：定位标题后三段，依次为 段1 / 段2 / 关键字
abs_idx = next(i for i, p in enumerate(P) if p.text.strip() == '摘 要')
seg1 = P[abs_idx + 1]
seg2 = P[abs_idx + 2]
seg3 = P[abs_idx + 3]
set_text(seg2,
    '在自建文言文选评测集上，设置单跳、多跳、低相关三类问题，对比纯 BM25、纯向量、混合召回及本文系统，并设置去路径搜索、去特征校准两组消融变体，'
    '采用 Recall@K、Precision@K、MRR、NDCG@K 与低相关误召率进行评估。实验表明，混合召回与路径搜索补充了多跳关联证据，特征校准有效降低了无关问题的误召率。'
    '系统提供 Flask 后台与问答前端页面，代码已按课程要求整理开源。')
set_text(seg3, '关键字：低资源语言；古代汉语；检索增强；BM25；路径搜索；蒙特卡洛树搜索；特征校准')

# 2. 背景目标：删除目标3之后残留的旧示例段（含 GMM）
t3 = next(p for p in doc.paragraphs if p.text.startswith('实现特征校准与无关问题拒答'))
nxt = t3._p.getnext()
from docx.text.paragraph import Paragraph
nxt_p = Paragraph(nxt, t3._parent)
if 'GMM' in nxt_p.text or 'SupCon' in nxt_p.text:
    delete(nxt_p)

# 3. 结论 6.3：删除不足3之后残留的旧示例段（含 GMM / Mixup）
c3 = next(p for p in doc.paragraphs if p.text.startswith('3. 评测规模偏小'))
nxt = c3._p.getnext()
nxt_p = Paragraph(nxt, c3._parent)
if 'GMM' in nxt_p.text or 'Mixup' in nxt_p.text:
    delete(nxt_p)

doc.save(OUT)
print('fixed')
