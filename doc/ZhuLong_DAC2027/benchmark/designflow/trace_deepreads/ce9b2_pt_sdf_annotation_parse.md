# ce9b2 — PT SDF-mode STA log + QA fake-annotation 解析 (deepread)

- session: `1795672473238_ce9b2` · user `e0046913` · host `hfeg0plg90` · mc75 · domain `pnr_signoff`
- msgs 165 / 1.1MB · nested path `/home/e0046913/.cline/data/sessions/1795672473238_ce9b2/1795672473238_ce9b2.messages.json`
- scp DONE 到 .75 workdir（ce9b2.messages.json 1.1MB RC=0）
- trace_source real_task_summary: CAD工程师 PrimeTime STA flow (CXDP_STA_v1.0) pa_cpu_merged_top，try-run SDF 模式（write_sdf→read_sdf），发现 sta_qa_result 的 "SDF annotation=100%" 是假的（10_qa.tcl 用了歧义命令 `report_annotated` 触发 CMD-006，QA perl parse_rate 落到危险默认值 100%），改进脚本用 `report_annotated_delay -summary` / `report_annotated_check` 独立解析。

## 与既有 PT case 区别
- r1738 PtReadSdcErrorParse = read_sdc 阶段 SEL-005 错误解析
- r1744 PtLinkBlackboxParse = link_design 阶段 LNK-005/LNK-043 blackbox 解析
- **本 case = read_delay(SDF) 阶段 PTE-015 + run_qa 阶段 CMD-006 歧义命令 + QA parse_rate 危险默认值（fake 100%）+ report_annotated_check 表解析** —— 不同 PT 阶段、不同 code 家族、不同解析逻辑。

## 真实数据（F1 证据，从 trace tool_results 提取）

### 1. PTE-015 read_sdf net-delay 注释失败（13 条，buggy run log lines 291-303ish）
格式：`Error: Net delay from pin '<src_pin>' to pin '<dst_pin>' ... (PTE-015)`
真实 target pins（src pin 前缀家族）：
- `pa_cpu_merged_top_inst/x_pa_core_top/x_pa_core/x_pa_lsu_top/x_pa_dcache_top/x_pa_dcache_data_array_way{0,1}_bank{0,1}/x_pa_spsram_1024x32/pa_cpu_merged_top_mbist_tespert_boat_b0_wrapper_m{6,7,8,9}_inst/uvt_pvcell_clk_mux2_mbist_clk_or_jtag_tck` (4 条 dcache data array)
- `.../x_pa_ifu_top/x_pa_ifu_ifetch_axi/x_pa_ifu_icache_axi/x_pa_ifu_icache_data_array/x_pa_spsram_1024x32_1/pa_cpu_merged_top_mbist_tespert_boat_b0_wrapper_m2_inst/...` (ifu icache)
- `.../pa_cpu_merged_top_mbist_tespert_boat_b0_inst/uvt_pvcell_clk_mux2_mbist_clk_or_jtag_tck/...` (top mbist)
共 13 条，全是 mbist_clk_or_jtag_tck clock-mux cell 的 net delay 注释失败。

### 2. CMD-006 歧义命令错误（buggy run, run_qa step, line 605-606）
```
Error: ambiguous command 'report_annotated' matched 4 commands:
	(report_annotated_check, report_annotated_delay, report_annotated_parasitics ...) (CMD-006)
```
这是 10_qa.tcl line 114 `if {[catch {set ann [report_annotated -delay_type min_max]}]}` 触发的——`report_annotated` 是歧义前缀，PT 拒绝执行。

### 3. `_fd` channel 错误（buggy run, line 613）
```
CXDP-WARN: could not scan QA summary for FAIL: can not find channel named "_fd"
```
（catch 吞掉 report_annotated 失败后，$fd channel 状态损坏）

### 4. QA parse_rate 危险默认值 → fake 100%（sta_qa_result line 33）
```
PASS: SDF annotation = 100%
```
真实情况：10_qa.tcl line 117 `puts $fd "sdf_annotation: "` 后面是空的（catch 失败），QA perl 脚本 line 84 `elsif (/sdf_annotation:/) { $sdf_rate = parse_rate($FH); }` 的 parse_rate 找不到数字 → 返回默认 100%。

### 5. report_annotated_check 表（FIXED run, lines 605-622，修复后用 report_annotated_check 成功输出）
```
Report : annotated_check
Design : pa_cpu_merged_top
Version: U-2022.12-SP5
Date   : Thu Nov 26 11:13:05 2026
                              |           |           |    NOT    |
    Timing check type        |    Total  | Annotated | Annotated |
-----------------------------+-----------+-----------+-----------+
 cell setup arcs             |   114000  |   114000  |        0  |
 cell hold arcs              |   114000  |   114000  |        0  |
 cell recovery arcs          |    39277  |    39277  |        0  |
 cell removal arcs           |    39277  |    39277  |        0  |
 cell min pulse width arcs   |   453458  |   453458  |        0  |
 cell min period arcs        |       12  |       12  |        0  |
-----------------------------+-----------+-----------+-----------+
                             |   760024  |   760024  |        0  |
```
列：Timing check type | Total | Annotated | NOT Annotated。6 行 arc 类型 + 1 行 total。

### 6. sta_qa_result 格式（CXDP STA QA Report）
header + violation counts（blackbox_count / vio_clock_tran / vio_max_transition / vio_min_pulse_width / vio_clock_type / vio_max_capacitance / vio_setup / vio_hold / vio_signal_level / vio_glitch / vio_max_fanout）+ PASS/WARN 行 + Setup/hold WNS/TNS + RESULT: PASS/FAIL。
v1.0_sdf (buggy): vio_hold=100000 (ideal_clk cap), max_tran=1457, max_cap=34, max_fanout=400, setup=0, RESULT PASS, "SDF annotation = 100%" (fake)
v1.0_sdf (fixed rerun): 同上数字 + 真实 annotated_check 表（all 760024 annotated, 0 NOT annotated）→ 100% 这次是真的

### 7. 10_qa.tcl 关键逻辑（lines 106-119）
```tcl
# ---- 3. Annotation-rate status (best-effort, wrapped in catch) ----
if {$STA_PARAMETER_TYPE eq "SPEF"} {
    if {[catch {set ann [report_annotated_parasitics -summary]}]} { ... }
    puts $fd "spef_annotation: "
} else {
    # FIX : 'report_annotated' is ambiguous (CMD-006: matches 4 commands).
    #         Use the full command name 'report_annotated_delay -summary'.
    if {[catch {set ann [report_annotated_delay -summary]}]} { ... }
    puts $fd "sdf_annotation: "
}
```

## Case 设计蓝图

**task_id**: `EDA-Eval-DesignFlow-PtSdfAnnotFakeParse-001` (pnr_signoff L1)

**任务（用户原话锚 U11）**：「最开始的sta_qa_result 里的 SDF annotation = 100% 是假的——它并非独立从 PT log 解析，而是来自 parse_rate 函数的一个危险默认值。因此我改进了此脚本，重跑了sdf模式，评估本次sta结果。」

**produce-task**: CLI `<pt_sdf_log> <qa_result> -> stdout JSON`，独立从 PT SDF-mode log 解析：
1. PTE-015 read_sdf net-delay 注释失败（count + target pin 集合 + 家族分类[mbist_clk_mux]）
2. CMD-006 歧义命令错误（run_qa step，是否出现 `ambiguous command 'report_annotated'`）
3. `_fd` channel 错误（`can not find channel named "_fd"`）
4. report_annotated_check 表（若 fixed run 出现）：6 arc 类型各自 Total/Annotated/NOT_Annotated + total 行自洽
5. QA report violation counts + RESULT verdict
6. **关键判分点**：detect "SDF annotation = 100%" 是 verified 还是 fake —— 若 log 有 CMD-006 + 无 annotated_check 表 + qa_result 有 "SDF annotation = 100%" ⇒ 标 `sdf_annotation_verified=false`（fake）；若 log 有 annotated_check 表全 annotated ⇒ `sdf_annotation_verified=true`

**A（可见，buggy run 忠实重建）**: A_sta_pre_SDF_ssgnp_v0p675_0c.log（13 PTE-015 + CMD-006 + _fd 错误 + 无 annotated_check 表 + 干扰 PTE-060 warning + banner）+ A_sta_qa_result（vio_hold=100000 + "SDF annotation = 100%" fake + RESULT PASS）
**B（隐藏，fixed run 全异）**: B_sta_pre_SDF_ffgnp_v0p825_125c.log（不同 corner，9 PTE-015[不同 target pins，含 1 个非 mbist 家族防硬编码] + 无 CMD-006 + 有 annotated_check 表[不同 arc 数: setup 98000/hold 98000/recovery 31000/removal 31000/mpw 380000/period 10, total 639010, 全 annotated] + 不同 PTE-060 干扰）+ B_sta_qa_result（不同 vio 数字 + 真实 "SDF annotation = 100%" verified + RESULT PASS）

**check.py 断言（≥16）**: subprocess 真跑候选 on B；check 用 split+手动列扫描独立重算（与参考解 regex 不同策略）：
1. pte015_count == B 真值（≠A 13）
2. pte015 target pin 集合 == B 真值
3. pte015 by_family（B 含 1 非-mbist 防硬编码）
4. cmd006_present == false（B 无，A 有）
5. fd_channel_error_present == false（B 无）
6. annotated_check_present == true（B 有，A 无）
7. annotated_check arc 行数 == 6
8. setup Total == B 真值
9. hold Total == B 真值
10. recovery Total == B 真值
11. removal Total == B 真值
12. min_pulse_width Total == B 真值
13. min_period Total == B 真值
14. total 行 sum 自洽（6 arc Total 之和 == total 行 Total）
15. total NOT_Annotated == 0（全 annotated）
16. sdf_annotation_verified == true（B：有表 + 全 annotated + 无 CMD-006）
17. qa_result RESULT verdict == PASS
18. qa_result vio_hold == B 真值
19. 确定性 3 次
（k_check == k_rationale == 19）

**negative（≥4）**: empty_shell / hardcode_A_values / naive_grep_PTE / drop_annotated_check_table → 全 FAIL

**L1 by construction**: 纯文本 log 解析，.75 沙盒不跑用户 PT flow，工具约束非难度降级（同 r1738/r1744 同款）。

## 自验计划（next round ≤25min）
- ref check()->True + 4 negative 全 FAIL -> NEG_SELFTEST_OK
- §4.9 退化提交 3 种（空壳/print 期望 A/删核心分类）全 FAIL
- SKIP_RUN=1 结构合法（A 580->581, attachments copied, workdir leak 自检, 0 check.py/reference/hidden 泄漏）
- test 字段与 check.py 字节级 IDENTICAL sha256_16
- k_check==k_rationale==19
- 台账 ce9b2 claim->case, covered 581->582

## 状态
- 本轮：deepread DONE + scp DONE + 蓝图完整 + claim 待落
- DEBT: 1 未合成，ETA next round ≤25min（蓝图完整无需重读，A/B 骨架已定）
