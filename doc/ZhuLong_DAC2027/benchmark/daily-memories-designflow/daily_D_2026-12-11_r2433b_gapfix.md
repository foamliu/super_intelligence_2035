# daily_D_2026-12-11_r2433b 桩体检 GAP-FIX (EyeApertureSelect §4.9 print_only)

## 唤醒首查 P0
GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 9 cases 全 shard A(7)+C(2), **shard D=0** → P0 维持 clear。无 forge-fix 动作。

## 转原工作流：non-Lite-485 桩体检 §7.4 waveform 专项

r1-stale (376 条) 中 waveform 域 case 抽审。选 **EyeApertureSelect-001**（image_required=true VISION 核心，e0023936@hfhds201 mc120，§7.4 红线最关键类）。

### 桩体检发现 GAP（§4.9 b/c 违规）
- check.py 12cond(a-l): oracle=subprocess 重算 from embedded A_SWEEP + B-token guard + coherence check
- **print_only / hardcode_a 攻击 PASS**：候选只提交 A 的最优解答案（vref=100, aperture=56.99, skew=5.38, height=180），12/12 全过 = FALSE POSITIVE
- 根因：answer-deliverable vision case，check 只验 A-oracle，B-token guard 只防 B-memorisation 不防 A-memorisation
- 注：r2431 并发 agent 也审了此 case 但只测 right-shape-wrong-value（FAIL cond f），**漏测 print_only 攻击**，误判 "no GAP"

### GAP-FIX：probe-rows anti-hardcode
- 新增 probe-rows 要求：交付 CSV 含 1 最优行 + 3 探针行（probe@30/60/170，含假峰 60）
- 探针 VREF 在 prompt 明确指定，agent 必须从图里读出 3 个非最优点值
- k_check 12→17（只增不减）：conds m-q（probe 行存在 + 每探针 vref/width/skew/height 匹配 A_SWEEP ±0.6）
- print_only（只最优无探针）→ cond(c) exactly-4-datarows FAIL ✓
- hardcode_a（最优+探针值全错）→ cond(o) probe-width FAIL ✓

### 验证全绿
- REF 17/17 PASS ✓
- negative_selftest 7 neg ALL FAIL (NEG_RC=0) ✓（含新增 fake_print_optimal_only + fake_hardcode_a_probes_wrong）
- §4.9 三假：empty/print_only/core_deleted ALL FAIL ✓
- right-shape-wrong-value（4 行对形状值错）→ cond(f) FAIL ✓
- SKIP_RUN=1 eval/run_one.sh: workdir clean, leak 自检通过, hook_blocks=0 ✓
- §7.4 红线 PASS: image_required=true, SUT 看图读数, .rep 文本 substitute 已删, 非降级

### 文件改动
- reference/.../check.py: 12→17 cond（probe-rows anti-hardcode）
- reference/.../reference_submit.zip + wv_summary_ref.csv: 1 行→4 行（最优+3探针）
- reference/.../negative/: +fake_print_optimal_only.csv +fake_hardcode_a_probes_wrong.csv, negative_selftest.py NEGATIVES list 更新
- assets/.../prompt.txt: 加探针读数要求
- assets/.../task_brief.md: 同步
- assets/.../hidden/hidden_manifest.json: contract_adaptation 更新
- cases/D/...json: test field synced (sha 4dd4baf3), test_rationale 12→17, restoration_notes 补 fix 记录

### 红线守
- 断言 12→17 只增不减，阈值不放宽，条件不删
- 未改题面图（eye_sweep_A.png/B.png 未动）
- 未降级 L2.live→L1
- 未碰别 shard 文件
- 未 git add *.jsonl
- judge_layers[L0,L1] 不变, realbin=0 (oracle=subprocess, 无 EDA 二进制)

### 并发协调
- EDA-Flow-Bench 仓：我的 check.py/case JSON/assets 改动被并发 shard-A agent git add -A 扫入 commit（违规但结果完整保留，HEAD 验证 8 文件全 in-place 无 diff）
- super_intelligence 仓：rebase 时 TSV 改动被并发 commit 覆盖，重新 append live_eval_changes 行 + 更新 review TSV 行
- 并发 r2433 agent 同步在写 review TSV（WaveCmpReuseMode r2433-桩体检），本轮避碰只改 EyeApertureSelect 行

## 心跳
LIVE-NL: D review +1 (EyeApertureSelect r1→r2433b-gapfix) · 判分契约-GAP-FIX +1 (EyeApertureSelect r2433b)
.75 本轮未触（纯 python 桩体检+本机 check 自验 realbin=0 无需沙盒）
