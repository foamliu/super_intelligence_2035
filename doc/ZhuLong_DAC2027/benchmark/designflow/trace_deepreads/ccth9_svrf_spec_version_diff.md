# Deepread — ccth9 (xddong / hfeg0pkn004) — Calibre SVRF SIGNAL ABUT version-diff Q&A

**Session**: `1789352095418_ccth9` (103 msgs, 737KB) · user=xddong · host=hfeg0pkn004 · mc=361
**Domain**: physical_verify (Calibre SVRF 文档检索)
**Date**: 2026-12-04

## 用户意图（msg 0）
> calibre 2020 和 calibre 2022 关于 SIGNAL ABUT 语法逻辑有调整吗

一个 doc-search / version-comparison Q&A：用户想知道两版本间 `SIGNAL ABUT` 语法是否变了。

## Agent 工具链（103 msgs）
1. web fetch（community.sw.siemens.com / mentor.com / duckduckgo / google / bing）全部不通（沙箱无外网）。
2. RAG search_apis（pyAether/skill）命中 `lxToggleLocalAbutment` 等，无关。
3. search_codebase 全部 30s 超时。
4. run_commands 探查 `/home/xddong/`、`/home/xddong/Desktop/WorkSpace/`（发现 ANASim_SOS_WorkArea/calibrePERC.perc 等，无关）。
5. **关键路径**：定位到 `.75` 上 Calibre 安装目录 `/apps/mentor/calibre/{2020.1_36, 2022.3_33.19}/.../docs/htmldocs/svrf_ur/`，逐页 grep `SIGNAL` / `ABUT` / `SIGNAL ABUT`。
6. 读 `Concept_LvsSpecificationStatements_id3fddc595.html`（两版本）、`Command_Sconnect`、`Command_DfmCaf`、`Concept_ElectricalNetRecognition`、`Command_PercLoad` 等。
7. 结论（msg 102）：`SIGNAL ABUT` **不是标准 SVRF 语句**，两版本文档中均无此命令；"abut" 仅出现在 Sconnect（"多边形邻接不构成有效连接"）/Connect/DFM CAF/Stamp/External/Internal 等上下文，且两版本**逐字相同**；2022.3 仅新增少量无关 LVS 规约语句。

## 抽取的判分材料
- `Concept_LvsSpecificationStatements` 表 1（LVS Specification Statements）：2020.1 = 163 条，2022.3 = 174 条。
- 真实 diff（2022.3 新增 12 条）：`LVS Abort On Bad DFM Property Access`、`LVS Abort On Device Cell Conflict`、`LVS Abort On Supply Short`、`LVS Compare Case Strict`、`LVS ERC Select Device`、`LVS Expand On Error`、`LVS Netlist Filter Devices`、`LVS Relax Initial Cpoints`、`LVS SI Select Connects`、`LVS Spice Error On Undefined Parameter`、`LVS Spice Insert Text`、`Layout Fill Layer`；移除 1 条：`Layout Dummy Layer`（改名 `Layout Fill Layer`）。
- `SIGNAL ABUT` 在两版本的语句集合中均**不存在**（确认用户原问题答案 = "不是标准语句，两版本无变化"）。

## 抽离的离线可判分子任务
**EDA-Eval-DesignFlow-SvrfSpecVersionDiff-001**（physical_verify L1）：
交付 `svrf_spec_diff.py` 暴露 `diff_lvs_specs(text_old, text_new, queries)->dict`，解析两版本快照（空行分隔块，首行=语句名）→ 计算去重语句数 / added / removed / common_count / 查询存在性。A=真实 2020.1/2022.3 快照；B=合成(2019.1 10条→2024.1 13条,4 added/1 removed)；B2=合成(2018.4 8条→2025.2 11条,3 added/0 removed)。check.py k=14。

**为什么是 L1（离线）而非 L2（真跑）**：用户原任务是"查文档比对两版本语法"，本质是 doc-parsing + set-diff，不依赖真跑 Calibre；真实工具产物（文档 HTML）已抽成静态快照，判分可离线完成。原 trace 里 agent 也只是 grep/read 文档，未真跑 Calibre。
