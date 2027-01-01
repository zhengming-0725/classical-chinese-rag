# -*- coding: utf-8 -*-
"""论文收尾修订：跨语体映射口径、拒答判定口径、对比实验表格、参考文献。

只做定点修改，不动用户已调好的排版：按段落文字锚点定位，新段落复制同位置段落
的 XML（保留 pPr / rPr），表格插在 4.3 末尾。
"""

import copy
import json
import shutil

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph

DOCX = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"
BACKUP = r"E:\Three\人工智能\期末论文\rag_low_resource\output\备份_视觉修订前.docx"
EVAL = r"E:\Three\人工智能\期末论文\rag_low_resource\output\auto_eval_result.json"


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


def clone_with_text(like_p, text, body, keep_runs=False):
    new_el = copy.deepcopy(like_p._p)
    p = Paragraph(new_el, like_p._parent)
    if keep_runs:
        set_text(p, text)
    else:
        for r in list(p.runs)[1:]:
            r._element.getparent().remove(r._element)
        if p.runs:
            p.runs[0].text = text
    return p


def insert_after(anchor_el, new_el):
    anchor_el.addnext(new_el)


def main():
    shutil.copyfile(DOCX, BACKUP)
    doc = docx.Document(DOCX)
    with open(EVAL, "r", encoding="utf-8") as f:
        res = json.load(f)

    # ---------- 1. 删除模板提示语 ----------
    p = find_para(doc, "注意：拟投期刊")
    p._p.getparent().remove(p._p)

    # ---------- 2. 摘要口径 ----------
    p18 = find_para(doc, "文言文（古代汉语，Classical Chinese）是中国传统典籍")
    set_text(p18, p18.text.replace("并通过特征校准对候选证据重排与阈值过滤",
                                   "并通过特征校准对候选证据重排与证据充分性判定"))

    p19 = find_para(doc, "在自建文言文选评测集上")
    t19 = p19.text.replace(
        "实验表明，",
        "针对白话提问与文言原文的词项错位，另人工整理小规模跨语体概念映射，仅在查询侧扩展文言对应词。实验表明，")
    set_text(p19, t19)

    # ---------- 3. 2.3 跨语体扩展条目 ----------
    p33 = find_para(doc, "分词：文言文本按汉字单字")
    new = clone_with_text(p33,
                          "跨语体查询扩展：白话提问中的概念词（如自省、抱负、担当、道义）在文言原文中往往不出现，"
                          "纯词项检索与字面判定都会落空。为此人工整理一份小规模概念映射表，查询命中映射词时"
                          "追加其文言对应词（省、志、任、义等）作为额外查询词元；语料侧索引保持不变，"
                          "避免现代词混入倒排表影响 IDF 权重。", doc)
    insert_after(p33._p, new._p)

    # ---------- 4. 特征校准段口径 ----------
    p36 = find_para(doc, "特征校准：融合词项相关度")
    set_text(p36,
             "特征校准：融合词项相关度与召回得分得到校准得分，按校准得分重排；另设证据充分性判定，"
             "若全部候选既没有实义双字词命中、加权相关度也低于下限（0.05），则判为语料未覆盖并交由生成环节拒答。"
             "此处不按分数下限删除候选，因为文言多跳题的第二篇证据字面重合天然偏低，删除会切断证据链，"
             "反而使召回低于不做校准的基线。判据也不能只看双字命中：经跨语体映射补入的文言词多为单字，"
             "双字命中恒为零，只按双字判定会把相关篇章误判为语料未覆盖，实测 6 道多跳题中有 3 道被误拒；"
             "改为“双字命中或相关度达下限”后，多跳题 6 道全部作答，4 道低相关题仍全部拒答。")

    # ---------- 5. 4.2 Precision 口径 ----------
    p52 = find_para(doc, "1. 检索指标")
    set_text(p52, p52.text + "3. Precision@K 的分母固定为 K=5，而系统每题实际只下发 1~2 条证据，"
                             "因此 P@5 普遍偏低（0.20~0.37），其绝对值不宜与其他工作横向比较，"
                             "仅用于反映下发证据中的噪声比例。")

    # ---------- 6. 4.3 结果分析补实测 ----------
    p54 = find_para(doc, "在自建文言文选评测集上，对比纯 BM25")
    set_text(p54, p54.text +
             "在作答行为上，修正证据充分性判据后，6 道多跳题全部作出回答，无一被判为语料未覆盖；"
             "4 道低相关题全部触发拒答，拒答准确率为 1.0，说明该判据既能拦住无关问题，"
             "也不会把跨语体表述的相关问题一并拒掉。")

    # ---------- 7. 三张结果表 ----------
    variants = ["bm25", "vector", "hybrid", "full", "no_calib", "no_path"]
    styles = [s.name for s in doc.styles]
    style_name = "Table Grid" if "Table Grid" in styles else None

    def build_table(rows_data):
        tb = doc.add_table(rows=0, cols=len(rows_data[0]))
        if style_name:
            tb.style = style_name
        tb.alignment = 1
        for r_i, row in enumerate(rows_data):
            cells = tb.add_row().cells
            for c_i, val in enumerate(row):
                cells[c_i].text = str(val)
                for par in cells[c_i].paragraphs:
                    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    par.paragraph_format.first_line_indent = Pt(0)
                    for r in par.runs:
                        r.font.size = Pt(9)
                        r.font.name = "宋体"
                        r.font.bold = (r_i == 0)
                        rpr = r._element.get_or_add_rPr()
                        rfonts = rpr.find(qn("w:rFonts"))
                        if rfonts is None:
                            rfonts = rpr.makeelement(qn("w:rFonts"), {})
                            rpr.append(rfonts)
                        rfonts.set(qn("w:eastAsia"), "宋体")
        return tb

    t1 = [["方法", "Recall@5", "Precision@5", "MRR", "NDCG@5", "低相关误召率"]]
    for v in variants:
        m = res["overall"][v]
        t1.append([v, f'{m["recall@k"]:.4f}', f'{m["precision@k"]:.4f}', f'{m["mrr"]:.4f}',
                   f'{m["ndcg@k"]:.4f}', f'{res["low_relevant"][v]["false_alarm_rate"]:.2f}'])

    t2 = [["题型", "方法", "Recall@5", "MRR", "NDCG@5"]]
    for grp, label in (("single_hop", "单跳10题"), ("multi_hop", "多跳6题")):
        for v in variants:
            m = res["by_type"][grp][v]
            t2.append([label, v, f'{m["recall@k"]:.4f}', f'{m["mrr"]:.4f}', f'{m["ndcg@k"]:.4f}'])

    t3 = [["方法", "误召率", "平均最高分"]]
    for v in variants:
        m = res["low_relevant"][v]
        t3.append([v, f'{m["false_alarm_rate"]:.2f}', f'{m["avg_top_score"]:.4f}'])

    tables = [
        ("表 1  六种方法在 20 题评测集上的整体指标（单跳 10 题 + 多跳 6 题）", t1),
        ("表 2  按题型分组的检索指标", t2),
        ("表 3  4 道低相关问题的拒答表现", t3),
    ]

    anchor_el = p54._p
    for cap, data in tables:
        tb = build_table(data)
        tb_el = tb._tbl
        tb_el.getparent().remove(tb_el)

        cap_p = clone_with_text(p54, cap, doc)
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.first_line_indent = Pt(0)
        for r in cap_p.runs:
            r.font.size = Pt(10.5)
            r.font.bold = False

        sep_p = clone_with_text(p54, "", doc)

        insert_after(anchor_el, cap_p._p)
        insert_after(cap_p._p, tb_el)
        insert_after(tb_el, sep_p._p)
        anchor_el = sep_p._p

    # ---------- 8. 参考文献 ----------
    refs = [
        "[1] LEWIS P, PEREZ E, PIKTUS A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks[C]"
        "//Advances in Neural Information Processing Systems 33 (NeurIPS 2020). 2020: 9459-9474.",
        "[2] ROBERTSON S, ZARAGOZA H. The probabilistic relevance framework: BM25 and beyond[J]. "
        "Foundations and Trends in Information Retrieval, 2009, 3(4): 333-389.",
        "[3] HART P E, NILSSON N J, RAPHAEL B. A formal basis for the heuristic determination of minimum cost paths[J]. "
        "IEEE Transactions on Systems Science and Cybernetics, 1968, 4(2): 100-107.",
        "[4] KOCSIS L, SZEPESVÁRI C. Bandit based Monte-Carlo planning[C]//Machine Learning: ECML 2006, "
        "Lecture Notes in Computer Science 4212. Berlin: Springer, 2006: 282-293.",
        "[5] 杨伯峻. 论语译注[M]. 北京: 中华书局, 1980.",
    ]
    p_ref = find_para(doc, "[1] 检索增强生成（RAG）与低资源语言检索相关综述文献")
    set_text(p_ref, refs[0])
    anchor_el = p_ref._p
    for r in refs[1:]:
        new_p = clone_with_text(p_ref, r, doc)
        insert_after(anchor_el, new_p._p)
        anchor_el = new_p._p

    doc.save(DOCX)
    print("已保存", DOCX)
    print("备份", BACKUP)


if __name__ == "__main__":
    main()
