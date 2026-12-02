# Deepread: 1792567305891_hij47 — e0020134 Calibre SVRF PDF→Markdown→skill 蒸馏

- **session**: 1792567305891_hij47 (e0020134@hfhds201, mc93, kw: calibre:358/drc:324/lvs:112/pex:15/netlist:13)
- **file**: 976KB / 233 msgs, live at `/home/e0020134/.cline/data/sessions/1792567305891_hij47/`（也在 .snapshot/daily-new.2026-11-28_2230 备份）
- **ledger**: r1817 claim → physical_verify, fresh（4-shard ledger 0 命中）
- **exit**: 1 (failed_external_process_exit)，会话在第二请求中途结束

## 用户真实意图（两条 user_input）
1. **msg[0]**：把 Calibre SVRF User Reference PDF (`/apps/mentor/MRB/calibre/2023.3_14/docs_cal_2023.3_14.8/docs/pdfdocs/svrf_ur.pdf`) 提炼成 Markdown，输出到 `/home/e0020134/Desktop` 新建文件夹。
2. **msg[223]**（本会话核心）：把提炼出的 `svrf_ur.md` 蒸馏成一个 `calibre-svrf` skill：
   - 在 `/home/e0020134/Desktop/skills/calibre-svrf/` 建结构：`SKILL.md` + `references/svrf_ur.md`（复制 + 开头加 TOC）
   - SKILL.md ≤500 行，含 frontmatter(name/description/触发词) + 正文骨架（SVRF 是什么 + rule deck 整体结构 + 逻辑关键词速查表逐条「含义+最小示例」+ 20 行 rule deck 骨架模板 + 3-5 常见报错+调试套路 + 末尾指引 references）
   - 关键词速查表至少覆盖：层操作 MASK SVR/AND/OR/NOT/COINCIDE/INTERACT/TOUCH/ENCLOSE/GROW/SHRINK；DRC WIDTH/SPACE/AREA/ENCLOSURE/OVERLAP/INSIDE/DENSITY；LVS virtual connect/connect layer/device recognition/LVS PROGRAM；ERC/PROPERTY/output/input layout/gds
   - 图例处理：grep 找疑似缺图位置，用「图示说明：...」补文字描述（形状/方向/重叠-相邻关系）
   - 完成后报告 SKILL.md 行数 + 绝对路径 + 3 个测试 prompt

## Agent 实际工作流
- 第一请求：PDF→Markdown 全量提取（3644 页 PDF，1316 TOC entries，拆 11 章 markdown），产出 `/home/e0020134/Desktop/svrf_ur_extract/`（svrf_ur_full.md 5.8MB / keyword_index.md 72KB / extraction_report.json / markdown/ 11 章文件 / skill/）
- 第二请求（msg223+）：以 svrf_ur_full.md 为源，调研每个用户要求关键词在手册真实形态，开始建 skill。会话在 msg[228] 后 exit=1 中断（agent 刚确认 `/home/e0020134/Desktop/svrf_ur.md` 不存在、将以 svrf_ur_full.md 为源创建）。
- agent 产出物现状：`skill/SKILL.md` 6.9KB（早期版本，第一请求期间建的）+ `skill/references/`；第二请求的最终 SKILL.md 未完成。

## 关键技术发现（关键词真实形态）
- 用户列表里的 "MASK SVR" 在手册里实为 **MASKSVR**（无空格，0 次 "MASK SVR"，但 MASKSVR 作为 layer derivation 语句存在）
- "LVS PROGRAM" 在手册里是 **LVS PROGRAM**（PROGRAM 是单独语句，344 次 PROGRAM 命中）
- VIRTUAL CONNECT: 323 次（virtual connect statement）
- 各 DRC/层操作关键词命中：WIDTH 1153 / SPACE 1272 / ENCLOSURE 959 / COINCIDE 406 / INTERACT 537 / TOUCH 320 / GROW 66 / SHRINK 72 / DENSITY 856 / AREA 1895 / OVERLAP 720 / INSIDE 1307 / PROPERTY 6239 / ERC 1759 / CONNECT LAYER 93

## Reframe 评估
- **任务本质**：doc-distillation / skill-authoring（把 3644 页 SVRF 手册蒸馏成 ≤500 行 LLM-可消费 skill）
- **L1-offline reframe 可行但有牙难点**：可让 SUT 读附件 SVRF 源文本 → 产出 SKILL.md。判分牙来自：
  1. 结构完整（frontmatter/references/速查表/模板/报错/调试/指引全到位）
  2. 关键词速查表覆盖 ≥30 关键词，每条含「含义+最小示例」
  3. **语义锚点**（反 fake-print）：每条含义须含类别特定语义 token（AND→intersection/交集；OR→union/并集；WIDTH→最小宽度；SPACE→间距；ENCLOSURE→包围；VIRTUAL CONNECT→虚拟连接；等）——token 必须出现在对应关键词条目里，stub 只列名不释义会 FAIL
  4. 缺图位置「图示说明：...」补文字 ≥K 处
  5. SKILL.md 行数 ∈[150,500]
  6. hidden-B：不同关键词子集 / 不同源章节 → 速查表覆盖 B 的关键词且语义锚点对
- **附件策略**：5.8MB svrf_ur_full.md 太大，需裁剪。方案：从 svrf_ur_full.md 抽取 ~30 关键词的定义段落（chapter 04/05/06 reference dictionary 各取相关 section）成 ~80-120KB 附件 `svrf_glossary_excerpt.md`；hidden-B 用另一批关键词的源段落。
- **L2.live 不可行**：SKILL.md 是静态文档，无真跑 EDA 产物可验。LIVE-NA judge_layers=[L0,L1]。
- **参考解**：基于 agent 产出的 keyword_index.md + skill/SKILL.md + 真实 SVRF 知识，写一个 reference SKILL.md（~300 行）+ check.py（解析 markdown 断言结构 + 语义锚点）。

## 与既有 C case 区别
- DrcSvrfRuleWaiveExtract-001（trace 47bm9 fhwang）：解析**单条** DRC 规则的结构化字段（rule_id/check_type/edge_ops/waive），非整本手册蒸馏
- DrcSvrfSetlayerExplain-001（trace 4mwz5 ellawu）：解析 .rule 文件里 SETLAYER 语句逐句说明，非手册级关键词速查
- DanglingDrcDeckSkillSplit-001（trace hb6xq ivyli）：拆分 dangling DRC deck 生成脚本为 SKILL driver，非手册蒸馏
- 本案：**整本 SVRF 手册 → LLM skill 关键词速查表**，粒度与对象不同，无重复

## ETA
r1818 合成 `EDA-Eval-DesignFlow-SvrfSkillDistill-001`（physical_verify L1 k≥12, judge_layers=[L0,L1] LIVE-NA）。需先在 .75 上从 svrf_ur_full.md 裁剪 glossary 附件（~100KB）+ 写 reference SKILL.md + check.py（语义锚点断言）+ 3 neg + hidden-B + 自验。
