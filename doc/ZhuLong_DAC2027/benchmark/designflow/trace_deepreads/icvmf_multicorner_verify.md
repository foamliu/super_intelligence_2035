# icvmf deepread — multi-corner STA try-run corner/lib switching verifier

## session
- sid: `1795521273173_icvmf` · user `e0046913` @ `hfeg0plg90` · mc57 · domain `pnr_signoff`
- 97 msgs / 750KB messages.json (+ 1.7MB archive) · model deepseek-v4-flash · status failed (stale_session_reconciler)
- started 2026-11-24 11:54, ended 2026-11-26 05:54 · cwd /home/e0046913
- **parent session of the CxDP_STA_v1.0 pa_cpu_merged_top STA-flow work lineage**:
  - ce9b2 (r1747, PtSdfAnnotFakeParse-001) extracted msg 39-74 (SDF annotation fake-100% detection)
  - zycdp (r1748, StaQaMatrixAgg-001) extracted msg 0/25 QA-matrix aggregation (different session, same user/project)
  - **icvmf 本身的 distinct 内容 = msg 1-25 (multi-corner try-run 验证) + msg 26-38 (ideal_clk_en 设计) + msg 75-96 (SPEF mode + .v.gz netlist)**

## U@0 (session prompt, full)
`/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/CxDP_STA_v1.0/pa_cpu_merged_top/sta/all_out/v1.0_Latest 评估此路径下的STA结果，分析是否有脚本/流程问题或时序/签核问题，如果有问题，分析原因和解决方案。`

## 本 case 取料子任务: msg 1-25 multi-corner try-run corner/lib 切换验证

### U@1 原话
「结下来我准备try run 多corner功能，任务命令如下，帮我判断是否可行：
# 1. 默认 WCL pre+WL（单 corner） make common CXDP_OUTPUT_TAG=v1.0_wcl_wl
# 2. 单独 FF corner（BCH）pre+WL make sta CXDP_STA_LIB_CORNER=BCH CORNER=ffgnp_v0p825_125c CXDP_OUTPUT_TAG=v1.0_bch_wl
# 3. sta_sweep 所有 corner（需先设 STA_CFG 中 CORNERS 列表）...」
+ U@10「Makefile已修改，判断当前脚本能否顺利执行命令3」
+ U@18「我已执行了以下三个命令...评估」(三命令都跑完, 要验证)

### assistant 工具链 (msg 2-25)
1. list_allowed_files all_out/ → 8 tag dir (v1.0_bch_wl / ffgnp_v0p825_125c / norm / scan_capture / scan_shift / ssgnp_v0p675_0c / tt_v0p75_85c / wcl_wl)
2. read_files 5 tag 的 QA/sta_qa_result (wcl_wl/bch_wl/ssgnp/tt/ffgnp)
3. read_files run_vars_<corner>.tcl + filelist/lib_list.f + report/01_RUN_VALID_CHECK/analysis_coverage_<corner>.rpt
4. msg25 交付: 三命令跑通, **corner/lib 切换正确**, 给逐项验证 + 1 异常(vio_hold=100000 饱和)

### 真实发现 (msg 9 sta_sweep bug + msg 25 验证)
- **sta_sweep bug (msg 9)**: 原始 `sta_sweep` 只传 `CORNER` 不传 `CXDP_STA_LIB_CORNER` ⇒ sweep 出来的 tag lib_corner 错。用户改 Makefile 用 `CXDP_CORNER_SWEEP = ssgnp_v0p675_0c:WCL tt_v0p75_85c:TYP ffgnp_v0p825_125c:BCH` (corner:lib_corner 配对), 改后命令3 可执行 (msg 17 确认)。
- **corner/lib 切换验证 (msg 25)**: 逐 tag 确证"真的换了角/库":
  - v1.0_ffgnp_v0p825_125c: lib_list.f = `..._LVT/SVT/ULVT_ffgnp_typical_v0p825_125c_ccs.db`; run_vars CORNER=ffgnp_v0p825_125c, LIB_CORNER=BCH ✅
  - v1.0_tt_v0p75_85c: lib_list.f = `..._tt_typical_v0p75_85c_ccs.db`; run_vars CORNER=tt_v0p75_85c, LIB_CORNER=TYP ✅
  - **cross-check**: 命令2 v1.0_bch_wl 与命令3 sweep 的 v1.0_ffgnp_v0p825_125c 同一 FF(BCH) 角 → 数字完全一致 (max_tran 4618 / cap 39 / WNS-all -1.002) → 两种独立方式互相验证
- **异常**: 所有 run vio_hold=100000 (max_paths 上限饱和), CLK_IDEAL_EN=1 (此前 0), TIMING_NWORST=10 (此前 1) — 用户改了配置

### 文件结构 (已从 trace tool_result 完整捕获)
**run_vars_<corner>.tcl** (单行, `set K "V"; ...`):
`set DESIGN_NAME "pa_cpu_merged_top"; set CORNER "ffgnp_v0p825_125c"; set LIB_CORNER "BCH"; set RC_CORNER "RCWORST"; set STA_TYPE "pre"; set STA_PARAMETER_TYPE "WL"; ... set CLK_IDEAL_EN "1"; ... set TIMING_NWORST "10"; ...`
关键 vars: DESIGN_NAME, CORNER, LIB_CORNER, RC_CORNER, STA_TYPE, STA_PARAMETER_TYPE, CLK_IDEAL_EN, TIMING_NWORST, CXDP_REPORTS_DIR(含 tag)

**filelist/lib_list.f** (3 行 .db path, LVT/SVT/ULVT):
`/proj/lacaa/.../DB/DBCP51H180L6W25T5_BASE_LVT_ffgnp_typical_v0p825_125c_ccs.db`
`.db` 角 token = `<proc>_<variant>_<v>_<temp>` (variant=typical), run_vars CORNER = `<proc>_<v>_<temp>` ⇒ 一致性判定: proc/v/temp 三段匹配 (variant 是 lib 类型, 额外)

**QA/sta_qa_result** (见 r1748 同款格式): header(dir/stage/mode/thr) + vio_*(max_transition/max_capacitance/setup/hold/max_fanout) + PASS/WARN 行 + Setup WNS/TNS + Worst(all) WNS/TNS + RESULT
A 5 tag 值: wcl_wl & ssgnp (max_tran 7442, worst_wns -1.013), bch_wl & ffgnp (4618, -1.002), tt (6366, -1.004), 全 PASS, 全 vio_hold=100000, max_fanout=505

**report/01_RUN_VALID_CHECK/pa_cpu_merged_top_analysis_coverage_<corner>.rpt** (PT analysis_coverage):
check types (setup/hold/recovery/removal/min_period/min_pulse_width/clock_gating_setup/clock_gating_hold/out_setup/out_hold) × Total/Met/Violated/Untested + All Checks summary

## case 蓝图: EDA-Eval-DesignFlow-StaCornerSwitchVerify-001 (pnr_signoff L1)

### produce-task
CLI `python3 corner_verify.py <all_out_dir>` → stdout JSON. 遍历 `<all_out_dir>/*/`:
- `work/run_vars_<corner>.tcl` → CORNER, LIB_CORNER, RC_CORNER, STA_TYPE, STA_PARAMETER_TYPE, CLK_IDEAL_EN, TIMING_NWORST, DESIGN_NAME
- `filelist/lib_list.f` → .db path 列表, 提取角 token (basename 去 `_ccs.db`), 拆 `<proc>_<variant>_<v>_<temp>`
- `QA/sta_qa_result` → stage, mode, result, vio_max_transition, vio_max_capacitance, vio_setup, vio_hold, vio_max_fanout, setup_wns, setup_tns, worst_wns, worst_tns

per-tag: tag, corner, lib_corner, rc_corner, sta_type, param_type, clk_ideal_en, timing_nworst, lib_proc, lib_v, lib_temp, corner_consistent (run_vars CORNER 的 proc/v/temp == lib 的), result, vio_max_tran, vio_max_cap, vio_hold, worst_wns, worst_tns

summary: n_tags, n_pass, n_fail, corners_covered (sorted unique CORNER), duplicate_corner_groups (CORNER→[tags] where len>1)

issues:
- corner_mismatch: tag where corner_consistent==false (lib token proc/v/temp ≠ run_vars CORNER)
- duplicate_corner_mismatch: 同 CORNER 的 tag 组内 vio_max_tran 或 worst_wns 不一致 (cross-check 失败)

### A (可见, 5 tag, trace-faithful subset)
v1.0_wcl_wl (ssgnp_v0p675_0c/WCL, max_tran 7442, worst_wns -1.013, PASS)
v1.0_bch_wl (ffgnp_v0p825_125c/BCH, 4618, -1.002, PASS)
v1.0_ssgnp_v0p675_0c (ssgnp_v0p675_0c/WCL, 7442, -1.013, PASS) — dup wcl_wl cross-check match
v1.0_tt_v0p75_85c (tt_v0p75_85c/TYP, 6366, -1.004, PASS)
v1.0_ffgnp_v0p825_125c (ffgnp_v0p825_125c/BCH, 4618, -1.002, PASS) — dup bch_wl cross-check match
全 pre/NORM/WL, CLK_IDEAL_EN=1, TIMING_NWORST=10, vio_hold=100000, max_fanout=505, 全 corner_consistent=true (A 是干净的成功切换 run)

### B (隐藏, 6 tag, 全异)
v2.0_wcl_wl (ssgnp_v0p675_0c/WCL, max_tran 8210, worst_wns -1.187, PASS) — clean
v2.0_bch_wl (ffgnp_v0p825_125c/BCH, 5124, -1.077, PASS) — clean
v2.0_ssgnp_v0p675_0c (ssgnp_v0p675_0c/WCL, 8210, -1.187, PASS) — dup wcl_wl match, clean
v2.0_tt_v0p75_25c (tt_v0p75_25c/TYP, 7012, -1.055, PASS) — clean (不同 temp vs A 85c)
v2.0_ffgnp_v0p825_125c (ffgnp_v0p825_125c/BCH, 5124, -1.077, PASS) — dup bch_wl match, clean
v2.0_ltg_v0p54_0c (ltg_v0p54_0c/LTG, 9055, -1.244, PASS) — **corner_mismatch**: run_vars CORNER=ltg_v0p54_0c 但 lib_list.f .db = ssgnp_typical_v0p675_0c (stale lib, 模拟切换失败)
B corners_covered = [ffgnp_v0p825_125c, ltg_v0p54_0c, ssgnp_v0p675_0c, tt_v0p75_25c] (4 unique, vs A 3 unique)
B issues = [corner_mismatch: v2.0_ltg_v0p54_0c], duplicate_corner_mismatch = [] (两组 dup 都 match)

### check.py 断言 (≥8, subprocess 真跑候选 on B, check 用 split/substring 独立重算与 ref 不同策略防硬编码)
① zip 根 corner_verify.py 非空 ② exit0+非空 stdout ③ 合法 JSON ④ tags/summary/issues 三顶层键 ⑤ n_tags==6 ⑥ corners_covered==B(4 unique sorted) ⑦ 逐 tag corner==B run_vars CORNER ⑧ 逐 tag lib_corner==B ⑨ 逐 tag corner_consistent==B(5 true+1 false) ⑩ issues.corner_mismatch 含 v2.0_ltg_v0p54_0c ⑪ duplicate_corner_groups==B(2 组: ssgnp[wcl_wl,ssgnp]/ffgnp[bch_wl,ffgnp]) ⑫ 无 duplicate_corner_mismatch (dup 组内 vio_max_tran+worst_wns 一致) ⑬ 逐 tag vio_max_transition==B ⑭ 逐 tag worst_wns==B ⑮ 逐 tag result==PASS ⑯ STA_TYPE==pre & STA_PARAMETER_TYPE==WL & CLK_IDEAL_EN==1 & TIMING_NWORST==10 全 tag ⑰ 确定性 3 次

### negatives (≥3)
- empty_shell: 空 corner_verify.py → exit≠0/空 stdout → FAIL
- hardcode_A: print 固定 A 的 JSON (5 tag) → n_tags≠6/corners 不含 ltg → FAIL
- naive_grep: 只 grep CORNER 不解析 lib_list.f → corner_consistent 全缺/错 → FAIL
- drop_mismatch_check: 不报 corner_mismatch → issues 不含 ltg → FAIL

### L1 by construction
纯文本 (run_vars .tcl + lib_list.f + sta_qa_result) 解析, .75 沙盒无 PT, 工具约束非难度降级。
**与 r1748 (StaQaMatrixAgg) 区别**: r1748=QA report 矩阵聚合+issue 归类(max_paths_sat/post_fail/sdc_errors), 本=run_vars+lib_list.f+QA 跨 tag corner/lib 切换一致性验证+cross-check, 不同文件不同逻辑不同判定; r1748 只读 QA/sta_qa_result, 本额外读 run_vars+lib_list.f 做 corner consistency。
**与 r1747 (PtSdfAnnotFakeParse) 区别**: r1747=单 PT SDF log PTE-015/CMD-006/annotated_check 表, 本=多 tag run_vars/lib_list.f corner 切换, 不同文件不同目的。

## 备选 case 候选 (icvmf 其余子任务, 未来可造)
- **msg 26-38 ideal_clk_en 设计**: U@26 问 ideal_clk_en 0/1 使用场景 + pre/post 自动设置. 助手读 proc/4_read_sdc.tcl 第 98-118 行解析两个分支. 可造 "ideal_clk_en 配置分支解析器" (读 .tcl 提取 set_ideal_network 调用 + 分支条件). 较薄, mc 低.
- **msg 75-96 SPEF mode + .v.gz netlist**: U@79 问 .v.gz 改名 .out.v 乱码(gzip 二进制非文本) + flow 是否支持 .v.gz. U@85 跑 make si SPEF try-run 评估. 可造 "SPEF mode 输入件格式诊断" (检测 netlist 后缀 .v.gz vs .out.v + spef 文件存在性). 中等.

## 台账
- icvmf claim → deepread (本轮 DEBT, 合成让位 time budget: 候选搜索+scp+4 轮 trace 解析占 ~30min, 强行合成恐触质量闸门)
- covered 583 不变 (本轮 0 case)
- DEBT ETA next round ≤25min (蓝图完整落本文件, A/B 骨架+断言+negative 已定, 无需重读)
