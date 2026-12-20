# daily D r2575 · 2026-12-14 · infra-block 心跳轮 + §4.4 WaveCmpMismatchDiagQA-001 offline spot-check

## P0 forge-fix（最高优先）
- GET http://10.251.36.15:8890/api/fixing（Bearer forge-agent-2026）HTTP 200 → cases=[9 条，全部 shard A]。
- shard D = 0，P0 维持 clear（以 API 为准，自 r2449 起持续）。
- designflow/forge_fix_queue_D.tsv 仅 header（cron 快照与 API 一致，D 无待修）。

## .75 可达性（铁律 2）
- eda_flow MCP `open_session(task_id=reach_d, eval_id=reach_d)` → `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`。
- 判定：.75 infra-block r114（EDA sandbox 后端 wedge，自 r2462 起持续）。铁律 2 记 infra，非能力结论。
- 影响：case 造题主线需 .75 fetch messages.json 做 deepread → 本轮无法合成新 case；2 条 claimed(mpxww/a3ff8) 仍待 .75。
- 池口径维持 r2562 纠正：`covered=867 / target=35345, 剩余可做≈33135`，mc≥10 池并未枯竭，是因 .75 不可达。

## §4.4 offline spot-check · WaveCmpMismatchDiagQA-001（waveform，vision 红线域）
- **选这条理由**：waveform 是 AUDIT-SELF 红线域（AGENTS.md §7.4 造题红线第 1 条「看图不许降级读数值」），且此前未 spot-check。
- **case 形态**：design_flow / entry_point=outputs/submit.zip / domain=waveform / judge_layers=[L1]。真实 trace（rongjiez@hfeg0plg54, session 1793930888265_7sgr2, mc=40），code-grounded 波形对比排错 Q&A → 交付 Python 诊断工具（非读数值降级，工具须真实解析 Perl 脚本抽取标识符）。
- **断言**：check.py 23 个 _cond 调用，去 setup 前置后 15 条实质断言 a–o，与 test_rationale k=15（①–⑮）对齐，≥8 ✓。
- **hidden B 有牙**：A=compare_wave_A.pl(SHIFT_TARGET=exp/SKIP_SIDE=exp, 96 行) vs B1=compare_wave_B1.pl(SHIFT_TARGET=a2d/SKIP_SIDE=exp, 91 行) vs B2(SHIFT_TARGET=exp/SKIP_SIDE=a2d) vs B3(trivial 无 shift/compare)；A/B 结构性不相交（非换文件名）。
- **check() 只跑 B**：`_find_hidden(workdir, B1/B2/B3)` 定位 hidden 脚本，候选工具在 B1/B2/B3 上实跑，A 不参与判分 ✓。
- **§4.9 三假**：
  - neg3_print_only（打印期望 JSON 到 stdout 不写 out_path）→ FAIL @(c)
  - neg2_stub（写空字段 stub JSON）→ FAIL @(d) shift_target 空 + (f) cited 空
  - neg1_hardcoded_A（硬编码 A 答案）→ FAIL（B1 期望 shift_target=a2d 非 A 的 exp；且 (g) A-only markers 泄漏检测击穿）
- **anti-hardcode (g)**：A_ONLY_MARKERS=[dq0<7>, exp_DQ0<7>, 5.092900e-07, 5.1064e-07, 5.0794e-07, 1.35n] 不得出现在任何 B 输出 → 有效防背题。
- **数据驱动 (d/e/i/j)**：B1 shift_target=a2d（非 A 的 exp）/ B2 skip_side=a2d（非 A 的 exp）→ 硬编码 A 行为的候选在 B 上必 FAIL。
- **3-seed 确定性 (o)**：B1 规范排序 JSON md5 三跑一致。
- **negative_selftest 运行结果**：`NEG_RC=3/3 · REF_PASS=1 · SELFTEST_OK=1`（gold PASS，3 neg 全 FAIL）。
- **结论**：ROBUST，check.py 零改，无需修。EDA-Flow-Bench 仓零改（纯 spot-check）。

## 全 D 工作线状态（维持 CLOSED）
- DEDUP：27/27 裁决完。
- anti-hardcode：GAP=0（696 case，REVIEW 0 open）。
- CONTRACT：P1+P2+P3 全完。
- LIVE-NL：570/570（仅 WaveCmosAvg45-001 待 .75 waveview）。
- AUDIT-SELF：121/121 Lite-500 D 审完（3 S2 全 resolved，waveform 看图红线守住）。

## 收尾
- WAITING: 0（下一轮 60s 后立即开下一条；仅真外部阻塞才 WAITING: 1）。
- 双仓提交：super_intelligence_2035（MEMORY_D + daily）→ main；EDA-Flow-Bench 零改（纯 spot-check 无产物变更，不提交）。
- 📦 体积：TASK=42KB(只读)/MEMORY=~31.4KB 达标。
