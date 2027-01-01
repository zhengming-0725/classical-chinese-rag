# -*- coding: utf-8 -*-
from docx import Document

OUT = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
doc = Document(OUT)
P = doc.paragraphs

def set_text(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)

abs_idx = next(i for i, p in enumerate(P) if p.text.strip() == '摘 要')
set_text(P[abs_idx + 1],
    '文言文（古代汉语，Classical Chinese）是中国传统典籍的主要载体，在古籍整理与传统文化教学中存在检索与问答需求。'
    '从自然语言处理角度看，文言文属于典型低资源语言：机器可读的问答对与释义对齐语料稀缺，缺乏面向文言的预训练模型与专用分词器，'
    '词典、句法等语言资源远少于现代汉语。通用检索增强方法直接迁移到文言文本时，存在词项匹配弱、跨语体召回困难、噪声证据混入等问题。'
    '本项目面向低资源古代汉语，实现一套不依赖重型训练模型的检索增强推理系统：离线构建篇章—概念关联图谱，融合 BM25 与 TF-IDF 词袋向量做混合召回，'
    '集成 A* 与 MCTS 路径搜索进行多跳证据扩展，并通过特征校准对候选证据重排与阈值过滤。')

doc.save(OUT)
print('abstract fixed')
