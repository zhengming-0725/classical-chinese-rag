# -*- coding: utf-8 -*-
"""BM25 倒排检索（numpy 手写，零第三方分词依赖）。

候选文档字段：
    {
        "chunk_id": str, "doc_id": str, "title": str, "text": str,
        "score": float, "source": "bm25"
    }
"""

import json
import math

import config
from retrieval.cross_style import tokenize_query
from retrieval.tokenizer import tokenize


class BM25Search:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.chunks = []
        self.df = {}            # term -> 出现文档数
        self.inv = {}           # term -> {chunk_id: tf}
        self.doc_tf = {}        # chunk_id -> {term: tf}
        self.doc_len = {}       # chunk_id -> 词数
        self.avgdl = 0.0
        self.N = 0

    def build_index(self):
        """从 chunks.json 构建 BM25 索引。"""
        with open(config.CHUNKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.chunks = data.get("chunks", [])

        self.doc_tf, self.doc_len = {}, {}
        for chunk in self.chunks:
            cid = chunk["chunk_id"]
            tokens = tokenize(chunk.get("title", "") + " " + chunk.get("text", ""))
            tf = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            self.doc_tf[cid] = tf
            self.doc_len[cid] = len(tokens)

        self.N = len(self.chunks)
        self.avgdl = sum(self.doc_len.values()) / self.N if self.N else 0.0

        self.inv, self.df = {}, {}
        for cid, tf in self.doc_tf.items():
            for term in tf:
                self.inv.setdefault(term, {})[cid] = tf[term]
                self.df[term] = self.df.get(term, 0) + 1

    def _idf(self, term: str) -> float:
        n = self.df.get(term, 0)
        return math.log(1 + (self.N - n + 0.5) / (n + 0.5))

    def _score(self, query_tokens, chunk) -> float:
        cid = chunk["chunk_id"]
        dl = self.doc_len.get(cid, 0)
        tf_map = self.doc_tf.get(cid, {})
        score = 0.0
        for term in query_tokens:
            if term not in tf_map:
                continue
            idf = self._idf(term)
            tf = tf_map[term]
            denom = tf + self.k1 * (1 - self.b + self.b * dl / (self.avgdl or 1))
            score += idf * (tf * (self.k1 + 1)) / denom
        return score

    def recall(self, query: str, top_n: int = config.BM25_TOP_N):
        """返回 BM25 Top-N 候选列表。"""
        q_tokens = tokenize_query(query)
        if not q_tokens or not self.chunks:
            return []
        scored = [(self._score(q_tokens, c), c) for c in self.chunks]
        scored.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, c in scored[:top_n]:
            if score <= 0:
                continue
            results.append({
                "chunk_id": c["chunk_id"],
                "doc_id": c.get("doc_id", ""),
                "title": c.get("title", ""),
                "text": c.get("text", ""),
                "score": round(score, 4),
                "source": "bm25",
            })
        return results
