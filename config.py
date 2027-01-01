# -*- coding: utf-8 -*-
"""全局配置：路径、检索参数、模型参数、阈值、实验开关。

研究对象：低资源古代汉语（文言文 / Classical Chinese）。
所有模块统一从这里读取配置，避免参数散落在各文件里。
"""

import os

# ---------- 研究语言 ----------
LANG = "classical_chinese"   # 低资源古代汉语（文言文）

# ---------- 路径 ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CORPUS_DIR = os.path.join(DATA_DIR, "corpus")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

CHUNKS_FILE = os.path.join(DATA_DIR, "chunks.json")
DOC_META_FILE = os.path.join(DATA_DIR, "doc_meta.json")
GRAPH_FILE = os.path.join(DATA_DIR, "entity_graph.json")
EVAL_QA_FILE = os.path.join(DATA_DIR, "eval_qa.json")

# ---------- 文本切块 ----------
CHUNK_SIZE = 120          # 每个 chunk 字符数（文言篇章短，切块偏小）
CHUNK_OVERLAP = 20        # 相邻 chunk 重叠字符数

# ---------- 检索参数 ----------
BM25_TOP_N = 20           # BM25 召回条数
VECTOR_TOP_N = 20         # 向量召回条数
HYBRID_TOP_K = 10         # 混合融合后进入路径搜索的条数
FINAL_TOP_K = 5           # 最终进入上下文的证据条数
EVIDENCE_REL_CUT = 0.35   # 低于最高分该比例的"陪跑"证据不再展示（减少噪声展示）

# 混合融合权重（BM25 得分与向量得分需先各自归一化）
BM25_WEIGHT = 0.5
VECTOR_WEIGHT = 0.5

# ---------- 路径搜索（A*/MCTS） ----------
PATH_SEARCH_ENABLE = True
PATH_SEARCH_ALGO = "mcts"   # "astar" / "mcts"
MAX_HOPS = 2                # 最多扩展跳数
ASTAR_HEURISTIC_W = 1.0
MCTS_ITERATIONS = 50
MCTS_EXPLORATION = 1.414

# ---------- 特征校准 / 重排 ----------
RERANK_ENABLE = True
SCORE_THRESHOLD = 0.2       # 低于该分数的候选文档被过滤
REL_FLOOR = 0.02            # 加权相关度绝对下限（与归一化无关）
SUFFICIENCY_GATE = True     # 证据充分性关卡：无实义双字命中且相关度低于下限时整体拒答
SUFF_REL_MIN = 0.05         # 无实义双字命中时，加权相关度仍需达到的绝对下限
PATH_BONUS = 0.04           # 路径搜索补入的候选排序加成（体现证据链）

# ---------- 向量模型 ----------
# 低资源语言无现成通用预训练向量模型，默认用词袋 TF-IDF 兜底；
# 后续若有文言微调编码器，可在此替换，上层逻辑不变。
EMBEDDING_MODEL = "tfidf-bag-of-words"
VECTOR_DIM = 0

# ---------- 生成模块 ----------
GEN_MODEL = "template"      # "template" 兜底 / 后续接本地模型或 API
ANSWER_MAX_LEN = 300

# ---------- 实验 ----------
RANDOM_SEED = 0
EVAL_TOP_K = 5
