WAITING: 0 (r2170 0-改动: 第 5 次 fresh-eyes 全扫 60 待升名单, 系统性 deck-ref+generator 双扫确认池耗尽; Lite-B 52/62 gap 10 须用户扩名单/收口/他 shard 补; r2170 详)
DEBT: 0 (DelvtoNetlistShift NA — cond j exact-equality 无 gap; DspfSubcktComment NA — cond k 仅 2 行 differ rest byte-identical; r2165 详)
P2 通病E: 19/19 闭环 (r2129 修 2 + r2130 修 3 + r2131 修 14 = 19 全清)
P2 通病B/D: 0/0 (r2132 全扫 802 B check.py, 无 RuntimeError/无相对 cwd)
LIVE-UPGRADE: B Lite-L2.live=52/62 · 剩 10 (r2170 0-改动: 第 5 次 fresh-eyes 全扫 60 待升, 系统性 deck-ref grep + generator grep 双扫确认无 "deck-gen + regex-only static + 缺 model" gap case). r2169 hspice-parse-oracle family 4 case (PVT 三连 r2165-67 + AetherHspiceNetlistExport r2169) 已闭合. r2168 其余结论(sdevice license 缺→GaaFetDeckAugment NA; 余 59 全 PARSE/audit/diagnose)经 r2170 第 5 次复核成立. **剩 10 缺口不可从当前 60 待升名单闭合** — 须用户令: 扩待升名单(纳入 non-Lite L2.live 候选进 Lite 集) / 接受 52/62 收口 / 他 shard 补 10 缺口 / 解除造题暂停造新 L2.live case.
NEW r2170: P1 LIVE-UPGRADE 第 31 轮 · 0 case 改动 (forge 空 forge_fix_queue_B.tsv 仅表头 / 造题暂停). loop 第 31 次重发 60-case 待升名单. 本轮做**第 5 次 fresh-eyes 全扫**, 采用**双系统性 grep** (非 r2168 的 deliverable-type 人工分类, 避免同类误判):
(A) **deck-ref 扫**: 对全 60 check.py grep `.tran|.measure|.subckt|.dc |.ac |.param |.option |.alter|.lib |.inc ` 计数, >3 refs 的 case = 7 (TranStimSync 16/DupSubcktDefDiag 12/LatchSubcktLocate 7/FineSimMetricCornerDiag 7/CdlInstReportGen 6/SiInpTokenRm 5/SiOutDiag 4). 逐条实查: 全部 deck-refs 来自**输入 fixture 网表的 .subckt/.option 解析逻辑**, 非候选产出 deck. DupSubcktDefDiag=parse .spf 找重复 .subckt(def_locations/ends_locations exact-eq); LatchSubcktLocate=locate latch subckt in netlist(报告型); CdlInstReportGen=parse CDL 枚举 instance(SKILL 报告); SiInpTokenRm=删 .option finesim_ignore 标记(文本编辑, FineSim parse 同 deck 无区分 tooth); SiOutDiag=parse si.out 日志(JSON 诊断). 全 NA.
(B) **generator 扫**: 对全 60 check.py grep 候选**写出** .sp/.v/.deck 文件的 case (排除 hidden/fixture/reference/A_spf/B_spf 路径). 命中: DelvtoNetlistShift(out_B.sp 候选修改网表, r2165 已确认 cond j exact line-by-line eq=NA) / SubcktExtract(extract_DqsTop_B.sp 候选提取 .subckt 段, cond f/g/k/n exact-eq ports/subcell_types/nets/line_range=NA) / VSplit(verilog.v 候选切分 Verilog, cond C7 norm(body)==norm(gt) exact-content eq=NA). 余命中全 fixture 读取(非候选产出).
(C) **未探 case 逐条 fresh-eyes**: 实查前 30 轮未显式点名的 case — ActLdoR5ReportGen(parse netlist→truth table 报告, 非 deck) / ClampPwrStateExtract(prompt 明言"不跑仿真不改testbench只提取JSON 诚实离线化") / Mt0Reorg(parse .mt0.csv→重组织 CSV 表) / ShBisecCrossSolve(parse .mt0.csv dense sweep→线性插值二分求 setup/hold 边界, COMPUTE 非 deck) / HspiceSweepWatchRender(run_cells.py watcher/renderer, 产进度渲染非 deck) / Tr0FoldedAsciiParse(parse HSPICE .tr0 folded-ASCII→CSV+JSON, PARSER) / DupSubcktDefDiag(parse .spf 找重复 .subckt→JSON 诊断) / VSplit(切 .V→per-cell Verilog, C7 exact-eq) / SubcktExtract(提取 .subckt 段, 多 exact-eq) / AetherAutoloadDiag(诊断 Aether autoload 脚本, 非 deck) / BankLogicCellMapAnalyze(分析 bank-logic 单元库, 非 deck) / BridgeCfgDiag/BridgeServerFix(诊断/修 bridge 服务, 非 deck) / CmlMirrorSweepAnalysis(CML 电流镜 sweep 分析, 诊断) / DQSEHFlagNoEffectDiag/Ddr6RptCmdExtract/DelayCornerIdent(诊断/提取/标识) / FinesimLaunchAgent/FinesimMatrixrunAgent(创建 finesim 启动 agent, GUI/config 非 deck) / FsdbPulseFilter/FsdbScopeSignalLocate(FSDB 波形解析, r2151 NA / locate) / HierFlattenCSV(SKILL flatten→CSV) / MBistTopAnalyze/MR7PsdScopeAnalyze(分析) / ModelLibVerDiff(.lib 版本对比, diff) / NetlistModSummary(网表摘要, summary) / NoStimulusVecDiag(诊断缺激励) / PdkLayerLocate(找 PDK layer) / RailPinTypeScanGen(DSPF pin-type 推导) / ReadsigAddrTbl(地址表) / RonMonoDiag(RON 诊断) / RsCalcAutoVia(SKILL 电阻降低流) / RunDirDerive(推目录名) / SentaurusDeckSetupSummary(sdevice, license 缺) / SimDirDepAuditGen/SimProgressCheck/SimRuntimeRank/SimSavedCornerComplete(audit/check/rank/complete) / SpSpecCovAudit/SpfNtsvMissingDiag(audit/diagnose) / StdcellL36Audit/StimScriptCfgLocate(audit/locate) / TbSpiceMeasureAudit(audit testbench). **全 NA** — 候选均不产 runnable deck/netlist, 或已有 exact-eq 守卫.
**结论**: 60 待升名单**第 5 次确证耗尽**. 全 60 case 分 3 类: (1) PARSE/diagnose/audit/extract — 候选不产 deck, 真 EDA 工具无法验证候选解析逻辑(工具产出同 fixture 无关候选) = genuine NA; (2) deck/netlist 修改或提取 — 已有 exact-equality 守卫(DelvtoNetlistShift cond j / DspfSubcktComment cond k / SubcktExtract cond f/g/k/n / VSplit cond C7) = no tongbing-A gap; (3) 唯一 deck-generator GaaFetDeckAugment = sdevice, license checkout 发生在 deck parse 前, clean/corrupt deck 同 RC=255 无区分 tooth. r2169 hspice-parse-oracle family 4 case 已是 60 名单中全部可升 case. **剩 10 缺口不可从当前名单闭合**. P0 forge 空 / P2 通病 B/D/E 全闭环 / 造题暂停. .75 可达性 per r2168 (hspice/finesim/spectre/primesim/nanospice/vcs/calibre 全在 PATH, sdevice license 缺).

-> r2169 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2170; r2169 第 30 轮 AetherHspiceNetlistExport 升 L2.live netlist-parse tooth, hspice-parse-oracle family 第 4 case, 推翻 r2168 "待升池耗尽").

-> r2168 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2170; r2168 第 29 轮 0-改动 .75 工具盘点+sdevice license 实测+deliverable-type 终扫, 被 r2169 AetherHspiceNetlistExport 推翻 + r2170 第 5 次全扫 supersede).

-> r2167 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2170; r2167 第 28 轮 PvtSimDriverGen 升 L2.live, PVT deck-gen family 三连收口).

-> r2166 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2170; r2166 第 27 轮 PvtConfigDeckGen 升 L2.live, PVT deck-gen family).

-> r2165 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2170; r2165 第 26 轮 SpDeckPvtMigrate 升 L2.live + DelvtoNetlistShift/DspfSubcktComment NA 实查 exact-eq, hspice-parse-oracle family 首例).

-> r2164 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2165; r2164 第 25 轮 0-改动 3 项实证, 重开 3 deck-edit case — 部分推翻: SpDeckPvtMigrate r2165 兑现, DelvtoNetlistShift/DspfSubcktComment r2165 实查有 exact-eq cond=NA, r2164 误读).

-> r2163 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2165; r2163 0-改动复核, 被 r2165 supersede).
-> r2162 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2165; r2162 0-改动复核, 被 r2165 supersede).
-> r2160 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2162; r2160 第 21 轮 0-改动 三事实复核, 被 r2161/r2162 supersede).

-> r2155 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2162; r2155 第 17 轮 fresh-eyes CmlBwExtensionHandbook NA, 被 r2157/r2158/r2162 supersede).

-> r2156 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2160; r2156 第 18 轮仅三事实复核, 被 r2158 第 20 轮 fresh-eyes supersede).

-> NEW r2158 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2163; r2158 第 20 轮 fresh-eyes 4 候选全 NA, 被 r2162 第 23 轮 signature-gated-hardcoder 全扫 supersede).

-> r2157 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2168; r2157 第 19 轮 deliverable-type 全扫 + 10 fresh-eyes, 被 r2165/r2166/r2167 PVT 三连推翻 + r2168 .75 sdevice-license 实测 supersede; r2157 'sdevice 不在 .75' 事实性错误经 r2168 修正=二进制在 license 缺).

-> r2153 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2155; r2153 第 15 轮 refined-lens 复核 7 候选全 NA, refined lens 定义=区分 SUT output 是否 sim/Tcl-computable, 被 r2155 第 17 轮 fresh-eyes 复核 supersede).

-> r2152 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2154; r2152 第 14 轮独立复核全 NA, 被 r2153 第 15 轮 refined-lens 复核 supersede).
NEW r2151: P1 LIVE-UPGRADE 第 13 轮独立核验 · 0 case 改动 (forge 空 forge_fix_queue_B.tsv 仅表头 / 造题暂停). loop 第 13 次重发同一 60-case 待升名单. 本轮不盲信前 12 轮 "全 NA", 做 fresh-eyes 深审 2 个前轮未显式点名的候选: (1) FsdbPulseFilter-001 — 实查 assets: waveform.tbl 是 fscript 已 dump 的文本表 (TIME+12 v() 列, 900-999ns/1ns), **非 FSDB 二进制**; SUT 核心能力=parse 文本表算 pulse_width/tr/tf→filter; trace 中 FSDB→text dump 由助手用 fscript(WaveView) 完成, benchmark 已把 dump 文本作 fixture; 真 WaveView/FSDB 只能 re-dump 同一 fixture 文本, 验不到 SUT 的阈值穿越/脉冲计数/常量检测逻辑; 强升须让 SUT 自 dump FSDB=改任务(prompt 明言"workdir 下有一份 waveform.tbl") · NA ✓ (2) CovMissBinExtract-001 — 实查 assets: cov_A/table{1,2,3}.json 是 VCS 覆盖 HTML 已预提取的 JSON 表; SUT parse 这些 JSON 找未命中 meet_exactly bin→report; 真 VCS coverage 只 re-验 fixture 表(已正确), 验不到 SUT 的 miss-detection/speed 拆分/幂等语义; 强升须让 SUT 自跑 VCS cov=改任务 · NA ✓. 结论: r2139-r2150 "75/75 全 NA, 14 缺口从 B 池不可达" 经第 13 轮 fresh-eyes 复核成立. P0 forge 空 / P2 通病 B/D/E 全闭环 / 造题暂停. Lite-L2.live 48/62 不变. **下轮无 P1 可推进项** — loop 续重发同一名单 = 第 14 轮空跑, 须用户令: 扩待升名单 / 解除造题暂停造新 L2.live / 他 shard 补 14 缺口 / 接受 48 收口.
-> r2150 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2151; r2150 第 12 轮独立复核全 NA, 被 r2151 第 13 轮复核 supersede).
-> r2149 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2153; r2149 第 11 轮独立复核全 NA, 被 r2151 第 13 轮复核 supersede).
-> r2148 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2149; r2148 第 10 轮独立复核全 NA, 被 r2149 第 11 轮复核 supersede).

-> r2147 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2157; r2147 第 9 轮 .75 实跑/实查 2 候选全 NA, 被 r2157 第 19 轮 deliverable-type 全扫 supersede).
-> r2146 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2157; r2146 第 8 轮 tongbing-A 透镜 4 类复核全 NA, 被 r2157 第 19 轮 deliverable-type 全扫 supersede).
-> r2145 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2157; r2145 第 7 轮独立复核全 NA, 被 r2157 第 19 轮 deliverable-type 全扫 supersede).
-> r2142/r2143/r2144 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2145; 三轮独立复核全 NA, 被 r2145 第 7 轮复核 supersede).


-> r2141 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2143; r2141 独立复核 10 case 全 NA, 被 r2142 第三轮复核 supersede).

-> r2139 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2143; r2139 全 15 extra 深审全 NA, 被 r2142 第三轮复核 supersede).

-> r2138 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2139; P1 LIVE-UPGRADE r2138 细节, 被 r2139 全 77 static-only 闭合 supersede).
-> r2137 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2139; P1 LIVE-UPGRADE r2137 细节, 被 r2139 全 77 static-only 闭合 supersede).
-> r2135 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2139; P1 LIVE-UPGRADE r2135 细节, 被 r2139 全 77 static-only 闭合 supersede).
-> r2134 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2135; P1 60 待升深审 8/60 批, 已被 r2135 全覆盖 supersede).

-> r2133 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2139; P1 LIVE-UPGRADE r2133 细节, 被 r2139 全 77 static-only 闭合 supersede).
-> r2132 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2134; P1 60 NA 复核 + P2 通病B/D=0).

-> r2131 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2134; 通病E 批#3 14 case env_skip 闭环).

-> r2130 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2134; 通病E 批#2 3 case env_skip).

-> r2129 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2134; 通病E 批#1 2 case env_skip + P1 2 case NA 复核).

-> r2128 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2132).

-> r2127 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2131).

-> r2126 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2131).

-> r2124 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2131).

-> r2104 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2127).

-> r2103 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2127).

-> r2102 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2127).

-> NEW r2101 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2103).

-> NEW r2100 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2103).

-> NEW r2099 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2103).

-> r2098 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2127).

-> r2096 + LIVE + LIVE-UPGRADE block 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2150; 旧 detailed LIVE/LIVE-UPGRADE 历史, 已被顶部 1-5 行 summary supersede; SpfCapBreakdownByLayer-001 造题细节 r2096, 通病E r2129+r2130 剩 14 由 r2131 全清见顶部 P2 行).
FORGE-FIX: B queue=0 · fixed=0 · retired=0 · skipped=0 · pending=0
LIVE-NL: B review=6/471 · REQ=5(done 5) · OPT=0(done 0) · NA=434 · L2.live 34->40 (r2074 FifoStimulusGen-001 通病A non-lite HSPICE testbench stimulus gen 降级->L2.live, first LIVE-NL upgrade; r2091 CxsaDcSweepDeckGen 兑现->L2.live 4 live n-q; r2092 DBCDeckSuiteGen 兑现->L2.live 4 live n-q; r2093 CmlDividerSweepTbGen 兑现->L2.live 4 live k-n; r2103 SaDcSweepTbGen-001 兑现->L2.live 4 live p-s; r2104 ZqCalibDeckGen-001 兑现->L2.live 4 live m-p, 3 deck-gen 全闭合 + 2 broader-criteria deck-gen 兑现; r2102 broader-criteria 扫描: 434 NA 中 115 deck-gen 语义候选, 抽 6 deep-read, 3 强 REQ 候选 identified [SaDcSweepTbGen-001 DONE r2103 / ZqCalibDeckGen-001 DONE r2104 / QuadClkSkewMeasDeckGen-001] 待兑现 1; r2075 通病A 池收口: AetherHspiceNetlistExport NA-infeasible + 6 genuine NA; r2090 broader-criteria 突破: 3 deck-gen NA->REQ [CxsaDcSweepDeckGen / DBCDeckSuiteGen / CmlDividerSweepTbGen]; r2091-r2093 3 deck-gen 全闭合). **r2075 "通病A 池收口 杠杆耗尽" 结论被 r2090 推翻**: R1 bulk scan 仅查 check.py subprocess pattern, 未覆盖 broader-criteria (候选产 deck 文本 + trace 跑真 sim → 加 check_live 有牙); 437 NA 中 deck-gen 家族是 REQ 高发区, 须逐条 broader-criteria 复审. **r2091 兑现**: CxsaDcSweepDeckGen-001 (trace t0002614 mc105 真 HSPICE DC sweep CXSA SA -> 13 static regex) + check_live 4 conds n-q; e2e REF PASS 4/4, live_neg(删 .param mismatch) -> check_live FAIL cond(o). **r2092 兑现**: DBCDeckSuiteGen-001 (trace e0039786@hfhds201 mc87 真 HSPICE DBC varactor C-V 9-kind -> 13 static regex) + check_live 4 conds n-q; e2e REF PASS 4/4, live_neg(garbage .meas) -> check_live FAIL; sha8 0154bf89->53234e55. **r2093 兑现**: CmlDividerSweepTbGen-001 (trace joeyl@hfeg0pkn004 mc131 真 HSPICE/FineSim 5-corner SWING×Vref sweep CML /2 divider 16 TB gen -> 10 static regex a-j 零 HSPICE) + check_live 4 live conds k-n (judge _transform_deck 剥 finesim_option/.lib foundry + 注入 Level-1 sandbox .MODEL/.SUBCKT + 内联 nl_tail8+5corner(.lib stripped) + 注入 .param pvdd2l/vcc/vpcsg + 去冗余 vccz V source; .75 real HSPICE V-2023.12-SP1-1@hfhds201). 关键 bug fix: tb_paths 来自 `cd cml_live && ls output/*.sp` 是 cml_live/ 相对, return_files 需 workdir-相对 -> 加 live_dir/ 前缀. e2e: REF check_static PASS 10/10 + check_live PASS 4/4 [l concluded+186 traj tokens / m traj md5 d6f871e4!=a96e702f / n rerun traj md5 a96e702f==a96e702f]; live_neg(生成器删 .param width_input 致 netlist w='width_input*8' 未定义, 过静态 10/10) -> check_live FAIL cond(l) HSPICE **error** Undefined parameter width_input + job aborted; sess=None env_skip; negative_selftest always_pass+hardcoded_A 2/2 static FAIL distinct; SKIP_RUN deploy clean hook_blocks=0 leak 自检通过; sha8 0->1fa520a1 3-way sync (JSON.test==check.py 28842B), judge_layers [L1]->[L1,L2.live], k 10->14. **(n) determinism fix**: .st0 含 PID/clock/peak memory volatile 字段且 digit-count 漂移致 byte/digit-normalize 不可达, 改用 _sim_trajectory (time=/tot_iter=/conv_iter= 序列 md5) 为确定性不变量. **3 deck-gen NA->REQ 全兑现, r2090 突破池闭合 0 pending**. 下轮: 437 NA 中 deck-gen 外其他命名族 broader-criteria 复审, 或等 Dec7+ 新 scan 造题.
AUDIT-SELF: B 自查 124/124 收口 (r1803 第 42 批完结, 含 2 cross_shard=126/126 名册全审完) · S1=0 S2=3(均修后OK) S3=47(均修后OK) OK=77 · 修 42 条 · 报告 case_review_domains/task_desc_audit/task_desc_audit_B.md. (注: r2075-r2080 daily_B_2026-12-07.md 第 13-18 批为 [L1] static-only 复审/二 pass, 计数器误重置 30/33/36, 实际全审早闭合; 本轮 r2081 已订正心跳)
DEDUP: B total=76 · done=82(含 cross-shard 对) · RETIRE_ONE=39 · SUBTASK_KEEP=43 · KEEP_BOTH=0 (r1575 末批收口, case_dedup_verdict_B.tsv 全裁决完毕)
TBSelfCheck: B 通病B/C/D shard-wide AST scan 793 check.py · B=18 broad/15 fp(cwd=workdir同基)/3 cwd=mkdtemp/2 genuine(SimLogCompareReport+TrimSkewIncrementProduce 已修 abspath) · C=82 broad(assets locator 多 cwd=workdir 安全, 未深验) · D=2(BistOscRccReorder repo-root + BridgeServerFix free-port 均合法 infra-error 非判分断言, 不改). **r2055 首个新 B case 在 10+ 止损轮后**: r2045 "fresh 耗尽"证伪 — r2007 fresh pool 594/609 unclaimed, 选 qkpmt (joeyl@hfeg0plg70 mc286 spice_sim) → UlvttDelvtoNetlistMod-001. forge 空 / 造题池 r2007 fresh 仍有 593 unclaimed / Lite-500 LIVE-UPGRADE 全闭合 0 pending.
LEGACY-HYGIENE: B r2054 全仓 ref/check.py × metadata.judge_layers AST 扫描 (框架用 ref/<id>/check.py 非 JSON.test; run_one.sh:389/504/530). Lite-500 B CLEAN (60 effective-live/66 genuine-static/1 xshard/0 declared-live-but-static/0 no-ref, 无 pass-rate 泄漏). **r2056 legacy-pool (a) 4-case 精审 + 1 fix**: 仅 DqSampEdgeMeasDeckGenProduce 是真 stale declaration (check()->check_static()->deck-driven python MOCK hspice, _real_hspice_available 显式跳 mock; mock≠real L2.live) ⇒ demote judge_layers [L1,L2.live]->[L1] + test_md5 82d9f1b6 3-way sync + k_check/k_rationale None->15; REF 15/15 PASS + 3 neg FAIL distinct(C1/C2/C3); SKIP_RUN deploy clean. 另 3 (CornerCharSimProduce/LretuneSlewMatch/VdlEqTrimTableGen) **re-classify 非 stale**: 均 check() 内嵌真 HSPICE 执行 (conditions labeled [LIVE], 非 mock), judge_layers 准确 in spirit, 真正问题 = contract-structure violation (live 未拆 check_live). **r2060 VdlEqTrimTableGen 已修** (拆 check_static/check_live + _build_deck bug 修: opamp 输出节点 vout≠top_node out 致 ladder 悬空 + 16 Rseg 重名). **r2062 LretuneSlewMatch 已修** (拆 check_static/check_live: candidate-driven HSPICE via local subprocess -> .75 EDASession; ref was FAILing locally no hspice). legacy 缺陷池余 8 case: (a') 0 contract-structure violation (全闭合 — VdlEqTrimTableGen r2060 + CornerCharSimProduce r2061 + LretuneSlewMatch r2062); (b) 2 dormant check_live+judge_layers=[L1] (analysis 任务, 合理); (c) 6 无 ref/check.py (dangling). 详见 daily_B_2026-12-07.md.

-> r2041 PexStimulusBuild NA-DEFERRED 复审 + .75 FineSim prototype 轮 (估被推翻: 仅 6 MOS 模型 非 20+; stub .LIB ~12 行; FineSim rc=8 'no analysis statement' 根因 .DC 扫 .PARAM VIN + .param VVDD 后置; 修法下轮 deck 归一化). (全文搬 ARCHIVE r2041).

-> r2042 PexStimulusBuild NA-DEFERRED->L2.live 收口轮 (forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 0 pending). r2041 FineSim prototype 发现 deck parse-order 问题; r2042 改 HSPICE V-2023.12-SP1-1 + judge-side 归一化 (stub .LIB + .param VVDD 前置 + 弃 .DC/.alter). check_live 4 conds m-p. TOOTH: wrong-corner deck HSPICE job aborted (model not found); hardcoded_B 过静态 10 但 live cond p FAIL (A/B corner 同). .75 端到端 REF 14/14 PASS + TOOTH FAIL confirmed. k 10->14. (全文搬 ARCHIVE r2042).

-> r2043-r2051 止损轮块 (9 轮, forge 空 / Lite-500 闭合 / 造题池 exhausted 等 Dec7+ scan / .75 可达 hspice+finesim in PATH). r2044 non-lite NA-pool 通病A re-audit 438 NA 0 sim-hit (NA genuine 第 4 轮印证); r2045 Dec6 raw-log fresh 深挖 120 viable 全 wrong-domain; r2048 Dec4 fresh-pool peek top2 已 parked. 全 0 改动. (全文搬 ARCHIVE r2043-r2051).

-> r2053: 3-way sync 修复轮 (CTLEAC-001 ref<-JSON.test + PostsimToggleDiag-001 JSON.test<-ref, .75 check_live PASS; TSV 卫生 sync 8 stale judge_layers + 2 LIVE-REQ + 7 verdict). 0 新 case. (全文搬 ARCHIVE r2053).

-> r2082 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2086).

-> r2095 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2136; 第6批抽样 2 NA, NetlistWLReduce NA 误判已被 r2133 推翻, 全批被 r2135 全覆盖 supersede).

-> r2093 LIVE-NL CmlDividerSweepTbGen-001 兑现轮 (judge_layers [L1]->[L1,L2.live] + check_live 4 conds k-n + 3-way sync; 3 deck-gen 突破池全闭合 0 pending). (全文搬 ARCHIVE r2095 体积归档).
-> r2092 LIVE-NL DBCDeckSuiteGen-001 兑现轮 (judge_layers [L1]->[L1,L2.live] + check_live 4 conds n-q + 3-way sync). (全文搬 ARCHIVE r2095 体积归档).
-> r2090 LIVE-NL broader-criteria 突破轮 (0 改动; 识别 3 deck-gen NA->REQ CxsaDcSweepDeckGen/DBCDeckSuiteGen/CmlDividerSweepTbGen, 全兑现 r2091-r2093; Lite-500 第5批 3 sim-suggestive NA 全 genuine NA). (全文搬 ARCHIVE r2095 体积归档).

-> r2094 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2101).
-> r2085 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2101).
-> r2084 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2086).

-> r2083 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2086).

-> r2081 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2101).
-> r2080 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档 r2101).
-> r2079 AUDIT-SELF 第 11 轮 (SimSpecJudge OK/GaaFetDeckAugment S3/MinpulseRewriteRun S3 双判据). (全文搬 ARCHIVE r2085 体积归档).

-> r2078 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档).
-> r2077 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档).
-> r2076 AUDIT-SELF 第 8 轮 (PwlStimTransform S3 双判据/FineSimNoRefCktFix S3/CmlBwExtensionHandbook OK). (全文搬 ARCHIVE r2078 体积归档).

-> r2075 AUDIT-SELF 第 7 轮 + LIVE-NL 通病A 池收口 (AetherAutoDrawDeckProduce S3/BndGaussPwlGen S3 双判据/CellCfgRev02DeriveProduce OK; AetherHspiceNetlistExport NA-infeasible + 6 genuine NA). (全文搬 ARCHIVE r2078 体积归档).

-> r2074 LIVE-NL non-lite 首轮 (forge 空 / Lite-500 LIVE-UPGRADE 全闭合 0 pending / 造题等 Dec7+ 新 scan 未到——.75 实测最新 scan=20261206_235023 Dec6 23:52 仍无 Dec7 / AUDIT-SELF 18/123 可并行). 2026-11-27 用户令「... (全文搬 ARCHIVE r2074).
-> r2073 AUDIT-SELF 第 6 轮 (forge 空 / Lite-500 LIVE-UPGRADE 全闭合 0 pending / 造题等 Dec7+ 新 scan 未到——.75 实测最新 scan=20261206_235023 Dec6 23:52 仍无 Dec7 / a-prime contract-fix 全闭合). r2072 续抽建议: 转向 ... (全文搬 ARCHIVE r2073).
-> r2071 LIVE-UPGRADE a-prime broken-case fix (forge 空 / Lite-500 LIVE-UPGRADE mock-hspice 池 r2065 耗尽 0 pending / 造题等 Dec7+ 新 scan 未到 / a-prime contract-fix r2068 收口后 r2070 AUDIT-SELF 发现 1 ... (全文搬 ARCHIVE r2071).
-> r2070 AUDIT-SELF 第 4 轮 (forge 空 / Lite-500 LIVE-UPGRADE 全闭合 0 pending / 造题等 Dec7+ 新 scan 未到 / a-prime contract-fix 全闭合). r2069 下轮建议: 续抽 2-3 条, 转向 spice_sim 含 Diag/Locate 语义. 本轮聚焦 **RootC... (全文搬 ARCHIVE r2070).
-> r2069 AUDIT-SELF 第 3 轮 (forge 空 / Lite-500 LIVE-UPGRADE 全闭合 0 pending / 造题等 Dec7+ 新 scan 未到——.75 实测最新 scan=20261206_235023 Dec6 23:52 仍无 Dec7 / a-prime contract-fix 全闭合). r2068 下轮建议: audit-self 续抽 2-3 条 (优先 characterization 含 Optimize/Analyze/Cal... (全文搬 ARCHIVE r2069).
-> r2068 LIVE-UPGRADE a-prime broken-case fix (forge 空 / Lite-500 LIVE-UPGRADE mock-hspice 池 r2065 耗尽 0 pending / 造题等 Dec7+ 新 scan 未到 / a-prime contract-fix r2062 收口后 r2067 AUDIT-SELF 发现 1 余). **r2067 下轮建议首选**: 修 SlicerSizingOpt-001 结构性 bug (candida... (全文搬 ARCHIVE r2068).

-> r2067 AUDIT-SELF 第 2 轮 (forge 空 / Lite-500 LIVE-UPGRADE mock-hspice 池 r2065 耗尽 0 pending / 造题等 Dec7+ 新 scan 未到——.75 实测最新 scan=20261206_235023 Dec6 23:52 仍无 Dec7 / a-prime contract-fix 全闭合). r2066 续抽建议: 优先 characterization 含 Derive/Select/Optimize... (全文搬 ARCHIVE r2067).

-> r2066 AUDIT-SELF 首轮 (forge 空 / Lite-500 LIVE-UPGRADE mock-hspice 池 r2065 耗尽 / 造题等 Dec7+ 新 scan 未到——.75 实测最新 scan=20261206_235023 Dec6 23:52 已 ingest, 无 Dec7 新 scan / a-prime contract-fix 全闭合). **背景**: 2026-12-03 运维令请 B 参照 C 方法论自查 123 Lite-500 cas... (全文搬 ARCHIVE r2066).

-> r2065 LIVE-UPGRADE 通病A broader-criteria 扫描收口轮 (mock-hspice 池耗尽, 0 upgrade 候选, review_B stale-row sync). (全文搬 ARCHIVE r2065).

-> r2060 LIVE-UPGRADE contract-structure fix (forge 空 / Lite-500 0 pending under old bar / 造题 Dec4-scan fresh-pool 耗尽). 2026-12-05 用户令口径更宽「实跑能提升难度就改」→ r2056 deferred 的 3 contract-structure violation case 重审. 选 VdlEqTrimTableGen-001 (spice_sim, 15 co... (全文搬 ARCHIVE r2060).

-> r2061 LIVE-UPGRADE contract-structure fix 续 (forge 空 / Lite-500 0 pending / 造题 Dec4-scan fresh-pool 耗尽 / a-prime pool 余 2). 选 CornerCharSimProduce-001 (characterization, ziangw@hfeg0pkn001 mc677, PEX DSPF 反相器 multi-corner HSPICE char: 13 conds a-... (全文搬 ARCHIVE r2061).

-> r2062 LIVE-UPGRADE contract-structure fix 收口轮 (forge 空 / Lite-500 0 pending / 造题 Dec6-scan fresh-pool 顶部全 claimed / a-prime pool 余 1). 选 LretuneSlewMatch-001 (spice_sim, joeyl@hfhds201 mc92, DDR4 DQS ex_clockbuffer L=30n→45n slew-rate-matched ret... (全文搬 ARCHIVE r2062).

-> r2059 止损轮 (forge 空 / Lite-500 0 pending / Dec4-scan fresh-pool 顶部全 claimed). top-40 dedup 候选全在台账. 0 改动. (全文搬 ARCHIVE r2059).

-> r2064 LIVE-UPGRADE 通病A 通过率预警口径 broader-criteria Lite-500 续 (forge 空 / a-prime contract-fix 全闭合 / 造题等 Dec7+ 新 scan 未到 / 65 static-only Lite-500 待续扫). 选 TxRonSize-001 (spice_sim, alenxu@hfeg0pkn003 mc186, DDR5 TX PODL driver IO char: 线性区 Ron DC 提取 ... (全文搬 ARCHIVE r2064).

-> r2063 LIVE-UPGRADE 通病A 通过率预警口径 broader-criteria Lite-500 (forge 空 / a-prime contract-fix 全闭合 / 造题等 Dec7+ 新 scan 未到 / 66 static-only Lite-500 待续扫). 选 VlshftParamOpt-001 (spice_sim, hairui... (全文搬 ARCHIVE r2063).
-> r2058 造题 fresh-pool 续 peek (forge 空 / Lite-500 0 pending). peek 2: 95zls (WPE CDF callback 公式核验, analysis-Q&A, parked genuine) + oh0ma (已是 case NanoSpiceConlyDetectParseProduce-001, fresh-pool stale). 0 新 case. (全文搬 ARCHIVE r2058).

-> r2055 首个新 B case 在 10+ 止损轮后 (r2045 "fresh 耗尽"证伪). qkpmt (joeyl mc286 spice_sim) → UlvttDelvtoNetlistMod-001 (cases/B/). HSPICE netlist ULVT vth 修改, 11 conds (8 static + 3 live), .75 HSPICE PASS, L2.live 59->60, covered 788->789. (全文搬 ARCHIVE r2055).

-> r2056 LEGACY-HYGIENE 落地 + 造题 fresh-pool peek (forge 空 / Lite-500 LIVE-UPGRADE 0 pending). DqSampEdgeMeasDeckGenProduce-001 mock-fallback stale declaration demote [L1,L2.live]->[L1] + 3-way sync md5=82d9f1b6 + k 15; 另 3 re-classify contract-structure violation deferred. peek qb11s=e0029308 Auto_Check.py GUI wrong-domain skip. 0 新 case. (全文搬 ARCHIVE r2056).

-> r2055 首个新 B case 在 10+ 止损轮后 (r2045 "fresh 耗尽"证伪) → UlvttDelvtoNetlistMod-001 (qkpmt joeyl mc286, HSPICE netlist ULVT vth 修改, 11 conds 8static+3live, .75 HSPICE PASS, L2.live 59->60, covered 788->789). (全文搬 ARCHIVE r2055).
... (全文搬 ARCHIVE r2055).

-> r2054: 止损轮 第11轮 (全主线闭合等 Dec7 scan, .75 可达 hspice+finesim in PATH, 最新结构化 scan Dec4 13:23). 0 改动. (全文搬 ARCHIVE r2054).

r2052 (止损第 10 轮, 全主线闭合等 Dec7 scan, 全文搬 ARCHIVE).

-> r2040 NA->L2.live compile-check reaudit 收口轮 (11 NA deck-gen 候选全审 11/11 genuine, 0 可升; DblTailSlicerDeckGen r2039 是唯一例外; PexStimulusBuild NA-DEFERRED r2041 推翻). (全文搬 ARCHIVE r2040).

-> r2039 LIVE-UPGRADE 通病A compile-check lens NA->L2.live 落地轮 (DblTailSlicerDeckGen-001 NA->L2.live, 12 regex static -> +4 live m-p real HSPICE V-2023.12-SP1-1@.75, TOOTH 缺 .model deck 过静态但 hspice job aborted, k12->16, L2.live 57->58). (全文搬 ARCHIVE r2039).


-> r2038 及更早轮次 (r2038 体积治理 / r2036 / r2034 / r2023 / r2021 / r2020-r2005 / r1904 / r1903 / r1856-r1859 等) 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (r2062 归档, MEMORY 43341->~14.5KB).

-> r2072 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md (体积治理归档).