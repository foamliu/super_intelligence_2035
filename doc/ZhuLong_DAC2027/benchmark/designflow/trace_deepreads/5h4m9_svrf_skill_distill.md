# Deepread — 1792649470548_5h4m9 (e0020134 @ hfhds201) — Calibre SVRF rule-doc → skill distillation

- **session**: 1792649470548_5h4m9.messages.json, e0020134 @ hfhds201 (10.129.32.75 = .75 itself)
- **meta**: mc=116, keywords lvs:416/calibre:371/drc:219/pex:8 (physical_verify); 126 msgs / 951KB; model glm-5.3-flash; cwd /ai_sandbox/lacaa/V0_20260425/agentdir/e0020134; status=failed (external process exit, stale-session reconciler) but task实质完成
- **source PDF**: /apps/mentor/MRB/calibre/2023.3_14/docs_cal_2023.3_14.8/docs/pdfdocs/svrf_ur.pdf (Calibre SVRF user reference, 3644 页 / 29.4MB)
- **output dir**: /home/e0020134/Desktop/skills_v2/

## 用户意图（U0 原文摘要）
"把这份设计规范文档蒸馏成 skill，帮助大模型理解 design rule 里逻辑关键词的含义"。两步：①PDF→Markdown（svrf_raw.md，保留章节/代码块/参数表/示例）；②蒸馏成 calibre-svrf/SKILL.md（<500 行）+ references/svrf_keywords.md（完整关键词内容 + TOC）。SKILL.md 要含 frontmatter、A–Z 逻辑关键词速查（含义+语法+最小示例）、20 行 rule deck 骨架模板、3-5 报错+调试。**图例处理（重要）**：A–Z 章节很多关键词配了几何示意图，PDF→md 后图丢失只剩 alt/图注，要逐个关键词补"图示说明：..."纯文字描述（参与运算的层、几何形状、相对关系、运算结果），写到模型靠纯文字脑补出图的程度。

## Agent 实际执行
1. **环境探测**：policy enforcing，profile python-runner/shell-runner；pdftotext 可用；发现已有 svrf_raw.md（106024 行/5.88MB），验证为完整提取（3644 换页符 = 3644 页全量）。
2. **结构校验**：Ch1 前言→Ch2 概念→Ch3 规则元素→**Ch4 参考词典 A–F(4566 行起)→Ch5 G–O(35519)→Ch6 P–Z(59043)**→Ch7 设备语言→Ch8 DFM→Ch9 TVF→Ch10 报错→Ch11 示例→Index；18 H1/882 H2/11838 行。图注以 `**Figure 4-1. ...**` 形式幸存（960 处提及），图本体（矢量）丢失。
3. **关键词发现**：SPACE/WIDTH 实为 DFM Measure 关键词，常规 DRC 宽度/间距对应 **Internal/External**；MASK SVR→Mask SVDB Directory；COINCIDE→Coincident Edge/Inside/Outside Edge；OUTPUT 是 check 输出子句非独立 statement；**"LVS PROGRAM" 不存在**（用户口误，skill 里做显式映射）。
4. **生成 references/svrf_keywords.md**：切片 Ch4–6 + 插入 46 处"图示说明" + 带行号 TOC（806 条）；最终 77987 行/4.4MB。
5. **生成 SKILL.md**：4 块并行写后拼接，340 行（<500），15 字母分组，无哨兵泄漏。
6. **密度修正**：手册明确 Density 约束是 0–1 比值（"20% 写成 0.20"），骨架里 `< 70` 是错的→改 `< 0.70`；references 头部 grep 示例用了不存在的 `^## WIDTH`→修正。
7. **QA 全绿**：46 处图示说明全部插入；TOC 行号抽检 6/6 全对；最终清理临时文件。

## 重构为 L1 case（EDA-Eval-DesignFlow-SvrfSkillDistill-001）
- **抽象**：真实 PDF 千页不可包含 → 抽象为引擎无关 L1 纯 Python 蒸馏 CLI `svrf_skill_distill.py --rule-doc <md> --out-dir <dir>`，读任意 SVRF rule markdown 文档→产出 SKILL.md + references/svrf_keywords.md。
- **输入**：合成 SVRF-style markdown 规则文档（`## KEYWORD`→`*Category:*`→定义→`#### Usage`→`#### Arguments`→`#### Description`→`#### Examples`含`**Figure N.**`图注 + `## Rule Deck Skeleton` + `## Common Errors` 两小节）。
- **A（可见）**：6 关键词 AND/AREA/DENSITY/ENCLOSURE/EXTERNAL/INTERNAL，均带丢失图注。
- **B（隐藏）**：8 关键词 COINCIDE/GROW/INTERACT/NOT/OR/SHRINK/SIZE/TOUCH，不同 skeleton/errors，均带丢失图注。A/B 关键词不相交（反硬编码）。
- **check.py 12 条独立断言**：①zip 含 .py py_compile ②CLI 跑 B exit0+无Traceback+OUTPUT_DIR标记+out-dir存在 ③SKILL.md 存在非空 ④references/svrf_keywords.md 存在非空 ⑤frontmatter 含 name:/description: ⑥description 含≥2 触发词 ⑦references 有 ## TOC 且≥4 条目 ⑧references 含全部 8 个 B 关键词且≥6 个 ## 标题 ⑨SKILL.md 覆盖≥6/8 B 关键词 ⑩SKILL.md 含 rule deck 骨架 fenced 块(LAYOUT PATH/PRIMARY) ⑪SKILL.md 含≥2 段"图示说明" ⑫反硬编码 B 标题数>A-only 标题数。
- **自验**：ref PASS 12/12 + 4 negs(naive_hardcode→c8 / empty→c3 / no_figure_desc→c11 / print_only→c2) 全 FAIL distinct + SKIP_RUN framework accept(infra_fail=0/hook_blocks=0/no-leak/3 attachments copied) + test sha 同步(90fbf79909/9082) + build_jsonl C 720→721。
- **反硬编码验证**：ref 跑 A→A 关键词(6)/7 图示说明/83 行；跑 B→B 关键词(8)/98 行；A≠B 双向确认输入驱动。
