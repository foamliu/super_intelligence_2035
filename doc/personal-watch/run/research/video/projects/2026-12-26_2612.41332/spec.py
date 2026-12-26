# -*- coding: utf-8 -*-
"""《论文解读》arXiv:2612.41332 口播文案（single source of truth）

论文: CADFlow: Evaluating Multimodal Agents on Productivity Tasks via Professional CAD Workflows
      (arXiv:2612.41332v1, 2026-12-24, cs.CL; 25 页)
作者: Yuchi Wang, Xinyu Fang, Rongyao Fang 等 10 位 (MMLab, CUHK / Alibaba Token Foundry / Zhejiang University 等)
所有数字均出自论文摘要/正文/表格（作者自报，未复现）。
"""

VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "+0%"
LEAD_IN = 1.2
GAP_LINE = 0.42
GAP_SCENE = 1.05
TAIL = 2.6
TARGET_MIN = 120.0
TARGET_MAX = 185.0

SCENES = [
    {"id": "s1", "label": "01 · 难题：AI 能交一套能开工的 CAD 设计吗", "lines": [
        ("l1_1", "让 AI 交一套能开工的工程图纸，现在最强行不行？"),
        ("l1_2", "新基准 CADFlow：一百三十个专业 CAD 作业，覆盖机械、建筑、土木、电路与厂站等五领域。"),
        ("l1_3", "每个作业都给简报、图纸、规格和现成原生项目。"),
        ("l1_4", "考的不是画零件，而是在真实工具里完成多阶段流程，最后交完整设计。"),
    ]},
    {"id": "s2", "label": "02 · CADFlow：原生工具里的多阶段工作流", "lines": [
        ("l2_1", "关键点：把 CAD 当成真实工作流，而不是孤立操作。"),
        ("l2_2", "选手在 FreeCAD 或 KiCad 里，用 MCP 工具和 Python 代码设计、修改、装配。"),
        ("l2_3", "每题配专家审核的检查清单；评分双轨：程序化检查明确约束，再加独立智能体检查。"),
        ("l2_4", "三个分项：功能正确、工程质量、视觉质量；关键项不通过，该类分数直接封顶六十分。"),
        ("l2_5", "最后再把三个分项合成一个总分。"),
    ]},
    {"id": "s3", "label": "03 · 造题与双轨评分：专家复核 + 细项诊断", "lines": [
        ("l3_1", "题目按领域、语言、格式、操作、输入的设计矩阵采样，避免同质。"),
        ("l3_2", "每题围绕一个核心设计改动，上游决定约束下游，专家逐条修订防捷径。"),
        ("l3_3", "十位 CAD 专家复核一百件产物，双轨评分与专家判断的相关系数达零点七四。"),
        ("l3_4", "细项：几何与布局通过率八成多，装配连接不到六成，项目文件导出约五成五。"),
    ]},
    {"id": "s4", "label": "04 · 结果：最强 71.93，八个不足 50", "lines": [
        ("l4_1", "结果：十二个前沿模型里，最强的 GPT-6 Astra 也只有七十一点九三分。"),
        ("l4_2", "十二个里有八个不到五十分；最低的 Seed2.1 Pro 只有十一点六七分。"),
        ("l4_3", "但耗得多不等于做得好：Opus 5.5 用四千四百多万 token，仍比最强低五点八二分。"),
        ("l4_4", "DeepSeek V4.1 Flash 平均两百九十六点九轮、三百一十八点二次调用，总分只有三十七点六零。"),
        ("l4_5", "而 GPT-6 Astra 平均八十八点四轮、九百一十二万 token、九十九点四次调用。"),
    ]},
    {"id": "s5", "label": "05 · 结论与边界：长程一致才是瓶颈", "lines": [
        ("l5_1", "结论：模型能画出像样的几何，但长流程保持一致、满足装配制造要求，仍是瓶颈。"),
        ("l5_2", "作者还发现：给中间原生项目能改善后续完成，说明长程连贯性是难点。"),
        ("l5_3", "对设计流与工具框架：评测要跑原生工具、分项判分，轮数、token、工具调用一起记账。"),
        ("l5_4", "边界：作者自报未复现；GPT-6 Astra 当裁判可能有自我偏好。链接在简介。"),
    ]},
]

PAPER = {
    "title_en": "CADFlow: Evaluating Multimodal Agents on Productivity Tasks via Professional CAD Workflows",
    "authors_short": "Yuchi Wang, Xinyu Fang, Rongyao Fang",
    "arxiv": "arXiv:2612.41332",
    "date": "2026-12-24",
    "url": "https://arxiv.org/abs/2612.41332",
}

if __name__ == "__main__":
    import re
    total = 0
    for sc in SCENES:
        n = sum(len(re.findall(r"[\u4e00-\u9fff]", t)) for _, t in sc["lines"])
        total += n
        print(f"{sc['id']}  {sc['label']:<34} {n:4d} 汉字")
    print("总汉字数:", total)
