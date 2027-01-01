# -*- coding: utf-8 -*-
"""混合召回：融合 BM25 与向量结果。

融合方式采用 RRF（Reciprocal Rank Fusion，按排名融合）而不是 min-max 加权：
min-max 会把"本次召回的 top-1"恒定为 1.0，与"这个问题到底有没有证据"无关，
下游校准层再拿它当绝对分用，就会把真正相关的篇章压下去（文言短篇尤其明显）。
RRF 只用排名，无量纲，两路结果尺度不一致也不会互相淹没。

score = w_bm25 * 1/(K + rank_bm25) + w_vec * 1/(K + rank_vec)
"""

import config
from retrieval.bm25_search import BM25Search
from retrieval.vector_search import VectorSearch

RRF_K = 10   # 排名平滑常数，取值越小越强调头部


def _rrf(scored: list) -> dict:
    """返回 {chunk_id: RRF 得分}。"""
    out = {}
    for rank, s in enumerate(scored, start=1):
        out[s["chunk_id"]] = 1.0 / (RRF_K + rank)
    return out


class HybridRetriever:
    def __init__(self):
        self.bm25 = BM25Search()
        self.vector = VectorSearch()
        self._ready = False

    def build_index(self):
        """两路分别建索引。"""
        self.bm25.build_index()
        self.vector.build_index()
        self._ready = True

    def recall(self, query: str):
        """返回融合后的候选列表。"""
        if not self._ready:
            self.build_index()

        bm25_hits = self.bm25.recall(query)
        vec_hits = self.vector.recall(query)

        bm25_rrf = _rrf(bm25_hits)
        vec_rrf = _rrf(vec_hits)

        merged = {}
        for hit in bm25_hits + vec_hits:
            cid = hit["chunk_id"]
            if cid not in merged:
                merged[cid] = {
                    "chunk_id": cid,
                    "doc_id": hit.get("doc_id", ""),
                    "title": hit.get("title", ""),
                    "text": hit.get("text", ""),
                    "score": 0.0,
                }
            fused = (config.BM25_WEIGHT * bm25_rrf.get(cid, 0.0)
                     + config.VECTOR_WEIGHT * vec_rrf.get(cid, 0.0))
            merged[cid]["score"] = max(merged[cid]["score"], fused)

        results = sorted(merged.values(), key=lambda x: x["score"], reverse=True)
        return results[: config.HYBRID_TOP_K]
