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
→ r1318 详块见 ARCHIVE_OPERATOR_DESIGNFLOW_A.md「归档块 · 2026-11-27 r1339 瘦身 · A2」（r1318: REQ-2 check_live 设计 .75 真 finesim 实跑验证轮(只读·不改判分). Q1 mock 保真 CONFIRMED + Q2 live-neg 牙 CONFIRMED(删 .model ./ cheat→真 finesim can't find model+exit=5). 结论已被 r1319/r1321 落盘吸收. 原文照搬归档）
CONTRACT: P1=4/4 L2.live PASS(A) ✅r1274+r1277+r1292regression(全 8 L2.live case check_live(ref) on .75 PASS: FindPcells/PyAetherCurDesignApi/RtlDesignScenarioBoot-001/-v2/FmRtl2RtlDemo/NetCellMap/SvIntegrateGen/ViewCopyInstCount) · P2=2/2 T1 + 2/2 T2 ✅r1275 T1(NetCellMap-001+SvIntegrateGen-001 route .75 real vcs/vlogan)+r1291 T2(FmRtl2RtlDemo-001 route .75 real vcs L2.live)+r1292 T2(FloatPinToTop-001 自决=stays L1 infra-honest: .75 pyAether 沙盒实测 dbCreateLabel/dbGetInstByName/dbGetPinShapes 不存在, 参考解 _pyaether_pin_float 引用这 3 个不存在 API → pyAether 路径无法真跑, check.py 已声明 L1-boundary mirroring CTLEAether-001, 加 check_live 要么误杀正解(强探针)要么无牙(弱探针), 故留 judge_layers=[L0,L1]) · P3=585/585 ✅r1272(8 L2.live+577 L0L1) · P4=122 A-owned ✅r1273(T1=2/T2=2[1 L2.live r1291 + 1 L1 r1292]/T3=117). pilot 12 中 PowerFillMergeGen-001+RsCalcChkPtGen-001 实际在 cases/C domain=layout_virtuoso ⇒ 归 C(指南表 A 系误标). P2 详 r1275: 2 T1(NetCellMap cond j vcs / SvIntegrateGen cond h,i vlogan+vcs) 非侵入包装(原 check→_check_static_impl 一字不动 + check_static 收口三元组 + check_live route .75 + check 兼容), case JSON judge_layers=[L0,L1,L2.live]+test sha 同步, 2 negative_selftest 改用 check_static 三元组(r1274 pilot 同款 stale 修). .75 可达: eda_flow MCP open_session 秒级 + vcs/vlogan @ /apps/synopsys/SRB/vcs/R-2020.12/bin + smoke RC=0 simv 产 license OK. 自验: check_static(ref)全PASS + check_live(ref)全PASS on .75(NetCellMap 6 B_MODS 真 elaborate / SvIntegrateGen 真 vlogan+vcs 产 simv) + negatives 全 FAIL 4-distinct{NetCellMap b,e,h,i / SvIntegrateGen c,d,e,m} + teeth(NetCellMap 注入 .NONEXIST_PORT_ 端口: mock 静默过 / 真 vcs Error fewer port connections FAIL). P1 详 r1274(4 A pilot FindPcells/PyAetherCurDesignApi/RtlDesignScenarioBoot-001/-v2). P3 详 r1269+r1271+r1272. P4 详 r1273. 🚫 未改 断言/strictness/prompt/assets/hidden/别 shard
LITE_FIX: A=116/116 green ✅ · P0 余 0(A 自身) · 本轮 0 fix+3 spot-check(VcdToFsdbMigration-001/SyncManifestCheck-001/DelayCellParamGen-001 全 0-fix TRUE-GREEN L0-L5=111111 PASS, trio 全 3-distinct no-DEBT); buckets 344/30/124/2[strict_green/fixed/runtime_pending/cross_shard, retired=0] vs r1267 344/30/125/1(r1267 后 3 新提交 C#r1202+D#r1439+B#r1256-followup 均 0-status-change, B 1gv→cross_shard OtaAcReport 被 C touch flag 重分类 非 progress 非 regression). per-owner A 116g / B 124gv+2cross_shard / C 20p0f+109g+7p1f+1p3f=137[28 fixed 待 promote] / D 119g+2p1f=121[2 fixed 待 promote]. cross-shard OPEN: PUvddSweep-001+OtaAcReport-001(B) 待 B resolve; OpampChar-001(B) hung 99r. 🚫 未降断言/未改 prompt/未改 check 逻辑/未碰 jsonl/未碰别 shard case/reference · 清单 md5=f7816ef4137353904e40a1a3b01fb3ae
→ r1717 详块见 daily_A_2026-11-29.md §r1717
→ r1716 详块见 daily_A_2026-11-29.md §r1716
→ r1715 详块见 daily_A_2026-11-29.md §r1715
→ r1726 详块见 daily_A_2026-11-30.md §r1726
WAITING: 0（r1726: 候选池扫描+DEBT · 0 交付 case · 0 改既有 check.py · 0 碰别 shard. **本轮为候选池复核+DEBT 轮(非交付轮)**. fullscan 用户令(11-28)已 r1722 闭合(0 new A-fresh, 46min 窗, summary_stats.scansync 已记录). 本轮复核: mc≥10 A-domain 候选 761 条中 mc>240 全已 claimed; mc 10–300 去重后 **134 条 FRESH**(存 designflow/.scratch/fresh_A.txt, 顶 mc297 wellesc verilog/netlist/lvs). 选中 v8z6j(e13zhang@hfeg0pkn005, mc186, verification: Xcelium xrun/xmvlog/xmelab UVM DDR6/LPDDR6 debug → 单编译单元 wrapper 方案B)已 claim, 意图已捕获(trace_deepreads/v8z6j_verification_xcelium_uvm.md), 484msg L2 case 需完整深读+Xcelium-on-.75 验证, **DEBT: 1 deepread 未合成, ETA r1727**. 工具事故: eda_flow run_commands 本轮瞬断(偶 `echo` 都 exit -1 + Cadence-Tcl-parser WARNING, r1725 尚正常⇒.75 后端瞬态), 已建立 pyAether-subprocess-ssh 回退通道(ssh OK, scp/cat 可用)⇒非阻塞. .75 REACH_OK hfhds201(open_session 秒级 + run_code pyAether 正常 + ssh 子进程到 hfeg0pkn005/hfeg0plg58 OK). 📊 trace 覆盖率: covered 2545/5435=46.8%(不变, 本轮 0 mark case). 🎯 通过率: 最近20条 x/20(观察值, 本轮 0 跑). 📦 体积: MEMORY≈21KB(合规)/TASK_A=43KB(只读未动). 详 daily §r1726. r1725 见下: 交付 EDA-Eval-DesignFlow-TclRender-001 · 0 改既有 check.py · 0 碰别 shard. 选料 1795498642887_0jndy(e0046718@hfeg0plg76, mc112, pt_shell/innovus/rtl 主导, FRESH 未入任何 shard 台账). **本轮交付**: case=EDA-Eval-DesignFlow-TclRender-001(digital L1, judge_layers=[L0,L1]), A 档 trace-faithful(e0046718 backend_platform 数字后端设计服务平台 TCL Jinja2 模板渲染器). 深读 ~1750 msg(144 active + 1606 archived): 用户构建 Python 平台, 核心 template/<stage>/*.tcl Jinja2 模板(invs_setup.tcl/pt_setup.tcl + stage.tcl), 运行 stage 时从 run.json 取变量(user_variables + tool_config 扁平化 + 系统路径变量 __dbs_path__ 等)渲染 push 到 insert_script/<stage>/. 用户原话 msg1206: invs_setup.tcl 里面存放工具使用的变量, 使用 jinja2 的模式从 run.json 中获取; push 后 invs_setup.tcl 直接就是变量的实际值. 附件 A=A_run.json(chip_alpha/run1)+A_template.zip(4 stage: floorplan/place/invs + initchk/sta/pt, 真实模板从 .75 fetch). 隐藏 B=B_run.json(codec_top/run2, 全 user_variables/tool_config/datain 版本不同 防背题), template 共用. 判分关键: 渲染器须三路合并变量 — user_variables(直接)+tool_config 扁平化(innovus_*/pt_shell_* 前缀, 不扁平则残留{{}})+系统路径变量(__dbs_path__=run/<run>/dbs/<stage>, __datain_<type>__path__=datain/<type>/<version>). reference/render_ref.py 镜像 module.py merge_all_variables+render_stage_script 逻辑. check.py 18 条独立断言(render.py 存在/exit0/4 文件存在/DESIGN_NAME==DSP_MAC/CLOCK_PERIOD==2.5/innovus_useFirSkew==false 扁平化/routing_layer==M5 扁平化/pt_shell_analysis_type==ocv 扁平化/pba_mode==path/process_corner==ss/__datain_netlist 版本 20261128/__datain_sdc 版本 20261128/__dbs_path run2/floorplan/无残留{{}}/确定性). 自验: ref check()→True(SELFTEST PASS) + 3 negative(empty_shell/hardcode_A/no_flatten)全 FAIL→NEG_SELFTEST_OK + SKIP_RUN=1 结构合法(attachments copied=task.md+A_run.json+A_template.zip + workdir clean + leak 自检通过) + build_jsonl 收录(shard A 566→567). 台账 0jndy mark→case, covered 567→568. .75 REACH_OK hfeg0plg76(open_session 秒级 + scp fetch trace/template/module.py + run_code pyAether 解析 JSON 1750msg + close cleaned×2). 9 项全绿: .75 REACH_OK + scan=232800 不变(本轮无需 refresh) + summary_stats 不变 + scansync 一致(232800) + judge_layers A +1(TclRender L0L1) + neg-selftest +1(TclRender 3 neg 全 FAIL) + nonlite 469/469 + Lite 116/116 + changes.tsv A 0 改(新 case 不改既有 check.py). PAPER_SKIP(no latexmk). 📦 体积: MEMORY≈21KB(合规)/TASK_A=43KB(只读未动). 详 daily §r1725.）承 r1724 收口(WAITING 0)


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


> ⚠️ 同步事故自报合集（均 additive/无丢失/无 force-push, A 文件正确, 事后两仓 0/0 sync 工作树 clean）: r1045/r1137/r1310/r1334/r1420/r1428/r1430/r1434/r1444/r1510/r1511/r1558/r1589/r1617/r1692/r1696/r1699. **统一教训**: 共享工作树下别线 broad `git add` 会扫入本人 in-flight 改动 ⇒ `git add` 与 `git commit` 均须带 pathspec(否则共享 index 别线 staged 文件被一并提交), fetch 后立即 add+commit+push 缩短窗口. 详见 daily + ARCHIVE「r1517 瘦身 A2」(早期原文).
→ r1028 及更早详块见 ARCHIVE_OPERATOR_DESIGNFLOW_A.md（2026-11-23 r1059 瘦身归档：r1028 heartbeat + r1027-r8xx 旧轮次指针，原文照搬）
