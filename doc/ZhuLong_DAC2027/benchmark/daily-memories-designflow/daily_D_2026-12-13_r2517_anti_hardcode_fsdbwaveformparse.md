# r2517 — §4.4 抽查 FsdbWaveformParseAnalyzeProduce-001 §4.9 anti-hardcode (ROBUST, no GAP) + .75 infra-block r57

**日期**: 2026-12-13
**轮次**: r2517 (shard D)

## P0 forge-fix
GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001 pnr_signoff revise 2026-12-11 06:01)。
shard==D==0 → P0 维持 clear，无 forge-fix 动作。
(TSV forge_fix_queue_D.tsv 是 12-08 stale 快照列 5 条 r2448 已修完，API 实时返 0 条 D，以 API 为准。)

## .75 可达性实测 (infra-block 第57轮)
- eda_flow list_files(dir=/home/t0002965/log, pattern=*.log): 返 error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"
- 连续 r2460-r2517 (57 轮) infra-block
- 铁律2 记 infra (非能力结论)，造题/non-lite realbin 不可行→降级下轮重试
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace，无 .75 无法深读)

## 本轮主产出：§4.4 抽查 FsdbWaveformParseAnalyzeProduce-001 §4.9 anti-hardcode (ROBUST)

**case**: EDA-Eval-DesignFlow-FsdbWaveformParseAnalyzeProduce-001 (waveform 域, L1, trace colinxu@hfeg0pgn041/mc=8, fscript FSDB dump table 多信号 digital/analog 分类 + 边沿/脉冲/过零分析)

### 选取理由
- §4.4 抽查未覆盖池 (370 active unchecked) 中 waveform 域 k 最低 (k=10)
- §7.4 红线优先 (waveform 域是 vision 线核心评测对象)
- 纯本地可行 (check.py 静态分析 + 三假构造，无需 .75)

### §4.9 三假测试结果 (全部 FAIL → ROBUST, 无 GAP)
1. **fake_print_only** (dumb: 读 B 取信号名, 硬编码 n_points=50/t_end=4.9e-9, 分析全零): **FAIL** {v(top.clk) t_end mismatch} ✓
2. **fake_print_only2** (smart: 读 B 正确计算 cheap fields n_points/t_start/t_end/type, 但边沿/脉冲/过零/stats 分析全零): **FAIL** {v(top.vramp) n_zero_crossings wrong} ✓
3. **fake_core_deleted** (读 B, 每信号 found=False, 核心分析删除): **FAIL** {v(top.clk) not found} ✓
4. **fake_hardcode_a** (硬编码 A 的 4 信号 gold, 忽略 argv B): **FAIL** {signal set mismatch: A[clk/precmd/sineout/writecmdall] vs B[clk/actcmd/csn/iread/vramp]} ✓

### 根因分析 (为何 ROBUST)
check.py 设计有三层独立防线，print_only 无法击穿：
- **条件 3**: `set(rep.keys()) == b_sigs` — B 与 A 信号集不同 (B=5 信号含 csn/vramp, A=4 信号含 sineout)，hardcode_a 直接 FAIL
- **条件 4-6**: 结构性断言 (found/type/n_points/t_start/t_end/v_min/v_max/n_zero_crossings) 与 B 实际值逐一比对，cheap-field-only 伪造击穿不了
- **条件 7**: **关键防线** — check 用独立重实现 (`_edges`/`_pulses`/`_zc`) 从 B 重新计算 n_edges/n_rising/n_pulses/n_zero_crossings 并断言相等，smart print_only (分析全零) 在此击穿
- **条件 9-10**: 确定性 (run twice) + 随机化 (3 seeds 子表) 进一步防背题

### 验证 (全绿)
- REF reference_submit.zip (solve.py) check() PASS ✓
- negative_selftest: 3 neg (print_only/core_deleted/hardcode_a) ALL FAIL as intended, ALL OK ✓
- §4.9 三假 (我自行构造的 4 个 fake 含 smart print_only) ALL FAIL ✓
- test field sha f79b0912 == reference/check.py sha f79b0912 MATCH ✓
- judge_layers=[L1] 不变 (realbin=0, 纯静态)
- k_rationale=10 == k_check=10 ✓
- hidden_manifest: B 与 A 结构性不相交 (5 信号 vs 4 信号, 50 点 vs 40 点, 含 csn/vramp vs sineout), token_disjoint ✓
- trace_source: colinxu@hfeg0pgn041/mc=8 真实溯源 ✓

### 结论
**ROBUST, 无 GAP, 无需修复**。断言数/阈值/条件未变 (只增不减红线不触发)。case JSON/check.py/assets/hidden 均未改。

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(697, 本轮抽查 1 ROBUST 无修) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570(仅 WaveCmosAvg45-001 待.75)

## 守红线
- 未改 check.py/断言/阈值/prompt/assets/hidden (case ROBUST 无需修)
- 未碰别 shard, 未 git add *.jsonl
- .75 infra-block 铁律2 记 infra 非能力结论
