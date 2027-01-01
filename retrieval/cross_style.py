# -*- coding: utf-8 -*-
"""跨语体查询扩展：白话提问 -> 文言对应词（零第三方依赖）。

问题来源：用户用现代汉语提问，语料是文言原文。像"自省""抱负""担当"这类
现代双音节词在文言原文里并不出现，纯词项检索与"实义双字命中"判定都会落空，
导致明明相关的篇章也判成"语料未覆盖"。

做法：人工整理一份小规模概念映射表（data/cross_style_map.json），只在查询侧
做扩展——命中映射表的现代词，追加其文言对应词作为额外查询词元。语料侧索引
不变，避免把现代词混进倒排表影响 IDF。

映射表规模很小且只覆盖通用主题词，属于低资源条件下的规则兜底；后续若接入
文言预训练编码器，可整体替换本模块。
"""

import json
import os

import config
from retrieval.tokenizer import tokenize

MAP_FILE = os.path.join(config.DATA_DIR, "cross_style_map.json")

_map = None


def _load_map():
    global _map
    if _map is not None:
        return _map
    if not os.path.exists(MAP_FILE):
        _map = {}
        return _map
    with open(MAP_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    _map = {k: v for k, v in raw.items() if not k.startswith("_") and isinstance(v, list)}
    return _map


def expand_tokens(query: str):
    """返回该查询命中映射表后追加的文言词元列表（去重、保序）。"""
    mapping = _load_map()
    extra = []
    for modern, classical in mapping.items():
        if modern in query:
            for tok in classical:
                if tok not in extra:
                    extra.append(tok)
    return extra


def tokenize_query(query: str):
    """查询侧分词：基础分词 + 跨语体映射扩展词元。"""
    tokens = list(tokenize(query))
    for tok in expand_tokens(query):
        if tok not in tokens:
            tokens.append(tok)
    return tokens


def expand_tokens_report(query: str):
    """调试用：返回 {现代词: [文言词]}，便于页面或日志展示扩展依据。"""
    mapping = _load_map()
    return {k: v for k, v in mapping.items() if k in query}
