# daily_D 2026-12-15 r2597 — infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → HTTP 200 `{"cases":[]}`
- shard D 待修 = 0, P0 维持 clear (自 r2449 起持续)

## .75 infra-block r136
- eda_flow MCP `open_session({task_id:'r2597-reach'})` → 133s 返 `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`
- EDA sandbox 后端 wedge, 铁律 2 记 infra, 非能力结论, 自 r2462 起持续
- 影响: 本轮无法造新 case (需 .75 取 trace) / WaveCmosAvg45-001 L2.live 待 .75 waveview 解封

## §4.4 offline spot-check — Waveform-001 (waveform)
- judge_layers=[L1], L1-only pure-Python waveform tbl analyzer (vision-relevant 域, D 高优先)
- **check.py 零改** (断言/阈值/逻辑只增不减)

### negative_selftest GREEN
8 neg 全 FAIL + REF PASS True (reference_submit.zip tbl_analyzer.py):
- naive_always_digital → FAIL (e) sense type
- naive_always_analog → FAIL (d) clk type
- naive_skip_missing → FAIL (f) absent found
- naive_fixed_levels → FAIL (h) clk ref levels
- fake_empty_shell (§4.9a) → FAIL (k) seed + (m)(n)(o) A'-prime
- fake_print_expected (§4.9b) → FAIL (e)(i)(j)(k)
- fake_ref_core_deleted (§4.9c) → FAIL (m)(n)(o) A'-prime
- neg_fake_hardcode_b (anti-hardcode B-stub) → FAIL (m)(n)(o) A'-prime B-gold!=A'gold

### §4.9 三假 distinct labels (均非 return True)
- §4.9(a) empty shell → (k) seed 随机窗不匹配 + (m)(n)(o) A' B-gold!=A'gold
- §4.9(b) print-only → (e) sense type + (i) rise/fall 0 + (j) nzc None + (k) seed
- §4.9(c) core-deleted → (m)(n)(o) A' B-gold 4/4@0/1.8 != A'gold 3/3@0.1/1.5

### anti-hardcode A∩B 结构性不相交 (r1082 范式)
- 同信号名 v(tb.clk)/v(tb.sense)/v(tb.absent), signature-based stub 无法区分 A'/B
- B hidden gold: clk 4/4 @0/1.8, sense 4zc @±0.5
- A'-prime gold: clk 3/3 @0.1/1.5, sense 3zc @±0.8 (不同值, 同名)
- neg_fake_hardcode_b 报 B-gold 被 (m)(n)(o) A'-prime cross-check 击穿 FAIL

### metadata-fix
- before: k_check=None, k_rationale=None, check_sha256=None, check_size=None
- after:  k_check=16, k_rationale=16, check_sha256=21aa14216bd25e1676d01262e80433f7354561a94cba867e8a24ff1f8431f6c6, check_size=35802
- test_rationale 11→16 markers: 原文 header "11 条断言" 仅 ①..⑪ 对齐 check.py cond a-k 11 组, 但 check.py 实有 cond a-p 16 组, 缺 ⑫-⑯ 对应 A'-prime anti-hardcode cross-check (l)(m)(n)(o)(p)
  - ⑫(l) A' 运行: 候选在 A' 上退出 0 且含三信号 key
  - ⑬(m) A' clk: type=digital, n_rising==3, n_falling==3
  - ⑭(n) A' clk ref levels: v_low~0.1, v_high~1.5, mid~0.9
  - ⑮(o) A' sense: type=analog, n_zero_crossings==3, 双极 v_min~-0.8/v_max~0.8
  - ⑯(p) A' absent: found==False
- header 11→16, 16 markers ①..⑯ 对齐 check.py cond a-p 16 组, 只增不减/只澄清不删
- k_check=16(a-p)=k_rationale 16(①..⑯) 对齐
- test field sha == check.py sha == 21aa1421 无 drift
- check.py 断言零改

## 闭环
- EDA-Flow-Bench: cases/D/EDA-Eval-DesignFlow-Waveform-001.json metadata 更新
- super_intelligence_2035: MEMORY + daily 更新
- shard D P0=0 全清, .75 infra-block r136 维持
