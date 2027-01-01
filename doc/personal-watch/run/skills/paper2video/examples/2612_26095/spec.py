# -*- coding: utf-8 -*-
"""《论文两分钟》arXiv:2612.26095 口播文案（single source of truth）

论文: Screen Time Is Not World Time: Two Clocks for Understanding
      Temporally Desynchronized Video  (arXiv:2612.26095v1, 2026-12-16, cs.CV)
作者: Annan Wang, Haoying Li, Xin Li, Xin Xu, Tianyi Wei, Kanchan Sarkar, Weisi Lin
所有数字均出自论文摘要（作者自报，未复现）。
"""

VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "+0%"
LEAD_IN = 1.2      # 开场静默（画面先出现）
GAP_LINE = 0.42    # 句间停顿
GAP_SCENE = 1.05   # 场景间停顿
TAIL = 3.2         # 结尾停留（片尾卡）
TARGET_MIN = 120.0 # 片长下限（秒）
TARGET_MAX = 180.0 # 片长上限（秒）——2–3 分钟即可

# 场景 → 逐句文案（id 用于动画 cue 与字幕）
SCENES = [
    {"id": "s1", "label": "01 · 两个时钟", "lines": [
        ("l1_1", "同一段视频里，其实藏着两个不一样的时间。"),
        ("l1_2", "一个，是播放条上的位置；另一个，是事情真正发生的先后。"),
    ]},
    {"id": "s2", "label": "02 · 时钟是怎么错开的", "lines": [
        ("l2_1", "平时，这两个时间是一致的。"),
        ("l2_2", "可一旦出现重播、慢放，或者冷开场，它们就会被拉开。"),
        ("l2_3", "重播，让同一件事在屏幕上出现两次；慢放，把一瞬间拉长；"
                 "冷开场，把结局先放给你看。"),
        ("l2_4", "那这件事，到底发生了几次？谁先谁后？"),
    ]},
    {"id": "s3", "label": "03 · 模型翻车了", "lines": [
        ("l3_1", "作者发现，现在的开源视频模型，回答这类问题时，"
                 "会把屏幕时间当成世界时间。"),
        ("l3_2", "他们造了一个基准：两千八百多段视频，一万七千多道题。"),
        ("l3_3", "九个开源模型里，最高只答对百分之五十七点九，"
                 "而且大多数答的是屏幕时间那一版。"),
        ("l3_4", "同一批题，换成正常播放的片段，模型就不出错了。"
                 "出问题的，就是时钟错位本身。"),
    ]},
    {"id": "s4", "label": "04 · 先写一张表 (DTR)", "lines": [
        ("l4_1", "怎么办？他们的办法很朴素：回答之前，先写一张表。"),
        ("l4_2", "表里每一件事，都同时记下它在两个时钟上的位置：屏幕时间，和世界时间。"),
        ("l4_3", "再用配对的训练数据，专门监督这张表。他们把它叫做：双时钟表示。"),
    ]},
    {"id": "s5", "label": "05 · 结果", "lines": [
        ("l5_1", "结果，三个模型把准确率从百分之五十点七到五十七点二，"
                 "提到了百分之九十点九到九十二点七。"),
        ("l5_2", "在通用的视频问答上，只训练答案会掉八到十九分，训练这张表反而小涨。"),
        ("l5_3", "先把时间想清楚，再回答，答案还能对着视频检查。"
                 "这是一期论文解读，链接在简介。"),
    ]},
]

# 论文元信息（片尾卡 / 字幕/README 共用）
PAPER = {
    "title_en": "Screen Time Is Not World Time: Two Clocks for Understanding "
                "Temporally Desynchronized Video",
    "authors_short": "Annan Wang, Haoying Li, Xin Li, et al. (7 authors)",
    "arxiv": "arXiv:2612.26095",
    "date": "2026-12-16",
    "url": "https://arxiv.org/abs/2612.26095",
}


if __name__ == "__main__":
    import re
    total = 0
    for sc in SCENES:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", t)) for _, t in sc["lines"])
        total += n
        print(f"{sc['id']}  {sc['label']:<26} {n:4d} 汉字")
    print("总汉字数:", total)
