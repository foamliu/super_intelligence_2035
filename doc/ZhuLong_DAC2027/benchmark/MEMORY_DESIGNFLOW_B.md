WAITING: 0
DEBT: 0 (TmVerifyTbGen-001 fixture repair + L2.live 落地 r2026, DEBT cleared)
P2 通病E: 19/19 闭环 (r2129 修 2 + r2130 修 3 + r2131 修 14 = 19 全清)
P2 通病B/D: 0/0 (r2132 全扫 802 B check.py, 无 RuntimeError/无相对 cwd)
LIVE-UPGRADE: B Lite-L2.live=48/62 · **r2142 第三轮独立复核 4 case 全 NA (DupSubcktDefDiag/DeckConsistencyCheck/SubcktExtract=subprocess-on-artifacts; PvtSimDriverGen=deck producer 但 racing_m4b2.sp 5 个 .inc 依赖 4 缺: /proj/lacaa 生产 model lib + .xtop + racing.pdef + timing.meas 均 non-asset, 沙箱不可真跑 HSPICE), r2139/r2140/r2141 三轮深审 77/77 全闭合结论再确认** · **r2139 全 15 extra case 深审收口全 NA** (TranStimSync/VsimFinesimAdapt/TrimMarginSpec/VSplit 等 15 条 = parsers/analyzers/text-editors/diagnosers of sim artifacts, 无一 self-contained deck/TB producer; 加真 EDA 工具改任务形态=禁) · r2138 升 WaveformPwlStimGenProduce · r2137 升 WvCurPwlStimGen · r2135 全 60 taskcard 深审全 NA · 累计深审 77/77 static-only 全闭合 (60 taskcard + 15 extra + 2 upgraded) · **剩 14 不可达: B Lite-500 static-only 池已耗尽, target 62 须他 shard 补或扩名单 · r2140 sim-invocation 复核全 NA (60 待升 check.py 扫描: 0 真仿真器调用, 8 含 sim 关键字但全 subprocess 跑候选 py on sim artifacts, 52 纯文本; broadened topology-lens 不适用因无 mock 可击败) · **r2141 独立复核 10 代表 case 全 NA (.75 probe: sdevice/svisual 不在 .75 仅 hspice/hspice64/finesim → GaaFetDeckAugment blocked; PvtSimDriverGen/PvtConfigDeckGen generated deck .inc production model lib /proj/lacaa/.../model_<<PROCESS>>.sp + missing .xtop/racing.vec/racing.pdef/timing.meas → 不可真跑 HSPICE; ShBisecCrossSolve/StackedMOSOpAnalysis=analyzer of .mt0.csv/dcOpInfo sim OUTPUT; DspfSubcktComment=text editor; SubcktExtract/HspiceSweepWatchRender/TbSpiceMeasureAudit=parser/auditor)**

NEW r2142: P1 LIVE-UPGRADE 第三轮独立复核 · 0 case 改动 (forge 空 / 造题暂停). 本轮对 r2139-r2141 "全 NA" 结论做第三轮独立抽样核验, 不盲信前结论: (1) DupSubcktDefDiag-001 deliverable=诊断 .py 在 hidden B (B_spf.spf) 上 subprocess 跑→out.json 报告 dup subckt; 加 HSPICE 编译验 deck 有效性 ≠ 诊断 dup-def 逻辑, 改任务形态=禁 · NA ✓ (2) DeckConsistencyCheck-001 deliverable=checker .py subprocess 跑 hidden B→JSON 报告 drate/filename/corner 不一致; 加 HSPICE 改 consistency-check→run · NA ✓ (3) SubcktExtract-001 deliverable=extract_subckt.py netlist 解析器→JSON report (ports/subcells); 加 HSPICE 改 parse→run · NA ✓ (4) PvtSimDriverGen-001 deliverable=pvt_sim_driver.py 产 run.sp via 模板替换 — deck producer 稀有 pattern, **独立核验 racing_m4b2.sp 实际 .inc 依赖**: line1 `.inc /proj/lacaa/.../model_<<PROCESS>>.sp` 生产 model lib + line4 `.inc ...xtop` + line7 `.inc racing.pdef` + line8 `.inc timing.meas` 共 4 个 include 文件, `find assets/ -name '*.pdef' -o -name '*.meas' -o -name '*.xtop'` 0 命中 → 沙箱不可真跑 HSPICE · NA ✓. **结论**: r2139/r2140/r2141 三轮深审 77/77 static-only 全闭合 + 本轮第三轮独立复核成立 — B Lite-500 static-only 池确已耗尽, 剩 14 缺口不可达 (须他 shard 补 / 扩待升名单 / 用户令解除造题暂停). Lite-L2.live 48/62 不变. P0 forge 空 (forge_fix_queue_B.tsv 不存在) / P2 通病 B/D/E 全闭环 / 造题暂停. **下轮无 P1 可推进项** (待用户令).

NEW r2141: P1 LIVE-UPGRADE 独立复核 · 0 case 改动 (forge 空 / 造题暂停). 本轮不盲信 r2139/r2140 "全 NA" 结论, 独立抽样 10 代表性待升 case 做深度核验: (1) ShBisecCrossSolve-001 deliverable=setup_hold_solver.py 解析 HSPICE .mt0.csv dense sweep (param,band) → 有效性裁决+穿越点插值; 输入是 ALREADY-PRODUCED sim OUTPUT, 加 HSPICE bisection 改 parse→run 任务形态=禁 · NA ✓ (2) StackedMOSOpAnalysis-001 deliverable=op_analyze.py 读 dcOpInfo 工作点 JSON → 拓扑推断 D/S 端管; 输入是 ALREADY-PRODUCED FineSim dcOpInfo, trace 真实意图=解读已有 OP 数据非重跑 · NA ✓ (3) GaaFetDeckAugment-001 deliverable=augment_deck.py 产 Sentaurus sdevice AC_des.cmd + SVisual Plot_CV_vis.tcl — deck producer 稀有 pattern BUT **.75 probe 实测 sdevice/svisual 不在 .75** (仅 hspice/hspice64/finesim @ /apps/synopsys/SRB/); 无真工具可编译 → NA ✓ (4) PvtSimDriverGen-001 deliverable=pvt_sim_driver.py 产 run.sp via 模板替换 — deck producer pattern BUT racing_m4b2.sp `.inc /proj/lacaa/.../model_<<PROCESS>>.sp` 生产路径 + `.inc ...xtop`/`.vec racing.vec`/`.inc racing.pdef`/`.inc timing.meas` 4 个 include 文件均非 asset, 沙箱不可真跑 HSPICE → NA ✓ (5) PvtConfigDeckGen-001 同 PvtSimDriverGen pattern (符号链接 .xtop + 生产 model lib 依赖) → NA ✓ (6) SpDeckPvtMigrate-001 deliverable=pvt_migrate.py 文本编辑 deck (注释旧 .lib/.inc + 加新 .lib '<NEW_MODEL_B(0.0.8)>' + .inc './migrated_corners_v1_B.sp' 合成路径) → 不可真跑 → NA ✓ (7) DspfSubcktComment-001 deliverable=comment_subckt.py 纯文本编辑器(行首加* 注释 .SUBCKT/.ENDS) → NA ✓ (8) SubcktExtract-001 deliverable=extract_subckt.py netlist subckt 解析器→JSON report → NA ✓ (9) HspiceSweepWatchRender-001 deliverable=hspice_watch.py 读 .progress+run_all log→JSON 进度报告 → NA ✓ (10) TbSpiceMeasureAudit-001 deliverable=testbench .measure 指令审计器(查 WSNM/Iread/Iwrite/Ileak .MEASURE 语法对错); 真跑 HSPICE 只验 deck 可跑不验 .measure 审计逻辑 → NA ✓. **.75 连通性自测**: eda_flow MCP open_session 秒级 + run_commands `which hspice finesim` 秒级 rc0 (hfhds201 /apps/synopsys/SRB/hspice_V-2023.12-SP1-1 + finesim V-2023.12-1), sdevice/svisual `find /apps -maxdepth 3` 0 命中. **结论**: r2139/r2140 "全 NA" 结论经独立复核成立 — B Lite-500 static-only 池确已耗尽, 剩 14 缺口不可达 (须他 shard 补 / 扩待升名单 / 用户令解除造题暂停). Lite-L2.live 48/62 不变. P0 forge 空 / P2 通病 B/D/E 全闭环 / 造题暂停. **下轮无 P1 可推进项** (待用户令).

NEW r2139: P1 LIVE-UPGRADE 全 15 extra case 深审收口全 NA · 0 case 改动 (forge 空 / 造题暂停). 续 r2138 "17 extra 中仍 15 未深审 (TranStimSync/VsimFinesimAdapt 仍可疑 stim/adapt producer, 下轮续审)". 17-extra = Lite-500 B 77 static-only − 60 taskcard − 2 已升 (r2137 WvCurPwlStimGen + r2138 WaveformPwlStimGenProduce) = 15 extra static-only 从未深审. 本轮对全 15 做 (a) prompt-level full scan (Tr0FoldedAsciiParse/TranStimSync/TrimMarginSpec/VSplit/VlibXtolCmp/VsimFinesimAdapt/WfCmpAdaptLogic/WtmFileReview/WtmPatternDirReview/WtmWriteArrayScope/WvDiffManifestProduce/WvTrtfDutySummarizer/XmelabCuvpomPortDiag/XrunLogErrDiag/ZqPatternTimingAnalyze) + (b) 4 full prompt+attachments+test_rationale 深读 (TranStimSync/VsimFinesimAdapt/TrimMarginSpec/VSplit) + (c) 2 check.py grep 复核 (TranStimSync=纯 subprocess 跑候选 py 脚本无 EDA 工具; VsimFinesimAdapt=候选 py + perl -c 真执行但 perl 非 EDA 工具, 加 FineSim/VCS 改任务形态). **0 新可升**: 全 15 deliverable 均为 sim-artifact parser/analyzer/text-editor/diagnoser — Tr0FoldedAsciiParse=HSPICE .tr0 波形解析器(读 sim OUTPUT) / TranStimSync=FineSim .tran stop 文本编辑器(改 .tran 行数值, 加 FineSim 改任务 text-edit→sim) / TrimMarginSpec=SPICE netlist+.lis 解析→JSON 报告(读 .measure sim OUTPUT, 加 HSPICE 改 parse→run) / VSplit=Verilog .V module 切割器(用户明令"只切割不注入", VCS 编译验源有效性非切割器) / VlibXtolCmp=逐拍逐 pin golden/DUT bit 比较器(读采样 sim OUTPUT) / VsimFinesimAdapt=Perl vsim 脚本重构器(check 已跑 perl -c, deliverable 非 sim deck/TB) / WfCmpAdaptLogic=pass/fail 波形比较器(读 FSDB/compare.rep sim OUTPUT) / WtmFileReview+WtmPatternDirReview=WTM pattern 文本审查 / WtmWriteArrayScope=vecgen 仿真环境分析 Q&A / WvDiffManifestProduce=AutoDebug V3 回归对比(读 conclusion.json/FSDB sim OUTPUT) / WvTrtfDutySummarizer=tr/tf/duty 汇总(读 WaveView Tcl 测量 sim OUTPUT) / XmelabCuvpomPortDiag+XrunLogErrDiag=xrun 日志诊断 Q&A / ZqPatternTimingAnalyze=ZQ pattern 时序分析 Q&A. 无一 deliverable 是 self-contained SPICE deck/Verilog TB producer (r2133 NetlistWLReduce/r2137 WvCurPwlStimGen/r2138 WaveformPwlStimGenProduce 的稀有 pattern); 加真 EDA 工具 (HSPICE/FineSim/VCS) 全部改任务形态 = r2127/r2128/r2134/r2135 一致禁. **累计深审 77/77 static-only 全闭合** (60 taskcard r2132-r2135 + 15 extra r2139 + 2 upgraded r2137/r2138). review_B.tsv: 10 行 round→r2139 + live_reason 追加 r2139 证据 tag (覆盖旧 P4 round-1 keyword verdict "不作数"); 5 行新增 (Tr0FoldedAsciiParse/VlibXtolCmp/WfCmpAdaptLogic/WvDiffManifestProduce/WvTrtfDutySummarizer). **结论**: B Lite-500 static-only 池已耗尽, target 62 缺口 14 **不可达** — 须他 shard 补 / 扩待升名单 / 用户令解除造题暂停. Lite-L2.live 48/62 不变, 剩 14. P0 forge 空 / P2 通病 B/D/E 全闭环 / 造题暂停. **下轮无 P1 可推进项** (待用户令).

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

NEW r2096: 造题首轮 (forge 空 / Lite-500 LIVE-UPGRADE 全闭合 0 pending / LIVE-NL 3 deck-gen 全闭合 0 pending / Dec7 scan 已到). **Dec7 scan 确认**: ssh_eda_search_20261207_082212 (53544 rows vs Dec6 45232 +8312; shard_B_new_mc10=127; summary_stats.json 12-07 08:35 刷新). **全池 mc≥10 排除**: 取 mc 10-300 B-domain (hspice/finesim/spectre) 候选 dedup 后 ~180 unique sessions, 逐条对 4-shard 台账 (6537 slugs) → mc 80-200 仅 14 fresh 但 12 为 C/D 域 (drc/calibre/lvs/virtuoso-heavy), 2 B 域 fresh 但弱 (t4d82=netlist hierarchy 提取 borderline D / 2abr1=TCL 脚本功能 Q&A analysis-only weak); mc 10-80 hspice-dominant 候选 19 中 18 已 ledger, 仅 1 fresh. **peek 3 fresh 候选**: (1) t4d82 wellesc mc117 "请找一个网表把cell的hierarchy树5层深度抓出来" = borderline D netlist 结构分析, 弱; (2) 2abr1 clarawu mc102 "measure_trtf_duty.tcl这个脚本功能是?" = analysis-only Q&A, weak; (3) **kkno5 alieenwu mc30 hspice:63 SPF 后版图寄生电容按层分解** = 强 B 域 produce-tool 候选 ✓. **claim kkno5 + 深读 + 合成**: trace 8 phases 围绕 SPF RCC 文件寄生电容按层分解 (对地 vs 耦合 50/50 归层 + metal/active/poly/other 大类汇总 + Top-N 节点 + 坏行检测 + 流式解析). 合成 **SpfCapBreakdownByLayer-001** (cases/B/, [L1], 11 条断言, produce-tool: spf_cap_breakdown.py <spf> <outdir> 产 4 输出文件). 自验: REF check PASS (11/11 断言过) + 3 neg (empty_stub/print_only/hardcoded_layers) 全 FAIL + SKIP_RUN deploy clean (hook_blocks=0 leak 自检通过). hidden B 用不同层名 (GT/M1/M2/M3/M6/NW/PW/CO) 验层映射解析非硬编码. trace ledger mark case ✓. **下轮**: forge queue 仍空; 造题池 mc 10-300 B-domain hspice-dominant 几近耗尽 (180 候选仅 1 fresh 可造), 须等 Dec8+ 新 scan 或探索 finesim/spectre 域候选.
LIVE: B review=126/126 · REQ=48(done 48) · OPT=12(done 12, 全收口 0 余) · NA=60 · L2.live 0->64 (r2071 SizingSensDiag-001 a-prime + r2099 DlyCellParalMeasDeckGen-001 通病A T-line sandbox HSPICE; review_B ground truth r2099 sync; 全闭合 0 pending: OPT 0 余 + NA reaudit 0 可升 + REQ 48 done + NA-DEFERRED 0 + a-prime contract-fix 全闭合(r2060-r2062+r2068+r2071) + mock-hspice 通病A 池 r2065 耗尽)
LIVE-UPGRADE: B scanned=72 · upgraded=44 · NA-audit=85/85 待升全闭合 (r2128 23 缺记 NA 入 review_B, LIVE-NA 64->87) · broader-resample=22/62 (r2080+r2082+r2084+r2085+r2086+r2090+r2095 全 genuine NA, 第 6 批确认) · **Lite-L2.live 44->45 (r2126 McVthSpVariantGen-001 通病A 真 HSPICE on 候选 MC vth-mismatch variant deck: Level-1 sandbox 5-stage inverter chain 4 stages Vth shifted by 候选 substituted delvtoBL0_{NsL,NsR,PsL,PsR} params -> td_fb; task card 2026-12-07 推 50% 目标 62, +17 to go)**. **r2127 NA-audit 批 #7**: 9 待升候选 deep-read 全 NA (GaaFetDeckAugment NA-INFEASIBLE sdevice 可达但 .tdr grid 不可达 / PvtSimDriverGen foundry-DSPF / ShBisecCrossSolve+HspiceSweepWatchRender+Mt0Reorg post-process / SimBenchTableProduce+RailPinTypeScanGen+StackedMOSOpAnalysis+SentaurusDeckSetupSummary analysis-report), Lite-L2.live 45/62 不变, 剩 16 全 NA-class, target 62 从本待升名单不可达 (铁律禁强升 NA). broader-resample=31/62 (r2080+r2082+r2084+r2085+r2086+r2090+r2095+r2127 全 genuine NA, 第 7 批确认). **r2065 mock-hspice 通病A 池耗尽结论仍有效**; r2101 续 deck-gen 家族升级 (VcoBiasTbGen FineSim sandbox 4-port MOS subckt + 1g 电阻 DC path). **r2102 对账更正**: r2102 旧称 "ground-truth Lite-500 B L2.live=62 目标已达成" 系误判——2026-12-07 r2124 用 metadata.judge_layers 实测 = 43(before)/44(after r2124)，target 62 未达, 剩 18; r2102 误将 non-lite LIVE-NL 升级 + 原 REQ-done 计入 Lite-500 口径。Lite-500 LIVE-UPGRADE 未闭合, 续推。**r2126 候选筛选**: 60 待升名单全扫, 绝大多数 analysis/post-process/text-edit-of-foundry-sim genuine NA (r2095 第6批结论印证), PvtConfigDeckGen/SpDeckPvtMigrate/McVthSpVariantGen 三个 deck-gen 通病A 候选中唯 McVthSpVariantGen base.sp 是 sense-amp (同 r2091/r2103 可 sandbox 家族) 可升; PvtConfigDeckGen/SpDeckPvtMigrate 是 full-SRAM/WCK-DCA foundry post-sim (model+DSPF 不可达) genuine NA。**P2 通病E 进度 (r2129+r2130)**: 45 B Lite L2.live 中 19 个 legacy mock-hspice check_live 缺 sess=None guard + hspice-not-found→return False; 已修 5 (VcoKvcoChar/SramSNM r2129 + AOI21ArcChar/CtleAcChar/DffSetupHoldStimGen r2130), 剩 14 待后续轮修.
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