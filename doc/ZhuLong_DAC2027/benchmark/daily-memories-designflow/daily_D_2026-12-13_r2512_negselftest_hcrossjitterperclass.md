# daily D r2512 — §4.4 negative_selftest 抽查 HcrossJitterPerclassProduce-001 (2026-12-13)

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 1 条:
  - `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard=A domain=pnr_signoff revise 2026-12-11 06:01
- **shard D = 0** → P0 维持 clear, 无 forge-fix 动作.
- forge_fix_queue_D.tsv (12-08 stale 快照 5 条) 滞后于 API, 以 API 为准.

## .75 可达性
- `eda_flow.list_files({dir:"/home/t0002965/log"})` → 超时 (600s talking to sandbox http://10.129.32.75:8670).
- 第 52 轮连续 infra-block (r2460→r2512).
- 铁律2: 记 infra (非能力结论). 造题 / non-lite realbin 不可行 → 降级下轮重试.
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace, 无 .75 无法深读; r2496 交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当).

## 本轮主产出: §4.4 每轮抽查 1 条 negative_selftest
**Case**: `EDA-Eval-DesignFlow-HcrossJitterPerclassProduce-001`
- domain: **waveform** (high-risk vision class, §7.4 红线第1条复核对象)
- judge_layers: `["L1"]`
- k_check: 15
- trace_source: botaoj / mc=169
- 任务: H-crossing jitter per-class 统计 — oute/outo rise/fall_count + period_rise/fall + max_tie_rise/fall/all + dcd, 线性插值穿越计数独立 oracle.

### 验证结果
1. **判分契约**: `check.py` `return True` (line 164) — 合规.
2. **test_rationale**: `15 条断言：①submit.zip 含 hcrossing_jitter.py 且对隐藏 B exit 0 且产出 report.json ②report.json 含 signals.oute/outo 两段 ③oute rise_count 精确匹配独立 oracle（线性插值穿越计数）④oute fall_count ⑤outo rise_count ⑥outo fall_count ⑦oute period_rise（LSQ 文率=整周期）TOL 1.0ps ⑧oute period_fall ⑨period_rise==period_fall ⑩max_tie_rise TOL 0.20ps ⑪max_tie_fall ⑫max_tie_all ⑬oute dcd TOL 0.50ps ⑭outo dcd ⑮TIE 数组长度==边沿数+|TIE|<=max_tie_all+tol+缺输入文件非零退出` — k=15 清单完整.
3. **negative_selftest.py** 运行:
   - GOLD (reference_submit.zip): **PASS** (rc=0) "CHECK: PASS"
   - NEG empty_shell: **FAIL(ok)** (rc=1) "CHECK: FAIL - report.json not produced"
   - NEG print_expected: **FAIL(ok)** (rc=1) "CHECK: FAIL - [oute] rise_count 713 != oracle 790"
   - NEG hardcode_a: **FAIL(ok)** (rc=1) "CHECK: FAIL - [oute] rise_count 713 != oracle 790" (A 值≠B 值, anti-hardcode 设计正确)
   - RESULT: ALL GOOD ✓
4. **§7.4 红线复核 (waveform 域)**: check.py 真跑候选 `subprocess` 于 hidden B (`fixture_B.csv` 1.7MB), 断言 rise/fall_count 经**独立线性插值穿越计数 oracle**, **非"读数值降级"** — §7.4 红线第1条 ✓.

### 观察记录
- 该 case 3 neg (empty_shell / print_expected / hardcode_a) 覆盖 §4.9 精神; hardcode_a 是比 core_deleted 更强的 anti-hardcode 测试, 未补 core_deleted 以避免过度修改 (守"断言条数只增不减、条件不删"红线; 加 neg 不改 check.py).
- hidden B (`reference/.../hidden/fixture_B.csv` 1.7MB + `truth_B.json`) 与 visible A (`assets/.../fixture_A.csv` 92KB) 规模/取值结构性不同, anti-hardcode B 设计 ✓.

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden.
- 未碰别 shard 文件.
- 未 `git add` 任何 `*.jsonl`.
- 纯本地只读抽查, 未触 .75 (infra-block).

## 全 D 工作线维持
- DEDUP CLOSED
- AUDIT-SELF CLOSED
- anti-hardcode GAP=0 (696)
- CONTRACT P1+P2+P3 done
- LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75)

## 体积
- TASK=42KB (只读超红线不可改)
- MEMORY=30.5KB (<32KB 达标)
