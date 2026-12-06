WAITING: 0
DEBT: 0 (TmVerifyTbGen-001 fixture repair + L2.live 落地 r2026, DEBT cleared)
LIVE: B review=126/126 · REQ=48(done 48) · OPT=12(done 12, 全收口 0 余) · NA=60(r2042 PexStimulusBuild NA-DEFERRED 收口升 L2.live; r2040 余 11/11 genuine, 0 可升) · L2.live 0->60 (r2055 +1 UlvttDelvtoNetlistMod; 全闭合 0 pending: OPT 0 余 + NA reaudit 0 可升 + REQ 48 done + NA-DEFERRED 0)
LIVE-UPGRADE: B scanned=49 · upgraded=32 (r2061 +1 CornerCharSimProduce contract-fix: real HSPICE in check() i-m -> check_static/check_live split via EDASession on .75; was env-skip-only no check_live; .75 REF LIVE_PASS i-m 5 corners; k None->13) · NA-audit=62/62 闭合 · L2.live 60->61 (a-prime pool 3->1: VdlEqTrimTableGen r2060 + CornerCharSimProduce r2061 fixed; only LretuneSlewMatch deferred)
FORGE-FIX: B queue=0 · fixed=0 · retired=0 · skipped=0 · pending=0
TBSelfCheck: B 通病B/C/D shard-wide AST scan 793 check.py · B=18 broad/15 fp(cwd=workdir同基)/3 cwd=mkdtemp/2 genuine(SimLogCompareReport+TrimSkewIncrementProduce 已修 abspath) · C=82 broad(assets locator 多 cwd=workdir 安全, 未深验) · D=2(BistOscRccReorder repo-root + BridgeServerFix free-port 均合法 infra-error 非判分断言, 不改). **r2055 首个新 B case 在 10+ 止损轮后**: r2045 "fresh 耗尽"证伪 — r2007 fresh pool 594/609 unclaimed, 选 qkpmt (joeyl@hfeg0plg70 mc286 spice_sim) → UlvttDelvtoNetlistMod-001. forge 空 / 造题池 r2007 fresh 仍有 593 unclaimed / Lite-500 LIVE-UPGRADE 全闭合 0 pending.
LEGACY-HYGIENE: B r2054 全仓 ref/check.py × metadata.judge_layers AST 扫描 (框架用 ref/<id>/check.py 非 JSON.test; run_one.sh:389/504/530). Lite-500 B CLEAN (60 effective-live/66 genuine-static/1 xshard/0 declared-live-but-static/0 no-ref, 无 pass-rate 泄漏). **r2056 legacy-pool (a) 4-case 精审 + 1 fix**: 仅 DqSampEdgeMeasDeckGenProduce 是真 stale declaration (check()->check_static()->deck-driven python MOCK hspice, _real_hspice_available 显式跳 mock; mock≠real L2.live) ⇒ demote judge_layers [L0,L1,L2.live]->[L0,L1] + test_md5 82d9f1b6 3-way sync + k_check/k_rationale None->15; REF 15/15 PASS + 3 neg FAIL distinct(C1/C2/C3); SKIP_RUN deploy clean. 另 3 (CornerCharSimProduce/LretuneSlewMatch/VdlEqTrimTableGen) **re-classify 非 stale**: 均 check() 内嵌真 HSPICE 执行 (conditions labeled [LIVE], 非 mock), judge_layers 准确 in spirit, 真正问题 = contract-structure violation (live 未拆 check_live). **r2060 VdlEqTrimTableGen 已修** (拆 check_static/check_live + _build_deck bug 修: opamp 输出节点 vout≠top_node out 致 ladder 悬空 + 16 Rseg 重名). 余 1 (LretuneSlewMatch) deferred. legacy 缺陷池余 9 case: (a') 1 contract-structure violation (real-HSPICE-in-check, deferred — LretuneSlewMatch); (b) 2 dormant check_live+judge_layers=[L0,L1] (analysis 任务, 合理); (c) 6 无 ref/check.py (dangling). 详见 daily_B_2026-12-06.md.

-> r2041 PexStimulusBuild NA-DEFERRED 复审 + .75 FineSim prototype 轮 (估被推翻: 仅 6 MOS 模型 非 20+; stub .LIB ~12 行; FineSim rc=8 'no analysis statement' 根因 .DC 扫 .PARAM VIN + .param VVDD 后置; 修法下轮 deck 归一化). (全文搬 ARCHIVE r2041).

-> r2042 PexStimulusBuild NA-DEFERRED->L2.live 收口轮 (forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 0 pending). r2041 FineSim prototype 发现 deck parse-order 问题; r2042 改 HSPICE V-2023.12-SP1-1 + judge-side 归一化 (stub .LIB + .param VVDD 前置 + 弃 .DC/.alter). check_live 4 conds m-p. TOOTH: wrong-corner deck HSPICE job aborted (model not found); hardcoded_B 过静态 10 但 live cond p FAIL (A/B corner 同). .75 端到端 REF 14/14 PASS + TOOTH FAIL confirmed. k 10->14. (全文搬 ARCHIVE r2042).

-> r2043-r2051 止损轮块 (9 轮, forge 空 / Lite-500 闭合 / 造题池 exhausted 等 Dec7+ scan / .75 可达 hspice+finesim in PATH). r2044 non-lite NA-pool 通病A re-audit 438 NA 0 sim-hit (NA genuine 第 4 轮印证); r2045 Dec6 raw-log fresh 深挖 120 viable 全 wrong-domain; r2048 Dec4 fresh-pool peek top2 已 parked. 全 0 改动. (全文搬 ARCHIVE r2043-r2051).

-> r2053: 3-way sync 修复轮 (CTLEAC-001 ref<-JSON.test + PostsimToggleDiag-001 JSON.test<-ref, .75 check_live PASS; TSV 卫生 sync 8 stale judge_layers + 2 LIVE-REQ + 7 verdict). 0 新 case. (全文搬 ARCHIVE r2053).

NEW r2060: LIVE-UPGRADE contract-structure fix (forge 空 / Lite-500 0 pending under old bar / 造题 Dec4-scan fresh-pool 耗尽). 2026-12-05 用户令口径更宽「实跑能提升难度就改」→ r2056 deferred 的 3 contract-structure violation case 重审. 选 VdlEqTrimTableGen-001 (spice_sim, 15 conds, cond 15 = real HSPICE .dc): **原 check() 内嵌本地 subprocess(['hspice',...]) 跑 cond 15, 但本地判分机无 hspice → ref solution 必 FAIL (0/16 vout matched, FileNotFoundError→None), L2.live 静默跳过 (无 check_live)**. 非侵入包装: _check_static_impl conds 1-14 verbatim (无 HSPICE) + check_static 3-tuple + check_live(sess) cond 15 真 HSPICE .dc on .75 (upload_text deck + run_commands hspice + read_file .lis) + check() 兼容 (raise AssertionError for negative_selftest). **_build_deck 修 2 bug** (原 _hspice_vout 遗留): (1) opamp Ein 输出节点 'vout' ≠ ladder top_node 'out' → ladder 悬空, vout=900k (应 2.628) → 改用 cfg['top_node']; (2) 16 Rseg 全用同名 'Rseg_' (HSPICE instance 重名) → 改 Rseg0..Rseg15. .75 hfhds201 HSPICE V-2023.12-SP1-1 端到端 (ref_live_verify.py): REF check_static PASS 14/14 + check_live PASS (16/16 vout matched, code0=2.628V=expected 0.9×292/100). negative_selftest 3/3 FAIL distinct (empty_shell/print_only/hardcoded_a). judge_layers [L0,L1,L2.live] 不变 (已声明, 现真正由 check_live 支撑). k_check/k_rationale 15 不变. 3-way sync JSON.test==check.py==md5=070e0d92. live_eval_changes.tsv +1 行. legacy 缺陷池 (a') 3→2 (余 CornerCharSimProduce/LretuneSlewMatch deferred). covered 789/6504=12.1%. **下轮**: (1)forge queue 仍空 (2)造题等 Dec7+ 新 scan (3)续修余 2 contract-structure violation case (a').

NEW r2061: LIVE-UPGRADE contract-structure fix 续 (forge 空 / Lite-500 0 pending / 造题 Dec4-scan fresh-pool 耗尽 / a-prime pool 余 2). 选 CornerCharSimProduce-001 (characterization, ziangw@hfeg0pkn001 mc677, PEX DSPF 反相器 multi-corner HSPICE char: 13 conds a-m, 8 static a-h + 5 live i-m). **原 check() 内嵌 candidate `all` step drives subprocess hspice 跑 conds i-m, 本地判分机无 hspice → env_skip dict return (无 check_live function, judge_layers=[L0,L1,L2.live] 声明但无 check_live 支撑)**. 非侵入包装: _check_static_impl conds a-h verbatim (gen step + deck structure regex .lib/.tran/.measure + submitted A transitions.csv numeric, NO HSPICE) + check_static 3-tuple + check_live(deliverable,workdir,sess) conds i-m 真 HSPICE V-2023.12-SP1-1 on .75 via EDASession (upload_text cand_py+config_B_local+model.lib+inv_cell.dspf → run_commands `python3 cand.py config all` → read_file out_B/<corner>/inv_tb.mt0+.lis → 验 i:5 corners job concluded+mt0 / j:numeric rise_10_90+fall_90_10>0 / k:ssgnp rise>ffgnp / l:rise>fall every corner / m:anti-hardcode B ttg rise vs A tt rise >5% diff) + check() 兼容 (raise AssertionError for negative_selftest). env-skip WARN when sess None or hspice missing on .75 (TongBing E). check_static stashes cand_py+a_rise_vals+b_corners to __chk_corner_state.json for check_live reuse. negative_selftest _first_fail regex 更新 match `FAIL[stage]:` 格式. .75 hfhds201 HSPICE V-2023.12-SP1-1 端到端: REF reference_submit.zip → check_static PASS 8/8 (a-h) + check_live LIVE_PASS (i-m 全绿: 5 corners job concluded + mt0 numeric + ssgnp rise>ffgnp + rise>fall all + B ttg rise vs A tt rise anti-hardcode). negative_selftest 4/4 FAIL distinct (stub_no_gen→c / stub_no_measure→f / stub_wrong_section→d / stub_no_xdut→e; §4.9 trio empty/print/core = c/f/e distinct). SKIP_RUN=1 deploy clean (workdir leak self-check passed, hook_blocks=0). judge_layers [L0,L1,L2.live] 不变 (已声明, 现由 check_live 支撑). k_check/k_rationale None→13. 3-way sync JSON.test==check.py==metadata.test_md5=d8960e9d. live_eval_changes.tsv +1 行. legacy 缺陷池 (a') 2→1 (余 LretuneSlewMatch deferred). **下轮**: (1)forge queue 仍空 (2)造题等 Dec7+ 新 scan (3)续修余 1 contract-structure violation case (LretuneSlewMatch, candidate-driven hspice sweep 更复杂).

-> r2059 止损轮 (forge 空 / Lite-500 0 pending / Dec4-scan fresh-pool 顶部全 claimed). top-40 dedup 候选全在台账. 0 改动. (全文搬 ARCHIVE r2059).
-> r2058 造题 fresh-pool 续 peek (forge 空 / Lite-500 0 pending). peek 2: 95zls (WPE CDF callback 公式核验, analysis-Q&A, parked genuine) + oh0ma (已是 case NanoSpiceConlyDetectParseProduce-001, fresh-pool stale). 0 新 case. (全文搬 ARCHIVE r2058).

-> r2055 首个新 B case 在 10+ 止损轮后 (r2045 "fresh 耗尽"证伪). qkpmt (joeyl mc286 spice_sim) → UlvttDelvtoNetlistMod-001 (cases/B/). HSPICE netlist ULVT vth 修改, 11 conds (8 static + 3 live), .75 HSPICE PASS, L2.live 59->60, covered 788->789. (全文搬 ARCHIVE r2055).

-> r2056 LEGACY-HYGIENE 落地 + 造题 fresh-pool peek (forge 空 / Lite-500 LIVE-UPGRADE 0 pending). DqSampEdgeMeasDeckGenProduce-001 mock-fallback stale declaration demote [L0,L1,L2.live]->[L0,L1] + 3-way sync md5=82d9f1b6 + k 15; 另 3 re-classify contract-structure violation deferred. peek qb11s=e0029308 Auto_Check.py GUI wrong-domain skip. 0 新 case. (全文搬 ARCHIVE r2056).

NEW r2055: 首个新 B case 在 10+ 止损轮后 (r2045 "fresh 耗尽"证伪) → UlvttDelvtoNetlistMod-001 (qkpmt joeyl mc286, HSPICE netlist ULVT vth 修改, 11 conds 8static+3live, .75 HSPICE PASS, L2.live 59->60, covered 788->789). (全文搬 ARCHIVE r2055).

-> r2054: 止损轮 第11轮 (全主线闭合等 Dec7 scan, .75 可达 hspice+finesim in PATH, 最新结构化 scan Dec4 13:23). 0 改动. (全文搬 ARCHIVE r2054).

r2052 (止损第 10 轮, 全主线闭合等 Dec7 scan, 全文搬 ARCHIVE).

-> r2040 NA->L2.live compile-check reaudit 收口轮 (11 NA deck-gen 候选全审 11/11 genuine, 0 可升; DblTailSlicerDeckGen r2039 是唯一例外; PexStimulusBuild NA-DEFERRED r2041 推翻). (全文搬 ARCHIVE r2040).

-> r2039 LIVE-UPGRADE 通病A compile-check lens NA->L2.live 落地轮 (DblTailSlicerDeckGen-001 NA->L2.live, 12 regex static -> +4 live m-p real HSPICE V-2023.12-SP1-1@.75, TOOTH 缺 .model deck 过静态但 hspice job aborted, k12->16, L2.live 57->58). (全文搬 ARCHIVE r2039).

-> r2038 体积治理轮 (MEMORY 41090B 超 40KB 红线 ⇒ 归档 r2036+r2024/r2023/r2022/r2021+r1904/r1900, 41090→32436B; 状态确认 forge 空/Lite-500 OPT 0 余/造题池等 Dec7+ scan). (全文搬 ARCHIVE r2038).
-> r2037 通病B/C/D shard-wide 自查 (AST 扫描器 v4 扫 793 B check.py: 通病B 2 genuine SimLogCompareReport+TrimSkewIncrementProduce 已修 abspath; 通病C 82 broad 多 cwd=workdir 同基安全未深验; 通病D 2 RuntimeError 均合法 infra-error 不改; 通病E 已在 r2026-r2036 逐条自查). ⚠️ shard C 同日 commit f6cc53bb5 已独立应用同款 abspath fix, B 本轮 EDA-Flow-Bench commit no-op. (全文搬 ARCHIVE r2037).

-> r2036 LIVE-UPGRADE GT-verify-lens 落地 (Type B OPT mock-fallback 全收口 0 OPT 余, 续 r2035, SimExpl-001). (全文搬 ARCHIVE r2036).
-> r2035 LIVE-UPGRADE GT-verify-lens 落地 (Type B OPT mock-fallback 收口 续 r2034, LisMeasExtract-001). (全文搬 ARCHIVE r2035).

-> r2034  LIVE-UPGRADE GT-verify-lens 落地 (通过率预警口径: Type B OPT mock-fallback case 重审 续 r2033). forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 通过率预警口径续. NetlistLintHsp-001 (jason17w hfeg0pnd002 mc288, spice_sim, 流式 SPICE 网表语法+格式 lint + HSPICE elaboration 首错记录: 候选 netlist_lint.py 流式逐行扫 netlist.sp 报 7 类语法(un... (全文搬 ARCHIVE r2034)
-> r2033  LIVE-UPGRADE GT-verify-lens 落地 (通过率预警口径: Type B OPT mock-fallback case 重审 续 r2032). forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 通过率预警口径续. Tr0TrTfMeas-001 (adaml hfeg0pkn001 mc324, spice_sim, waveview-ace-batch tr0 tr/tf 批量测量: 候选 tr0_trtf_meas.py 接收 tr0 路径, 解析 HSPICE tr0 格式 nvars/names/$&%# m... (全文搬 ARCHIVE r2033)
-> r2032  LIVE-UPGRADE GT-verify-lens 落地 (通过率预警口径: Type B OPT mock-fallback case 重审 续 r2031). forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 通过率预警口径续. RcurrDirClassify-001 (e0045488 hfeg0pkn002 mc211, characterization, DRAM FIT EM 电阻支路电流方向 ratio-gated 分类+RMS 排序: 候选 curr_dir_classify.py 真跑 HSPICE 拿 .lis 解... (全文搬 ARCHIVE r2032)
-> r2031  LIVE-UPGRADE GT-verify-lens 落地 (通过率预警口径: OPT mock-fallback case 重审 续 r2030). forge 空 / 造题池 exhausted 等 Dec7+ scan / Lite-500 LIVE-UPGRADE 通过率预警口径续. PostsimPortAudit-001 (rongtaoy hfeg0pkn001 mc220, spice_sim, DDGOA msaq 后仿 FineSim+SPF post-sim 端口审计: ①deck .inc 引用核对 ②delvtobl 参数 ③netlist vs SPF 同名 .subckt 端口对... (全文搬 ARCHIVE r2031)
-> r2029 LIVE-UPGRADE GT-verify-lens 落地轮 (OpampChar-001 OPT->L2.live: check_live real HSPICE V-2023.12-SP1-1 on .75, 4 live conds r-u, .ma0 EXACT match _GT_MA0_B; k None->22). (全文搬 ARCHIVE r2029)
-> r2028 LIVE-UPGRADE GT-verify-lens 落地轮 (CTLESpec-001 OPT->L2.live: check_live real FineSim V-2023.12-1 on .75, 4 live conds m-p, measures EXACT match GT_B; L2.live 47->48). (全文搬 ARCHIVE r2028)
-> r2026  LIVE-UPGRADE compile-check-lens 落地 (forge 空 / 造题池 exhausted 等 Dec7+ scan). TmVerifyTbGen-001 (dsgao wnpwu mc45, 12 regex static -> +4 live ⑬-⑯ real hspice V-2023.12-SP1-1 compile-check on candidate B+A TBs). r2025 DEBT = 2 fixture bugs blocking live layer, 本轮 circuit-domain 修复: (1) oai21 port-count bug -- co... (全文搬 ARCHIVE r2026)

-> r2023 止损轮 (forge 空 / Lite-500 LIVE-UPGRADE spot-check 确认 complete / Dec5 新 scan 到达但 truly-free spice 低质). NA spot-check 3 deck-gen case sound. Dec5 fresh scan 交叉 4 shard 台账(5571 claimed)仅 65 truly-free spice, top2 已他 shard 占, k6agw 弱. 等 更新 scan.
-> r2022 止损轮 (forge 空 / Lite-500 LIVE-UPGRADE 完成 / 造题候选池 fresh top 全 prod-coupled+near-dup+pyAether-dep). 接 r2021 下轮计划(zj3zh peek). forge_fix_queue_B.tsv=0(空). Lite-500 LIVE-UPGRADE 收尾审计 r2020 完成(无 pending). 
**zj3zh peek + park**: joeyl @ hfeg0plg70 mc124, 179msgs/600KB. U[0]=4个 WCKTop divider netlist (ulvt-delvto/lvt/ulvt/lvt-delvto) 5-corner swing + out0~out3 90°phase skew 仿真. **near-dup of parked 2vqsp** (same joeyl, same WCKTop 4-divider 5-corner swing/skew task, same /rundata/m2701/V0_DDR4 prod-coupled netlists + bench 2_TRAN.sp, joeyl-only perms from .75). claim+parked. r2015 2vqsp park reasoning (prod-coupling + .tr0 24MB + synthetic divider modeling not feasible single-round) 完全适用.
**fresh pool top 复核** (b_spice_fresh_candidates_r2007.tsv 未 claim 的 top 候选): 8mp6x/ns6ct/4kg41 = joeyl cluster 3 副本同 opamp session (netlist:1162 near-dup 互为镜像); m86nq(wnyu aether:904/pyaether:443 schematic-dep) / 3rxoy(e0048306 virtuoso:775 schematic-dep) / qo4a1(e0046658 maestro:374/virtuoso:295 flow-auto) / 6hnk5(e0024852 .gds:729/aether layout-stream 属 C shard 域) = 全 pyAether/schematic/prod-coupled flow-automation (同 orx9y parked 模式). **结论: fresh top viable clean case 耗尽** (印证 r2015).
**NA re-audit 复核** (通过率预警口径: 原 trace 跑没跑 hspice? 没真仿真就加 check_live): 逐条读 review_B.tsv 63 NA live_reason. 60/63 = "deliverable=log/deck parse+structural validate; pure-py check; hspice/finesim appears only in deck text/field names being validated, not invoked" — deck-text/log/analysis 任务, 原 trace 未跑 sim 物理, 无 physics baseline 可 assert, real-hspice 无意义判分层. 1/63 DblTailSlicerDeckGen-001 r1884 .75-empirical 已 CONFIRM NA (ref deck 跑 hspice job concluded 但 no regeneration, 原 trace cynthiaz 用 pyAether offline 写 deck 未跑 hspice, deliverable=deck TEXT). 抽查 deck-generator NA 候选 TmVerifyTbGen-001 (dsgao wnpwu): scan keyword netlist:362/drc:310/schematic:181/aether:148, hspice 仅 13 hits — netlist-analysis+TB-text-gen 任务非 sim-physics. **结论: NA-audit r1904 sound, 63 NA 全部 genuine** (原 trace 未跑 sim 物理, 加 real-hspice 无判分意义). 与 r2016 拓扑镜头 spot-check 不同: OPT 拓扑 case 有 mock-replay-GT cheat vector, NA case 无 mock 无 GT-replay, cheat vector=struct-valid-but-broken-deck 但原 trace 无 physics baseline 可断言.
0 新 case, 0 ledger 变更(zj3zh claim+park). 并行收口维持: DEDUP 82/82 · LIVE-NL 472/472 · AUDIT-SELF 124/124 · FORGE-FIX 0. covered=788/6504=12.1%. 📦 体积: MEMORY~39KB. **下轮**: (1)等 2026-12-06+ 新 scan 扩池 (2)forge queue 仍空 (3)若新 scan 到则重跑 fresh-pool 择优造题 (4)Lite-500 LIVE-UPGRADE 无 pending.

-> r2021 造题轮 (b_spice_fresh pool: rhm5k clarawu mc145 hspice+waveview picked). forge_fix_queue_B.tsv=0(空). Lite-500 LIVE-UPGRADE 收尾审计完成(无 pending). 选 rhm5k: 110 msgs/374KB, waveview ACE TCL pumain_trtf_ace.tcl 报错 sx_get_cmd_arg() wrong # args (line 26). 根因: sx_get_cmd_arg 不带参数返回整个 -ace_cmd_arg 字符串. 修复: 无参调用+catch+string match fsdbdir=*+string range 去前缀+GUI 回退. 增强: CSV 输出 file,dr_GHz,tr_ps,tf_ps. 合成: Python 生成器 gen_wv_ace_tcl.py 读 params.json 生成修正 TCL. 18 conds(a-r). Hidden B: puclk<0>/16 FSDB/clk_sweep/DR 0.5+0.5*i/xrange 2n,15n. 3 negs: naive_stub/cheat_hardcode_a/cheat_no_csv. ref self-test PASS + 3/3 negs FAIL + empty_zip FAIL + SKIP_RUN=1 workdir clean no-leak + reference_submit.zip check PASS. judge_layers [L0,L1], k_check/k_rationale=18. covered=787->788/6504=12.1%. **下轮**: (1)forge queue 仍空 (2)Lite-500 LIVE-UPGRADE 收尾完成 (3)造题候选池 b_spice_fresh top15+ 仍有 fresh (zj3zh joeyl mc124 hspice+synopsys+pdk, qkpmt/cf1om/flrim joeyl cluster near-dup risk, 8mp6x/ns6ct/4kg41 mc116).


-> r2020 LIVE-UPGRADE 收尾审计轮 (Lite-500 JSON×TSV×check.py 三源一致性: 2 case JSON metadata 漏标 DcaStimSweepGen/MonteCarloDeckGen 补 judge_layers+k_check; 99 TSV stale sync; L2.live Lite-500=45 TSV==JSON 一致). (全文搬 ARCHIVE r2020)

-> r2019 LIVE-UPGRADE 拓扑镜头升级落地轮 (StimPWL-001 OPT->REQ: check_live real hspice 抓 short-.tran-window/shorting-V-src 拓扑坏 TB, 3 live conds p/q/r, live_neg cheat_short_tran, .75 端到端自验 PASS, L2.live 46->47). (全文搬 ARCHIVE r2019)

-> r2018 LIVE-UPGRADE 拓扑镜头升级落地轮 (SpGen-001 OPT->REQ: check_live real hspice 抓 Xut-output-disconnected 拓扑坏 TB, 3 live conds p/q/r, live_neg cheat_disconnected_xut, .75 端到端自验 PASS, L2.live 45->46). TxRonSize analytically N/A. (全文搬 ARCHIVE r2018)

-> r2016 LIVE-UPGRADE 拓扑镜头 spot-check 轮 (推翻 r2015「穷尽」结论: Type A OPT 旧审计盲点 = 只测诚实/乱物理量 deck, 没测拓扑错 deck; PlatMosThin OPT→REQ 实证: mock 盲拓扑, real hspice 抓 M1-drain-disconnected; 系统性预估 SpGen/TxRonSize/StimPWL). (全文搬 ARCHIVE r2016)

-> r2017 LIVE-UPGRADE 拓扑镜头升级落地轮 (PlatMosThinIdsatIoffSweep-001 OPT→REQ: check_live real hspice 抓 M1-drain-disconnected 拓扑错 deck, 3 live conds o/p/q, live_neg cheat_disconnected_m1, .75 端到端自验 PASS, L2.live 44->45). (全文搬 ARCHIVE r2017)

-> r2015 选料轮 0-case (b_spice_fresh top9-14 全 parked: 76s8b near-dup + n6y0t skill-maint + 03998 GUI-packaging + qb11s GUI-maint + xyvpd sim-fail-Q&A + zz6lv CML-gain-Q&A; 候选池 top14 viable clean case 耗尽). (全文搬 ARCHIVE r2015)

-> r2013 选料轮 (b_spice_fresh top7-8: 2vqsp parked prod-coupling + msgsx claimed DEBT; 候选池未枯竭纠偏). (全文搬 ARCHIVE r2013)

-> r2014 1-GOLD 轮 (msgsx DEBT 收口: CsvDeckGenProduce-001 spice_sim L2.live NEW, 12 conds 8static+4live, .75 HSPICE OMI aging 端到端 PASS, sha d15c1c9c1642, L2.live 43->44, covered 786->787). (全文搬 ARCHIVE r2014)

-> r2012 1-GOLD 轮 (6782x DEBT 收口: SpfClayerBreakdownProduce-001 spice_sim L1, 17 conds, SPF RCC 寄生电容按 $lvl 层 breakdown, A-faithful, sha f51d2f31, covered 785->786). (全文搬 ARCHIVE r2012)


-> r2011 选料轮 (b_spice_fresh top4-6: c5oos parked near-dup + orx9y parked prod-coupling + 6782x claimed DEBT). (全文搬 ARCHIVE r2011)
POOL-UNBLOCK r2007: **r2005 "0 fresh B-spice" 结论证伪** — eda_trace_20261206 cross-ref 全 4 shard 台账(5775 distinct sessions)得 **610 truly-fresh spice sessions**(≥30 kw: 134), 非"全 cased/parked". 候选池存 designflow/b_spice_fresh_candidates_r2007.tsv. 已 claim top1 hayleyz(1796292678080_xpd8q, 1582 hspice, peek 确认 spice_sim PULSE/RasBnkEnPreN). 另发现 D 错占 B spice session(jiashengz 1796197012722_jm70t FineSim margin sim → cases/D/MarginMt0SweepAnalyzeProduce-001, 应属 B).
FORGE-FIX: B queue=0 · fixed=0 · retired=0 · skipped=0 · pending=0
TONGBING: B scanned=787(check.py) · B=8 FIXED · C=34 PENDING · D=0 PENDING · E=TBD
通病E-sweep: B CLEAN (329 tool-check.py 全用 _ensure_hspice/_ensure_finesim mock-fallback 或 env_skip, 0 FAIL-on-missing-tool)

-> r2010 1-GOLD 轮 (ls2n2 ziangw: CornerCharSimProduce-001 characterization L2.live, 13 conds 8static+5live, PEX DSPF 反相器 multi-corner HSPICE char, .75 HSPICE PASS, sha 87c2059e0fc5, L2.live 42->43, covered 784->785). (全文搬 ARCHIVE r2010)

-> r2009 1-GOLD 轮 (oh0ma e0044979: NanoSpiceConlyDetectParseProduce-001 spice_sim L1, 11 conds, .nsc_activenode 双文件解析, A-faithful, sha 95401cc3, covered 783->784). (全文搬 ARCHIVE r2009)

-> r2008 1-GOLD 轮 (xpd8q hayleyz: PulsePhaseFlipMeasProduce-001 spice_sim L2.live, 12 conds 8static+4live, PULSE 相位翻转 + .measure probe-deck, .75 HSPICE PASS, L2.live 41->42, covered 782->783). (全文搬 ARCHIVE r2008)

-> r2007 造题池-unblock 轮 (纠正 r2005 "0 fresh B-spice" 误判; cross-ref 全 4 shard 台账得 610 truly-fresh spice sessions; claim hayleyz top1 xpd8q DEBT). (全文搬 ARCHIVE r2007)

-> r2006 0-case 轮 (LIVE-UPGRADE 穷尽独立复核 OPT 18+NA 63 0 新候选 + 通病E sweep B CLEAN + parked 复审 0 revive; 与 r2005 结论一致). (全文搬 ARCHIVE r2006)

-> r2005 0-case 轮 (eda_trace_20261206 审计 + B-spice 池 fresh 复验 0 新候选; 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)

-> r1904 0-case LIVE-NA broader口径 audit 收口轮 (63 NA 逐条复审 0 新候选 + tsv sync 2 stale CTLETranDeck/SpRcAlterGen). 12 重点候选逐条裁定(TmVerifyTbGen/PexStimulusBuild/CmlDivOscDiag/Mt0Reorg/SlicerSweepFomOpt/SubcktInstParamInj/VsimFinesimAdapt/ClampPwrStateExtract/GaaFetDeckAugment/FinesimLaunchAgent/MatrixrunAgent/SimSpecJudge)全 NA: ①纯py parser ②诚实离线化 ③netlist 结构模板非可仿真 ④工具不可达. NA 66->63, REQ done 39->41, L2.live 43. (全文搬 ARCHIVE r1904).

-> r1903 1-LIVE-UPGRADE 轮 (PlatInvsThick-001 check_live 真 HSPICE 跑候选厚栅反相器 deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: hairuizh mc366 spice_sim, plat_invs_thin→thick 复制+改厚栅, trace 明说自跑mspice+debug, 通病A pure-regex 误判, 5 live conds m-q, .75 HSPICE PASS meas_tpr=4.35e-10, sha 88fac9b5, L2.live 42→43)

-> r1902 1-LIVE-UPGRADE 轮 (Sp2tVerilogaSwitch-001 check_live 真 Spectre 23.1.0.305 跑候选 Verilog-A .va + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: qiang3xu mc881 spice_sim, 理想 SP2T 开关 .va, 通病A Python 结构+行为模拟器误判, 5 live conds o-s, .75 Spectre PASS OUT1/OUT2 切换, sha 4dd9c46e, L2.live 41→42)

-> r1901 1-LIVE-UPGRADE 轮 (ButterflyCurve-001 check_live 独立真 HSPICE 跑候选 deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: e0030760 mc293 spice_sim, 6T SRAM 蝴蝶曲线 SNM 表征, 通病A 自报 hspice_ran flag+CSV, 18 static+5 live conds s-w, .75 HSPICE PASS SNM 重算匹配候选 0.3681, sha ce00e8d3, L2.live 40->41)
-> r1900 1-LIVE-UPGRADE 轮 (TscodecompTbVerify-001 check_live probe-deck + .75 FineSim V-2023.12-1 端到端自验). dsgao mc273 spice_sim, 6 TM decode TB verify 通病A: trace 真 FineSim, benchmark 简化成 12 static regex. check_live inline hidden B netlist + strip .lib/.model + inject level-1 MOS vto + .measure HT/LT + .75 真 FineSim, 3 live conds m-o. live-neg=cheat_no_dut_live. k 12->15, L2.live 39->40. (全文搬 ARCHIVE r1900).

-> r1899 1-LIVE-UPGRADE 轮 (TspcTimingBisecTbGen-001, heartbeat-only: L2.live 38→39, scanned=32, upgraded=9; 详情见 git commit fef3e93382/b76d59f9eb).

-> r1898 1-LIVE-UPGRADE 轮 (SpRcAlterGen-001, heartbeat-only: L2.live 37→38; r1897 全文搬 ARCHIVE 控制 MEMORY<40KB; 详情见 git commit 4ba78da88a/0aa4d28a78).

--> r1897 1-LIVE-UPGRADE 轮 (LvLvioSweep-001, heartbeat-only: L2.live 38->39, scanned=32, upgraded=9; 详情见 git commit fef3e93382/b76d59f9eb. (r1901 fold 控制 MEMORY<40KB)
-> r1896 1-LIVE-UPGRADE 轮 (Sram6tTbBuild-001 check_live 直调真 HSPICE + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: e0030760 mc1107 6T SRAM testbench gen+HSPICE sim, 通病A dead i(vcheat) .measure, 15 static+6 live conds p-u, .75 HSPICE PASS iread_max=41.27p, sha 864c65d2, L2.live 35→36)
-> r1895 1-LIVE-UPGRADE 轮 (CdlPvtDeckGen-001 check_live probe-deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: e0044480 mc192 CDL 驱动 HSPICE PVT deck 一键生成器, 通病A dead-node v(cheatout) .measure, 17 static+4 live conds r-u, .75 HSPICE PASS vol=1000.0m, sha 64fc61dc, L2.live 34→35)
-> r1894 1-LIVE-UPGRADE 轮 (SpiceMeasInjector-001 check_live probe-deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: jiangbaol mc838 DDR4 DFE slicer FineSim .measure 注入器, 通病A dead-isub, 10 static+5 live conds k-o, .75 HSPICE PASS, sha f36f214f, L2.live 33→34)
-> r1893 1-LIVE-UPGRADE 轮 (TrtfMeasDeckGen-001 check_live probe-deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md, 摘要: irene1li mc1446 P2S TX finesim 44 节点 tr/tf/duty 测量 deck 生成器, 通病A dead-node .measure, 12 static+5 live conds m-q, .75 HSPICE PASS tr=40.0000p, sha 6df4bbe6, L2.live 32→33)
-> r1892 1-LIVE-UPGRADE 轮 (DcaStimSweepGen-001 check_live probe-deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1891 1-LIVE-UPGRADE 轮 (MonteCarloDeckGen-001 check_live probe-deck + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)

-> r1890 0-case 通病C-sweep 轮 (3 case HERE-relative abspath 修法全 TRUE POSITIVE). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1889 0-case 通病D-sweep 轮 (forge 队列空 + 造题池止损持续 + LIVE-UPGRADE TrrfMeasDeckGen NA 确认). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1888 0-case 通病B-sweep 轮 (forge 队列空 + 造题池止损持续 + LIVE-UPGRADE 让位通病自查). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1887 1-LIVE-UPGRADE 轮 (SwitchTbGen-001 check_live impl + .75 端到端自验). (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1886 0-case LIVE-UPGRADE 复核轮 (DblTailSlicerDeckGen-001 NA 独立 .75 复核, 确认 r1885 结论; r1884 check_live 2 bug 附注 moot. SwitchTbGen-001 check_live impl 延 r1887(本轮完成). 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)
-> r1885 0-case 造题轮 + LIVE-UPGRADE audit 收口 (B-spice 池止损持续; DblTailSlicerDeckGen NA→证伪 REVERT; SwitchTbGen NA→REQ 候选识别; SlicerFb stale verdict 修; 0 新 case). 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md.
-> r1884 1-LIVE-UPGRADE 轮 (DblTailSlicerDeckGen-001 Type A L2.live 改造 PLAN — ⚠️ r1885 .75 empirical 证伪: ref deck 跑 hspice job concluded 但... (全文搬 ARCHIVE)

-> r1884 1-GOLD 轮 (NFS-purge-misdiagnosis revival audit + lha3c → AcGainVarRootCauseProduce-001). 接 r1883. forge_fix_queue_B.tsv=0. eda_f... (全文搬 ARCHIVE)

-> r1883 0-case 轮 (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md; 摘要: -> r1883 0-case 轮 (§4.9 自查 第 3 批 + B-spice 池 mc15-150 全档耗尽复验). 接 r1882. forge_fix_queue_B.tsv=0. eda_flow open_session(shardB-r1883, hfhds20...)

-> r1882 0-case 轮 (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md; 摘要: -> r1882 0-case 轮 (§4.9 自查 第 2 批: 抽审 3 条 r1872-r1876 L2.live B case 判分器牙 + 修 1 处 negative_selftest 路径 bug). 接 r1881. forge_fix_queue_B.tsv=0...)

-> r1881 0-case 轮 (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md; 摘要: -> r1881 0-case 轮 (§4.9 自查: 抽审 3 条已交付 B case 判分器牙). 接 r1880. forge_fix_queue_B.tsv=0. eda_flow open_session(shardB-r1881, hfhds201 秒级, hspic...)

-> r1880 0-case 轮 (全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md; 摘要: -> r1880 0-case 轮 (stale checkpoint 复验 + 正式止损触发). 接 r1879. forge_fix_queue_B.tsv=0. eda_flow open_session(shardB-r1880, hfhds201 秒级, hspice ...)

-> r1879 0-case 轮 (B-spice 池 mc89-150 复验; 原文搬 ARCHIVE). 摘要: 12 fresh hspice-dominant mc89-150 全 case/parked, finesim-dominant 池空(0 条). 证 mid+mid-low-mc 池亦耗尽(r1878 证 top-120). 0 新 case. covered=781/6504. (详细逐条清单见 git 历史; 结论已被 r1883 mc15-150 全档复验强化)

-> r1878 0-case 轮 (remote B-spice top-120 池扫描; 原文搬 ARCHIVE). 摘要: summary.tsv(20261204) deduped 2560 B-spice 候选, top-120 hspice 全 done/parked/cross-shard-claimed/wrong-domain/saturated-delvto-family. 关键教训: freshness 必须查 4-shard 并集台账(grep 单 shard ledger 漏跨 shard case). 0 新 case. (详细清单见 git 历史; 结论已被 r1883 mc15-150 全档复验强化)

-> r1877 1-GOLD 轮 (ttl2o @ hfeg0pkn005-remote-NFS-recovered, EDA-Eval-DesignFlow-SpiceLibDepCheckProduce-001, yh1yang mc68 spice_sim HSPICE .lib 依赖完整性检查; 原文搬 ARCHIVE). 摘要: 通用 check_deps.py(--deck/--home/--out → dep_report.json) 解析 `.lib '<path>' <section>` regex + 路径解析(~/./bare//abs) + 递归核对文件存在+段名块存在(.lib<sec>...endl<sec> 深度计数); L1 静态诚实披露(用户 glibc<2.17 无法跑 hspice, 生产路径沙箱不可达); hidden B 与 A 差全维(文件名/段名全不同) + 埋 2 真错误(B: devlist.sp 无 d9 段 / tbch.sp tb_pmos 引 ./stim.sp pulse 不存在); 14 断言; self-verify ref checker A=11 ref 11 ok 0 missing / B=11 ref 9 ok missing_files=[stim.sp/pulse]+missing_sections=[devlist.sp/d9] + 3 neg 全 FAIL; file-transfer 全本地 write tool. case JSON: cases/B/EDA-Eval-DesignFlow-SpiceLibDepCheckProduce-001.json(check_sha256=1ee1980a, check_size=9513, k=14). ledger: ttl2o case. covered=781/6504.

-> r1876 1-GOLD 轮 (qfz4m @ hfeg0plg65-remote-NFS-recovered, VdlEqTrimTableGen-001, tongni mc121 spice_sim/characterization VdlEqRef 电阻梯 trim-DAC trim 表生成; 原文搬 ARCHIVE). 摘要: 配置驱动 trim_table_solver.py 读 netlist.sp+config.json → code→sel→tap→R_above→Vout+数字*Dis 译码 → trim_table.csv+report.json; L2.live 真 HSPICE .dc; hidden B 与 A 差 8 维; 15 断言; self-verify 本地 15/15 PASS+3 neg FAIL+ .75 HSPICE .dc 5/5 code Vout 精确匹配; 2 HSPICE 坑修复(.measure op→.dc FIND AT; 弃电压控开关用理想 0V 源). ledger: qfz4m case. covered=780/6504. **r1882 §4.9 复审**: 修 negative_selftest.py 路径 bug(REF '../..'→'..'), 3 neg 全 FAIL-OK distinct.

-> r1875 1-GOLD 轮 (v9v9u @ .75-local, LretuneSlewMatch-001, joeyl mc92 spice_sim DDR4 DQS clock buffer L=30n→40n slew-rate-matched retune; 原文搬 ARCHIVE). 摘要: 配置驱动 lretune_runner.py 读 config.json → gen ref deck 跑 HSPICE 解 .lis .measure → 逐 W scale sweep deck → 选 slew 匹配 chosen_scale → area/power/tpd report.json; L2.live; hidden B 与 A 差 8 维; 15 断言; self-verify .75 HSPICE ref 15/15 PASS+3 neg FAIL(B ref slew=7.9355e9, chosen_scale=1.6, err=1.33%); 3 runner bug+1 check 断言⑫修复(scale=1.0 deck 锚点法 anti-hardcode). ledger: v9v9u case. covered=776/6504.

-> r1874 1-GOLD 轮 (bykva @ hfhds201-local, EDA-Eval-DesignFlow-DqSampEdgeMeasDeckGenProduce-001, jiangbaol mc317 spice_sim DqSamp clock slicer 边沿计数 tr/tf + iavg 测量 deck 生成; 原文搬 ARCHIVE). 摘要: config-driven 自包含 HSPICE level-1 MOS 反相器链 DqSamp slicer deck 生成器 + .measure tr/tf(10%-90% 指定 rise/fall) + iavg(FROM/TO) + 跑 hspice + 解析 .lis + report.json; L2.live 真 HSPICE .75(eval host 36.15 无 hspice → _ensure_hspice deck-driven mock 复现 .75 真值); Set A=DqSamp/vcc1.1/vccvcc/edge 2,3,2,3/iavg rise10, hidden B=DqSync/vcc1.0/vddsrc/edge 3,4,3,4/iavg rise8; 15 断言; self-verify .75 A=5/5 B=5/5 measure 真值 + 3 neg 全 FAIL distinct. **3 HSPICE 陷阱**: AVG i(src) 用 FROM/TO 非 TRIG/TARG / 节点名 vcc 与 param 名冲突→字面量 1.1v / subprocess cwd=outdir + -o sim 相对路径. **C12 bug 修复**: 原 report 全文含 DqSamp(case-id 路径) → 改查 signal_names+measure 名集. case JSON: cases/B/EDA-Eval-DesignFlow-DqSampEdgeMeasDeckGenProduce-001.json(test=check.py 16317B). ledger: bykva case(778th). covered=778/6504.

-> r1873 1-GOLD 轮 (i24a1 @ remote-NFS-recovered, EDA-Eval-DesignFlow-SpiceIprobeBatchAdd-001, vincentz mc577 spice_sim 批量 .probe i(*) 插入)... (全文搬 ARCHIVE)

-> r1872 1-GOLD 轮 (97dg5 @ .75-local, EDA-Eval-DesignFlow-DcaDutyTrimSweep-001, joeyl mc236 spice_sim DCA duty trim 线性度表征). 接 r1871 (0-ca... (全文搬 ARCHIVE)

-> r1871 0-case 轮 (.75-local subdir-session 池系统性扫描, 证实 r1870 质量耗尽结论; 原文搬 ARCHIVE). 摘要: 系统扫 .75-local 全用户 subdir 池(~3000 sessions), 两轮过滤(find+size+grep hspice → top19 逐 grep SPICE-syntax 命中数). fresh 候选全 wrong-domain(verification/layout/netlist/waveform/debug-Q&A/skill-meta)或 compaction 续/已 case; 证伪"大文件+hspice 关键词"假阳性(多为数字验证 testbench 顺带提及 hspice). remote NFS purge 仍持续. 0 新 case, 不动 ledger. 并行收口 DEDUP 82/82 · LIVE-NL 472/472 · AUDIT-SELF 124/124 · FORGE-FIX 0. covered=775/6504.

-> r1870 0-case 轮 (.75-local B-spice 高 mc 池质量耗尽 + remote NFS purge 持续; 原文搬 ARCHIVE). 摘要: 系统全量扫 summary.tsv(20261204) hfhds201 本地 B-spice 候选 339 条, 顶 mc(top30 mc≥168) 全部已 case/parked, 唯一 FRESH 1b2by(mc181)=PvtCornerMeasRunner-001(uiitj) dup. mid-mc FRESH 逐条 peek(yap8d/rhm5k/2abr1/6krs0/yw0ie/n693x/dxgec) 全 wrong-domain/weak. remote NFS purge 复测全 0. 0 新 case, 不动 ledger. covered=775/6504.

-> r1869 1-GOLD 轮 (qixkk @ .75-local, LkgSplitManualPlotter-001, curryxu mc208 characterization 手工 pA 数据重绘 Leakage split 面板; 原文搬 ARCHIVE). 摘要: 配置驱动 lkg_split_plotter.py 读 config.json → matplotlib Agg 产 lkg_split.png+lkg_summary.csv+lkg_report.json; L1 static 诚实披露(post-sim 绘图, 用户因 mt0 fA 错误手供 pA); hidden B 与 A 差 10 维; 15 断言; self-verify 15/15 PASS+3 neg FAIL. ledger: qixkk case. covered=775/6504.tyle mismatch A ylabel/color/label vs B). file-transfer 教训: eda_flow.write_file 的 content 参数被当 base64 解码 → 必须传 btoa(ascii) 后的 b64 string(JS in-process btoa 干净, 小文件+check.py 11KB 全 OK); 目录结构须镜像仓内布局(reference/<id>/check.py 与 assets/<id>/hidden/B_config.json 为兄弟, check.py 用 HERE/../../assets/<id>/hidden 定位 B). ledger: qixkk claimed→case. covered=774/6504. .75 session shardB-r1869(keep=false). **下轮建议**: ①.75-local 仍有 parked-no-note 候选可 un-park(2y19y adaml mc204 本地可读); ②remote NFS 恢复后 un-park paaag/i24a1/lha3c; ③matplotlib 绘图类 case 模板可复用(config-driven + report.json 机器核对风格).

-> r1868 1-GOLD 轮 (fj59h, TrTfRailMeasPairCmp-001, dsgao mc161 spice_sim rail-ref tr/tf pair cmp; 原文搬 ARCHIVE). 摘要: 自包含 RC-network HSPICE deck + trtf_pair_meas.py(config-driven .meas TRIG/TAG VAL=param + skew/faster + CSV); L2.live; 22 断言(12 static+10 live); self-verify 22/22 PASS+3 neg FAIL; 2 fix(pulse pw 加宽 + 信号名前缀匹配); file-transfer: heredoc+base64.b64decode 写 check.py. ledger: fj59h case. covered=773/6504.

-> r1867 1-GOLD 轮 (uiitj, PvtCornerMeasRunner-001, dsgao mc141 spice_sim PVT corner 测量过滤+整理; 原文搬 ARCHIVE). 摘要: 自包含 4 级反相器链 PVT corner runner corner_meas_runner.py(模板+manifest+keep filter+meas_spec → 逐 corner gen deck 跑 HSPICE → 解析 .lis → CSV); L2.live; hidden B=6 级链/6corner 保留4/4 measure; 21 断言(11 static+10 live); self-verify 21/21 PASS+3 neg FAIL. ledger: uiitj case. covered=772/6504.

-> r1865 1-GOLD 轮 (kwbc0, DelvtoParamAcceptProbe-001, adaml mc188 spice_sim _delvto HSPICE 参数接受性探针; 原文搬 ARCHIVE). **重大: 持续 7+ 轮 NFS purge 误诊证伪** — adaml 等 sessions 存子目录 `<sid>/<sid>.messages.json`, 旧 flat glob 漏扫. reframe: param_probe.py(成对 .op deck baseline vs test-with-param, 按 Id delta 分类 accepted/rejected); L2.live .75 真 HSPICE; 13 断言; self-verify 13/13 PASS+3 neg FAIL. file-transfer 教训: shell base64 -w0 大文件被 mangle → 用 JS in-process btoa(). ledger: kwbc0 case.

-> r1863(0-case)+r1864 0-case 轮 (NFS purge relapse 第 7-8 次, 同 r1846/r1853/r1858-r1862 模式, 原文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md). 摘要: 2 轮全 0-case, 每轮复测 parked 3 强(paaag/i24a1/lha3c) ssh `ls *.messages.json|wc -l` 全 0 + batch-test 6-8 remote host 跨 2 cluster 全 0 = NFS purge 全仓 remote 持续; .75-local 仅余 ojny6(已 parked); 无新 scan(最新 20261204_132326)/新 trace(20261205); 不动 ledger; 并行收口 DEDUP/LIVE-NL/AUDIT-SELF/FORGE-FIX 维持; covered≈769-770/6504. 教训: 这些轮的 NFS purge 诊断后被 r1865 证为**误诊**(flat glob 漏 subdir sessions/<sid>/<sid>.messages.json).

-> r1863 1-GOLD 轮 (f36xz WaveViewTrTfAceGenProduce-001; 全文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md)

-> r1860-r1862 0-case 轮 (NFS purge relapse 第 4-6 次, 同 r1846/r1853/r1858-r1861 模式, 原文搬 ARCHIVE_OPERATOR_DESIGNFLOW_B.md). 摘要: 3 轮全 0-case, 每轮复测 parked 3 强(paaag/i24a1/lha3c) ssh `ls *.messages.json|wc -l` 全 0 + batch-test 6-12 remote host 跨 2 cluster 全 0 = NFS purge 全仓 remote 持续; .75-local 仅余 ojny6(已 parked); 无新 scan(最新 20261204_132326)/新 trace(20261205); 不动 ledger; 并行收口 DEDUP/LIVE-NL/AUDIT-SELF/FORGE-FIX 维持; covered≈769/6504. 教训: 这些轮的 NFS purge 诊断后被 r1865 证为**误诊**(flat glob 漏 subdir sessions/<sid>/<sid>.messages.json).

<!-- ARCHIVE r1845-r1859 (15 rounds) moved/folded to ARCHIVE_OPERATOR_DESIGNFLOW_B.md to keep MEMORY<=40KB (§8). 摘要: r1845 1GOLD o42pw(AnalogIddAggregator) · r1846 0-case NFS purge · r1847 1GOLD org0l(SpfLvariantDeriver) · r1848 1GOLD org0l postsim deck · r1849 0-case 侦察 · r1850 1GOLD xbe1r(L40WfingerScale) · r1851 0-case 2 park · r1852 0-case 池全消费 · r1853 0-case NFS purge · r1854 1GOLD jnk3p(PvtMinMaxExcel) · r1855 1GOLD xhxnv(NulvtDelvtoAllCells) · r1856 1GOLD mz270(PvtCornerSweepDeck) · r1857 0-case 池全消费 · r1858 0-case 72 fresh B-spice 解锁但 NFS purge 全 remote · r1859 0-case NFS purge 第 3 次 batch-test 8 host 全 0. -->
