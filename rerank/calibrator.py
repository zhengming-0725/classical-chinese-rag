# -*- coding: utf-8 -*-
"""特征校准 / 重排（纯 Python，可跑通）。

职责一：排序。相关度为主导（召回得分经 min-max 归一化后只有相对意义，
不能作绝对判据），路径搜索补入的证据给小额加成，体现"证据链"。

职责二：判"要不要作答"，但不负责删证据。
低资源文言下，多跳题的第二篇证据字面重合天然很低（0.03~0.06），一旦按分数
下限删除，证据链就断了，召回反而低于不做校准的基线。因此这里只打 rejected
标记，把"拒答"交给生成层执行：
- 全部候选都没有实义双字命中 → 判为语料未覆盖，rejected=True；
- 有实义命中 → 正常作答，即使部分证据分数很低也保留（由 FINAL_TOP_K 截断）。
"""

import config
from reasoning.relevance import relevance_detail


class FeatureCalibrator:
    def __init__(self):
        self.reranker = None   # 重排模型，可选预留
        self.rejected = False  # 本次是否判为证据不足

    def _features(self, query: str, candidate: dict):
        """返回 (加权相关度, 实义命中数, query 双字词总数)。"""
        return relevance_detail(
            query,
            candidate.get("text", ""),
            candidate.get("title", ""),
        )

    def calibrate(self, query: str, candidates: list):
        """返回校准、重排后的候选列表（不删证据）；证据不足时置 rejected。"""
        self.rejected = False

        scored = []
        for c in candidates:
            rel, bigram_hits, q_bigrams = self._features(query, c)
            recall_score = c.get("score", 0.0)
            cal_score = 0.8 * rel + 0.2 * recall_score
            if c.get("source") == "mcts":
                cal_score += config.PATH_BONUS
            c["score"] = round(cal_score, 4)
            c["relevance"] = round(rel, 4)
            c["bigram_hits"] = bigram_hits
            scored.append((cal_score, q_bigrams, c))

        if not scored:
            self.rejected = True
            return []

        scored.sort(key=lambda x: x[0], reverse=True)

        if config.SUFFICIENCY_GATE and any(q > 0 for _, q, _ in scored):
            if max(c["bigram_hits"] for _, _, c in scored) == 0:
                self.rejected = True

        return [c for _, _, c in scored]
