# -*- coding: utf-8 -*-
"""端到端冒烟测试：使用 data/ 下的文言示例语料跑通完整管线。"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import config
from retrieval.hybrid_recall import HybridRetriever
from reasoning.mcts import MCTSSearch
from rerank.calibrator import FeatureCalibrator
from generation.answer import AnswerGenerator
from eval.auto_metrics import run_auto_eval

retriever = HybridRetriever()
retriever.build_index()
path = MCTSSearch()
calibrator = FeatureCalibrator()
generator = AnswerGenerator()

queries = [
    "学而时习之 有朋自远方来 出自哪篇",
    "学而不思则罔 思而不学则殆",
    "鱼与熊掌不可得兼 舍生取义",
    "师者 传道受业解惑 出自哪篇",
]

for q in queries:
    hits = retriever.recall(q)
    hits = path.expand(q, hits)
    hits = calibrator.calibrate(q, hits)
    evidence = hits[: config.FINAL_TOP_K]
    ans = generator.generate(q, evidence)
    print("Q:", q)
    print("  证据:", [(e["chunk_id"], e["title"], e["score"]) for e in evidence])
    print("  回答:", ans["answer"].replace("\n", " | "))
    print("  路径:", path.last_path)
    print()

print("=== 自动评测 ===")
result = run_auto_eval()
print(json.dumps(result, ensure_ascii=False, indent=2))
