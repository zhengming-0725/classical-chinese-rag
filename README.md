# 面向低资源古代汉语的检索增强推理系统

面向**文言文（古代汉语，Classical Chinese）**这一低资源语言的 RAG 系统：混合召回 + A*/MCTS 路径搜索 + 特征校准，Flask 提供问答页面与离线评测入口。

## 为什么文言文属于低资源语言

论文中可据此界定，回应"低资源语言"要求：

- **标注资源匮乏**：缺乏大规模机器可读的问答对、释义对齐语料与人工标注集；
- **预训练模型缺失**：几乎没有面向文言的通用预训练语言模型与现成分词器，通用现代汉语模型在文言文本上分布差异大；
- **语言资源稀缺**：可用词典、句法分析、领域知识库都远少于现代汉语，属于典型的低资源历史语言（low-resource historical language）。

系统在无现成文言模型的条件下，用可复现的轻量检索与路径推理方案完成检索增强，并在自动指标与人工评估上对比基线与消融变体。

## 目录结构

```
rag_low_resource/
├── app.py                  # Flask 入口：/、/api/query、/api/eval
├── config.py               # 全局配置（语言、路径、检索/搜索/校准/实验参数）
├── data/
│   ├── corpus/             # 原始文言文本（txt/md）
│   ├── chunks.json         # 切块结果（示例，待填真实语料）
│   ├── doc_meta.json       # 文档元信息
│   ├── entity_graph.json   # 篇章—概念关联图谱（首次运行自动生成）
│   └── eval_qa.json         # 人工标注评测集（示例）
├── retrieval/
│   ├── tokenizer.py        # 文言分词：单字 + bigram，虚词停用
│   ├── bm25_search.py       # 手写 BM25
│   ├── vector_search.py     # TF-IDF 词袋向量 + 余弦（可替换文言编码器）
│   └── hybrid_recall.py     # 两路归一化加权融合
├── reasoning/
│   ├── graph_builder.py    # 篇章/概念关联图谱构建
│   ├── relevance.py        # 相关度（词项命中）
│   ├── astar.py            # A* 多跳路径搜索
│   └── mcts.py             # MCTS 多跳路径搜索
├── rerank/calibrator.py    # 特征校准、加权、阈值过滤、重排
├── generation/answer.py    # 模板兜底生成（不编造无依据内容）
├── eval/
│   ├── auto_metrics.py     # 六变体自动指标评测
│   └── human_eval.py       # 人工评估统计
├── templates/index.html     # 问答页面
└── output/                 # 实验结果落盘 + 冒烟测试
```

## 环境与启动

本机 Anaconda 自带 Flask 1.1.2，管线代码不依赖 numpy / jieba，直接用 Anaconda 解释器运行：

```powershell
cd rag_low_resource
& "D:\Anaconda\python.exe" app.py
# 浏览器打开 http://127.0.0.1:5000
```

冒烟测试（走 data/ 下文言示例语料）：

```powershell
& "D:\Anaconda\python.exe" output\smoke_test.py
```

## 语料来源建议

- 先秦典籍：《论语》《孟子》《左传》《荀子》等选段；
- 唐宋散文：《古文观止》选篇（如《师说》《捕蛇者说》）；
- 文本可从公开古籍文库整理，按句/段切块后写入 `data/chunks.json`；
- 评测问答用"白话提问 + 文言原文作答"，可在论文中讨论跨语体检索这一低资源挑战。

## 已实现的评测变体

- 检索基线：纯 BM25 / 纯向量 / 混合召回
- 本文系统 full：混合 + 路径搜索 + 特征校准
- 消融：no_path（去路径搜索）、no_calib（去特征校准）

### 评测集题型（`data/eval_qa.json`）

| 类型 | 含义 | relevant_doc_ids | 统计指标 |
|---|---|---|---|
| `single_hop` | 单篇直接命中 | 单篇文档 | Recall@K、Precision@K、MRR、NDCG@K |
| `multi_hop` | 需跨两篇关联 | 两篇及以上文档 | 同上，按题型分组出指标 |
| `low_relevant` | 语料未覆盖的无关问题 | 空数组 | 误召率 false_alarm_rate、平均最高得分 |

- 常规指标只在有标注的样本上平均；低相关样本单独统计误召率（不该作答却作答的比例），不并入 Recall/MRR 均值。
- **口径说明**：多跳题按"系统给出的证据集合"计命中，检索 top-K 与证据链路径上的篇章都算系统输出（页面同时展示证据与证据链）；低相关题的"误召"以系统最终是否作答为准，判为证据不足而拒答不算误召。
- 检索融合采用 RRF（按排名融合）而非 min-max 加权：min-max 会把本次召回的 top-1 恒定为 1.0，与"这个问题到底有没有证据"无关，会让校准层误把无关候选当强证据。
- 结果结构：`overall`（跨题型汇总）、`by_type`（按题型分组）、`low_relevant`（误召率）。

### 当前实测（12 篇示例语料、20 条评测集）

| 变体 | Recall@5 | MRR | NDCG@5 | 低相关误召率 |
|---|---|---|---|---|
| BM25 | 0.9688 | 0.9688 | 0.9466 | 1.0 |
| 向量 | 0.9688 | 0.9688 | 0.9466 | 1.0 |
| 混合召回 | 0.9688 | 0.9688 | 0.9466 | 1.0 |
| **本文系统（full）** | **0.9688** | **1.0** | **0.9608** | **0.0** |
| 消融 no_path | 0.9688 | 1.0 | 0.9608 | 0.0 |
| 消融 no_calib | 0.9688 | 0.9688 | 0.9466 | 1.0 |

- 单跳 10 题全部命中且排第一；多跳 6 题 Recall 0.917、MRR 1.0。
- 校正与证据充分性判定把低相关误召从 1.0 压到 0.0，这是系统相对基线的实质收益。
- 在 12 篇小语料上检索本身已接近饱和，路径搜索没有可测量的召回增益；把召回预算压到 top-2 时差异才显现：full Recall 0.9688 vs no_path 0.875。该设置可作为"检索预算受限"的实验列入论文。

## 后续可替换点（接口已预留）

| 位置 | 当前实现 | 可替换为 |
|---|---|---|
| retrieval/tokenizer.py | 单字 + bigram + 虚词停用 | 文言专用分词器 |
| retrieval/vector_search.py | TF-IDF 词袋 | 文言微调编码器 / 跨语言向量模型 |
| rerank/calibrator.py | 词项相关度加权 | 交叉编码器 / 重排模型 |
| generation/answer.py | 模板归纳 | 本地 LLM / API（保留"无依据不发挥"约束） |

## 填入真实数据的步骤

1. 把文言文本切块后写入 `data/chunks.json`（字段见模板注释）；
2. 补充 `data/doc_meta.json`；
3. 在 `data/eval_qa.json` 标注问答对与相关文档；
4. 首次运行自动构建 `entity_graph.json`；
5. 调 `/api/eval` 或 `eval/auto_metrics.run_auto_eval()` 出自动指标。
