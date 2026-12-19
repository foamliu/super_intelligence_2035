# Deepread/probe: r2203 fresh-scan (20261210_083538) A-pure candidate assessment

**Scan**: `ssh_eda_search_20261210_083538/summary.tsv` (78597 rows, +25054 vs 20261207's 53544)
**Date**: 2026-12-10
**Action**: 2026-11-28 用户令「A 既然没活，就让重新 fullscan」执行 — fresh scan 已由 cron 产出，本轮做 A-pure 候选筛选 + 逐条深读评估。
**.75 REACH_OK**: eda_flow open_session + run_commands + scp 3 traces 全通

## A-pure 候选筛选
- 口径: mc≥10, A-keyword(verilog/rtl/synth/vcs/verdi/dc_shell/pt_shell/innovus/sdc/formality/vivado/yosys/openroad/systemverilog) 计数 > C-keyword(calibre/virtuoso/aether/hspice/spectre/drc/lvs/pex/schematic/cellview/pyAether) 且 A-keyword≥2
- 去重 by session_file basename
- 结果: 16 A-pure 候选, vs 全 4-shard ledger(5862 sid) diff → **3 fresh**(未 claim):
  - `1796780775870_i5fvp` (yingyu@hfeg0plg54, mc55, 119 innovus+46 calibre+27 netlist+6 synth)
  - `1796623334370_y17cp` (e0046718@hfeg0plg76, mc46, 61 netlist+30 innovus+19 calibre+4 synth)
  - `1796361362974_tjh9r` (t0003091@hfeg0plg10, mc26, 18 synth+6 netlist+4 innovus)
- 其余 13 候选均已 cross-shard claimed

## 逐条深读评估（scp 取 messages.json → 解析 user text msgs）

### 1. i5fvp (yingyu@hfeg0plg54, 48 msgs / 478KB) — **PARKED**
**User intent (verbatim)**:
- U#1-2: 「我想复现一个PR结果：/proj/lacaa/.../thomasw/openE902/run/rev20261110_wodft_DBC180_60_60_1.8NS_yuyingLEF_CTS_LVT/，我的配置路径在/proj/lacaa/.../e0047484/openE902/run/rev20261201_wodft_DBC180_60_60_1.8NS_yuyingLEF_CTS_LVT/，请帮我分析我的配置和他的有区别吗？为什么我跑的过程会中断？」
- U#3: 「我的跑的过错出现了什么问题，报了什么错」
- U#4: 「qrcTechFile 和 TechFile 有什么区别」

**Verdict**: open-ended PR(Innovus/openE902) config 对比 + run 中断诊断 + 概念 Q&A。用户要解释/分析，非交付脚本。判分边界弱(audit 高风险 S2/S3)，非干净 produce-task。**parked** (note: open-ended PR config debug/Q&A)

### 2. y17cp (e0046718@hfeg0plg76, 706 msgs / large) — **PARKED**
**User intent**: 多 session context-summary 续作。U#1 是 context summary（前序 session 已完成: 解释 defaults_fingerprint / 加 -wait 命令(bsub -b 方案) / 更新 floorplan scripts / 消除 invs_setup.tcl 与 floorplan.tcl 变量重复 / 加 gen_view.tcl）。本轮新请求: U#2「整理一份安装指南，假如我要给其他部门使用」+ U#3 datain 目录约定说明 + U#4/5 继续/增加。

**Verdict**: 在自研「数字后端设计服务平台」(Python 3.7.1) 上做 feature 增改 + 安装指南。深度绑定专有平台代码库(invs_setup.tcl/floorplan.tcl/gen_view.tcl/run.json/defaults_fingerprint 等)，reframe 成自包含 produce-task 需大量合成且会剥离真实工程意图。706 msgs 体量过大(>600 msgs 触发拆轮门槛)。**parked** (note: 706-msg platform feature-addition on proprietary codebase, too tied to proprietary files to reframe self-contained)

### 3. tjh9r (t0003091@hfeg0plg10, 255 msgs) — **PARKED**
**User intent**: U#3「下载 asic-query skill 装成 skill，回答 DFT 的 MBIST 是做什么 / 如何用 report_constraint 报告所有违例」+ U#4「运行一次后有 bm25 缓存了吗」+ U#5「set_false_path 和 set_multicycle_path 有什么区别」

**Verdict**: 纯 EDA 概念解释 Q&A (经 asic-query RAG skill)。无交付物，判分边界弱。**parked** (note: EDA concept Q&A via asic-query skill, pure explanation not produce-task)

## 结论
- 2026-12-10 fresh scan 的 3 条 A-pure fresh 候选**全部为 Q&A/debug/platform-building**，无干净 produce-task。
- 印证 r2181 结论: A-pure fresh 池对「deliver-script produce-task」形态已枯竭；fresh session 多为开放性 Q&A 或深度绑定专有代码库的 platform 维护。
- 非 A-pure 候选(C/B/D 域)未筛 — 留给对应 shard。
- summary_stats.json 已由并发 session 更新至新 scan(20261210_083538, total_rows=78597, mc10 dedup=7492, shard_A_pool_mc10=4420, shard_A_new_mc10=837)。
- 下轮建议: (a) 继续从 fresh scan 找更低 mc 的 A 候选(mc10-30 band 可能有 produce-task); (b) 或对 y17cp 类 platform 任务尝试提取单个可独立子任务(如 install-guide 生成 / -wait 命令实现)做 reframe — 但需评估专有依赖剥离度。
