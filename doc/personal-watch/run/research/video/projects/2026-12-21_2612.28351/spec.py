# -*- coding: utf-8 -*-
"""《论文解读》arXiv:2612.28351 口播文案（single source of truth）

论文: From Linguistic Information Density to Pretraining Efficiency:
      Evidence from Chinese-English Parallel Texts
      (arXiv:2612.28351v1, 2026-12-17, cs.CL)
作者: Ziliang Wang (School of Artificial Intelligence, Central South University)
所有数字均出自论文摘要/正文/表格（作者自报，未复现）。
"""

VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "+0%"
LEAD_IN = 1.2
GAP_LINE = 0.42
GAP_SCENE = 1.05
TAIL = 3.2
TARGET_MIN = 120.0
TARGET_MAX = 180.0

SCENES = [
    {"id": "s1", "label": "01 · 同文不同数", "lines": [
        ("l1_1", "同一段话，中文和英文，谁更省 token？"),
        ("l1_2", "各自七万二千词表的 BPE：英文二十五块，中文十七块。"),
        ("l1_3", "同一个 token 预算，中文能读到更多内容。"),
        ("l1_4", "但到底能省多少训练成本？这篇论文把它算清了。"),
    ]},
    {"id": "s2", "label": "02 · 配对实验", "lines": [
        ("l2_1", "作者配对约六百零六万对中英文档，英文是机器翻译。"),
        ("l2_2", "清洗后，六百零五万六千二百一十对训练，六千零一十六对验证。"),
        ("l2_3", "同一个七点五亿参数模型，从零训练：英文 BPE、中文 BPE、中文词典分词。"),
        ("l2_4", "架构、硬件、每次更新的 token 数，全部固定。"),
    ]},
    {"id": "s3", "label": "03 · 省了多少", "lines": [
        ("l3_1", "先看中文 BPE：更新七千八百二十二次；英文要一万零一百四十九次。"),
        ("l3_2", "步数少百分之二十二点九，训练时间少百分之二十三点零。"),
        ("l3_3", "从二十九点二小时，降到二十二点五小时。"),
        ("l3_4", "下游准确率也没掉，微平均高了一点二个百分点。"),
        ("l3_5", "再换词典加动态规划分词：时间少百分之二十二点一，准确率高一点五八个点。"),
        ("l3_6", "八项任务、两万零六百二十三道配对选择题，它拿到三十九点二七，英文是三十七点六九。"),
    ]},
    {"id": "s4", "label": "04 · 词典分词", "lines": [
        ("l4_1", "词典从哪来？五万八千三百六十条标准汉字和常用词打底。"),
        ("l4_2", "再从语料合并高频片段，补一万三千三百八十四条，加二百五十六个字节，凑成七万二。"),
        ("l4_3", "分词不用贪心，而是用动态规划，把整篇切成最少 token。"),
        ("l4_4", "比如“更多元化”，贪心切三块，动态规划只切两块。"),
        ("l4_5", "少一块，就是省一步。"),
    ]},
    {"id": "s5", "label": "05 · 成本账不是智商账", "lines": [
        ("l5_1", "结论是：同一内容，编码越紧凑，固定预算下能读到的就越多。"),
        ("l5_2", "但作者也提醒：英文是机器翻译，语言和翻译效应没有完全分开。"),
        ("l5_3", "准确率增益，主要来自 HellaSwag 和 DREAM 两项任务。"),
        ("l5_4", "别读成“中文更聪明”，它讲的是分词与信息密度的成本账。"),
        ("l5_5", "这是一期论文解读，链接在简介。"),
    ]},
]

PAPER = {
    "title_en": "From Linguistic Information Density to Pretraining Efficiency: Evidence from Chinese-English Parallel Texts",
    "authors_short": "Ziliang Wang",
    "arxiv": "arXiv:2612.28351",
    "date": "2026-12-17",
    "url": "https://arxiv.org/abs/2612.28351",
}


if __name__ == "__main__":
    import re
    total = 0
    for sc in SCENES:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", t)) for _, t in sc["lines"])
        total += n
        print(f"{sc['id']}  {sc['label']:<26} {n:4d} 汉字")
    print("总汉字数:", total)
