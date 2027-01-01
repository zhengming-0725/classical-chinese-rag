# -*- coding: utf-8 -*-
"""把人工打分表转换成人工评估结果（无依赖，可重复运行）。

用法（在 rag_low_resource 目录下）：
    & "D:\Anaconda\python.exe" output\human_eval_from_sheet.py output\人工评估打分表_已核对.csv
双人标注（可选，用于算一致率）：
    & "D:\Anaconda\python.exe" output\human_eval_from_sheet.py output\人工评估打分表_你.csv output\人工评估打分表_同学.csv

要求：CSV 的三列分数（检索相关性 / 依据充分性 / 回答正确性）都已填 1~5 的整数。
输出：data/human_eval.json、output/human_eval_result.json，并在终端打印各维度均分与一致率。
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
from eval.human_eval import run_human_eval

COLS = {
    "relevance": "检索相关性(1-5)",
    "adequacy": "依据充分性(1-5)",
    "correctness": "回答正确性(1-5)",
}


def load_sheet(path, annotator):
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rec = {"qid": r["qid"].strip(), "annotator": annotator}
            for key, col in COLS.items():
                val = (r.get(col) or "").strip()
                if not val:
                    raise ValueError(f"{path} 的 {r['qid']} 缺少「{col}」分数")
                score = int(float(val))
                if not 1 <= score <= 5:
                    raise ValueError(f"{path} 的 {r['qid']} 「{col}」超出 1~5：{val}")
                rec[key] = score
            rows.append(rec)
    return rows


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    annotators = ["A", "B", "C"]
    records = []
    for i, path in enumerate(sys.argv[1:]):
        records.extend(load_sheet(path, annotators[i]))

    os.makedirs(config.DATA_DIR, exist_ok=True)
    with open(os.path.join(config.DATA_DIR, "human_eval.json"), "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    result = run_human_eval()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("标注记录", len(records), "条")
    if result.get("means"):
        m = result["means"]
        print(f"检索相关性 {m['relevance']} | 依据充分性 {m['adequacy']} | 回答正确性 {m['correctness']}")
        print("双人一致率", result["agreement"], "（配对题数", result["paired_count"], "）")


if __name__ == "__main__":
    main()
