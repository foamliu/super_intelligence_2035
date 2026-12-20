# LIVE-NA broader口径 scan — r1904 (2026-12-06)

**背景**：r1898-r1903 已升级 13 条 LIVE-NA→REQ (通病A 铁证: trace 真跑 EDA 工具但 benchmark 简化成静态 regex)。本轮流续扫剩余 63 条 LIVE-NA，找 trace 真跑 EDA 工具但被 generic P4 string 误判的候选。

## 方法
1. 列 63 条 truly-NA (case JSON 无 L2.live)
2. grep real_task_summary 找 trace 真跑 hspice/finesim/spectre/vcs 的命中
3. 对命中逐条读 prompt+check.py+hidden netlist，判「候选 deliverable 是否=deck/TB(可真跑判) vs =parser/分析器(纯 py)」+「hidden netlist 是否 sim-runnable」

## 逐条裁定（重点 12 条）

| case | trace 真跑? | deliverable | hidden netlist sim-runnable? | 裁定 |
|---|---|---|---|---|
| CTLETranDeck-001 | hspice tran | gen_tran_deck.py→.sp deck | YES (已升级 r?) | 已 REQ (tsv stale→sync) |
| SpRcAlterGen-001 | finesim alter | gen deck | YES (已升级 r1898) | 已 REQ (tsv stale→sync) |
| TmVerifyTbGen-001 | finesim TB | gen_tm_tb.py→3 TB decks | **NO** — TstCodeCmp 内 oai21G 实例化 7 节点 vs def 8 端口(缺 Y), SaNpCtrlB oai21G 9 节点(多 1); A netlist Ras_Tscodecomp 同 pattern → trace-faithful 结构模板非可仿真 deck | NA confirmed (netlist 不可仿真, check_live 会让 ref 也 FAIL) |
| PexStimulusBuild-001 | finesim PEX | pex_stimulus_builder.py→stim .sp | **NO** — ref_stimulus_B.sp .include 4 个 /proj 生产文件 (option_hspice.sp/pwr.sp/switch.sh/.netlist/.dspf), 候选产 .sp 同结构, stub 无法补 pwr.sp/switch.sp 定义的 IV7/VIPRB2 等 subckt | NA confirmed (生产环境强耦合) |
| CmlDivOscDiag-001 | finesim .pt0 | cml_divider_osc_diag.py (.pt0 解析器) | N/A — deliverable=parser | NA confirmed (诚实离线化, prompt 明说 "hspice/finesim 只在背景里出现不被调用") |
| Mt0Reorg-001 | hspice .mt0 | mt0_reorg.py (CSV 重组器) | N/A — deliverable=CSV 重组 | NA confirmed (候选重组已产 .mt0, 不跑 sim) |
| SubcktInstParamInj-001 | (trace py-runner) | gen_param_inject.py (netlist 文本修改) | N/A — deliverable=改 netlist 文本+report.json | NA confirmed (文本变换, 无 deck 可跑) |
| VsimFinesimAdapt-001 | (trace 适配 Perl) | vsim_adapt.py (Perl 文本重构) | N/A | NA confirmed (Perl 文本重构) |
| SlicerSweepFomOpt-001 | finesim sweep .mt0 | sweep_fom_optimizer.py (sweep 结果解析+选优) | N/A | NA confirmed (解析已产 sweep log) |
| ClampPwrStateExtract-001 | finesim 静态功耗 | clamp_pwr_state_extract.py (网表结构提取→JSON) | N/A — 诚实离线化 | NA confirmed (prompt 明说 "不跑仿真...只从给定网表提取") |
| GaaFetDeckAugment-001 | Sentaurus sdevice | AC_des.cmd + Plot_CV_vis.tcl | **NO** — Sentaurus TCAD 不在 .75 (hspice/finesim only) | NA confirmed (工具不可达) |
| FinesimLaunchAgent/MatrixrunAgent | finesim matrixrun (dry-run 验证) | extract_bundle.py (CLI agent 命令构造器) | N/A — deliverable=命令构造, trace 仅 dry-run 验证 | NA confirmed (deliverable=agent 非 sim deck) |
| SimSpecJudge-001 | multi-sim 5 类型 | SPEC 合规 judge (解析 .mt0/.ma0/.mc0→报告) | N/A — deliverable=judge 解析 measure 文件 | NA confirmed (r1902 已 noted trace 不如 PlatInvsThick 明确; 候选判分已产 measure 文件) |

## 结论
- **63 条 LIVE-NA 经逐条复审，未发现新的通病A 误判**
- 13 条已升级 case (r1898-r1903) 已穷尽 clean 通病A 候选 (trace 真跑 + deliverable=可仿真 deck + hidden netlist 自包含可 stub)
- 剩余 NA 主要 4 类: ①纯 py parser/分析器(deliverable 解析已产数据) ②诚实离线化(prompt 明说工具不调用) ③netlist 结构模板非可仿真(port mismatch/生产耦合) ④工具不可达(Sentaurus)
- **tsv sync**: CTLETranDeck + SpRcAlterGen 2 条 stale NA→REQ 已修正 (NA 66→63, REQ done 39→41)
- **.75 可达性确认**: open_session 秒级, hspice V-2023.12-SP1-1 + finesim V-2023.12-1 在 PATH, latest scan 仍 20261204_132326 (无新 full scan)

## 下轮
- LIVE-UPGRADE broader口径 已穷尽 (63 NA 全审, 0 新候选)
- 等 20261206+ 新 full scan (eda_trace_20261206.log 已存在, 检查是否有 fresh B-spice 料)
- 转 §4.9 自查 / ledger 治理 / DEDUP 收尾维持
