# -*- coding: utf-8 -*-
"""A* 路径搜索（纯 Python + heapq 标准库）。

在关联图上从召回候选出发，沿邻接表做最多 MAX_HOPS 跳扩展，
启发函数 h = 节点文本与 query 的相关度；代价 g = 跳数。
扩展到的新 chunk 合并进候选列表，最佳路径写入 self.last_path。
"""

import heapq
import os

import config
from reasoning.graph_builder import GraphBuilder
from reasoning.relevance import relevance


class AStarSearch:
    def __init__(self):
        self.g = GraphBuilder()
        self.last_path = []
        self._ready = False
        self._chunk_by_id = {}

    def _ensure(self):
        if self._ready:
            return
        if os.path.exists(config.GRAPH_FILE):
            self.g.load()
        else:
            self.g.build()
            self.g.save()
        self._chunk_by_id = {c["chunk_id"]: c for c in self.g.chunks}
        self._ready = True

    def _text(self, nid: str) -> str:
        if nid in self._chunk_by_id:
            return self._chunk_by_id[nid].get("text", "")
        for n in self.g.graph["nodes"]:
            if n["id"] == nid:
                return n.get("text", "")
        return ""

    def expand(self, query: str, candidates: list):
        """基于候选文档沿图谱扩展，返回补充后的候选列表。"""
        self._ensure()
        start = [c["chunk_id"] for c in candidates]

        counter = 0
        open_heap = [(0.0, counter, nid, 0, [nid]) for nid in start]
        closed = set(start)
        expanded = {}
        best_path = []

        while open_heap:
            f, _, node, g, path = heapq.heappop(open_heap)
            if g >= config.MAX_HOPS:
                continue
            for nb, _ in self.g.adj.get(node, []):
                if nb in closed:
                    continue
                h = relevance(query, self._text(nb))
                if nb in self._chunk_by_id:
                    expanded[nb] = max(expanded.get(nb, 0.0), h)
                    if h > 0:
                        best_path = path + [nb]
                newg = g + 1
                heapq.heappush(open_heap, (newg + (1 - h), counter, nb, newg, path + [nb]))
                counter += 1
                closed.add(nb)

        self.last_path = best_path

        existing = {c["chunk_id"] for c in candidates}
        for nid, score in sorted(expanded.items(), key=lambda x: x[1], reverse=True):
            if nid in existing or score <= 0:
                continue
            c = self._chunk_by_id[nid]
            candidates.append({
                "chunk_id": nid,
                "doc_id": c.get("doc_id", ""),
                "title": c.get("title", ""),
                "text": c.get("text", ""),
                "score": round(score, 4),
                "source": "astar",
            })
        return candidates
