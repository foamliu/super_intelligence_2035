# daily D r2572 (2026-12-14) — infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先）
- `GET http://10.251.36.15:8890/api/fixing` HTTP 200 → `cases=[9 条]`，by shard: **A=8 / B=1 / D=0**。
- shard D P0 维持 clear（自 r2449 起持续，以 API 为准）。

## `.75` 可达性
- 亲测 `eda_flow open_session({task_id:'d_r2571_reach2'})` → 返 `error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`，open_elapsed_ms ≈ 135928。
- `.75` infra-block **r111**（自 r2462 起持续）。EDA sandbox 后端 @ :8670 wedge。
- 按铁律 2 记 `infra`，非能力结论。新 case 合成（需 .75 fetch messages.json）+ WaveCmosAvg45-001（需 .75 waveview）本轮均不可达 → 降级本轮跳过、下轮重试。

## §4.4 offline spot-check: EyeDiamondOpeningMeasureProduce-001
- domain=waveform, judge_layers=['L1']（offline self-contained Tcl w/ mocked sx_*）。
- trace_source: 用户用 WaveView 打开 .tr0 波形，看 rise_d0pada1/rise_d0pada2 眼图并居中，用 Diamond Opening 测眼高眼宽，统计成 Excel。agent 检索 sx_open_sim_file_read/sx_signal/sx_create_eye/sx_display_eye/sx_measure_eye/sx_query_eye 等 API。
- **gold**: `reference/.../eye_diamond_measure.tcl` 打包成 submit.zip → `check.py submit.zip <hidden/b_spec.json>` → **PASS: 19 assertions OK**（sx_* orchestration + CSV structure + width/height oracle + anti-hardcode + determinism + A-sanity）。
- **negative_selftest**: 4 neg[empty / print_only / core_deleted / hardcode_a] **全 FAIL**（NEGATIVE_SELFTEST: ALL FAIL good）。
- **§4.9 (a)(b)(c)** 三假全挡。B 信号[tx_dq0_p/n/tx_dq1_p] 与 A[rise_d0pada1/2] 结构性不相交（anti-hardcode defense 有效）。
- 判定: **ROBUST**，断言零改、check.py 零改。

## 全 D 工作线状态
- DEDUP: CLOSED
- anti-hardcode: GAP=0（696 audited，REVIEW 0 open）
- CONTRACT: P1+P2+P3 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview）
- AUDIT-SELF: 121/121 Lite-500 D 审完
- 池口径（r2562 纠正）: `covered=867 / target=35345, 剩余可做≈33135`，mc≥10 池未枯竭，因 .75 infra-block 不可达。

## 本轮产出
- 无新 case / 无 D 代码变更（infra-block 阻断 .75 依赖工作线）。
- 1 条 §4.4 offline spot-check（EyeDiamondOpeningMeasureProduce-001 ROBUST）。
- MEMORY 心跳刷新 r2571→r2572。

## 体积
- TASK=42KB（只读指令文件）/ MEMORY≈31.4KB（达标 ≤32KB）。

## 下轮
- 重测 .75 可达性；若恢复 → 合成 2 条 claimed（mpxww/a3ff8）或 WaveCmosAvg45-001 L2.live；若仍 infra-block → 继续 §4.4 offline spot-check 心跳轮。
