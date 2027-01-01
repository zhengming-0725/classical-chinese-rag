# -*- coding: utf-8 -*-
"""人工评估统计（纯 Python）。

标注表 human_eval.json（放 data/ 或 output/）：
    [
        {
            "qid": str, "annotator": str,
            "relevance": int 1~5,      # 检索相关性
            "adequacy": int 1~5,       # 依据充分性
            "correctness": int 1~5     # 回答正确性
        }
    ]

统计：各维度均分、双人标注一致率（完全一致比例），结果落盘 output/human_eval_result.json。
"""

import json
import os
from collections import defaultdict

import config

DIMENSIONS = ["relevance", "adequacy", "correctness"]


def run_human_eval():
    src = os.path.join(config.DATA_DIR, "human_eval.json")
    if not os.path.exists(src):
        result = {"note": "未找到 human_eval.json，暂无人工评估结果。"}
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        with open(os.path.join(config.OUTPUT_DIR, "human_eval_result.json"), "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        return result

    with open(src, "r", encoding="utf-8") as f:
        records = json.load(f)

    dim_sum = {d: 0.0 for d in DIMENSIONS}
    by_q = defaultdict(dict)
    for rec in records:
        for d in DIMENSIONS:
            dim_sum[d] += rec.get(d, 0)
        by_q[rec["qid"]][rec.get("annotator", "a1")] = rec

    n = len(records) or 1
    means = {d: round(dim_sum[d] / n, 4) for d in DIMENSIONS}

    # 双人一致率：同一 qid 有两位标注人时，三维度打分完全一致的比例
    agree, paired = 0, 0
    for qid, anns in by_q.items():
        if len(anns) >= 2:
            paired += 1
            a, b = list(anns.values())[0], list(anns.values())[1]
            if all(a.get(d) == b.get(d) for d in DIMENSIONS):
                agree += 1
    agreement = round(agree / paired, 4) if paired else 0.0

    result = {"means": means, "paired_count": paired, "agreement": agreement}
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(config.OUTPUT_DIR, "human_eval_result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result
