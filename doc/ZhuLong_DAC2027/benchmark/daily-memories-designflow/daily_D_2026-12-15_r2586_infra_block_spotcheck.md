# daily_D 2026-12-15 r2586 — infra-block 心跳轮 + §4.4 WaveformStagePartitionQA-001 spot-check

## 上下文
- shard D P0: GET /api/fixing HTTP 200 返 cases=[] → shard D=0 维持 clear（自 r2449 起持续）。
- .75 infra-block r125：本轮亲测 `eda_flow.open_session` 600s → error_log "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"。EDA sandbox 后端 wedge（自 r2462 起持续）。铁律 2 记 infra，非能力结论。
- 因 .75 不可达：scan/scp/messages.json fetch 全部不可用 → 造题主线 blocked；2 条 claimed(mpxww/a3ff8) 仍无 deepread 笔记。
- 全 D 工作线 CLOSED[DEDUP/anti-hardcode GAP=0/CONTRACT P1+P2+P3/LIVE-NL 570/570/AUDIT-SELF 121/121]。

## 本轮产出：§4.4 offline spot-check WaveformStagePartitionQA-001（waveform）
case: `benchmarks/EDA-Eval-DesignFlow/cases/D/EDA-Eval-DesignFlow-WaveformStagePartitionQA-001.json`
domain: waveform · judge_layers: [L1] · trace_source: e0039602@hfeg0pkn003 / 1791795684242_lxy78.messages.json / mc=22

### spot-check 结果（全 ROBUST）
1. **gold PASS**：solution/waveform_stage_analyzer.py 打包成 submit.zip → check() 返回 `True` (rc=0)。
2. **negative_selftest 全 FAIL**：5 neg(empty/print_only/hardcode_a/always_ok/wrong_counts) 全 rc=1 distinct。
   - empty.py → FAIL: json parse error（空壳跑 B 无输出）
   - print_only.py → FAIL: A-only literal leaked in source: dq0<0>
   - hardcode_a.py → FAIL: A-only literal leaked in source: dq0<0>
   - always_ok.py → FAIL: rounds_count=99
   - wrong_counts.py → FAIL: total_nets=1287
3. **§4.9 三假全挡**：empty(空壳)/print_only(只打期望)/hardcode_a(硬编码 A 答案) 全 FAIL。
4. **anti-hardcode A∩B=∅ 结构性不相交**：
   - A visible conclusion.json：fail_net=dq0<0> / fail_pvt=SS0.88v-40c / pass_pvt=FF1.15v130c / total_nets=311 / verdict_counts={EQUIVALENT:141,DIFFERENT:159,GRAY:10,NO_DATA:1} / rounds=3 / main_window=834.5n~838.5n step 10p
   - B hidden：fail_net=dq5<3> / fail_pvt=SS0.77v-25c / pass_pvt=FF1.24v110c / total_nets=287 / verdict_counts={138,132,14,3} / rounds=2 / main_window=712.3n~716.3n step 20p
   - B2 cross-input（全参异化）：fail_net=dq7<2> / total_nets=296 / rounds=3 / waveform_stage_count=7 / main_window=611.1n~615.1n step 20p / stage 顺序多 R3_cone/R3_nodata
   - A-only token 闸门(A_TOKENS: dq0<0>/834.5n/838.5n/SS0.88v-40c/FF1.15v130c/PerBnk_ActWrPreActRd_4b4g.../cone_r1/nodata_r1) ①断言检查 SUT 源码不得含；⑲ B2 cross-check 6 字段全异于 B 打掉 B-hardcoded 桩；⑳ B 3-run md5 确定性。
5. **k_check=k_rationale 对齐**：check.py 32 assert/raise callsites → 20 逻辑断言组（①..⑳），与 test_rationale 20 marker 一一对应。k=20 ≥8 合规。
6. **check.py 零改 + test sha 同步**：test field sha256 == check.py sha256 == f3b5d7aaace84cdfb8b02eb4bf6b57c2afb67542e4cf12438751c981412c3feb，无 drift；只增不减。

### metadata-fix（只增不减，check.py 零改）
- k_check: None → 20
- k_rationale: None → 20
- check_sha256: None → f3b5d7aaace84cdfb8b02eb4bf6b57c2afb67542e4cf12438751c981412c3feb
- check_size: None → 12858
- test_rationale 已为 20 条 ①..⑳（无需改）

## 体积
TASK=42KB(只读)/MEMORY=~31.4KB（红线 40KB 内）。
