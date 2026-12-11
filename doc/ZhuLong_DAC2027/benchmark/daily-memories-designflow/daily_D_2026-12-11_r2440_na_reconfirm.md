# daily_D_2026-12-11_r2440_na_reconfirm.md

## r2440 流水（non-Lite D 桩体检 NA-reconfirm 2 条轮, 2026-11-27 non-Lite-485, 2026-12-11）

唤醒首查 GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 7 条 cases
(A=2/C=5), shard=='D'=0 → P0 维持 clear, 无 forge-fix 动作. TSV 快照 5 行(12-08)滞后以 API 为准
(r2410-r2413 已修完 7 条全 pending 待复审).

并发协调: super_intelligence 仓工作树有并发 shard-D agent 活动(r2437 DEDUP + r2439 DEDUP,
占 case_dedup_verdict_D.tsv + live_eval_changes.tsv + MEMORY_D.md). 避碰选 non-Lite 桩体检
(live_eval_review_nonlite_D.tsv 未被并发碰, 安全). r2425 已触 §6 止损(mc≥5 fresh 池饱和),
本轮不造题, 按 2026-11-27 最高优先令做 non-Lite-485 桩体检 §7.4 waveform 专项.

抽 2 条 r1-stale-NA(未 reconfirm) 波形/analog 域:

### ① FmInstFreq-001 NA-reconfirm no GAP
- trace: e0023936@10.129.32.75 mc44 sess 1793093179379_4ne3u, waveform 域
- task: WaveView ACE Tcl 脚本算 FM 信号瞬时频率 f=1/(t2-t1) from RISE 扫描, append 到新波形 "frequency", 新窗口显示
- check: 16cond(a-p) subprocess tclsh harness(harness.tcl+wv_stubs.tcl 离线 WaveView 模拟器)
  on hidden config_B/B2(不同 EDGE_TIMES) + 独立 oracle _expected_freqs 重算 + anti-hardcode
  (cond-o A-specific literals absent + cond-m B differs from A) + determinism(cond-p 3 reruns)
- 验证: REF 16/16 PASS(return True) + negative_selftest 6 neg ALL FAIL[empty_shell/print_expected/
  ref_core_deleted/naive_fall_scan/naive_first_only/naive_wrong_formula] NEG_RC=0
- hardcode_a stub(本轮自构: 全 API 调用正确但硬编码 A 的 5 个 freq 值为字面量, 不从 scan 算) →
  FAIL at cond(m) B append count 5!=6(B 有 7 edges→6 freq points, stub 只硬编码 A 的 5 个) ✓
- realbin=0(tclsh + offline wv_stubs.tcl/harness.tcl 模拟器, 无真实 WaveView 二进制; 诚实物化:
  check docstring 明确 "offline WaveView ACE Tcl emulator feeds FAKE rise-edge times")
- §7.4 PASS(非 vision: Tcl 脚本生成+文本解析, 非波形图视觉读数; judge_layers=[L0,L1])
- 判据: 判分不实质依赖真实 EDA 工具产物(离线 tclsh stub)+诚实离线化+check 有牙 → NA-reconfirm(与 r1 旧判一致, 无 GAP)
- ⚠ DEDUP 注记: FmInstFreq-001 与 FMFreqVsT-001(r2431 GAP-FIX)同 user e0023936 同任务主题
  (FM 瞬时频率 Tcl ACE 脚本), 但不同 session(4ne3u mc44 vs qb1ua mc103), 需后续 DEDUP 裁决
  (SAME_TRACE_DUP vs CROSS_TRACE_DUP). 本轮仅记注, 不动 DEDUP TSV(并发 r2439 占用).

### ② Ddr5ClDelayPivot-001 NA-reconfirm no GAP
- trace: ericw@hfhds206 mc28 sess 1789610397098_48m5j, analog_context 域
- task: 解析 DDR5 DRCPA Task4FSM.v(`ifdef FF/elsif TT/elsif SS 选择 CL_tCK)→ 生成 Speed×corner
  CL delay pivot CSV(CL_delay = CL_tCK × (2000/data_rate))
- check: 14+cond(30 _fail calls) subprocess 跑候选 ddr5_cl_delay_pivot.py on hidden B Task4FSM.v
  + 独立断言 CSV header/row_count/values + cross-input A' anti-hardcode(cond-14 A' value mismatch)
  + BANNED_IMPORTS(subprocess/socket/urllib/ctypes/numpy/pandas 禁 SUT 调外部工具) + hardcode_a guard(cond-5 row count)
- 验证: REF CHECK PASS(return True) + negative_selftest 5 neg ALL FAIL[empty_shell(FAIL cond-3)/
  print_only(FAIL cond-3)/hardcode_a(FAIL cond-5 row count 10!=13)/core_deleted(FAIL cond-4 header)/
  neg_fake_hardcode_b(FAIL cond-14 A' value mismatch row 0 col 1 got 18.95 expected 19.79)] NEG_RC=0
- realbin=0(纯 Python Verilog 文本解析+CSV 生成, 无 EDA 工具二进制; BANNED_IMPORTS 防绕过)
- §7.4 PASS(非 vision: Verilog 文本+CSV 表格解析, 非波形图视觉读数; judge_layers=[L0,L1])
- 判据: 判分不实质依赖真实 EDA 工具产物(纯 Python 解析)+诚实离线化+check 有牙 → NA-reconfirm(与 r1 旧判一致, 无 GAP)

### 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON, 未碰别 shard 文件
- 无口径变更不登记 live_eval_changes.tsv
- TSV 2 行 round tag 更新 r1→r1+r2440-桩体检-na-reconfirm, live_verdict LIVE-NA→NA-reconfirm
- 未 git add *.jsonl

### .75 REACH_OK
本轮纯本地 subprocess 桩体检(tclsh+python), 未触 .75 实跑.

review 50→52/485.
