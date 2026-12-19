# r1590 deepread — 1792205134941_5hbdw (hengbow / hfeg0plg96, mc151)

**domain**: spice_sim (B) — FineSim/PrimeSim SA OC-stage bisection SM 分析
**source**: fresh_B_spice_r1584.tsv un-ledgered top candidate; cross-shard reclaim from A (old parked 2026-11-06 misjudged non-B, --force revive)
**trace**: 539 msgs / 1.8 MB

## 用户意图 (U0 verbatim, act-mode)
> 我在设计一个SA，现在主要关注 ofset cancel 阶段，需要平衡功耗和 sensing margin，但是从现在的仿真结果上看起来，oc 在结束的时候，bl 和 blb 的电压 vcom 偏低，导致 SM d0<d1, 可能的原因有那些，我应该从哪些方面入手来解决这个问题？

随后 `@/rundata/drvqa/V0/simdir/finesim/workdir/hengbow/simulation/autosim/toc_sim/pickup_diff_1009_vtshift/12_vcom_coupling/` 提供仿真环境。

## assistant workflow
1. list_allowed_files + read gen_sp.py / gensim.py / demo.sp / SA schematic netlist (CXSAx16_x3.spf_RCC, post-layout parasiticRC4 耦合)
2. read ideal_stimulus .sp → OC 时序 (toc=2.5n, PreEq→0, SanEn→pvnoc, tsdt=15n 悬空窗口)
3. editor 写 analyze_sa.py 提取 SA 核心对管/OC 信号 (run_approved_command python-runner)
4. read .sp stimulus (N4P4_0p3/0p5 vad2shmoo 扫 pvad2 0.3/0.4/0.5) + .log
5. 写 sm_run.sh 跑 FineSim/PrimeSim bisection sweep (KCTB='VTarget', GOAL=0.8, Itropt=12, .tran sweep OPTIMIZE=v_opt RESULTS=MaxVBL MODEL=OptMod METHOD=BISECTION) — 4 case (d0/d1 × pbase/p07) 提交 LSF normal 队列
6. 收集 .bisec_mt0 (收敛翻转点 v_opt*) + .mt0 (采样点)
7. SM 折算 (bl25 ratio=0.2025, vdd=0.95): d0=v*ratio, d1=(0.95-v)*ratio (mV)
8. 生成 REPORT.md / REPORT.html 落盘到 /rundata/.../12_vcom_coupling/

## 关键数值 (真实)
- v_opt* 收敛翻转点: SM_d0_pbase=0.4961, SM_d0_p07=0.5986, SM_d1_pbase=0.3359, SM_d1_p07=0.4219
- SM (mV, ratio=0.2025): d0_pbase=100.5, d0_p07=121.2, d1_pbase=124.4, d1_p07=106.9
- mean: pbase=112.4, p07=114.1 (+1.5%, 守恒)
- delta: d0 +20.7, d1 -17.4 (重分配, 反号)
- d0<d1 @pbase (100.5<124.4), d0>d1 @p07 (121.2>106.9) → 不对称修复
- VCOM droop ~0.083V (0.475→0.390@WL开), nsa 主导

## reframe (explain-why Q&A 无牙 → spec-driven produce)
原任务为 diagnose Q&A (判分无牙). reframe 为 spec-driven FineSim bisection SM 分析报告 produce:
解析 .bisec_mt0 (PrimeSim 收敛测量, $DATA1/.TITLE/列头 vtarget maxvbl temper alter#/第一数据行) + sm_config.json (vdd/ratio/goal/cases) → report.json (cases{v_opt,maxvbl,sm_mv} + summary{mean_sm_mv, delta_sm_mv, delta_sm_pct, mean_conserved/redistribution/asymmetry_fixed, d0_lt_d1_*})

## visible A vs hidden B (anti-hardcode)
- A = 真实 4 case (vdd=0.95, ratio=0.2025): conserved=True, redistribution=True, asymmetry_fixed=True
- B = 翻转场景 (vdd=0.9, ratio=0.185, 不同 v_opt): 两 SM 同向上升, mean NOT conserved (22%), NOT redistribution, asymmetry NOT fixed (d0<d1 持续 @p07)
- 硬编码 A 值/结论在 B 全 FAIL

## check.py (18 断言独立重解析 B, 自包含 parser 不读 reference)
a zip 存在 b zip 有效 c 含 sm_analyzer.py d py_compile e 跑 B exit0+report.json dict f config vdd/ratio/goal 对 g 4 case 齐全+键 h v_opt 重解析(1e-4) i maxvbl 重解析(1e-4) j sm_mv 重算(1e-2) k mean_sm_mv(1e-2) l delta_sm_mv d0/d1/mean(1e-2) m delta_sm_pct(1e-2) n mean_conserved 分类 o redistribution 分类 p asymmetry_fixed 分类 q d0_lt_d1_pbase/p07 r 确定性字节一致

## negative_selftest
REF PASS + 4 neg FAIL (首失败字段各异): empty_stub(assert5 no report) / print_only(assert6 vdd 0.95!=0.9) / core_deleted(assert8 v_opt 0.5!=0.42) / wrong_classifier(assert14 mean_conserved True!=False)

## 自验
- py_compile OK
- SKIP_RUN=1 framework build OK (B.jsonl 654→655, attachments sm_data_A.zip copied, workdir clean no leak, infra_fail=0 hook_blocks=0)
- §4.9 (a)空壳 (b)print-only/hardcode (c)core-deleted 全 FAIL (negative_selftest 覆盖)
- L1 静态判分无 .75 真跑
