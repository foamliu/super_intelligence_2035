# -*- coding: utf-8 -*-
"""《论文解读》arXiv:2612.38761 口播文案（single source of truth）

论文: AnaGlyph: Contrastive Representation Learning for a Topology-Aware LLM on Analog Circuit Netlists
      (arXiv:2612.38761v1, 2026-12-23, cs.LG; IEEE TCAD early access)
作者: Mohsen Ahmadzadeh, Jiaqi Wang, Georges Gielen (ESAT-MICAS, KU Leuven)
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
    {"id": "s1", "label": "01 · 网表：文本没变，电路已经错了", "lines": [
        ("l1_1", "同一张模拟电路网表，改个名字、换换行，模型还认得出来吗？"),
        ("l1_2", "更麻烦的是：短接或断开一根连线，文本几乎没变，功能已经错了。"),
        ("l1_3", "语言模型把网表当一串词；但电路的含义，藏在连接关系和器件角色里。"),
        ("l1_4", "只靠文本相似度，会把改名当新电路，把改错当老熟人。"),
    ]},
    {"id": "s2", "label": "02 · AnaGlyph：把拓扑训进语言模型", "lines": [
        ("l2_1", "这篇论文提出 AnaGlyph：让 Qwen3-14B 直接读原生 SPICE 网表。"),
        ("l2_2", "做法是在网表末尾加一个 [TOPO] 记号，用它的最终隐藏向量，作为整张电路的拓扑摘要。"),
        ("l2_3", "训练三路：拓扑对比、网表文本对齐、只对回答算损失的指令微调。"),
        ("l2_4", "对比学习的正样本是改设备名、换行、换格式；困难负样本是短接、开路、引脚反接和器件变异。"),
        ("l2_5", "微调用 LoRA，两块 H100；上下文五百一十二与两千零四十八 token。"),
    ]},
    {"id": "s3", "label": "03 · 数据与 NetlistQA 三视图", "lines": [
        ("l3_1", "数据是一千零四十五个电路记录：八百九十四个训练，一百五十一个测试。"),
        ("l3_2", "扩充出约五万八千个对比视图，和约八千个文本说明与问答。"),
        ("l3_3", "他们还做了 NetlistQA：同一道题，给原网表、打乱行序、匿名化三个版本。"),
        ("l3_4", "三个版本全对，才算可靠正确；一共五百二十八道题，防止模型靠名字背答案。"),
    ]},
    {"id": "s4", "label": "04 · 四项指标与消融", "lines": [
        ("l4_1", "看结果：拓扑等价 F1 从只看回答的微调十点八，升到六十二点九。"),
        ("l4_2", "意图检索 R@1 十二点四升到三十五点八；NetlistQA 六十五点九升到八十三点七。"),
        ("l4_3", "网表生成 pass@1 从四十点三升到五十七点八，pass@5 从八十五升到九十五点一。"),
        ("l4_4", "消融：去困难负样本，拓扑 F1 掉到四十三点一；去文本对齐，检索 R@1 只剩八点六。"),
        ("l4_5", "合法功能改动排序答对二十一个；独立手写问题七十九点二对六十四点六。"),
    ]},
    {"id": "s5", "label": "05 · 结论与边界", "lines": [
        ("l5_1", "结论：把拓扑理解训进语言模型，一个骨干就能做比较、检索、问答和生成。"),
        ("l5_2", "边界：只测 Qwen3-14B，十六类生成电路都在训练数据里，换模型和分布还要再验。"),
        ("l5_3", "对电路与设计流智能体：评测要同时放改写题和拓扑破坏题。"),
        ("l5_4", "否则靠名字和格式拿高分，上真实网表就翻车。链接在简介。"),
    ]},
]

PAPER = {
    "title_en": "AnaGlyph: Contrastive Representation Learning for a Topology-Aware LLM on Analog Circuit Netlists",
    "authors_short": "Mohsen Ahmadzadeh, Jiaqi Wang, Georges Gielen",
    "arxiv": "arXiv:2612.38761",
    "date": "2026-12-23",
    "url": "https://arxiv.org/abs/2612.38761",
}

if __name__ == "__main__":
    import re
    total = 0
    for sc in SCENES:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", t)) for _, t in sc["lines"])
        total += n
        print(f"{sc['id']}  {sc['label']:<32} {n:4d} 汉字")
    print("总汉字数:", total)
