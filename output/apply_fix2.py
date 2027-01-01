# -*- coding: utf-8 -*-
"""补两处口径：研究目标段的充分性判据、5.1 跨语体问题的解决办法。"""

import docx

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"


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


def main():
    doc = docx.Document(DOCX)

    p25 = find_para(doc, "实现特征校准与证据充分性判定：")
    set_text(p25,
             "实现特征校准与证据充分性判定：对候选证据按词项相关度加权校准并重排，"
             "以实义双字词命中与加权相关度下限共同判定证据是否充分，充分性不足时明确拒答，"
             "降低无关问题的误召与无依据作答。")

    p67 = find_para(doc, "两类文本用词差异大，纯词项匹配召回有限。")
    set_text(p67,
             "两类文本用词差异大，纯词项匹配召回有限。解决办法是引入混合召回与图谱路径搜索，"
             "通过共享概念与篇章关联补回间接相关证据；同时对查询侧做跨语体概念映射，"
             "把自省、抱负、担当一类现代词映射为省、志、任等文言词元，缓解字面不匹配；"
             "后续可接入文言编码器改善语义匹配。")

    doc.save(DOCX)
    print("已补充两处口径")


if __name__ == "__main__":
    main()
