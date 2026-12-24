# -*- coding: utf-8 -*-
"""《论文解读》arXiv:2612.33911 口播文案（single source of truth）

论文: KiroLean: Lean-Checked Contracts for Context, Memory, and Tool Use in Agent Harnesses
      (arXiv:2612.33911v1, 2026-12-21, cs.AI)
作者: Yaroslav Kharkov, Ferhat Erata, Behrooz Omidvar-Tehrani, Rajdeep Mukherjee
      (AWS AI Labs / NVIDIA)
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
    {"id": "s1", "label": "01 · AI 工具框架也会藏 bug", "lines": [
        ("l1_1", "一个会写代码、会调用工具的 AI 智能体，背后都有一套工具框架。"),
        ("l1_2", "它负责组装上下文、保存记忆、分配工具权限，还要协调并发任务。"),
        ("l1_3", "麻烦在于：两个事件中间的顺序、一个参数组合，就可能让权限失效或旧任务乱写。"),
        ("l1_4", "这些边界情况，普通单元测试经常漏掉。"),
    ]},
    {"id": "s2", "label": "02 · 把契约交给 Lean", "lines": [
        ("l2_1", "这篇论文提出 KiroLean：把工具框架的关键行为写成可执行的 Lean 模型。"),
        ("l2_2", "流程分五步：恢复契约、建模型、差分检查、尝试证明、回放反例。"),
        ("l2_3", "差分检查用同样的输入，同时跑 Lean 模型和真实 Python 实现。"),
        ("l2_4", "证明成功，就给出一类保证；证明失败，就去找反例，并到真实代码里复现。"),
    ]},
    {"id": "s3", "label": "03 · 39 个目标，6 项发现", "lines": [
        ("l3_1", "他们在开源工具框架 KiroCrew 上，列出了三十九个契约目标。"),
        ("l3_2", "其中二十五个是核心：队列、许可、取消和只读命令分类；十四个是补充的记忆与上下文审计。"),
        ("l3_3", "队列的差分检查跑了四千五百个序列、两万零三百三十三次调用，没有发现不一致。"),
        ("l3_4", "但模型反例有六个，最后在真实实现里复现了三个。"),
    ]},
    {"id": "s4", "label": "04 · 一个被低估的通知", "lines": [
        ("l4_1", "一个具体发现：上下文预算超限时，系统会插入省略通知。"),
        ("l4_2", "输入十万一千三百五十五个字符，允许九万六千四百一十个；最后保留九万六千一百七十九，加一个二百三十一字符的通知。"),
        ("l4_3", "实际移除了五千一百七十六个字符，却只报告四千九百四十五个。"),
        ("l4_4", "这个差口，暴露了字符预算记账的错误。"),
    ]},
    {"id": "s5", "label": "05 · 证明不是补丁认证", "lines": [
        ("l5_1", "结论一：形式化契约能补单元测试的盲区，反例还能指出真实实现里该复现什么。"),
        ("l5_2", "结论二：证明覆盖的是模型，不是生产补丁；修复后的模型与合并的 PR 之间，仍要人工核对。"),
        ("l5_3", "作者也承认：这是单一工具框架研究，缺少匹配的测试基线，六个反例只复现三个。"),
        ("l5_4", "如果你也在做智能体工具链，这套方法值得放进评测清单。"),
    ]},
]

PAPER = {
    "title_en": "KiroLean: Lean-Checked Contracts for Context, Memory, and Tool Use in Agent Harnesses",
    "authors_short": "Yaroslav Kharkov, Ferhat Erata, Behrooz Omidvar-Tehrani, Rajdeep Mukherjee",
    "arxiv": "arXiv:2612.33911",
    "date": "2026-12-21",
    "url": "https://arxiv.org/abs/2612.33911",
}

if __name__ == "__main__":
    import re
    total = 0
    for sc in SCENES:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", t)) for _, t in sc["lines"])
        total += n
        print(f"{sc['id']}  {sc['label']:<28} {n:4d} 汉字")
    print("总汉字数:", total)
