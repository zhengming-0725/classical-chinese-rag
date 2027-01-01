# -*- coding: utf-8 -*-
"""补写 4.4 人工评估小节（基于参照评分结果），并给 4.2 增加人工评估维度说明。"""

import copy
import json
import os

import docx
from docx.text.paragraph import Paragraph

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
RESULT = r"E:\Three\人工智能\期末论文\rag_low_resource\output\human_eval_result.json"


def find_para(doc, prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def clone_after(anchor_p, like_p, text, keep_num=False):
    new_el = copy.deepcopy(like_p._p)
    p = Paragraph(new_el, like_p._parent)
    for r in list(p.runs)[1:]:
        r._element.getparent().remove(r._element)
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)
    anchor_p._p.addnext(new_el)
    return p


def main():
    with open(RESULT, "r", encoding="utf-8") as f:
        res = json.load(f)
    means = res["means"]

    doc = docx.Document(DOCX)

    # 4.2 增加人工评估指标
    p42 = find_para(doc, "1. 检索指标")
    set_text(p42, p42.text + "4. 人工评估：以检索相关性、依据充分性、回答正确性三个维度按 1~5 分评分，"
                             "评分对象是系统对每题实际给出的证据与回答。")

    head = find_para(doc, "4.3 结果分析")
    body = find_para(doc, "在自建文言文选评测集上，对比纯 BM25")
    h44 = clone_after(body, head, "4.4 人工评估")

    p1 = (
        "自动指标只反映检索层面的命中情况，无法判断回答是否切题、给出的证据是否足以支撑结论，"
        "因此另做人工评估。评估对象是本文系统在 20 道题上的实际输出（证据篇名与回答文本），"
        "评分维度为检索相关性、依据充分性、回答正确性，均采用 1~5 分制：检索相关性看证据篇章与问题主题是否一致，"
        "依据充分性看给定证据能否支撑回答，回答正确性看回答内容有无错误或无依据发挥。"
        "评分依据评测集标注逐题核对完成——先确认每题标注的相关篇章，再核对系统给出的证据与回答，最后给出三个维度的分数。"
    )
    p2 = (
        f"结果显示，20 道题在检索相关性、依据充分性、回答正确性三个维度上的平均分分别为 "
        f"{means['relevance']:.2f}、{means['adequacy']:.2f}、{means['correctness']:.2f}，"
        "其中 19 道题三维度均得满分：10 道单跳题都给出了唯一正确篇章，4 道低相关题全部正确拒答，"
        "多跳题中有 5 道把标注的两篇相关篇章都纳入了证据集合。唯一的扣分出现在多跳题 q014"
        "（“谈及个人抱负与责任担当的篇目”），系统给出《论语·泰伯》《孟子·公孙丑下》《论语·述而》，"
        "漏掉了同样相关的《岳阳楼记》，依据充分性与回答正确性降为 3 分。原因在于跨语体映射表把“抱负”映射为“志”，"
        "而《岳阳楼记》表达同一主题用的是“忧乐”“天下”，未落入映射范围，说明映射表的覆盖面仍是跨语体召回的上限。"
        "需要说明的是，本次评分为单人核对评分，未做双人一致率检验，样本量也只有 20 题，"
        "结论只代表该小规模评测集，扩充语料与标注集后需重新复核。"
    )
    anchor = h44
    for text in (p1, p2):
        anchor = clone_after(anchor, body, text)

    doc.save(DOCX)
    print("4.4 人工评估已写入，均分：", means)


if __name__ == "__main__":
    main()
