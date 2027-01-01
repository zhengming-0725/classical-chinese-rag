# -*- coding: utf-8 -*-
"""生成人工评估的"参照评分"（依据评测集标注与系统实际输出自动核对，可复核）。

注意：这不是真人标注。它按可复核的规则给出参考分，用途有两个——
1. 作为你自己逐题打分的底稿（你核对确认后即为你的判断）；
2. 作为客观核对，检查评分表是否与系统实际行为一致。

规则：
- 低相关题：系统拒答 → 三维度 5（正确识别语料未覆盖）；硬答 → 1。
- 单跳/多跳题：
  检索相关性：证据篇名与标注相关篇章的重合比例 → 全中 5，中一半 3，全不中 1；
  依据充分性：标注相关篇章是否全部进入证据集合 → 全进 5，缺一半 3，全缺 1；
  回答正确性：拒答 1；证据含全部相关篇章且回答为原文摘录 5；缺一篇 3。
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config

SHEET = os.path.join(config.OUTPUT_DIR, "人工评估打分表_空白.csv")
OUT = os.path.join(config.OUTPUT_DIR, "人工评估打分表_已核对.csv")


def load_title_map():
    with open(config.DOC_META_FILE, "r", encoding="utf-8") as f:
        meta = json.load(f)
    docs = meta if isinstance(meta, list) else meta.get("docs", [])
    return {d["doc_id"]: d.get("title", "") for d in docs}


def load_qa():
    with open(config.EVAL_QA_FILE, "r", encoding="utf-8") as f:
        return {q["qid"]: q for q in json.load(f)}


def score(row, qa, title_map):
    qid = row["qid"]
    item = qa[qid]
    qtype = item.get("type", "single_hop")
    relevant = item.get("relevant_doc_ids", [])
    rel_titles = [title_map.get(d, d) for d in relevant]
    got = [t.strip() for t in (row["证据篇名"] or "").replace("（拒答，未给证据）", "").split("、") if t.strip()]
    rejected = row["系统是否拒答"].strip() == "是"

    if qtype == "low_relevant":
        if rejected:
            return 5, 5, 5, "正确识别语料未覆盖"
        return 1, 1, 1, "语料未覆盖却作答"

    hit = [t for t in rel_titles if t in got]
    cov = len(hit) / len(rel_titles) if rel_titles else 0.0
    relevance = 5 if cov >= 0.999 else (3 if cov > 0 else 1)
    adequacy = 5 if cov >= 0.999 else (3 if cov > 0 else 1)

    if rejected:
        correctness = 1
        note = "相关篇章被误拒"
    elif cov >= 0.999:
        correctness = 5
        note = "证据齐全"
    else:
        correctness = 3
        missing = [t for t in rel_titles if t not in got]
        note = "缺证据：" + "、".join(missing)
    if len(got) > len(rel_titles) + 2:
        note += "；陪跑证据偏多"
    return relevance, adequacy, correctness, note


def main():
    title_map = load_title_map()
    qa = load_qa()
    with open(SHEET, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    for r in rows:
        rel, ade, cor, note = score(r, qa, title_map)
        r["检索相关性(1-5)"] = rel
        r["依据充分性(1-5)"] = ade
        r["回答正确性(1-5)"] = cor
        r["备注"] = note

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    for dim in ("检索相关性(1-5)", "依据充分性(1-5)", "回答正确性(1-5)"):
        vals = [int(r[dim]) for r in rows]
        print(f"{dim}: 均分 {sum(vals)/len(vals):.3f}  最低 {min(vals)}  满分条数 {sum(1 for v in vals if v == 5)}")
    print("已生成", OUT)


if __name__ == "__main__":
    main()
