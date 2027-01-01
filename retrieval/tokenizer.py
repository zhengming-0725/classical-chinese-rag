# -*- coding: utf-8 -*-
"""文言文（古代汉语）轻量分词工具（零第三方依赖）。

低资源语言背景下，没有可用的文言分词器与预训练模型，这里采用：
- 汉字单字 + 相邻字 bigram 作为词元；
- 剔除文言文高频虚词（之乎者也之类），降低噪声；
- 英文/数字词原样保留（文言文本中极少出现）。

后续若可安装通用分词器，可在本函数内部替换，上层调用不变。
"""

import re

# 标点 / 无意义符号
_PUNCT = set("，。！？、；：“”‘’（）《》【】…—·,.!?;:()[]\"' \t\n\r")

# 文言文高频虚词 / 代词 / 连接词（检索信息价值低，单字层停用）
_STOP = set(
    "之 乎 者 也 矣 焉 哉 于 於 而 则 以 且 所 何 若 此 其 斯 乃 遂 "
    "苟 虽 故 盖 夫 惟 唯 维 尔 汝 吾 余 予 邪 耶 欤 已 耳 诸 即 亦 "
    "犹 况 自 从 至 由 因 为 与 及 或 既 尝 曾 始 终 者 矣 焉"
    .split()
)

_WORD_RE = re.compile(r"[A-Za-z0-9]+")


def tokenize(text: str):
    """返回文言词元列表（单字 + bigram，已去虚词与标点）。"""
    if not text:
        return []
    tokens = []

    for m in _WORD_RE.findall(text):
        tokens.append(m.lower())

    zh_chars = re.findall(r"[\u4e00-\u9fff]", text)

    # 单字层：剔除虚词
    for ch in zh_chars:
        if ch not in _PUNCT and ch not in _STOP:
            tokens.append(ch)

    # bigram 层：相邻字组合（含语义的双音节词多在此层）
    for i in range(len(zh_chars) - 1):
        bg = zh_chars[i] + zh_chars[i + 1]
        if bg not in _PUNCT:
            tokens.append(bg)

    return [t for t in tokens if t and t not in _PUNCT]
