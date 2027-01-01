# -*- coding: utf-8 -*-
"""向量检索（纯 Python 词袋 TF-IDF 向量 + 余弦，零第三方依赖）。

预留真实 Embedding 接口：
- 后续若可安装 sentence-transformers / numpy，可在 _text_vec 内替换为 bge 模型编码，
  build_index / recall 的上层逻辑无需改动。

候选字段 source 记为 "vector"。
"""

import json
import math

import config
from retrieval.cross_style import tokenize_query
from retrieval.tokenizer import tokenize


class VectorSearch:
    def __init__(self):
        self.model = config.EMBEDDING_MODEL
        self.chunks = []
        self.doc_vecs = []       # list[dict]
        self.idf = {}

    def _term_df(self):
        df = {}
        for chunk in self.chunks:
            tokens = set(tokenize(chunk.get("title", "") + " " + chunk.get("text", "")))
            for t in tokens:
                df[t] = df.get(t, 0) + 1
        n = len(self.chunks) or 1
        self.idf = {t: math.log((1 + n) / (1 + d)) + 1.0 for t, d in df.items()}

    def _tokens_vec(self, tokens) -> dict:
        """按词元列表构造 TF-IDF 向量（语料侧与查询侧共用）。"""
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        # TF-IDF 加权
        return {t: c * self.idf.get(t, 1.0) for t, c in tf.items()}

    def _text_vec(self, text: str) -> dict:
        return self._tokens_vec(tokenize(text))

    @staticmethod
    def _cosine(a: dict, b: dict) -> float:
        if not a or not b:
            return 0.0
        dot = sum(w * b.get(t, 0.0) for t, w in a.items())
        na = math.sqrt(sum(w * w for w in a.values()))
        nb = math.sqrt(sum(w * w for w in b.values()))
        return dot / (na * nb) if na > 0 and nb > 0 else 0.0

    def build_index(self):
        """编码所有 chunk，保存向量列表。"""
        with open(config.CHUNKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.chunks = data.get("chunks", [])
        self._term_df()
        self.doc_vecs = [self._text_vec(c.get("title", "") + " " + c.get("text", ""))
                         for c in self.chunks]

    def recall(self, query: str, top_n: int = config.VECTOR_TOP_N):
        """返回向量 Top-N 候选列表（余弦相似度）。"""
        if not self.chunks:
            return []
        q_vec = self._tokens_vec(tokenize_query(query))
        sims = [(self._cosine(q_vec, v), i) for i, v in enumerate(self.doc_vecs)]
        sims.sort(key=lambda x: x[0], reverse=True)

        results = []
        for sim, i in sims[:top_n]:
            if sim <= 0:
                continue
            c = self.chunks[i]
            results.append({
                "chunk_id": c["chunk_id"],
                "doc_id": c.get("doc_id", ""),
                "title": c.get("title", ""),
                "text": c.get("text", ""),
                "score": round(float(sim), 4),
                "source": "vector",
            })
        return results
