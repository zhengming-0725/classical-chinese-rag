# -*- coding: utf-8 -*-
"""MCTS 路径搜索（纯 Python，标准库 random）。

在篇章—概念关联图上迭代执行 选择 -> 扩展 -> 模拟 -> 回传：
- 选择：沿 UCB 最大的邻居下钻，跳转偏好由边权（实义词项共现相似度）调节；
- 奖励：节点与 query 的相关度 × 边权；多跳的第二篇证据字面重合天然偏低，
  因此奖励按边权折算，避免只有第一篇被认可、多跳等于白做；
- 回传：更新访问次数与累计价值；
- 产出：把访问过且有价值的 chunk 合并进候选（补召回），最优路径写入 last_path，
  供页面展示"证据链"。
"""

import os
import random
from collections import defaultdict

import config
from reasoning.graph_builder import GraphBuilder
from reasoning.relevance import relevance

EXPAND_TOP_N = 5          # 最多补充几个候选，避免噪声灌满 top-K


class MCTSSearch:
    def __init__(self):
        self.g = GraphBuilder()
        self.last_path = []
        self._ready = False
        self._chunk_by_id = {}
        self.visit = defaultdict(int)
        self.value = defaultdict(float)
        self.query = ""

    def _ensure(self):
        if self._ready:
            return
        need_build = True
        if os.path.exists(config.GRAPH_FILE):
            self.g.load()
            # 旧版图谱没有加权关联边，视为不可用，重建
            need_build = not any(e.get("relation") == "related" and "weight" in e
                                 for e in self.g.graph.get("edges", []))
        if need_build:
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

    def _reward(self, nid: str, weight: float = 1.0) -> float:
        return relevance(self.query, self._text(nid)) * weight

    def _uct(self, nid: str, parent_visit: int) -> float:
        if self.visit[nid] == 0:
            return float("inf")
        exploit = self.value[nid] / self.visit[nid]
        explore = config.MCTS_EXPLORATION * (parent_visit ** 0.5) / self.visit[nid]
        return exploit + explore

    def _neighbors(self, nid: str, chunk_only: bool = True):
        """邻居列表 [(邻居, 边权)]；chunk_only 时只保留 chunk 节点。"""
        out = []
        for nb, _rel in self.g.adj.get(nid, []):
            if chunk_only and nb not in self._chunk_by_id:
                continue
            w = self.g.edge_weight.get((nid, nb), 0.6)  # 同篇/同主题边给中性权重
            out.append((nb, w))
        return out

    def _simulate(self, node: str):
        """从 node 随机下钻（不重访），返回 (平均奖励, 路径)。"""
        path = [node]
        cur = node
        rewards = [self._reward(cur)]
        for _ in range(config.MAX_HOPS):
            neighbors = [(nb, w) for nb, w in self._neighbors(cur) if nb not in path]
            if not neighbors:
                break
            cur, w = random.choice(neighbors)
            path.append(cur)
            rewards.append(self._reward(cur, w))
        return sum(rewards) / len(rewards), path

    def expand(self, query: str, candidates: list):
        """MCTS 补召回，返回补充后的候选列表。"""
        self._ensure()
        self.query = query
        random.seed(config.RANDOM_SEED)
        self.visit = defaultdict(int)
        self.value = defaultdict(float)

        start = [c["chunk_id"] for c in candidates if c["chunk_id"] in self._chunk_by_id]
        if not start:
            self.last_path = []
            return candidates

        best_path = []
        best_reward = 0.0

        for _ in range(config.MCTS_ITERATIONS):
            for s in start:
                node = s
                path = [node]
                depth = 0
                while depth < config.MAX_HOPS:
                    neighbors = [(nb, w) for nb, w in self._neighbors(node) if nb not in path]
                    if not neighbors:
                        break
                    node = max(neighbors, key=lambda nb: self._uct(nb[0], self.visit[node]))[0]
                    path.append(node)
                    depth += 1
                reward, sim_path = self._simulate(node)
                for nid in path:
                    self.visit[nid] += 1
                    self.value[nid] += self._reward(nid)
                if reward > best_reward:
                    best_reward = reward
                    best_path = sim_path

        self.last_path = best_path

        existing = {c["chunk_id"] for c in candidates}
        pool = []
        for nid, cnt in self.visit.items():
            if cnt == 0 or nid in existing or nid not in self._chunk_by_id:
                continue
            avg = self.value[nid] / cnt
            if avg <= 0:
                continue
            # 用纯相关度作补充候选得分：校准层会再与召回得分融合
            pool.append((avg, nid))

        pool.sort(reverse=True)
        for avg, nid in pool[:EXPAND_TOP_N]:
            c = self._chunk_by_id[nid]
            candidates.append({
                "chunk_id": nid,
                "doc_id": c.get("doc_id", ""),
                "title": c.get("title", ""),
                "text": c.get("text", ""),
                "score": round(min(avg * 2, 1.0), 4),
                "source": "mcts",
            })
        return candidates
