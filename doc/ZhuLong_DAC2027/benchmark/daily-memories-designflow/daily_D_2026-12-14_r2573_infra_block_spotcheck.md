# daily D r2573 (2026-12-14) — infra-block 心跳轮 + §4.4 offline spot-check AvgIsubCompareProduce-001

## P0 forge-fix (最高优先)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → HTTP 200, cases=[7 条: A=6 / B=1 / **D=0**]
- 本地 `designflow/forge_fix_queue_D.tsv` 仅 header 行（0 data rows），与 API 一致
- **shard D P0 = 0 维持 clear**（自 r2449 起持续），无需回推 forge

## .75 可达性 (铁律 2)
- `eda_flow.open_session({task_id:'reach_test_r2573'})` → **timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session**
- MCP server 前端在（接受调用），但 sandbox 后端 :8670 wedge（超时层）
- 判定：**.75 infra-block r112**（自 r2462 起持续），铁律 2 记 infra，非能力结论，降级本轮跳过、下轮重试
- 影响：summary.tsv 在 .75 上无法 scan/scp → mc≥10 池不可刷新；2 条 claimed(mpxww/a3ff8) 的 messages.json 无法 fetch → 无法 deepread → 无法合成新 case

## 池口径 (维持 r2562 纠正)
- `trace_ledger.py --shard D stats`: `covered=867 / target=35345, 剩余可做≈33135`
- mc≥10 池**并未枯竭**，而是因 .75 infra-block 不可达（summary.tsv 在 .75 上）

## §4.4 offline spot-check: EDA-Eval-DesignFlow-AvgIsubCompareProduce-001 (waveform)
**结论：ROBUST（§4.9 anti-hardcode 全挡）**

- **domain**: waveform · **judge_layers**: ['L1'] · **k_rationale**: 14 条断言
- **gold solution**: `avg_isub_compare.tcl` 跑 `check.py` → **PASS** (exit 0)
  - 14 断言覆盖：zip 含 tcl + tclsh rc=0 / proc 定义 / sx_wdf_info open / sx_current_sim_file 两 B 文件 / sx_signal 顶层发现 / sx_signal 逐模块(12) / sx_get_name / sx_wave_to_list 梯形积分 / d% 对比表 / 窗口 t0-t1 / sx_meas_average pitfall 警示等
- **negative_selftest**: 4 negatives 全 FAIL(ok)
  - empty.tcl → FAIL(ok)
  - naive.tcl → FAIL(ok)
  - core_deleted.tcl → FAIL(ok)
  - meas_average_only.tcl → FAIL(ok)（测「误用 sx_meas_average 全波形平均代替窗口梯形积分」失败模式）
- **§4.9 三假全挡**：empty=print-only 假 / core_deleted=删核心 / naive+meas_average_only=硬编码/错误方法，均 FAIL
- **anti-hardcode 设计**：
  - `check()` 只读 `workdir/hidden/b_spec.json`（hidden B），不读 A
  - **A/B 结构性不相交**：B 用 `isub(vdd_core)` / 12 个 `xi_pd_*` 模块（xi_pd_amp0/amp1/bias...）/ t0=200ns t1=600ns；A 用 `xi_dl_chargepump` / `inh_vdpg` 信号（DLL chargepump 场景）
  - 候选硬编码 A 答案 → B 模块/信号全不同 → FAIL
- 无 D 代码变更（纯只读 spot-check）

## 全 D 工作线状态 (维持 CLOSED)
- DEDUP: 27 对全裁决
- anti-hardcode: GAP=0 (696 case, REVIEW 0 open)
- CONTRACT: P1+P2+P3 全 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview，infra-block）
- AUDIT-SELF: 121/121 Lite-500 D 审完

## 交付
- 无新 case（.75 infra-block 无法 fetch messages.json 深读）
- 无 D 代码变更
- 本轮 = infra-block 心跳轮 + §4.4 offline spot-check
- WAITING: 0（下一轮 60s 后立即开下一条；.75 解封即可合成新 case）
