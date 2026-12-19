# r2518 — §4.4 抽查 WvTblSignalAnalyzeProduce-001 §4.9 anti-hardcode ROBUST + .75 infra-block r58

**日期**: 2026-12-13
**shard**: D (netlist_wave)
**主产出**: §4.9 anti-hardcode 抽查 WvTblSignalAnalyzeProduce-001 = ROBUST 无 GAP

## P0 forge-fix 复核
- GET /api/fixing (Bearer forge-agent-2026) 返 1 条: `EDA-Eval-DesignFlow-SdcUnitPsFix-001` shard A (pnr_signoff, revise 2026-12-11 06:01)
- shard==D==0 → P0 维持 clear, 无 forge-fix 动作
- TSV forge_fix_queue_D.tsv 5 条是 12-08 cron stale 快照 (r2448 已修完回推 forge), 以 API 为准

## .75 可达性 (infra-block r58)
- eda_flow list_files(dir=/home/t0002965/log, pattern=*.log) → error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"
- 第 58 轮连续 (r2460-r2518), 铁律2 记 infra 非能力结论
- 造题/non-lite realbin/WaveCmosAvg45 L2.live 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace; r2496 交叉验证 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当)

## 本轮主产出: §4.4 抽查 WvTblSignalAnalyzeProduce-001 §4.9 anti-hardcode

**Case**: EDA-Eval-DesignFlow-WvTblSignalAnalyzeProduce-001
- domain: waveform, judge_layers: [L1], k=14
- trace: deniss @ hfhds201, session 1794402601515_cs3x5, mc=163
- 任务: 解析 WaveView .tbl 波形导出, 逐信号时序分析 (digital 边沿/脉冲/tr/tf, analog 过零/v_min/v_max), 输出 JSON
- §7.4 红线优先: waveform 域 vision-line 核心评测对象

### check.py 防线分析
check 硬编码 hidden B 的期望值, 在 B 上跑 candidate 后断言:
1. reports 是 list, len≥7
2. found_count≥7
3-9. 4 个 clock (clk_dqs/dqs_pad/cas_n/we_n) 各: findable / type=digital / n_rising=5+n_falling=5 / v_low≈0+v_high≈1.2 / rise avg 50%tol / fall avg 50%tol / high n=5+low n=5
10-14. sense_ramp: findable / type=analog / v_min≈0.1 / v_max≈1.1 / v_mean≈0.6
15. len(reports)==7

**核心 anti-hardcode 防线 = per-clock tr/tf 各异**:
- rise: clk_dqs=1.2e-10, dqs_pad=2.0e-10, cas_n=2.4e-10, we_n=1.0e-10 (跨 2.4×)
- fall: clk_dqs=2.0e-10, dqs_pad=1.2e-10, cas_n=1.6e-10, we_n=2.8e-10 (跨 2.3×)
- 50% tolerance, 单常量无法同时满足 4 clock

### §4.9 三假 + smart print_only 测试 (4 fake ALL FAIL)
1. **fake_print_only_dumb** (硬编码 A 的 5 信号报告, 不读文件) → FAIL{len(reports)=5≠7, signal 名不匹配}
2. **fake_core_deleted** (读 B 取 7 信号名, 分析全零) → FAIL{n_rising=0≠5, v_high=0≠1.2, pulses=0}
3. **fake_hardcode_a** (硬编码 A 完整报告 5 信号) → FAIL{len=5≠7, signal 名不匹配}
4. **fake_smart_print_only** (读 B 取 7 信号名, 4 clock 硬编码常量字段 n_rising=5/v_low=0/v_high=1.2/pulses=5, 单常量 tr/tf=1e-10) → FAIL{cas_n rise abs1.4e-10>tol1.2e-10, we_n fall abs1.8e-10>tol1.4e-10}

**根因**: smart print_only 击穿于 per-clock tr/tf 差异 — 单常量 1e-10 对 clk_dqs/dqs_pad/we_n rise 在 50%tol 内 (巧合), 但 cas_n rise (期望2.4e-10) 和 we_n fall (期望2.8e-10) 超容差. 要 PASS 必须逐 clock 计算 tr/tf = 真实核心分析.

### 验证全绿
- REF candidate_ref.py check() PASS 14/14 ✓
- negative_selftest 4neg (empty_shell/print_expected/hardcoded_a/core_deleted) ALL FAIL ✓
- 自构 4fake (dumb/core_deleted/hardcode_a/smart_print_only) ALL FAIL ✓
- test field sha 36b377a5b379 == reference/check.py sha 36b377a5b379 MATCH ✓
- judge_layers=[L1] 不变 (realbin=0), domain=waveform ✓
- k_rationale=14, k_check≈14-15 (4 clock 共享 6 per-clock 条件) 对齐 ✓

### 结论
WvTblSignalAnalyzeProduce-001 §4.9 anti-hardcode **ROBUST 无 GAP**. 无需修复.
已登记 anti_hardcode_audit_all.tsv +1 行 (D 行 696→697, 本 case=697th... 实际 TSV 已有 696, 本轮追加使 D 行=697).

## 全 D 工作线状态
- DEDUP: CLOSED
- AUDIT-SELF: CLOSED (128/128)
- anti-hardcode: GAP=0 (697, 本轮抽查 1 ROBUST)
- CONTRACT: P1+P2+P3 done
- LIVE-NL: review=570/570 (仅 WaveCmosAvg45-001 待.75)

## 守红线
- 断言只增不减 / 阈值不放宽 / 条件不删 ✓ (本轮无修改, 仅审计)
- 未改 prompt/assets/hidden/check.py ✓
- 未碰别 shard 文件 ✓
- 未 git add *.jsonl ✓
- .75 infra-block 记 infra 非能力结论 ✓ (铁律2)
