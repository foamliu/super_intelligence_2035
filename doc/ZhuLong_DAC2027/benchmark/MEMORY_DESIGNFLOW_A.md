WAITING: 0（r1747: 交付 EDA-Eval-DesignFlow-PtSdfAnnotFakeParse-001 (pnr_signoff L1) · ce9b2 DEBT 收口单轮闭环. ce9b2=1795672473238_ce9b2 e0046913@hfeg0plg90 mc75 pnr_signoff(PT SDF-mode STA), 165msg/1.1MB, CXDP_STA_v1.0 pa_cpu_merged_top try-run SDF 模式 session. U@11 原话「最开始的sta_qa_result 里的 SDF annotation = 100% 是假的——它并非独立从 PT log 解析，而是来自 parse_rate 函数的一个危险默认值。因此我改进了此脚本，重跑了sdf模式，评估本次sta结果」. trace 演化出 4 个独立检查点: ① read_delay 阶段 13 条 PTE-015 'Net delay from pin <src> to pin <dst> ... (PTE-015)'(全 mbist_clk_or_jtag_tck clock-mux cell net-delay 注释失败) + ② run_qa 阶段 CMD-006 'ambiguous command report_annotated matched 4 commands'(10_qa.tcl 用歧义前缀 report_annotated) + ③ CXDP-WARN 'can not find channel named _fd'(catch 吞掉 report_annotated 失败后 $fd 损坏) + ④ sta_qa_result 'PASS: SDF annotation = 100%' FAKE(parse_rate 危险默认值). 修复后用 report_annotated_delay -summary / report_annotated_check 输出真实 annotated_check 表(6 arc setup 114000/hold 114000/recovery 39277/removal 39277/mpw 453458/period 12, total 760024 全 annotated, 0 NOT). 抽 PT SDF log + QA fake-annotation 检测分析器为自包含 L1 produce-task(CLI <pt_sdf_log> <qa_result>->stdout JSON, 独立解析 PTE-015 count+target pins+家族分类 + CMD-006 检测 + _fd 错误检测 + report_annotated_check 表(6 arc Total/Annotated/NOT_Annotated + total 自洽) + QA violation counts + RESULT + 关键 sdf_annotation_verified 判定[有表+全 annotated+无 CMD-006 => verified=true; 无表+CMD-006+qa 100% => fake=false]). 与 r1738 区别: r1738=read_sdc SEL-005, 本=read_delay SDF PTE-015 + run_qa CMD-006 + parse_rate fake-100% + annotated_check 表, 不同 PT 阶段不同 code 家族不同解析逻辑; 与 r1744 区别: r1744=link_design LNK-005/LNK-043 blackbox, 本=read_delay/run_qa PTE-015/CMD-006/fake-annot, 不同阶段; 与 r1745 区别: r1745=xrun_check 批次报告, 本=PT SDF log+QA report, 不同工具不同格式. A(可见)=A_sta_pre_SDF_ssgnp_v0p675_0c.log+A_sta_qa_result.txt(13 PTE-015 全 mbist + CMD-006 + _fd 错误 + 无表 + vio_hold=100000 + "SDF annotation = 100%" FAKE). B(隐藏)=B_sta_pre_SDF_ffgnp_v0p825_125c.log+B_sta_qa_result.txt(9 PTE-015[8 mbist+1 other reset_sync, other=1 防硬编码] + 无 CMD-006[含 benign Info 'report_annotated_check' 须不误判] + 无 _fd 错误 + 有 annotated_check 表[setup 98000/hold 98000/recovery 31000/removal 31000/mpw 380000/period 10, total 638010 全 annotated] + 1 畸形 'Net delay could not be annotated. (PTE-015)' 行须排除 + vio_hold=87531≠100000 + "SDF annotation = 100%" verified). check.py 25 条独立断言(subprocess 真跑候选 on B log+qa, check 用 split/substring+手动单引号提取独立重算全部字段与参考解 compiled-regex 不同策略防硬编码; 含 pte015_count==9≠13/pte015_pins line 集/by_family other=1≠0 自洽/cmd006==false(benign Info 不误判)/fd_err==false/annotated_check_present==true/6 arc 各 total==B(98000/98000/31000/31000/380000/10 均≠A)/total 638010 自洽+not_annotated==0/sdf_annotation_verified==true(B 表+全annot+无CMD006; A CMD006+无表=>fake false 防硬编码)/qa verdict PASS/vio_hold 87531≠100000+max_tran 892≠1457/basenames/确定性 3 次). L1 by construction(纯文本 log+qa 解析, .75 沙盒无 PT, 工具约束非难度降级, 同 r1738/r1744/r1745 同款). 自验: ref check()->True + 4 negative(empty_shell/hardcode_A/naive_grep_pte/drop_annotated_check_table)全FAIL->NEG_SELFTEST_OK + §4.9退化提交3种(空壳/print期望A/删核心)全FAIL + SKIP_RUN=1结构合法(attachments copied, workdir leak自检通过, 0 check.py/reference/hidden泄漏) + test字段与check.py字节级IDENTICAL sha256_16=0a9b51ecaf51ccfa + k_check==k_rationale==25. 台账 ce9b2 claim->case, covered 581->582. fullscan 用户令(#1-#3)已闭合 r1722/r1735(数据源枯竭稳定 since r1722), 本轮未重扫. scan 不变 + summary_stats 不变 + scansync 一致 + nonlite 469/469 不变 + Lite 116/116 不变 + changes.tsv A 0 改(新case不改既有check.py). 0 改既有 check.py/0 碰别 shard/0 碰 jsonl/0 降断言. PAPER_SKIP(no latexmk). 详 daily §r1747.）
→ r1747 详块见 daily_A_2026-11-30.md §r1747
WAITING: 0（r1746: 0 case 交付 (DEBT:1) · ce9b2 FRESH 候选发现 + 完整深读 + 蓝图落盘, 合成让位 time budget. ce9b2=1795672473238_ce9b2 e0046913@hfeg0plg90 mc75 pnr_signoff(PT SDF-mode STA), 165msg/1.1MB, CXDP_STA_v1.0 pa_cpu_merged_top try-run SDF 模式 session. 候选发现: fullscan 用户令(#1-#3)已闭合 r1722/r1735(041358 真重跑距今 ~4.5h, 数据源枯竭稳定), 本轮任务卡要求做 1 case. mc≥30 A-domain-pure 全 touched(r1735 确认), 本轮扫 mc10-100 A-domain-pure(过滤 vcs/verdi/dc_shell/pt_shell/innovus/formality/design_compiler/primetime + 排除 virtuoso/drc/calibre/hspice/spectre/maestro), 31 unique 候选去重后 4 FRESH: ce9b2(mc75 PT SDF)/zycdp(mc62 PT)/icvmf(mc57 PT)/2vff9(mc10 verilog). 选 ce9b2(mc 最高, PT SDF 子任务). scp 1.1MB RC=0 + 完整深读完成. U@11 原话「最开始的sta_qa_result 里的 SDF annotation = 100% 是假的——它并非独立从 PT log 解析，而是来自 parse_rate 函数的一个危险默认值。因此我改进了此脚本，重跑了sdf模式，评估本次sta结果」. trace 演化出 4 个独立检查点: ① read_delay 阶段 13 条 PTE-015 'Net delay from pin ... to pin ...' read_sdf net-delay 注释失败(全 mbist_clk_or_jtag_tck clock-mux cell) + ② run_qa 阶段 CMD-006 'ambiguous command report_annotated matched 4 commands (report_annotated_check/delay/parasitics...)'(10_qa.tcl 用了歧义前缀) + ③ CXDP-WARN 'can not find channel named _fd'(catch 吞掉 report_annotated 失败后 $fd 损坏) + ④ sta_qa_result 'PASS: SDF annotation = 100%' 是 FAKE(parse_rate 危险默认值, 非 PT log 独立解析). 修复后用 report_annotated_delay -summary / report_annotated_check 输出真实 annotated_check 表(6 arc 类型 setup 114000/hold 114000/recovery 39277/removal 39277/mpw 453458/period 12, total 760024 全 annotated, 0 NOT). 抽 PT SDF-mode log + QA report 分析器为自包含 L1 produce-task(CLI <pt_sdf_log> <qa_result>->stdout JSON, 独立解析 PTE-015 count+target pins+家族分类 + CMD-006 检测 + _fd 错误检测 + report_annotated_check 表(6 arc Total/Annotated/NOT_Annotated + total 自洽) + QA violation counts + RESULT + 关键 sdf_annotation_verified 判定[有表+全 annotated+无 CMD-006 => verified=true; 无表+CMD-006+qa 100% => fake]). 与 r1738 区别: r1738=read_sdc SEL-005, 本=read_delay SDF PTE-015 + run_qa CMD-006 + parse_rate fake-100% + annotated_check 表, 不同 PT 阶段不同 code 家族不同解析逻辑; 与 r1744 区别: r1744=link_design LNK-005/LNK-043 blackbox, 本=SDF annotation 质量. 蓝图完整(A/B 骨架+19 断言+4 negative 规划落 trace_deepreads/ce9b2_pt_sdf_annotation_parse.md). 合成让位本轮 time budget(候选搜索+深读 scp+4 轮 trace 解析占 ~33min, 强行合成恐触质量闸门), DEBT ETA next round ≤25min(蓝图完整无需重读, A/B 骨架已定). 台账 ce9b2 claim->deepread. covered 580 不变. fullscan 用户令(#1-#3)已闭合 r1722/r1735(041358 scan 仍最新, 距今 ~4.5h 窗口), 本轮未重扫(窗口过短且枯竭已百次确认, 非未扫描). scan 不变 + summary_stats 不变 + scansync 一致 + nonlite 469/469 不变 + Lite 116/116 不变 + changes.tsv A 0 改(本轮 0 case). .75 REACH_OK hfhds201(open_session 秒级+run_commands 秒级+ssh hfeg0plg90 scp ce9b2 1.1MB RC=0+close 待). 0 改既有 check.py/0 碰别 shard/0 碰 jsonl/0 降断言. PAPER_SKIP(no latexmk). 详 daily §r1746.）
→ r1746 详块见 daily_A_2026-11-30.md §r1746
WAITING: 0（r1745: 交付 EDA-Eval-DesignFlow-XrunBatchReportParse-001 (eda_other L1) · 4kc2g FRESH 候选发现并单轮闭环. 4kc2g=1792666841686_4kc2g wellesc@hfeg0plg17 mc370 eda_other(verilog:1131/cadence:320/lvs:102/drc:47/calibre:37), 243msg/1.2MB, wellesc verilog_lib_trans_v1 xrun_check 批次编译检查 session. 候选发现: top A-domain mc≥400 全 touched(确认 r1735 枯竭), mc30-400 扫 60 去重后仅 1 FRESH=4kc2g(其余 59 全 touched 跨 4 shard), 池枯竭稳定 but 4kc2g 可造. U@0「xrun_check 报告 overall=False modules=5, 这个检查结果是都有问题吗」+ U@14「请帮我把项目 verilog lib 转换的最后 xrun 检查, 修复」. trace 演化出 4 失败家族: [XRUN-ENV] 环境/工具层失败(非零退出+无 *E, code=255 RedHat 6.9 unsupported) + [XRUN-OS] OS 兼容拒绝 + ncvlog *E,COFILE mod__all.sv 缺失 + xmvlog *E,NOTDIR `CDLYW 未定义(61 条, +define+CDLYW=1 修复). 抽 xrun_check 批次报告分析器为自包含 L1 produce-task(CLI <report.txt>->stdout JSON, parse header run_id/converted_check/overall_ok + per-module ok/stage/n_err + reason 家族分类[XRUN-ENV]/[XRUN-OS]/*E,CODE + aggregate n_modules/n_ok/n_fail/by_category). A(可见)=A_xrun_check_report.txt 忠实重建(run_id d170/converted_check=6/6 module: 2 XRUN-ENV+1 XRUN-OS+1 COFILE(ncvlog)+1 NOTDIR(xmvlog n_err=61)+1 ok=True, 全 L1); B(隐藏)=B_xrun_check_report.txt 全异(run_id b504/converted_check=4/4 module: 1 ILLPRI(xmvlog stage=L2 n_err=3, A 无 L2 无 ILLPRI)+1 XRUN-OS+1 COFILE(ncvlog)+1 ok=True[AF_nor3Yx1 在 B ok=True 但 A ok=False 防背题]; B 无 XRUN-ENV/NOTDIR, A 无 ILLPRI/L2). check.py 16 条独立断言(subprocess 真跑候选 on B, check 用 split/substring+manual token walk 独立重算全部字段与参考解 compiled-regex 不同策略防硬编码; 含 header run_id/converted_check/overall_ok/n_modules==converted_check 自洽/n_ok/n_fail/n_ok+n_fail 自洽/m0 stage=L2 n_err=3 ILLPRI xmvlog/m1 XRUN-OS first_line 含 RedHat ref_path 含 batch/m2 COFILE ncvlog detail 含 mod__all.sv/m3 ok=True reason 全 null/by_category 独立重算匹配/by_category sum==n_fail/by_category 三键齐全/确定性 3 次). L1 by construction(纯文本 report 解析, .75 沙盒无 xrun, 工具约束非难度降级, 同 r1732/r1738/r1741/r1742/r1744 同款; 与 r1741 区别: r1741=raw ncelab sim log *E 行, 本=xrun_check 批次报告 header+per-module+reason 分类, 不同格式不同分类逻辑; 与 r1732 区别: r1732=build inout stubs, 本=parse report). 自验: ref check()->True + 3 negative(empty_shell/hardcode_A/naive_grep)全 FAIL->NEG_SELFTEST_OK + §4.9 退化提交(空壳/print 期望 A/删核心分类)全 FAIL + SKIP_RUN=1 结构合法(A 579->580, attachments copied, workdir leak 自检通过, 0 check.py/reference/hidden 泄漏) + test 字段与 check.py 字节级 IDENTICAL sha256_16=43782d0a50cbab4d + k_check==k_rationale==16. 台账 4kc2g claim->case, covered 579->580. fullscan 用户令(#1-#3)已闭合 r1722/r1735(数据源枯竭稳定, mc≥400 全 touched 本轮再确认, 4kc2g 为 mc30-400 唯一 FRESH), 本轮未重扫(041358 scan 仍最新, 4h 窗口). scan 不变 + summary_stats 不变 + scansync 一致 + judge_layers A +1(XrunBatchReportParse L0L1) + neg-selftest +1 + nonlite 469/469 不变 + Lite 116/116 不变 + changes.tsv A 0 改(新 case 不改既有 check.py). .75 REACH_OK hfhds201(open_session 秒级+ssh hfeg0plg17 scp 4kc2g 1.2MB RC=0+run_commands 秒级+close cleaned). 0 改既有 check.py/0 碰别 shard/0 碰 jsonl/0 降断言. PAPER_SKIP(no latexmk). 详 daily §r1745.）
→ r1745 详块见 daily_A_2026-11-30.md §r1745
→ r1744 详块见 daily (archived r1744 详块到 ARCHIVE)
→ r1744 详块见 daily_A_2026-11-30.md §r1744
→ r1743 详块见 daily (archived r1743 详块到 ARCHIVE)
→ r1743 详块见 daily_A_2026-11-30.md §r1743
→ r1742 详块见 daily (archived r1742 详块到 ARCHIVE)
→ r1742 详块见 daily_A_2026-11-30.md §r1742
→ r1741 详块见 daily (archived r1741 详块到 ARCHIVE)
→ r1741 详块见 daily_A_2026-11-30.md §r1741
→ r1740 详块见 daily_A_2026-11-30.md §r1740
→ r1739 详块见 daily_A_2026-11-30.md §r1739
→ r1738 详块见 daily_A_2026-11-30.md §r1738
→ r1737 详块见 daily_A_2026-11-30.md §r1737
→ r1736 详块见 daily_A_2026-11-30.md §r1736
→ r1735 详块见 daily_A_2026-11-30.md §r1735
→ r1734 详块见 daily_A_2026-11-30.md §r1734
→ r1733 详块见 daily_A_2026-11-30.md §r1733
→ r1732 详块见 daily_A_2026-11-30.md §r1732
→ r1731 详块见 daily_A_2026-11-30.md §r1731
→ r1730 详块见 daily_A_2026-11-30.md §r1730
→ r1729 详块见 daily_A_2026-11-30.md §r1729
→ r1728 详块见 daily_A_2026-11-30.md §r1728
→ r1727 详块见 daily_A_2026-11-30.md §r1727
→ r1725 详块见 daily_A_2026-11-30.md §r1725
→ r1724 详块见 daily_A_2026-11-30.md §r1724
→ r1723 详块见 daily_A_2026-11-29.md §r1723
→ r1722 详块见 daily_A_2026-11-29.md §r1722
→ r1721 详块见 daily_A_2026-11-29.md §r1721
→ r1720 详块见 daily_A_2026-11-29.md §r1720
→ r1719 详块见 daily_A_2026-11-29.md §r1719
→ r1718 详块见 daily_A_2026-11-29.md §r1718

→ r1714 详块见 daily_A_2026-11-29.md §r1714

→ r1713 详块见 daily_A_2026-11-29.md §r1713
→ r1712 详块见 daily_A_2026-11-29.md §r1712
→ r1711 详块见 daily_A_2026-11-29.md §r1711
→ r1710 详块见 daily_A_2026-11-29.md §r1710
→ r1709 详块见 daily_A_2026-11-29.md §r1709
→ r1708 详块见 daily_A_2026-11-29.md §r1708
→ r1707 详块见 daily_A_2026-11-29.md §r1707
→ r1706 详块见 daily_A_2026-11-29.md §r1706
→ r1705 详块见 daily_A_2026-11-29.md §r1705
→ r1704 详块见 daily_A_2026-11-29.md §r1704
→ r1703 详块见 daily_A_2026-11-29.md §r1703
→ r1702 详块见 daily_A_2026-11-29.md §r1702
→ r1701 详块见 daily_A_2026-11-29.md §r1701
→ r1700 详块见 daily_A_2026-11-29.md §r1700
→ r1699 详块见 daily_A_2026-11-29.md §r1699
→ r1698 详块见 daily_A_2026-11-29.md §r1698
→ r1697 详块见 daily_A_2026-11-29.md §r1697
→ r1696 详块见 daily_A_2026-11-29.md §r1696
→ r1695 详块见 daily_A_2026-11-29.md §r1695
LIVE-NL: A review=469/469 ✅r1454 · REQ=8(done 8, 0 pending)[3 preexisting active L2.live: FindPcells/PyAetherCurDesignApi/RtlDesignScenarioBoot-001-v2 + 5 R2 done: SimMakefileVCS r1448/Digital-010 r1449/DFTTestmaxFlow r1450/DrvqaGateNetlist r1451/VCSMakefile r1453] · OPT=0 · NA=461 · L2.live(active cases/A)=15(r1452 off-by-one 已纠: 误把 retired RtlDesignScenarioBoot-001 算入). r1454 R1 收口+数据卫生(0 改 check.py): 全 469 non-Lite 三分类填满(TODO 404→0). 程序化扫 374 active TODO test: 0 direct real-EDA subprocess + 0 shell=True EDA-runner; 222 sys.executable 跑候选 Py / 10 bash|make 候选 text-log-config 或 dry-run/mock(7 borderline 逐条核验全 NA: DcDontuseGen/HierDcSynth generic runner+compile_ultra 仅描述文本 / MkfileUnknownVarFailFast make 语法验 / StaSweepCfgFix mock make / SweepMeasFix+TqvVrefreshBuild 候选 bash 文本生成 no sim bin / X4oei log summary) / 24 仅 bash -n|py_compile 语法 / 118 纯静态 → 全 NA. 数据卫生 3 处误判修正: FmRtl2RtlFlow-001 r1452 LIVE-REQ-pending-R2 → NA(retired r1035 intent-dup of FmRtl2rFlowGen-001, excluded from build_jsonl; RTL2RTL intent 已由 Lite sibling FmRtl2RtlDemo-001 L2.live 覆盖, r1452 误审 retired case) / RtlDesignScenarioBoot-001 PREEXISTING → NA(retired; active L2.live 代表=-v2) / VCSMakefile-001 LIVE-REQ → LIVE-REQ-DONE(r1453 落盘 tsv verdict 未同步). 30 retired-TODO+2 retired-NA 一并标 NA(retired excluded from build). non-Lite A review 收口(REQ 8/8 done, OPT 0, NA 461). L2.live(active)=15 不变(本轮 0 改 check.py/judge_layers/case JSON). .75 REACH_OK hfhds201 RC0 27ms. 详 daily §r1454.
LIVE: A review=116/116 ✅r1316 · REQ=7(done 7, 0 BLOCKED)[7 已L2.live: FmRtl2RtlDemo/NetCellMap/SvIntegrateGen/ViewCopyInstCount + VpsRegrErrorEngineer-001 r1319 真 vcs / TotemSC-001 r1319 真 finesim / AsyncFifoSim-001 r1321 真 VCS ref-bug-fix+TB-race-fix] · OPT=3(done 0, 全BLOCKED有结论)[FsdbVerdiInteg verdi缺·FloatPinToTop pyAether缺API·CovFMFlow fm缺] · NA=106 · L2.live 8→11 ✅r1321. **r1320 OPT 收口**: AsyncFifoSim-001 .75真VCS跑ref→TEST FAILED 3err(full-detection MSB-only bug, 应top-2-bit per Cummings)⇒OPT「no false-pos」证伪⇒升LIVE-REQ(BLOCKED待ref+TB修复, fix已.75验证3err→1err); FsdbVerdiInteg-001 .75 which verdi=absent⇒OPT-BLOCKED(infra). OPT 4/4全有结论(0升L2.live). A shard Lite-500 live-eval 收口(REQ 6 done + 1 BLOCKED / OPT 3 BLOCKED / NA 106). **freeze-removed: 2026-11-26**（§1.1 清账：2026-11-26 20:5x 用户裁定 designflow 主线/zhulong 辅线/不设等待 ⇒ 冻结窗口表述清除, WAITING 回真实值, 「等 zhulong」不再作为停手理由）. r1319 R2 落盘(2 REQ LIVE-REQ 改造, 非侵入包装+live-neg+judge_layers+sha 三方同步, §5 七项全绿; EFB 6c6608e98, changes.tsv +2 行) — 详 contract_reform_A.md §R2 落盘节 + live_eval_review_A.tsv.
→ r1318 详块见 ARCHIVE_OPERATOR_DESIGNFLOW_A.md「归档块 · 2026-11-27 r1339 瘦身 · A2」
CONTRACT: P1=4/4 L2.live PASS(A) ✅r1274+r1277+r1292regression(全 8 L2.live case check_live(ref) on .75 PASS: FindPcells/PyAetherCurDesignApi/RtlDesignScenarioBoot-001/-v2/FmRtl2RtlDemo/NetCellMap/SvIntegrateGen/ViewCopyInstCount) · P2=2/2 T1 + 2/2 T2 ✅r1275 T1(NetCellMap-001+SvIntegrateGen-001 route .75 real vcs/vlogan)+r1291 T2(FmRtl2RtlDemo-001 route .75 real vcs L2.live)+r1292 T2(FloatPinToTop-001 自决=stays L1 infra-honest: .75 pyAether 沙盒实测 dbCreateLabel/dbGetInstByName/dbGetPinShapes 不存在, 参考解 _pyaether_pin_float 引用这 3 个不存在 API → pyAether 路径无法真跑, check.py 已声明 L1-boundary mirroring CTLEAether-001, 加 check_live 要么误杀正解(强探针)要么无牙(弱探针), 故留 judge_layers=[L0,L1]) · P3=585/585 ✅r1272(8 L2.live+577 L0L1) · P4=122 A-owned ✅r1273(T1=2/T2=2[1 L2.live r1291 + 1 L1 r1292]/T3=117). pilot 12 中 PowerFillMergeGen-001+RsCalcChkPtGen-001 实际在 cases/C domain=layout_virtuoso ⇒ 归 C(指南表 A 系误标). P2 详 r1275: 2 T1(NetCellMap cond j vcs / SvIntegrateGen cond h,i vlogan+vcs) 非侵入包装(原 check→_check_static_impl 一字不动 + check_static 收口三元组 + check_live route .75 + check 兼容), case JSON judge_layers=[L0,L1,L2.live]+test sha 同步, 2 negative_selftest 改用 check_static 三元组(r1274 pilot 同款 stale 修). .75 可达: eda_flow MCP open_session 秒级 + vcs/vlogan @ /apps/synopsys/SRB/vcs/R-2020.12/bin + smoke RC=0 simv 产 license OK. 自验: check_static(ref)全PASS + check_live(ref)全PASS on .75(NetCellMap 6 B_MODS 真 elaborate / SvIntegrateGen 真 vlogan+vcs 产 simv) + negatives 全 FAIL 4-distinct{NetCellMap b,e,h,i / SvIntegrateGen c,d,e,m} + teeth(NetCellMap 注入 .NONEXIST_PORT_ 端口: mock 静默过 / 真 vcs Error fewer port connections FAIL). P1 详 r1274(4 A pilot FindPcells/PyAetherCurDesignApi/RtlDesignScenarioBoot-001/-v2). P3 详 r1269+r1271+r1272. P4 详 r1273. 🚫 未改 断言/strictness/prompt/assets/hidden/别 shard
LITE_FIX: A=116/116 green ✅ · P0 余 0(A 自身) · 本轮 0 fix+3 spot-check(VcdToFsdbMigration-001/SyncManifestCheck-001/DelayCellParamGen-001 全 0-fix TRUE-GREEN L0-L5=111111 PASS, trio 全 3-distinct no-DEBT); buckets 344/30/124/2[strict_green/fixed/runtime_pending/cross_shard, retired=0] vs r1267 344/30/125/1(r1267 后 3 新提交 C#r1202+D#r1439+B#r1256-followup 均 0-status-change, B 1gv→cross_shard OtaAcReport 被 C touch flag 重分类 非 progress 非 regression). per-owner A 116g / B 124gv+2cross_shard / C 20p0f+109g+7p1f+1p3f=137[28 fixed 待 promote] / D 119g+2p1f=121[2 fixed 待 promote]. cross-shard OPEN: PUvddSweep-001+OtaAcReport-001(B) 待 B resolve; OpampChar-001(B) hung 99r. 🚫 未降断言/未改 prompt/未改 check 逻辑/未碰 jsonl/未碰别 shard case/reference · 清单 md5=f7816ef4137353904e40a1a3b01fb3ae
→ r1717 详块见 daily_A_2026-11-29.md §r1717
→ r1716 详块见 daily_A_2026-11-29.md §r1716
→ r1715 详块见 daily_A_2026-11-29.md §r1715
→ r1726 详块见 daily_A_2026-11-30.md §r1726
→ r1732 详块见 daily (archived r1732 详块到 ARCHIVE)
🎯 通过率: 最近20条 x/20 = y%（观察值 · 本轮 0 新跑, 沿用既有）

→ r1733 详块见 daily_A_2026-11-30.md §r1733（r1733 心跳: 交付 ConvertRunScript-001 eda_other L1, auz76 选料收口. 详 daily §r1733）

→ r1727 详块见 daily_A_2026-11-30.md §r1727（r1727 心跳: 交付 UvmScuWrapperTopo-001 verification L1, v8z6j DEBT 收口, covered 568→569. 详 daily §r1727）


→ r1694 详块见 daily_A_2026-11-29.md §r1694
→ r1693 详块见 daily_A_2026-11-29.md §r1693
→ r1692 详块见 daily_A_2026-11-29.md §r1692（fullscan 常驻令·case DEBT 收口轮: 交付 EDA-Eval-DesignFlow-EmyNetlistPostproc-001 · 0 改既有 check.py · 0 碰别 shard. 承 r1691 wf513 deepread DEBT. 11:50 开工. scan=105751(r1687 真重跑产物)本轮未重扫(r1691 已确认池新鲜 29min<85min, fullscan 用户令 #1-#3 已闭合 r1571-r1640). .75 REACH_OK hfhds201(open_session 秒级, 本轮 L1 case 无需 .75). **本轮交付**: case=EDA-Eval-DesignFlow-EmyNetlistPostproc-001(digital L1 judge_layers=[L0,L1]), A 档 trace-faithful(wellesc emy2verilog 网表后处理转换器). 附件 A=2 cell emy2verilog 原始 .v+.nl(AF_nor3Yx1 单行头 + bufIOLVx8_DLL 跨行头, 从 trace _tmp/gen/R_*.v 静态捕获格式, SUT 无需 Aether), 隐藏 B=2 cell(aoi21IOLVx3_Rd_pc60 strength 4,2 escaped vdd/vss 3inst decl-only port inh_vpc / trimnand2_WrDat2Csl strength 1,3 escaped vbkp/vss 3inst 跨行头, cell名/端口/strength 值均与 A 不同 防背题). 转换规则: inht_->inh_ 全局 + \NAME! 头端口->.NAME(inh_NAME) 命名连接(inht_ plain 丢) + body \NAME!->inh_NAME + module globals 块删 + strength0,1 从 .nl 注入 + ;;折叠. reference convert_ref.py(逻辑承 trace jj3_final.py convert(), 本地 4 cell 全验证产出干净 A 形态). check.py 14 条独立断言(subprocess 真跑候选 on B1+B2 解析输出 Verilog 结构: exit0/无\NAME!/无inht_/.NAME(inh_NAME) 命名连接/bare plain 丢/module globals 删/无globals./strength 值正确(防hardcode)/单 module/instance 数保持/无;;/plain 端口保留/decl-only port 保留/确定性). 自验: ref check()→True + 3 negative(空壳/hardcode_print B1 only/drop_fix_header)全 FAIL→NEG_SELFTEST_OK + SKIP_RUN=1 结构合法(A 550→551, workdir leak 自检通过). 台账 wf513 mark→case, covered 550→551. prior parking(wf513 「Aether-dependent/weak trace-faithful」)被 r1691+r1692 证伪: emy2verilog 原始 .v 作静态附件捕获后 SUT 无需 Aether, /proj A ref 不可读改用规则检查仍 trace-faithful. **结论: A-pure 池非枯竭, 4524 untouched 应系统复核 verilog/rtl 主导项**. 0 改既有 check.py/0 改 case/0 碰别 shard. 9 项全绿: .75 REACH_OK + scan=105751 不变(本轮无需 refresh) + summary_stats 不变 + scansync 一致(r1691 diff 0) + judge_layers 齐(A 593[+1 本轮新增]) + neg-selftest 本轮新增 EmyNetlistPostproc 全 FAIL + nonlite 469/469 + Lite 116/116 + changes.tsv A 本轮 0 改(新 case 不改既有 check.py). 详 daily §r1692.）
→ r1692 详块见 daily_A_2026-11-29.md §r1692
→ r1691 详块见 daily_A_2026-11-29.md §r1691
→ r1689 详块见 daily_A_2026-11-29.md §r1689
→ r1688 详块见 daily_A_2026-11-29.md §r1688
→ r1687 详块见 daily_A_2026-11-29.md §r1687
→ r1686 详块见 daily_A_2026-11-29.md §r1686
→ r1685 详块见 daily_A_2026-11-29.md §r1685
→ r1684 详块见 daily_A_2026-11-29.md §r1684
→ r1683 详块见 daily_A_2026-11-29.md §r1683
→ r1682 详块见 daily_A_2026-11-29.md §r1682
→ r1681 详块见 daily_A_2026-11-29.md §r1681
→ r1680 详块见 daily_A_2026-11-29.md §r1680
→ r1679 详块见 daily_A_2026-11-29.md §r1679
→ r1678 详块见 daily_A_2026-11-29.md §r1678
→ r1677 详块见 daily_A_2026-11-29.md §r1677
→ r1676 详块见 daily_A_2026-11-29.md §r1676
→ r1675 详块见 daily_A_2026-11-29.md §r1675
→ r1672 详块见 daily_A_2026-11-29.md §r1672
→ r1673 详块见 daily_A_2026-11-29.md §r1673
→ r1674 详块见 daily_A_2026-11-29.md §r1674
→ r1671 详块见 daily_A_2026-11-29.md §r1671
→ r1670 详块见 daily_A_2026-11-29.md §r1670
→ r1669 详块见 daily_A_2026-11-29.md §r1669
→ r1668 详块见 daily_A_2026-11-29.md §r1668
→ r1667 详块见 daily_A_2026-11-29.md §r1667
→ r1666 详块见 daily_A_2026-11-29.md §r1666
→ r1665 详块见 daily_A_2026-11-29.md §r1665
→ r1664 详块见 daily_A_2026-11-29.md §r1664
→ r1663 详块见 daily_A_2026-11-29.md §r1663
→ r1662 详块见 daily_A_2026-11-29.md §r1662
→ r1661 详块见 daily_A_2026-11-29.md §r1661
→ r1660 详块见 daily_A_2026-11-29.md §r1660
→ r1659 详块见 daily_A_2026-11-29.md §r1659
→ r1658 详块见 daily_A_2026-11-29.md §r1658
→ r1657 详块见 daily_A_2026-11-29.md §r1657
→ r1656 详块见 daily_A_2026-11-29.md §r1656
→ r1655 详块见 daily_A_2026-11-29.md §r1655
→ r1654 详块见 daily_A_2026-11-29.md §r1654
→ r1653 详块见 daily_A_2026-11-29.md §r1653
→ r1652 详块见 daily_A_2026-11-29.md §r1652
→ r1651 详块见 daily_A_2026-11-29.md §r1651
→ r1650 详块见 daily_A_2026-11-29.md §r1650
→ r1642–r1648（7 轮 fullscan-常驻令 teeth-guard 监控轮·只读·0 改判分·0 改 case, 9 项全绿, scan=043656(r1641)不变, A-pure 池枯竭第 101–107 次确认. neg_selftest 轮换 OK(FmRtl2RtlDemo/FindPcells/NetCellMap/TotemSC/AsyncFifoSim/DFTTestmaxFlow). A 三线收口不变）全文见 daily_A_2026-11-29.md §r1642–§r1648
→ r1641 详块见 daily_A_2026-11-29.md §r1641（fullscan 真重跑 043656, A fresh=0, 池枯竭第 100 次. 原文详块已归档 ARCHIVE r1647 瘦身 A1）
→ r1571–r1640（~70 轮 fullscan-常驻令 teeth-guard 监控/重扫轮·只读·0 改判分·0 改 case, 9 项全绿, scan 175430→192356→203745→211841→223314(r1600 用户令重跑)→000259→013643→030437→043656→061345 不变区间, A-pure 池枯竭第 30–112 次确认(每轮 0 genuine NEW A, 命中均已在台账或 C/D-drift). neg_selftest 轮换 OK(FindPcells/NetCellMap/MonErrorAuditFix/VCSMakefile/SimMakefileVCS/ViewCopyInstCount/TotemSC/VpsRegrErrorEngineer/DFTTestmaxFlow/DrvqaGateNetlist/AsyncFifoSim/FmRtl2RtlDemo/SvIntegrateGen). 用户令「A 既然没活，就让重新 fullscan」#1-#3 闭合(#1 多次真重跑✓/#2 summary_stats+scansync✓/#3 A fresh 0 genuine 数据源无新料非未扫描✓; #4 不触发). A 三线收口不变）全文见 daily_A_2026-11-28.md §r1571–§r1640 + daily_A_2026-11-29.md §r1571–§r1640
→ r1570 详块见 daily_A_2026-11-28.md §r1570（**fullscan 常驻令·case DEBT 收口轮·交付 EDA-Eval-DesignFlow-MonErrorAuditFix-001·0 改判分 0 碰别 shard**. 承 r1569 fullscan 164430 genuine A 候选 1795853542908_xweiw(jkxu@hfhds206 mc143 DDR5 verilog sim monitor-error debug)的 case DEBT. 脚本重建(scp trace.messages.json 726KB/163msgs from hfeg0pkn005, msg[5] tool_result 含原版 analyze_monitor_errors.py 284 行, /proj/drcpa Permission denied). 2 bug 确认: Bug1 B1 全 clean 8 sims→ValueError max() empty@L145 / Bug2 B2→Sims found=10 漏 3 RAN_ALL symlinked(实 13). case=EDA-Eval-DesignFlow-MonErrorAuditFix-001(verification L1 judge_layers=[L0,L1]), 附件 A=buggy 脚本+sample_simdir(3 rpt)+task.md, 隐藏 B=2 组 rpt 树(B1 全 clean 8 sims/0 err 触发 Bug1 / B2 混合 10 直+3 RAN_ALL symlink 指向目录外兄弟 sim=13 sims/5 err PUMP_MON·WL_MON·CS_MON 触发 Bug2). check.py 11 断言(subprocess 真跑候选 on B1+B2). reference fix=原脚本 2 处最小改动(L142 `if all_error_types and len(sim_names)<=300:` + L28 `find -L`). 自验 ref PASS+3 neg(空壳/只 print 期望/try-except 吞+删核心)全 FAIL→NEG_SELFTEST_OK. SKIP_RUN=1 合法(A 548→549, 全仓 2429→2430, workdir leak 自检通过). 台账 xweiw mark→case, covered 549→550. 9 项全绿. A 三线收口不变）
→ r1569 详块见 daily_A_2026-11-28.md §r1569 + ARCHIVE「归档块 · 2026-11-28 r1574 瘦身 · A1」（fullscan 常驻令·真重跑 164430 + 1 genuine A deepread[xweiw DDR5 verilog sim regression, 3 bugs+1feat] + case DEBT r1570·0 改判分·0 改 case·用户令 4 项全闭合·9 项全绿）
→ r1408–r1568（~120 轮监控/重扫/验证, scan 014416→160229, 交付 VsimDeletionAudit-001/AgingWindowAudit-001 covered 547→549, r1489-r1495 池解冻 4 新 case covered 543→547, r1448/r1450/r1451/r1453 R2 落 4 条 L2.live 11→15, r1452/r1454 non-Lite R1 收口, r1486 thermo r3 Pass@1=16.29%, 池枯竭 5–25 次）原文搬 ARCHIVE「r1642 瘦身 A1」+ daily §r1408–§r1568
→ r1434 详块见 daily_A_2026-11-27.md §r1434（teeth-guard 监控 + live_eval_summary.md r1395→r1434 刷新轮, 0 改判分. **里程碑: 全 benchmark live-eval 收口 REQ 48/48 done / OPT 34/34 有结论 / NA 416 / L2.live 31→66**. 9 项全绿, A 三线收口不变）
→ r1418 详块见 daily_A_2026-11-27.md §r1418
→ r1323–r1403 详块见 daily_A_2026-11-27.md §r1323–§r1403 + ARCHIVE（~40 轮 teeth-guard 监控轮·只读·0 改动, 含 r1349/r1330/r1320/r1316 多次瘦身归档 + r1351 review-tsv backfill + r1338 live_eval_summary 刷新. 均 .75 REACH_OK + neg OK 无回归 + 585 judge_layers 齐 + 两仓 0/0 sync. 原文 verbatim 归档）
→ r1312–r1322 详块见 daily_A_2026-11-26.md §r1312–§r1322（Lite-500 实跑评估 era: r1312 R1 三分类(REQ6/OPT4/NA106) / r1317 R2 check_live .75 真 vcs / r1320 OPT 收口(AsyncFifoSim MSB-bug证伪升LIVE-REQ / FsdbVerdiInteg verdi缺) / r1321 AsyncFifoSim-001 DONE L2.live 8→11 / r1322 4-shard 汇总(REQ59/OPT23/NA416, L2.live 31→41). A shard Lite live-eval 收口）
→ r1247–r1311 详块见 daily_A_2026-11-26.md + ARCHIVE + designflow/contract_reform_A.md（契约改造 era: r1270 P1 4 pilot / r1271 P3 462 mock judge_layers bulk / r1273 P4 122 本质问复核(T1=2/T2=2/T3=117) / r1275 P2 T1(NetCellMap+SvIntegrateGen route .75 real vcs/vlogan) / r1291 P2 T2 FmRtl2RtlDemo-001 L2.live / r1302 P2 终审 26 mock-only 全 FALSE / r1304 POOL_SWITCH 11-09→11-24. 均 P1 4/4 PASS + 🚫 未改断言/strictness/prompt. A 116/116 green 无回归）

→ r1100–r1246 详块见 daily_A_2026-11-{24,25,26}.md + ARCHIVE（~80 轮 Lite A 协调监控/修复: merge refresh + cycle-3 spot-check + cross-shard P0 复核, A 全程 116/116 green 无回归, 瓶颈 B non-green(hspice-mock P0). 含 r1137/r1045 同步事故自报. 原文搬 ARCHIVE r1187/r1228/r1244/r1260）
→ r1028 及更早详块见 ARCHIVE_OPERATOR_DESIGNFLOW_A.md（2026-11-23 及更早, Lite 修复主体 + casemaking era）


> ⚠️ 同步事故自报合集（均 additive/无丢失/无 force-push, A 文件正确, 事后两仓 0/0 sync 工作树 clean）: r1045/r1137/r1310/r1334/r1420/r1428/r1430/r1434/r1444/r1510/r1511/r1558/r1589/r1617/r1692/r1696/r1699/r1729. **统一教训**: 共享工作树下别线 broad `git add` 会扫入本人 in-flight 改动 ⇒ `git add` 与 `git commit` 均须带 pathspec(否则共享 index 别线 staged 文件被一并提交), fetch 后立即 add+commit+push 缩短窗口. 详见 daily + ARCHIVE「r1517 瘦身 A2」(早期原文). **r1729**: EDA-Flow-Bench 仓 C 线 commit `5f3490fac`(shard C #r1609 ParaInverterD4x8CircuitGen-001) 的 broad `git add` 扫入本人 in-flight 的 VcFormalLicScanDiag-001 全部 10 文件(cases/A json + assets task.md/A_fmscan.log/hidden/B_fmscan.log + reference check.py/lic_diag_ref.py/4 negatives)，混入 C 线 commit message 下推到 origin/master。本人文件内容正确(git diff HEAD 全 clean, 已逐文件比对), origin/master 已含, 无丢失/无 force-push/无覆盖。super_intelligence_2035 仓本人 3 文件(MEMORY_A/daily_A/ledger_A)已用 pathspec 正常独立 commit `e55222193a` 推送, 未受影响。事后两仓 0/0 sync 工作树 clean。
→ r1028 及更早详块见 ARCHIVE_OPERATOR_DESIGNFLOW_A.md（2026-11-23 r1059 瘦身归档：r1028 heartbeat + r1027-r8xx 旧轮次指针，原文照搬）
