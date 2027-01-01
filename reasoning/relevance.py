# -*- coding: utf-8 -*-
"""相关度工具：节点文本与 query 的词项重叠得分（A*/MCTS/校准共用）。

文言文本用单字 + bigram 表示，两者信息量不同：
- bigram 多为实义双音节词（如"从师""水稻"），命中基本代表语义相关；
- 单字常因虚词邻近而偶然命中，噪声大。

因此按词元长度加权（bigram 权重 2.0，单字 1.0），并返回 bigram 命中数，
供上层做"证据充分性"判定——只有单字偶然命中、零个实义 bigram 命中时，
不应视为有效证据。这样把"该不该作答"从相对分数判断改成绝对命中判断。
"""

from retrieval.cross_style import tokenize_query
from retrieval.tokenizer import tokenize

W_BIGRAM = 4.0
W_UNIGRAM = 1.0
TITLE_BONUS = 1.5   # 标题命中额外加权（篇章标题即主题，信号更强）


def _weight(tok: str) -> float:
    return W_BIGRAM if len(tok) >= 2 else W_UNIGRAM


def relevance_detail(query: str, text: str, title: str = ""):
    """返回 (加权覆盖率, bigram 命中数, query 中 bigram 总数)。"""
    q_tokens = list(set(tokenize_query(query)))
    if not q_tokens:
        return 0.0, 0, 0

    t_tokens = set(tokenize(text))
    title_tokens = set(tokenize(title)) if title else set()

    total = sum(_weight(t) for t in q_tokens)
    got = 0.0
    bigram_hits = 0
    for tok in q_tokens:
        w = _weight(tok)
        if tok in t_tokens:
            got += w
        elif tok in title_tokens:
            got += w * TITLE_BONUS
            if len(tok) >= 2:
                bigram_hits += 1
        else:
            continue
        if len(tok) >= 2 and (tok in t_tokens):
            bigram_hits += 1

    q_bigrams = [t for t in q_tokens if len(t) >= 2]
    return min(got / total, 1.0), bigram_hits, len(q_bigrams)


def relevance(query: str, text: str) -> float:
    """query 词项在 text 中的加权覆盖率（0~1），A*/MCTS 奖励用。"""
    return relevance_detail(query, text)[0]
