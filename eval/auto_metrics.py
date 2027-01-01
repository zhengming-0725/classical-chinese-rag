# -*- coding: utf-8 -*-
"""离线自动指标评测（纯 Python）。

评测集 eval_qa.json：
    {"qid", "query", "relevant_doc_ids", "answer", "type"}

对比变体：
- bm25：纯 BM25
- vector：纯向量
- hybrid：混合召回
- full：混合 + 路径搜索 + 特征校准（本文系统）
- no_path：混合 + 校准（消融：去路径搜索）
- no_calib：混合 + 路径搜索（消融：去特征校准）

指标定义（口径在论文里需说明）：
- 常规（single_hop / multi_hop）：Recall@K、Precision@K、MRR、NDCG@K；
- 多跳题目按"系统给出的证据集合"计命中：检索结果 top-K 与证据链路径上的
  篇章都算系统输出（页面同时展示证据与证据链），因为路径搜索的产物本身就是
  交给用户的证据，而不是中间态；
- 低相关（low_relevant）：误召率 = 系统最终作答的比例（judged rejected 视为
  "正确拒答"，不构成误召）、平均最高得分。
结果落盘 output/auto_eval_result.json。
"""

import json
import math
import os

import config
from reasoning.astar import AStarSearch
from reasoning.mcts import MCTSSearch
from rerank.calibrator import FeatureCalibrator
from retrieval.hybrid_recall import HybridRetriever

VARIANTS = ["bm25", "vector", "hybrid", "full", "no_path", "no_calib"]
REGULAR_TYPES = ("single_hop", "multi_hop")
LOW_RELEVANT = "low_relevant"


def recall_at_k(hits: list, relevant: set, k: int) -> float:
    if not relevant:
        return 0.0
    return len(set(hits[:k]) & relevant) / len(relevant)


def precision_at_k(hits: list, relevant: set, k: int) -> float:
    if k == 0:
        return 0.0
    return len(set(hits[:k]) & relevant) / k


def mrr(hits: list, relevant: set) -> float:
    for rank, doc in enumerate(hits, start=1):
        if doc in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(hits: list, relevant: set, k: int) -> float:
    dcg = 0.0
    for i, doc in enumerate(hits[:k], start=1):
        rel = 1.0 if doc in relevant else 0.0
        dcg += rel / math.log2(i + 1)
    idcg = sum(1.0 / math.log2(r + 2) for r in range(min(len(relevant), k)))
    return dcg / idcg if idcg > 0 else 0.0


def _load_qa():
    with open(config.EVAL_QA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _empty_regular():
    return {"recall@k": 0.0, "precision@k": 0.0, "mrr": 0.0, "ndcg@k": 0.0, "n": 0}


def run_auto_eval():
    retriever = HybridRetriever()
    retriever.build_index()
    path = AStarSearch() if config.PATH_SEARCH_ALGO == "astar" else MCTSSearch()
    calibrator = FeatureCalibrator()

    qa_set = _load_qa()
    k = config.EVAL_TOP_K

    def retrieve(query: str, variant: str):
        """返回 {"hits": [...], "path_docs": [...], "rejected": bool}。"""
        if variant in ("bm25", "vector"):
            hits = retriever.bm25.recall(query) if variant == "bm25" else retriever.vector.recall(query)
            return {"hits": hits, "path_docs": [], "rejected": not hits}

        hits = retriever.recall(query)
        path_docs = []
        if variant in ("full", "no_calib"):
            hits = path.expand(query, hits)
            chunk_idx = {c["chunk_id"]: c.get("doc_id", "") for c in path.g.chunks}
            path_docs = [chunk_idx[i] for i in getattr(path, "last_path", []) if i in chunk_idx]
        rejected = False
        if variant in ("full", "no_path"):
            hits = calibrator.calibrate(query, hits)
            rejected = calibrator.rejected
        else:
            rejected = not hits
        return {"hits": hits, "path_docs": path_docs, "rejected": rejected}

    by_type = {t: {v: _empty_regular() for v in VARIANTS} for t in REGULAR_TYPES}
    low = {v: {"false_alarm": 0, "top_score_sum": 0.0, "n": 0} for v in VARIANTS}

    for item in qa_set:
        qtype = item.get("type", "single_hop")
        relevant = set(item.get("relevant_doc_ids", []))

        for v in VARIANTS:
            out = retrieve(item["query"], v)
            hits = out["hits"]
            doc_ids = [h["doc_id"] for h in hits]
            if out["path_docs"]:
                doc_ids = doc_ids + [d for d in out["path_docs"] if d not in doc_ids]

            if qtype == LOW_RELEVANT:
                low[v]["n"] += 1
                if hits and not out["rejected"]:
                    low[v]["false_alarm"] += 1
                low[v]["top_score_sum"] += hits[0].get("score", 0.0) if hits else 0.0
                continue

            bucket = by_type[qtype][v]
            bucket["recall@k"] += recall_at_k(doc_ids, relevant, k)
            bucket["precision@k"] += precision_at_k(doc_ids, relevant, k)
            bucket["mrr"] += mrr(doc_ids, relevant)
            bucket["ndcg@k"] += ndcg_at_k(doc_ids, relevant, k)
            bucket["n"] += 1

    overall = {v: _empty_regular() for v in VARIANTS}
    for t in REGULAR_TYPES:
        for v in VARIANTS:
            b = by_type[t][v]
            n = b["n"]
            if n > 0:
                for metric in ("recall@k", "precision@k", "mrr", "ndcg@k"):
                    overall[v][metric] += b[metric]
                overall[v]["n"] += n
                for metric in ("recall@k", "precision@k", "mrr", "ndcg@k"):
                    by_type[t][v][metric] = round(b[metric] / n, 4)

    for v in VARIANTS:
        n = overall[v]["n"]
        if n > 0:
            for metric in ("recall@k", "precision@k", "mrr", "ndcg@k"):
                overall[v][metric] = round(overall[v][metric] / n, 4)

    low_relevant = {}
    for v in VARIANTS:
        n = low[v]["n"]
        low_relevant[v] = {
            "false_alarm_rate": round(low[v]["false_alarm"] / n, 4) if n else 0.0,
            "avg_top_score": round(low[v]["top_score_sum"] / n, 4) if n else 0.0,
            "n": n,
        }

    result = {"overall": overall, "by_type": by_type, "low_relevant": low_relevant}

    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    out_file = os.path.join(config.OUTPUT_DIR, "auto_eval_result.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result
