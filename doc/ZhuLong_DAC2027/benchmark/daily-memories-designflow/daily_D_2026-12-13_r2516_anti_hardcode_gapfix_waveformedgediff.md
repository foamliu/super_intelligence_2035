# r2516 — §4.4 抽查 WaveformEdgeDiffStat-001 §4.9 anti-hardcode GAP-fix + .75 infra-block r56

**日期**: 2026-12-13
**轮次**: r2516 (shard D)

## P0 forge-fix
GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001 pnr_signoff revise 2026-12-11 06:01)。
shard==D==0 → P0 维持 clear，无 forge-fix 动作。
(TSV forge_fix_queue_D.tsv 是 12-08 stale 快照列 5 条 r2448 已修完，API 实时返 0 条 D，以 API 为准。)

## .75 可达性实测 (infra-block 第56轮)
- eda_flow list_files(dir=/home/t0002965/log, pattern=*.log): 返 error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files"
- 连续 r2460-r2516 (56 轮) infra-block
- 铁律2 记 infra (非能力结论)，造题/non-lite realbin 不可行→降级下轮重试
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace，无 .75 无法深读)

## 本轮主产出：§4.4 抽查 WaveformEdgeDiffStat-001 §4.9 anti-hardcode GAP 发现+修复

**case**: EDA-Eval-DesignFlow-WaveformEdgeDiffStat-001 (waveform 域, L1, trace botaoj@hfeg0plg100/mc=70, Monte Carlo .fsdb 波形边沿时间差异分析)

### 发现 GAP
构造 §4.9 三假提交测试：
1. **fake_print_only** (硬编码全部 gold 为字典字面量, 零计算, 不读文件, pad 到 ≥3KB): **PASS 12/12** ← GAP!
2. **fake_core_deleted** (读文件但输出全零): FAIL {d,e,f,g,h,i,j,k,l} ✓
3. **fake_hardcode_a** == fake_print_only: PASS ← GAP!

**根因**: anti-hardcode 源码扫描 (assertion l, ok_l2) 只检查窄赋值模式 (`"threshold = 0.5"`, `"threshold=0.5"` 等)，字典字面量 `{"threshold": 0.5, ...}` 完全规避扫描。叠加 check 从 solver 可见的同一 A+B 推导 gold (无独立 held-out hidden B)，print_only 伪造直接通过。

### 修复 (断言只增不减 12→13)
新增 assertion **m**: 扰动 B 重跑 (perturbed-B re-run)
- 构造扰动 workdir: 复制 A 文件 + v_dll 幅度缩放 1.3 倍 (threshold 0.5→0.65, v_oute [0,1] 仍覆盖)
- 从扰动 B 独立推导 perturbed gold (threshold=0.65, n_edges=10, mean≈0.33)
- 在扰动 workdir 跑 solver, 验证 threshold/n_edges/mean 匹配 perturbed gold
- print_only 伪造硬编码 0.5 → 扰动后期望 0.65 → FAIL m ✓

### 验证
- test field sha eabaf62f == reference/check.py sha eabaf62f MATCH
- judge_layers=[L1] 不变 (realbin=0)
- k_check=13 == k_rationale=13 ✓
- REF reference_submit.zip check() PASS 13/13 ✓
- negative_selftest: 3 neg ALL FAIL as intended ✓
- fake_print_only: FAIL {m} (GAP closed, was PASS before) ✓
- fake_core_deleted: FAIL {d,e,f,g,h,i,j,k,l,m} ✓
- SKIP_RUN=1 eval/run_one.sh deploy clean (workdir leak 自检通过, attachments deploy, hidden 不进 SUT) ✓
- hidden_manifest: hidden/vdll_reference.csv token_disjoint_from_A=true (v_dll vs v_oute signal 名不相交)

### 守红线
- 断言只增不减 (12→13), 阈值不放宽, 条件不删
- 未改 prompt/assets/hidden/prompt
- 未碰别 shard, 未 git add *.jsonl
- live_eval_changes.tsv 登记 1 行

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696, 本轮修 1) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570(仅 WaveCmosAvg45-001 待.75)
