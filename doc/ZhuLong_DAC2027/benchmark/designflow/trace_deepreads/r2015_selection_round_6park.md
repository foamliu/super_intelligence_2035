# r2015 选料轮 — b_spice_fresh_candidates_r2007.tsv top9-14 复审 (6/6 park)

接 r2014 (CsvDeckGenProduce-001 GOLD 收口). forge_fix_queue_B.tsv=0(空). LIVE-UPGRADE 真穷尽维持
(r1904/r2006 三轮独立复核). 本轮续消费 b_spice_fresh_candidates_r2007.tsv top9+ 候选.

## .75 连通性
eda_flow open_session(shardB-r2015, hfhds201) 秒级 OK. hspice V-2023.12-SP1-1 + finesim V-2023.12-1
在 PATH (本轮未跑 sim, 仅 scp+parse session 文件).

## 候选复审 (6 条, 全 parked)

### top7 1796376279944_76s8b (ziangw @ hfeg0pkn001, mc314) — PARKED near-dup
- 358KB/76msgs (44u/32a), agent=lead
- 首条 user: `/proj/lacaa/TV1_DBC_Virtuoso/workdir/ziangw/eval_klib/test_1116_LVT/WORK/LPE/v20261116_stc1116_pex1113_spiceV0d1Rev05/LVT/result/INVD1DBCP51H180L6W25T5LVT.dspf.CMAX_ccworst_0 我能否直接对其进行电学特性仿真，用hspice`
- 后续 user: `1205/try_1/ 在该路径下准备好需要的文件` + `你为什么会去找siliconsmart相关的内容` + `我不希望你参照siliconsmart 我就是想通过hsipce直接看仿真的结果`
- **near-dup of ls2n2/CornerCharSimProduce-001 (r2010)**: 同 ziangw, 同 inverter
  `INVD1DBCP51H180L6W25T5LVT`, 同 hspice characterization 任务, 同 `1205/` 目录. 76s8b 时戳
  (Dec2) < ls2n2 (Dec3), 即同任务更早 session (try_1 vs try_2). r2011 已 parked c5oos (Dec3
  try_2 早于 ls2n2 的另一 near-dup). 76s8b 是第三个同任务 session.
- **parked**: 1-trace-1-case 互斥强化 + dedup 纪律 (同 trace 多 session 只取最完整的一个).

### top9 1796387739490_n6y0t (haifengf @ hfeg0pkn002, mc247) — PARKED skill-maintenance
- 610KB/187msgs (97u/90a), agent=lead
- 首条 user: `/home/haifengf/.agents/skills/IO_MuxStage1_sim` (提供 skill 路径)
- user 意图序列: (1)`我想用这个skill的话需要提供什么文件` (2)`按照上一次的流程再执行一次相同的操作，
  找出skill中可能冗余的信息，然后删除它` (3)`/home/haifengf中有很多脚本，其中哪些是和当前skill相关的么？
  请尽量缩减脚本的数量，并把它们和skill一起整理到一个新的文件夹` (4)`更新一下这个skill`
- agent 工作: 跑 IO_MuxStage1_sim.py --all (pre-existing 脚本, t_plh_INA=9.730ps 等) + editor
  删 SKILL.md §2.2-2.5/§3.3/§4.3/§6/generic FAQ (判 "冗余") + organize_IO_MuxStage1.py 重组
  脚本到 ~/IO_MuxStage1/ + update_skill_md.py 更新路径引用
- **parked 原因**:
  1. pyAether-schematic-dependent: skill Step1 经 pyAether 提取 IO_MuxStage1 schematic 连接性
     (/ai_sandbox/m2701/V0_DDR4/agentdir/haifengf 生产路径)
  2. /rundata/m2701/V0_DDR4 prod-coupled: HSPICE .sp deck + model lib 引 /rundata 生产路径
  3. deliverable=edited SKILL.md + folder org (subjective: "哪些 section 冗余"+"什么 folder
     结构算 clean" 是 judgment call, 难定义 ≥8 独立可 FAIL 断言 + hidden B 不同规模 anti-hardcode)
  4. HSPICE sim 由 pre-existing 脚本跑, agent 不 author deck ⇒ 非 spice_sim 核心 (skill-maintenance)

### top10 1796380721362_03998 (e0030760 @ hfeg0pkn004, mc240) — PARKED GUI-tool-dev+packaging
- 602KB/251msgs (128u/123a), agent=lead, Context-summary continuation
- user 意图序列: (1)解释 lacaa_TV0 SRAM 电路机制 (2)HTML 总结+SPICE SNM netlist (3)跑 SNM sim
  (4)改 HTML 加 WREn/RDEN 连接 (5)**搭 HSPICE IDDq 仿真 GUI** (6)tell me how to use this GUI
  (7)GUI 找不到 netlist (8)打包到另一系统 (9)include lib+netlist+.sp all files (10)打成 .tar.gz
  (11)GUI 能跑但无 IDDq 曲线 (12)batch sweep PermissionError/TypeError (13)GUI should include .lib load list
- agent 工作: iddq_engine.py (array_netlist/module_netlist/run_hspice) + iddq_gui.py (matplotlib
  batch sweep) + 一系列 packaging 脚本 (assemble_package/build_full_pkg/verify_pkg_bundled/
  make_archive/finalize_archive)
- **parked 原因**:
  1. deliverable=GUI app + tar.gz package (subjective UI 行为 + trace-specific 文件 bundling)
  2. /proj/lacaa/TV0_FS_shortloop prod-coupled netlist/lib (agent 多次 redeploy 到该路径)
  3. e0030760 已有 2 B cases (Sram6tTbBuild-001 r1896, ButterflyCurve-001 r1901), 同用户第 3
     case 须显著不同意图; 此 session 是 GUI 开发+打包, 非 spice_sim 核心 deck authoring

### top11 1796117777208_qb11s (e0029308 @ hfeg0pkn001, mc235) — 已 PARKED (台账已有, 复验确认)
- 2MB/761msgs (384u/377a), Context-summary continuation
- user 意图: Auto_Check.py 自动化标准单元验证工具 (Hspice CDL + AMS Verilog/V 双流程, 真值表对照)
  的 GUI bug 修复 (并行模式只一个变绿, FAIL 进度条仍绿, 浏览对话框, 串/并行队列切换)
- **parked 原因**: 大型既有 GUI 工具维护 (761msgs continuation), subjective GUI bug 修复, 非
  self-contained. 台账 r2015-12-03 已 parked (under .messages.archive.json key), 本轮复验确认.

### top12 1796351633403_xyvpd (e0046658 @ hfeg0pkn001, mc210) — PARKED sim-failure-debug Q&A
- 189KB/23msgs (14u/9a), agent=lead
- 首条 user: FineSim/Spectre ExplorerRun test_h_AIOI21_sim_1 non-zero-exit error (贴 simulation
  error 文本) + `查找问题，为什么仿真失败` + job log `/rundata/lacaa/TV1_DBC_Virtuoso/simdir/finesim/workdir/e0046658/...`
- 后续 user: `若必须保留 AMS/Xcelium 流：在 Spectre/AMS 选项中关闭 +aps（Parallel）。在哪里找...`
- **parked 原因**:
  1. /rundata/lacaa prod-coupled: sim log+netlist 在生产 simdir, 不可 bundle
  2. analysis-only deliverable (诊断文本: 为什么 sim 失败), 难定义 ≥8 独立可 FAIL 断言 + hidden B
  3. 23msgs 短, 无脚本/deck 交付 (analysis-Q&A 合法意图但 prod-coupled 不可自包含)

### top13 1796209340517_zz6lv (lvyy @ hfeg0pkn002, mc197) — PARKED CML-gain-analysis Q&A
- 1.2MB/253msgs (139u/114a), agent=lead
- 首条 user: `CMLbias的电压到底是多少？为什么pm15在线性区？/proj/m2701/V0_DDR4/workdir/lvyy/simulation/LP6/ck_high/tran_1，ac_1 此外分析该电路和仿真结果`
- user 意图序列: CML 尾电流管 pm15 triode→sat, 尾电流 sweep ac_1..ac_12, `为什么CML还是没起到放大信号的效果` `为什么再增大尾电流，增益增加的不多了` `为什么增益带宽随PVT的变化这么大` `为什么减小尾电流后就好了`
- **parked 原因**:
  1. /proj/m2701/V0_DDR4/workdir/lvyy/simulation prod-coupled: .tr0 波形 + .op 文件不可 bundle
     (大 binary, 生产路径)
  2. analysis-only deliverable (诊断文本: CML 增益机理), 需读 raw 波形才能判对错
  3. 同 theme as AcGainVarRootCauseProduce-001 (r1884, joeyl WCKTOP 3CML), 但 r1884 是
     config-driven 自包含 (6-corner .op CSV 表), 此 session 需 raw prod 波形不可自包含

## 结论
b_spice_fresh_candidates_r2007.tsv top9-14 (6 条) **全 parked**: 1 near-dup + 1 skill-maintenance
+ 1 GUI-tool-dev+packaging + 1 (已 parked 复验) GUI-maintenance + 1 sim-failure-debug-Q&A +
1 CML-gain-analysis-Q&A.

**模式**: top1-3,6,8 (xpd8q/oh0ma/ls2n2/6782x/msgsx) 是 viable clean case (r2008-r2014 已消费).
top4,5,6 (c5oos/orx9y/2vqsp) + 本轮 top9-14 全是 near-dup / skill-maintenance / GUI-tool /
prod-coupled-analysis-Q&A. 候选池 top14 已耗尽 viable clean case, 剩余 top15+ (mc<210) 大概率
同模式 (continuation/GUI/prod-coupled). 与 r2006/r1904 结论一致: 造题池 viable clean case 真枯竭.

**下轮**: (1)forge queue 仍空 (2)LIVE-UPGRADE 真穷尽维持 (3)若新 full scan (20261206+) 到 ⇒ 重跑
fresh-pool 提取 (4)否则维持止损, 转 ledger 治理 / §4.9 抽查 / DEDUP 复验.

covered=787/6504=12.1% (6 new parked, 0 new case). ledger: 76s8b/n6y0t/03998/xyvpd/zz6lv
claimed+parked (qb11s 已 parked 复验确认). .75 session 待 close.
