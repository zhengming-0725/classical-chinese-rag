# -*- coding: utf-8 -*-
"""Flask 应用入口。

路由：
- GET  /            首页（检索问答页面）
- POST /api/query   提交问题，返回检索结果、路径、回答、依据
- GET  /api/eval    跑离线自动指标（调试用）

启动：
    python app.py
默认地址 http://127.0.0.1:5000
"""

import json

from flask import Flask, jsonify, render_template, request

import config
from generation.answer import AnswerGenerator
from reasoning.astar import AStarSearch
from reasoning.mcts import MCTSSearch
from rerank.calibrator import FeatureCalibrator
from retrieval.hybrid_recall import HybridRetriever

app = Flask(__name__)

# ---------- 模块实例（后续填实现后即可用） ----------
retriever = HybridRetriever()
path_search = AStarSearch() if config.PATH_SEARCH_ALGO == "astar" else MCTSSearch()
calibrator = FeatureCalibrator()
generator = AnswerGenerator()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/query", methods=["POST"])
def api_query():
    data = request.get_json(force=True, silent=True) or {}
    query = (data.get("query") or "").strip()
    if not query:
        return jsonify({"error": "query 不能为空"}), 400

    # 1. 混合召回
    recalled = retriever.recall(query)

    # 2. 路径搜索补召回（可选）
    if config.PATH_SEARCH_ENABLE:
        recalled = path_search.expand(query, recalled)

    # 3. 特征校准 / 重排（只排序，并给出是否证据不足的判定）
    ranked = calibrator.calibrate(query, recalled)

    # 4. 生成回答：证据不足时不硬答，也不展示无关证据
    if calibrator.rejected:
        evidence = []
    else:
        top = ranked[0]["score"]
        evidence = [e for e in ranked[: config.FINAL_TOP_K]
                    if e["score"] >= top * config.EVIDENCE_REL_CUT] or ranked[:1]
    answer = generator.generate(query, evidence)

    # 证据链：chunk_id 换成篇名，页面直接可读；证据唯一时无需展示链条
    path_titles = []
    if not calibrator.rejected and len(evidence) > 1:
        for cid in getattr(path_search, "last_path", []):
            path_titles.append(getattr(path_search, "_chunk_by_id", {}).get(cid, {}).get("title", cid))

    return jsonify(
        {
            "query": query,
            "rejected": calibrator.rejected,
            "evidence": evidence,
            "path": [] if calibrator.rejected else getattr(path_search, "last_path", []),
            "path_titles": path_titles,
            "answer": answer,
        }
    )


@app.route("/api/eval", methods=["GET"])
def api_eval():
    # 离线评测入口，具体实现见 eval/auto_metrics.py
    from eval.auto_metrics import run_auto_eval

    results = run_auto_eval()
    return jsonify(results)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
