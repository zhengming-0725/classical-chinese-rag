# -*- coding: utf-8 -*-
"""实体关联图谱构建（纯 Python，可跑通）。

节点：
- chunk 节点：type=chunk
- topic 节点：type=topic，来自篇名（书名·篇名）与 chunk 内高频实义双字词
边：
- topic --appears_in--> chunk
- chunk --same_doc--> 同一 doc_id 的其他 chunk
- chunk --related--> 与其他 chunk 共享实义词项（bigram 权重高于单字），边上记录相似度权重

关联边不依赖标题切分：文言篇名之间往往毫无字面重合（《师说》与《论语·述而》
都论"师"却不同名），因此以正文的实义词项共现来建边，路径搜索才有多跳可走。
"""

import json
import os
import re
from collections import defaultdict

import config
from retrieval.tokenizer import tokenize

SIM_THRESHOLD = 0.04      # 两 chunk 相似度下限，低于此不建边（文言短篇共用词少，阈值偏高会断链）
TOP_CONCEPTS = 8          # 每个 chunk 取多少个概念词作 topic 节点


def _w(tok: str) -> float:
    return 2.0 if len(tok) >= 2 else 1.0


def _tokens(text: str) -> dict:
    """返回 {词元: 出现次数}。"""
    out = defaultdict(int)
    for t in tokenize(text):
        out[t] += 1
    return out


class GraphBuilder:
    def __init__(self):
        self.graph = {"nodes": [], "edges": []}
        self.adj = defaultdict(list)        # node -> [(neighbor, relation)]
        self.edge_weight = {}               # (a, b) -> float
        self.chunks = []                    # chunk 全表，供路径搜索取文本

    def build(self):
        """抽取概念与关联边，构建图谱。"""
        with open(config.CHUNKS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        chunks = data.get("chunks", [])
        self.chunks = chunks

        nodes, edges = [], []
        edge_weight = {}
        topic_to_chunks = defaultdict(list)
        doc_to_chunks = defaultdict(list)

        # 每个 chunk 的实义词项权重表（含标题，标题信号更可信）
        tok_maps = {}
        for c in chunks:
            cid = c["chunk_id"]
            nodes.append({"id": cid, "type": "chunk", "text": c.get("title", "")})
            doc_to_chunks[c.get("doc_id", "")].append(cid)
            tok_maps[cid] = _tokens(c.get("title", "") + " " + c.get("text", ""))

            # 篇名按「书名·篇名」切开，两段都作 topic
            for t in re.split(r"[\s·/／、，,]+", c.get("title", "")):
                if t:
                    topic_to_chunks[t].append(cid)

            # chunk 内高频实义双字词作概念节点（低资源下用共现代替实体识别）
            bigrams = [(tok, cnt) for tok, cnt in tok_maps[cid].items() if len(tok) >= 2]
            bigrams.sort(key=lambda x: x[1], reverse=True)
            for tok, _ in bigrams[:TOP_CONCEPTS]:
                topic_to_chunks[tok].append(cid)

        for topic, cids in topic_to_chunks.items():
            tid = "topic:" + topic
            nodes.append({"id": tid, "type": "topic", "text": topic})
            for cid in cids:
                edges.append({"source": tid, "target": cid, "relation": "appears_in"})

        for cids in doc_to_chunks.values():
            for i in range(len(cids)):
                for j in range(i + 1, len(cids)):
                    edges.append({"source": cids[i], "target": cids[j], "relation": "same_doc"})
                    edges.append({"source": cids[j], "target": cids[i], "relation": "same_doc"})

        # chunk-chunk 关联边：实义词项共现相似度
        ids = [c["chunk_id"] for c in chunks]
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                ta, tb = tok_maps[a], tok_maps[b]
                smaller = ta if sum(ta.values()) <= sum(tb.values()) else tb
                other = tb if smaller is ta else ta
                total = sum(_w(t) * n for t, n in smaller.items())
                if total <= 0:
                    continue
                shared = sum(_w(t) for t in smaller if t in other)
                sim = shared / total
                if sim < SIM_THRESHOLD:
                    continue
                edges.append({"source": a, "target": b, "relation": "related",
                              "weight": round(sim, 4)})
                edges.append({"source": b, "target": a, "relation": "related",
                              "weight": round(sim, 4)})
                edge_weight[(a, b)] = sim
                edge_weight[(b, a)] = sim

        self.graph = {"nodes": nodes, "edges": edges}
        self.edge_weight = edge_weight
        self._build_adj()

    def _build_adj(self):
        self.adj = defaultdict(list)
        self.edge_weight = {}
        for e in self.graph["edges"]:
            self.adj[e["source"]].append((e["target"], e["relation"]))
            if "weight" in e:
                self.edge_weight[(e["source"], e["target"])] = e["weight"]

    def save(self):
        os.makedirs(os.path.dirname(config.GRAPH_FILE), exist_ok=True)
        with open(config.GRAPH_FILE, "w", encoding="utf-8") as f:
            json.dump(self.graph, f, ensure_ascii=False, indent=2)

    def load(self):
        with open(config.GRAPH_FILE, "r", encoding="utf-8") as f:
            self.graph = json.load(f)
        self._build_adj()
        with open(config.CHUNKS_FILE, "r", encoding="utf-8") as f:
            self.chunks = json.load(f).get("chunks", [])
