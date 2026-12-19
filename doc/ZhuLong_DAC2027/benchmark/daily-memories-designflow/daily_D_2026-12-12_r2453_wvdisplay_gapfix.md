# daily_D r2453 — WvDisplaySignalInWv-001 §2.1 桩体检 GAP-FIX (concurrent w/ r2454-r2456)

**日期**: 2026-12-12  **轮次**: r2453 (concurrent/parallel to r2454-r2456)
**主线**: 2026-11-27 non-Lite-485 桩体检 §7.4 waveform 专项
**shard**: D  **DEBT**: 0  **WAITING**: 0

## 唤醒首查
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 7 条 cases 全 shard A(1)/C(6), **shard=='D'=0 → P0 维持 clear**。TSV 快照 `forge_fix_queue_D.tsv` 5 行 (2026-12-08) 滞后, r2410-r2418b 已修完全 pending 待复审, 以 API 为准。
- **.75 infra-block (铁律 2)**: `eda_flow open_session` → timeout(600s)@8670。非能力结论, 本轮记 infra 降级, 不造题 (造题需 .75 scp messages.json + scan summary.tsv)。
- 并发重度: r2454/r2455/r2456 活跃, shared TSV (live_eval_changes / 非lite) + cases/D 被占, MEMORY_D=148KB 4.6×超32KB红线归档阻塞。
- r2425 §6 止损: mc≥5 fresh 池饱和不造题。
- MeasStmtExtract-001 /nasdata portability gap (r2451/r2452 deferred DEBT): 评估后判定**非本轮范围** — 111 case 共性 pattern, `__file__`-based 修法会破坏 reference dir 直接 selftest (../../assets 不存在), 非单 case 能修, defer。

## 本轮主产出: WvDisplaySignalInWv-001 §2.1 桩体检 GAP-FIX

**选料**: 避碰并发 (WaveCmpScriptAnalysisQA-001 被 r2454 占), 从 non-Lite TSV 选 r1-2026-11-27 unreconfirmed waveform: **WvDisplaySignalInWv-001** (shaoyou@hfeg0pkn003 sess elali, judge_layers=[L1] k=14, domain=waveform)。

**桩体检发现 GAP**: check.py 14 cond (a-n) 纯静态 Tcl 源码文本解析 (无 subprocess 跑候选, realbin=0 诚实离线化 WaveView 不可沙盒)。构造 right-shape-wrong-value stub:
- `right_shape_bogus_var`: `sx_display_wave $wv $bogus` ($bogus 未定义变量) → **PASS = FALSE POSITIVE**
- `right_shape_wrong_obj`: `sx_display_wave $wv $sf` ($sf=sim file 错误对象) → **PASS = FALSE POSITIVE**

根因: cond (n) 仅禁 `second_arg == $sig_param`, 未要求 2nd arg == `sx_find_wave_in_file` 捕获变量。违 §4.3「🚫 仅子串/形状式断言」风险 — 验形状不验数据流链接。

**GAP-FIX (断言只增不减 14→15)**: 加 cond (o) 数据流链接:
```python
# o. set <wavevar> [sx_find_wave_in_file ...] 的 <wavevar> 必须 == sx_display_wave 2nd arg
set_wave = re.search(r"set\s+(\w+)\s+\[sx_find_wave_in_file\b", body_nc)
assert set_wave, "proc body must capture sx_find_wave_in_file result into a variable"
wave_var = set_wave.group(1)
assert second_arg == ("$" + wave_var), "sx_display_wave 2nd arg must be $<wavevar>"
```

**验证**:
- REF selftest: 15/15 PASS (return True) ✓
- 4 negative (header_only/hardcode_vvg/wrong_api/no_update): ALL FAIL distinct (b/c/d/g) ✓ 无回归
- §4.9 三假 + hardcode_a (empty/print_only/core_deleted/hardcode_a): ALL FAIL ✓
- right_shape_bogus_var: FAIL (o) `$bogus must be $wave` ✓ (原 PASS=GAP, 已修)
- right_shape_wrong_obj: FAIL (o) `$sf must be $wave` ✓ (原 PASS=GAP, 已修)
- correct_ref: PASS ✓ (唯一合法 PASS)

**case JSON sync**: test field == check.py (sha8 c9833fdb→d69e7e22, size 11441→12449); k_check/k_rationale 14→15; test_rationale 重写 "12 条断言"→"15 条断言" (原 stale: ①-⑫ + ⑬⑭ 已有但 prefix 仍写 12; 补 ⑮o); check_sha/check_sha256/check_size 同步; judge_layers=[L1] 不变 realbin=0。

**SKIP_RUN=1 eval/run_one.sh WvDisplaySignalInWv-001 --shard D**: deploy OK, workdir clean (no check.py/reference/hidden), leak 自检通过, hook_blocks=0。verdict=FAIL 仅因 SKIP_RUN cline 未产 submit.zip (预期, 非真 FAIL)。

**§7.4 红线第1条自查 PASS**: 本 case 是 produce-Tcl-script 任务 (生成 display_signal.tcl 显示信号), 非读波形图任务; 静态源码结构校验 = 交付物本身, shape=correctness, 诚实离线化无降级。

## 台账登记
- `live_eval_changes.tsv` 追加 1 行 (口径变更=断言增加, 必登记): WvDisplaySignalInWv-001, k 14→15, sha8 d69e7e22。
- `live_eval_review_nonlite_D.tsv` row 447 更新: live_verdict LIVE-NA→NA-reconfirm, round r1→r1+r2453-桩体检-gapfix (fcntl LOCK_EX 原地写, 571 行完整)。

## 守红线
- ✅ 断言只增不减 (14→15), 阈值不放宽, 条件不删
- ✅ 未改 prompt/assets/hidden/题面/图
- ✅ 未碰别 shard case, 未 git add *.jsonl
- ✅ 未降级 L2.live→L1 (本 case 本就 L1)
- ✅ .75 infra-block 记 infra 非能力结论 (铁律 2)
- ✅ 无 try/except:pass 包实跑断言 (本 case 纯静态)

## 计数
LIVE-NL: D review 58→59/485 · NA=34 · 判分契约-GAP-FIX 5→6 (WvEyeSelect r2423 + FMFreqVsT r2431 + ShiftInterval r2454 + WvDisplaySignalInWv r2453 + 2 prior)。
