# r2519 (2026-12-13) — §4.4 抽查 SineWaveAnalysis-001 §4.9 anti-hardcode ROBUST + .75 infra-block r59 open_session 实测

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 200, 返 1 条 case:
  - `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (shard A, pnr_signoff, revise 2026-12-11 06:01)
- shard==D==0 → **P0 维持 clear**, 无 forge-fix 动作.
- TSV `forge_fix_queue_D.tsv` 5 条是 12-08 cron stale 快照 (r2448 已修完回推 forge), 以 API 为准.

## .75 可达性实测 (本轮改用 open_session, 直接验任务书§2 判据)
- `tools.eda_flow.open_session({task_id:"reach_test", eval_id:"reach_test"})` → 132.6s 返回:
  - `error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
  - `workdir: ""` (空)
- 按任务书§2「`.75` 可达 = `eda_flow` MCP 工具能正常调用并返回 (`open_session`/`run_commands`/`run_code`)」判据: **.75 不可达** (open_session 不返可用 workdir).
- 第59轮连续 (r2460-r2519). 铁律2 记 `infra` (非能力结论).
- 后果: 造题 (需 .75 ssh 698 机取 trace) / non-lite realbin / WaveCmosAvg45 L2.live 均不可行 → 降级下轮重试.
- r2425 §6 止损维持不造题 (r2496 交叉验证: 674 非-case deepreads 全属别 shard, D 无可合成积压, 止损正当).

## 本轮主产出: §4.4 抽查 EDA-Eval-DesignFlow-SineWaveAnalysis-001 §4.9 anti-hardcode

### 选取理由
- 157 unchecked D 池 (audit TSV 697 已录, 总 846 case; 注: r2509-r2518 多条已审但 TSV 未录, 数据卫生 DEBT 后续).
- waveform 域 §7.4 红线优先 (看图题不降级).
- 纯本地可行 (judge_layers=[L1], realbin=0).
- trace: e0047722@hfeg0plg94/mc=52, 正弦波生成 + 过零点/频率/峰值分析.

### case 概况
- k_check=14, judge_layers=[L1], sha test_field=ed766c63 == reference/check.py=ed766c63 MATCH.
- check.py 结构: 自含 oracle(config) 从隐藏 B/B2/B3 独立重算 expected; A_IDENTIFIERS=['1.0e9','50.0e-9','2.5'] 源码扫描; 14 条件 a-n.

### §4.9 三假测试 (ALL FAIL → ROBUST 无 GAP)

**① fake_print_only smart** (读B config, cheat peak_max=amp/peak_min=-amp/peak_to_peak=2*amp, 清零 zero_crossing_count/times/rising/est_freq):
- FAIL{d zc=0≠100, e est_freq=None, h p2p=2.4 vs 2.3999987 diff1.3e-6>1e-6 tol, i, j, l, m} ✓
- 注: f/g peak±amp 巧合 PASS (amp=1.2, 实际 peak=1.1999993, diff 6.6e-7 < 1e-6), 但 h p2p 因误差累积 1.3e-6 > tol 击穿.

**② fake_core_deleted** (全零):
- FAIL{d,e,f,g,h,i,j,l,m} ✓

**③ fake_hardcode_a** (硬编码A amp=2.5/freq=1e9/t_end=50e-9/n=2000, 忽略argv B):
- FAIL{e,f,g,h,i,k,l,m} ✓
- k: A_IDENTIFIERS 1.0e9/50.0e-9/2.5 全 leak.
- 注: d zc=100/j rising=50 巧合匹配 (A 与 B 同周期数), 但 est_freq/peak/identifier 击穿.

### 根因 (三层独立防线)
1. check 内独立 oracle(config) 从隐藏 B/B2/B3 重算 expected, SUT 无法预知 B → 击穿 hardcode_a.
2. 条件 d/e/i/j 逐一比对 zero_crossing_count/est_freq/前6过零点时刻/rising → 击穿 smart print_only (分析清零).
3. 条件 k A_IDENTIFIERS 源码扫描 + 条件 h peak_to_peak 1e-6 abs tol → 击穿 smart cheat 与 A 标识符泄漏.

### 验证全绿
- 自写 ref solver (镜像 oracle 算法) check() 返 True + 14/14 PASS ✓
- 3 fake ALL FAIL ✓
- test field sha ed766c63 == reference/check.py sha ed766c63 MATCH ✓
- judge_layers=[L1] 不变 (realbin=0); k_rationale=14 == k_check=14 ✓
- audit TSV `anti_hardcode_audit_all.tsv` 追加 1 行 (D audited 697→698).

### 守红线
断言只增不减 / 阈值不放宽 / 条件不删 / 未改 prompt/assets/check / 未碰别 shard / 未 git add *.jsonl. 无需修复.

## 复现
- 工作目录: `/nasdata/app.e0031982/.cache/swa_audit/`
- `check.py` (from reference) + `submit_ref.zip` (REF) + `submit_{fake_print_only,fake_core_deleted,fake_hardcode_a}.zip`
- 跑: `python3 check.py <submit.zip> <workdir>` (注: __main__ 块有 bool 迭代 bug, 框架调 check() 直返 True 不受影响)

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0 (698 TSV录) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待.75).
