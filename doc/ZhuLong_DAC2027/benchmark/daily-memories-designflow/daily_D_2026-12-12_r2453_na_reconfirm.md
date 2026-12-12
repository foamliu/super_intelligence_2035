# daily_D 2026-12-12 r2453 — non-Lite D 桩体检 NA-reconfirm 2 条 (§7.4 waveform 专项)

## P0 复核
唤醒首查 GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 7 条 cases
全 shard A(1)/C(6), **shard=='D'=0** → P0 维持 clear, 无 forge-fix 动作.
(r2448/r2451b/r2452 已清空 8 D case 全 pending, 待 6AM cron reviewer 复审.)

## 并发协调
工作树重度并发: live_eval_review_nonlite_D.tsv(M 态) + case_dedup_verdict_D.tsv(M 态)
+ discuss/D.md(M 态) 均被并发 D agent 占. 按 r2439 既有避碰模式:
选 2 条 r1-stale-NA waveform 域桩体检, **不写共享 TSV(tag 推迟)**, 仅写 daily+MEMORY,
无 check.py/case JSON 改动(NA-reconfirm no GAP)不登记 live_eval_changes.tsv 不提交 EDA-Flow-Bench 仓.

## 桩体检 2 条

### ① WvDisplaySignalInWv-001 [waveform NA-reconfirm no GAP]
- trace: shaoyou@hfeg0pkn003 sess 1793777039061_elali mc80
- 任务: WaveView ACE Tcl 脚本 display_signal.tcl, proc display_signal {signame}
  将信号显示到当前活动波形窗口 (sx_get_active_wv→sx_current_sim_file→
  sx_find_wave_in_file→sx_display_wave→sx_update_wv)
- judge_layers=[L0,L1] k_check=14 k_rationale=14
- contract: return True / raise AssertionError ✓ (line 248 return True)
- check 14cond(a-n) 静态 Tcl 源码分析:
  (a)zip 含 display_signal.tcl 非空 (b)proc display_signal 单参数 signame
  (c)sx_get_active_wv (d)sx_current_sim_file (e)sx_find_wave_in_file 且 body 用 $sig_param
  (f)sx_display_wave (g)sx_update_wv (h)NULL/empty 错误处理
  (i)引用 v(vg) 演示调用 (j)花括号+方括号平衡 (k)无 FORBIDDEN_TOKENS(exec/system/subprocess...)
  (l)anti-hardcode: B_SIGNALS[v(vd)/v(out)/v(vdd)/v(in)] 不在 body + v(vg) 不硬编入 find_wave_in_file
  (m)API 链顺序: sx_find_wave_in_file 必在 sx_display_wave 之前
  (n)sx_display_wave 第 2 参数须是 $wave 非 $sig_param (防 threading raw signal name)
- 验证:
  - REF self-test: SELF-TEST PASS (14/14) ✓
  - negative_selftest: 4 neg ALL FAIL (header_only→b / hardcode_vvg→e / wrong_api→d / no_update→g) ALL_NEG_FAIL=True ✓
  - **right-shape-wrong-value stub 1** (全 5 sx_* API+proc+param+NULL+v(vg) demo 但 display 在 find 之前):
    FAIL cond (m) API chain order ✓
  - **right-shape-wrong-value stub 2** (正确顺序但 sx_display_wave $wv $signame 非 $wave):
    FAIL cond (n) display_wave 2nd arg ✓
  → check 验 API 链顺序与参数语义 非仅形状 = 有牙 ✓
- tempfile: mkdtemp prefix=chk_ + finally shutil.rmtree ✓ 无泄漏
- realbin=0 纯静态 Tcl 文本分析无 EDA 工具二进制
- §7.4 PASS: 非 vision, Tcl 脚本生成任务无波形图视觉读数, 无降级

### ② WvProbeReuseGuideQA-001 [waveform NA-reconfirm no GAP]
- trace: xiaoyu1d@hfeahpc501 sess 1793929018140_trfp9 mc40
- 任务: WaveView doc-search QA 工具 wv_probe_reuse_guide.py 读手册+自然语言问题
  → 结构化操作指南 JSON (probe 信号跨波形复用 how-to)
- judge_layers=[L0,L1] k_check=16 k_rationale=16
- contract: return True / raise AssertionError ✓ (line 288 return True)
- check 16cond(a-p) subprocess 跑候选 on hidden B/B2/B3(不同手册+问题):
  (a)tool 存在 (b)py_compile (c)B run exit 0 + valid JSON 9 required keys
  (d)B primary_command==sx_save_session (e)B command_parameters 含 file_path
  (f)B params 非空 (g)B procedure_steps 非空 + 含 sx_save_session
  (h)B2 primary_command==sx_export_data (i)B2 all 9 keys
  (j)B3 primary_command==sx_signal
  (k)anti-hardcode: A 的 sx_get_wave_fullname 不在 B primary
  (l)anti-hardcode: A 的 extract_replay 不在 B command_parameters
  (m)data-grounding: B primary_command 须在 manual_B 文本中出现
  (n)B prerequisites 含 session/file (o)B question 逐字回显
  (p)3-seed md5 确定性
- 验证:
  - REF check() 直接调用: returns True → PASS ✓
  - negative_selftest: 3 neg ALL FAIL (empty_shell/print_expected/delete_core) ALL_NEGATIVES_FAIL=PASS ✓
  - **right-shape-wrong-value stub** (legit parse manual+all 9 keys+valid 结构 但恒返 sx_save_session):
    FAIL cond (h) B2 primary_command=sx_save_session expected sx_export_data ✓
  → check 验 primary_command 精确值 per hidden input 非仅形状 = 有牙 ✓
- tempfile: mkdtemp prefix=__chk_ + finally shutil.rmtree ✓ 无泄漏
- realbin=0 Python markdown 解析, subprocess 仅跑 SUT py, 无 EDA 工具二进制
- §7.4 PASS: 非 vision, doc-search QA markdown 解析无波形图视觉读数, 无降级
- ⚠ §4.4 packaging note: __main__ block `check(ref,wd)=="PASS"` 但 check() returns True
  (非 "PASS" 字符串) → __main__ self-test 误打印 FAIL, 仅诊断 bug 非判分 GAP
  (check() 本身 return True 框架契约满足, framework 直调 check() 判 PASS 正确)

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON
- 未碰别 shard 文件
- 无口径变更不登记 live_eval_changes.tsv
- 未 git add *.jsonl
- TSV 2 行 tag 推迟 (并发占 live_eval_review_nonlite_D.tsv M 态, 待 contention 消后补)

## 心跳
- LIVE-NL: D review 53→55/485 · NA 32→34 · (TSV tag 推迟)
- DEDUP: D total=139 · done=74 (不变)
- AUDIT-SELF: D 128/128 收口
- .75 REACH: 本轮纯本地桩体检未触沙盒 (realbin=0)
- 📦 体积: TASK=收敛 / MEMORY=下示
