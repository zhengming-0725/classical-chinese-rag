# -*- coding: utf-8 -*-
"""生成人工评估打分表（不填分，供人工逐题打分）。

输出：output/人工评估打分表_空白.csv（utf-8-sig，可双击用 Excel 打开）
列：qid, type, 问题, 系统是否拒答, 证据篇名, 回答摘要, 检索相关性(1-5), 依据充分性(1-5), 回答正确性(1-5), 备注
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from generation.answer import AnswerGenerator
from reasoning.astar import AStarSearch
from rerank.calibrator import FeatureCalibrator
from retrieval.hybrid_recall import HybridRetriever


def main():
    retriever = HybridRetriever()
    retriever.build_index()
    path_search = AStarSearch()
    calibrator = FeatureCalibrator()
    generator = AnswerGenerator()

    with open(config.EVAL_QA_FILE, "r", encoding="utf-8") as f:
        qa_set = json.load(f)

    rows = []
    for item in qa_set:
        query = item["query"]
        recalled = retriever.recall(query)
        recalled = path_search.expand(query, recalled)
        ranked = calibrator.calibrate(query, recalled)

        if calibrator.rejected:
            evidence = []
        else:
            top = ranked[0]["score"]
            evidence = [e for e in ranked[: config.FINAL_TOP_K]
                        if e["score"] >= top * config.EVIDENCE_REL_CUT] or ranked[:1]

        answer = generator.generate(query, evidence)["answer"]
        titles = "、".join(e.get("title", "") for e in evidence) if evidence else "（拒答，未给证据）"

        rows.append({
            "qid": item["qid"],
            "type": item.get("type", ""),
            "问题": query,
            "系统是否拒答": "是" if calibrator.rejected else "否",
            "证据篇名": titles,
            "回答摘要": answer.replace("\n", " ")[:120],
            "检索相关性(1-5)": "",
            "依据充分性(1-5)": "",
            "回答正确性(1-5)": "",
            "备注": "",
        })

    out = os.path.join(config.OUTPUT_DIR, "人工评估打分表_空白.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("已生成", out, "共", len(rows), "题")


if __name__ == "__main__":
    main()
