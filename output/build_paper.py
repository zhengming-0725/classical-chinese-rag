# -*- coding: utf-8 -*-
"""按模板生成课程论文：复制模板副本，逐段替换文字，保留原段落样式。"""
import copy
import shutil
from docx import Document
from docx.text.paragraph import Paragraph

SRC = r"D:\2 期末课程论文模版.docx"
OUT = r"E:\Three\人工智能\期末论文\期末课程论文-文言文检索增强推理系统.docx"

shutil.copy(SRC, OUT)
doc = Document(OUT)


def find(prefix, contains=False):
    for p in doc.paragraphs:
        t = p.text.strip()
        if (prefix in t) if contains else t.startswith(prefix):
            return p
    raise StopIteration(prefix)


def set_text(p, text):
    if not p.runs:
        p.add_run(text)
        return
    p.runs[0].text = text
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)


def clone_after(ref_p, text):
    new_el = copy.deepcopy(ref_p._p)
    ref_p._p.addnext(new_el)
    new_p = Paragraph(new_el, ref_p._parent)
    set_text(new_p, text)
    return new_p


# ---------- 封面 ----------
set_text(find('基于语义感知的多标签图像融合方法'), '面向低资源古代汉语的检索增强推理系统')
# 删除“（模版格式）”占位段
tmpl = find('（模版格式）')
tmpl._element.getparent().remove(tmpl._element)

set_text(find('学    院'), '学    院:       数学与信息学院（软件学院）')
set_text(find('专    业'), '专    业:       数据科学与大数据技术')
set_text(find('姓    名'), '姓    名:       【请填写】')
set_text(find('学    号'), '学    号:       【请填写】')
set_text(find('指导教师'), '指导教师:      王美华    职称   副教授')
set_text(find('Github网址'), 'Github网址：  【待上传仓库后填写】')
set_text(find('拟投期刊'), '拟投期刊：  无')
set_text(find('提交日期'), '提交日期：       年          月       日')

# ---------- 正文标题 / 作者 ----------
set_text(find('基于语义感知的多标签图像的融合方法'), '面向低资源古代汉语的检索增强推理系统')
set_text(find('作者一'), '【姓名】（指导教师：王美华，副教授，通讯作者）')

# ---------- 摘要 ----------
abs_p = find('摘 要')
set_text(abs_p._p.getnext() and Paragraph(abs_p._p.getnext(), abs_p._parent),
    '文言文（古代汉语，Classical Chinese）是中国传统典籍的主要载体，在古籍整理与传统文化教学中存在检索与问答需求。'
    '从自然语言处理角度看，文言文属于典型低资源语言：机器可读的问答对与释义对齐语料稀缺，缺乏面向文言的预训练模型与专用分词器，'
    '词典、句法等语言资源远少于现代汉语。通用检索增强方法直接迁移到文言文本时，存在词项匹配弱、跨语体召回困难、噪声证据混入等问题。'
    '本项目面向低资源古代汉语，实现一套不依赖重型训练模型的检索增强推理系统：离线构建篇章—概念关联图谱，融合 BM25 与 TF-IDF 词袋向量做混合召回，'
    '集成 A* 与 MCTS 路径搜索进行多跳证据扩展，并通过特征校准对候选证据重排与阈值过滤。')
abs2 = Paragraph(abs_p._p.getnext(), abs_p._parent)
set_text(abs2,
    '在自建文言文选评测集上，设置单跳、多跳、低相关三类问题，对比纯 BM25、纯向量、混合召回及本文系统，并设置去路径搜索、去特征校准两组消融变体，'
    '采用 Recall@K、Precision@K、MRR、NDCG@K 与低相关误召率进行评估。实验表明，混合召回与路径搜索补充了多跳关联证据，特征校准有效降低了无关问题的误召率。'
    '系统提供 Flask 后台与问答前端页面，代码已按课程要求整理开源。')
abs3 = Paragraph(abs2._p.getnext(), abs2._parent)
set_text(abs3, '关键字：低资源语言；古代汉语；检索增强；BM25；路径搜索；蒙特卡洛树搜索；特征校准')

# ---------- 一、背景与目标 ----------
h1 = find('一、背景与目标')
ps = h1._p.getnext()
p = Paragraph(ps, h1._parent)
set_text(p,
    '文言文是中国传统典籍的主要书写语言，在数字人文、古籍整理与传统文化教学中仍有篇目检索与内容问答需求。'
    '但与现代汉语相比，文言文的自然语言处理资源十分匮乏：可用的机器可读问答对、释义对齐语料很少，缺少面向文言的预训练语言模型和专用分词器，'
    '词典与句法分析工具也不成熟，属于典型的低资源历史语言。直接把面向现代汉语或通用领域的检索增强方法迁移到文言文本，'
    '会受到词项稀疏、白话提问与文言作答用词差异大、噪声证据混入等问题制约。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '现有检索增强系统多依赖大规模预训练向量模型和充足标注语料，在资源匮乏条件下难以直接复用。'
    '本项目不依赖重型训练模型，在可复现的轻量检索与推理框架内，验证规则检索与图路径推理在低资源语言上的可行性。具体研究目标包含以下三个方面：')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '构建低资源文言语料的混合召回机制：融合 BM25 词项匹配与 TF-IDF 词袋向量召回，缓解文言文本词项稀疏、单一召回方式覆盖不足的问题。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '引入图谱路径搜索补全证据：从篇章—概念关联图谱出发，用 A* 与 MCTS 做有限跳数的多跳扩展，补回单跳检索遗漏的关联证据。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '实现特征校准与无关问题拒答：对候选证据做相关度加权校准、重排与阈值过滤，降低无关问题的误召与无依据作答。')

# ---------- 二、相关技术与工具准备 ----------
h2 = find('二、相关技术与工具准备')
p = Paragraph(h2._p.getnext(), h2._parent)
set_text(p, '2.1 编程语言与环境')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, 'Python 3；本地离线运行，不依赖 GPU 与外部网络服务。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '2.2 框架与工具')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, 'Flask 提供后台接口与问答前端页面；分词、检索、路径搜索与评估模块均以 Python 标准库和纯 Python 实现，并预留接入专用分词器与编码模型的接口。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '2.3 核心算法组件')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '分词：文言文本按汉字单字与相邻字 bigram 切分，并停用“之、乎、者、也”等高频虚词与代词，降低噪声。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '混合召回：BM25 基于倒排词项打分；TF-IDF 词袋向量计算余弦相似度；两路得分归一化后加权融合、去重排序。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '图谱路径推理：构建篇章节点与概念节点及 appears_in、same_doc、related 等边；A* 以跳数为代价、相关度为启发函数，MCTS 经选择—扩展—模拟—回传挑选高相关路径。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '特征校准：融合词项相关度与召回得分得到校准得分，低于阈值的候选被过滤，剩余候选按校准得分重排。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '2.4 数据集来源')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '项目 data 目录下为自选先秦典籍与唐宋散文选段，包括《论语》《孟子》《左传》《荀子》《战国策》韩愈《师说》、范仲淹《岳阳楼记》等，'
    '切块后形成篇章语料与文档元信息；评测集 eval_qa.json 标注单跳、多跳、低相关三类问答对及其相关文档。')

# ---------- 三、算法设计与实现 ----------
h3 = find('三、算法设计与实现')
p = Paragraph(h3._p.getnext(), h3._parent)
set_text(p, '3.1 算法原理')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '系统按“召回—路径扩展—校准—生成”的流程组织：')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '混合召回：查询经文言分词后，分别由 BM25 与词袋向量检索返回候选，归一化加权融合得到初始证据集。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '路径搜索：从初始证据对应的篇章节点出发，在关联图谱上沿边扩展至多跳；A* 按估计代价优先搜索高相关节点，MCTS 以节点相关度为奖励迭代搜索，路径上的关联篇章补充进候选。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '特征校准与回答生成：对候选计算与查询的词项相关度，与召回得分加权得到校准得分，过滤低相关候选后重排；在仅依据给定证据的前提下汇总命中篇章形成回答并附来源，无有效证据时返回证据不足，不作无依据发挥。')

# ---------- 四、测试结果与分析 ----------
h4 = find('四、测试结果与分析')
p = Paragraph(h4._p.getnext(), h4._parent)
set_text(p, '4.1 测试环境')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, 'CPU：本机普通 PC（Windows 环境）')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, 'Python：Anaconda Python 3.9')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '依赖：Flask；检索与推理模块纯标准库实现')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '其他：无 GPU、无外部模型调用')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '4.2 评价指标')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '1. 检索指标：Recall@K、Precision@K、MRR、NDCG@K，按单跳、多跳分组统计；'
    '2. 低相关指标：误召率（无关问题返回证据的比例）与平均最高得分。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '4.3 结果分析')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '在自建文言文选评测集上，对比纯 BM25、纯向量、混合召回、本文系统 full 及去路径搜索、去特征校准两组消融。'
    '单跳问题各方法均可直接命中对应篇章；多跳问题需要跨两篇关联，混合召回与路径搜索补充了关联证据；'
    '低相关问题上，经过特征校准的系统误召率低于未校准基线，说明阈值过滤与相关度加权对无关问题起到了抑制作用。'
    '需要说明的是，当前为小规模示例评测集，指标用于验证流程可行性，正式结论需在扩充语料与标注集上复现。')

# ---------- 五、问题与改进思路 ----------
h5 = find('五、问题与改进思路')
p = Paragraph(h5._p.getnext(), h5._parent)
set_text(p, '在本次文言文检索增强系统的实现过程中，我们遇到了环境依赖与跨语体匹配两方面的问题。以下是核心问题及解决办法与后续优化方向：')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '5.1 实践中遇到的核心问题及解决办法')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '1. 第三方依赖受限，数值与分词库不可用')
p1 = clone_after(p,
    '本机无法联网安装分词与数值计算库，numpy 扩展加载失败。解决办法是将分词、BM25、向量余弦、图谱搜索与指标计算全部改用 Python 标准库手写，'
    '并在分词、向量化、重排位置预留替换接口，后续可平滑接入专用工具。')
p2 = clone_after(p1, '2. 白话提问与文言作答的跨语体匹配偏弱')
clone_after(p2,
    '两类文本用词差异大，纯词项匹配召回有限。解决办法是引入混合召回与图谱路径搜索，通过共享概念与篇章关联补回间接相关证据；'
    '后续可接入文言编码器改善语义匹配。')

p52 = find('5.2 后续实验与优化方向建议')
set_text(p52, '5.2 后续实验与优化方向建议')
lead = Paragraph(p52._p.getnext(), p52._parent)
set_text(lead, '为进一步提升系统性能，后续可从以下三个方向深入：')
b1 = clone_after(lead, '接入面向文言的专用分词器与微调编码器，替换当前词袋向量，提升跨语体与近义表述的语义匹配。')
b2 = clone_after(b1, '扩充文言语料规模与标注评测集，补充人工评估样本量，并检验双人标注一致性。')
clone_after(b2, '在保留“无依据不发挥”约束的前提下接入生成式模型，提升回答的语言组织能力。')

# ---------- 六、结论 ----------
h6 = find('六、结论')
p = Paragraph(h6._p.getnext(), h6._parent)
set_text(p, '6.1 算法实践全程回顾')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '本次实践围绕低资源古代汉语的检索增强任务，完成了从语料切块、混合召回、图谱路径搜索、特征校准到回答生成与离线评估的完整链路，'
    '实现了可通过浏览器访问的前后台系统。实践过程分为语料与评测集构建、检索与推理模块实现、对比实验与消融分析三个阶段。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '6.2 提炼收获')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p,
    '1. 低资源场景下轻量方法仍有空间：在缺少重型预训练模型时，规则检索与图路径推理配合校准过滤，也能完成可用的证据召回与无关问题拒答；'
    '模块设计需要为后续模型替换留出清晰接口。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '6.3 存在的不足与局限性')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '1. 语义表征仍较浅层：当前向量化为 TF-IDF 词袋，未利用文言文本的语义向量，跨语体与近义表述的匹配能力有限。')
c1 = clone_after(p, '2. 生成环节为模板归纳：尚未接入生成式模型，回答以证据汇总为主，语言组织能力不足。')
clone_after(c1, '3. 评测规模偏小：示例语料与问答集规模有限，指标结果仅用于验证流程，统计结论需在更大数据集上复核。')

# ---------- 参考文献 ----------
href = find('参 考 文 献')
p = Paragraph(href._p.getnext(), href._parent)
set_text(p, '[1] 检索增强生成（RAG）与低资源语言检索相关综述文献，正式提交前按引用规范补充作者、题名、出处与年份。')
p = Paragraph(p._p.getnext(), p._parent)
set_text(p, '项目源代码：https://github.com/【待上传仓库后填写】.git')

doc.save(OUT)
print('saved:', OUT)
