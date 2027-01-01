# -*- coding: utf-8 -*-
"""回答生成（模板兜底，零第三方依赖）。

原则：只依据给定证据组织归纳，证据不足时明确说明，不做无依据发挥。
后续可在 _generate_with_model 中替换为本地模型或 API，上层逻辑不变。

返回：
    {"answer": str, "evidence_ids": [str, ...]}
"""

import re

import config


class AnswerGenerator:
    def __init__(self):
        self.model = config.GEN_MODEL

    def _excerpt(self, text: str, limit: int = 80) -> str:
        text = (text or "").strip()
        return text[:limit] + ("…" if len(text) > limit else "")

    def _fmt_title(self, title: str) -> str:
        """篇名规范成《书名·篇名》形式（如 论语·学而 -> 《论语·学而》）。"""
        title = (title or "").strip()
        if not title:
            return "未题名篇章"
        if title.startswith("《"):
            return title
        return "《" + re.sub(r"[《》]", "", title) + "》"

    def generate(self, query: str, evidence: list):
        """依据证据生成回答。"""
        if not evidence:
            return {
                "answer": "现有语料中未检索到足以支撑该问题的证据，"
                          "不作推断作答（证据不足）。",
                "evidence_ids": [],
            }

        evidence_ids = [e["chunk_id"] for e in evidence]
        lines = ["根据检索到的相关资料："]
        for i, e in enumerate(evidence, 1):
            lines.append(f"{i}. {self._fmt_title(e.get('title', ''))}："
                         f"{self._excerpt(e.get('text', ''))}")
        lines.append("以上为与问题相关的资料摘要，具体结论以原文为准。")

        return {
            "answer": "\n".join(lines),
            "evidence_ids": evidence_ids,
        }
