# daily D r2549 · 2026-12-14 · infra-record 心跳轮

## P0 forge-fix（最高优先）
- `GET http://10.251.36.15:8890/api/fixing` (Authorization: Bearer forge-agent-2026) HTTP 200
- 返回 1 条 case，全 shard A：`EDA-Eval-DesignFlow-SdcUnitPsFix-001` (pnr_signoff, revise 2026-12-11)
- **shard D = 0 → P0 维持 clear**
- 交叉参考 `designflow/forge_fix_queue_D.tsv`（12-08 cron 快照）仍列 5 条 D case，但**以 API 为准**（TSV 滞后）
- **本轮新增验证**：逐条核查 TSV 列出的 5 条 D case 的代码是否真已修（r2448 声称已修+回推 pending）：
  1. `DecoderLogicNetlistProduce-001`（tempfile 泄漏）：check.py line 292-293 + 584-585 两处 finally 均有 `shutil.rmtree(tmp, ignore_errors=True)` ✓ **已修**
  2. `ClosureDeckBuilder-001`（tempfile 泄漏）：check.py line 453-454 (static) + 669-670 (live) 两处 finally 均有 rmtree ✓ **已修**
  3. `AutoCellFlow-001`（缺 hardcode_a 负例）：`reference/.../negative/naive_hardcode_a.py` 存在 ✓ **已补**
  4. `CellVerilogExtract-001`（缺 hardcode_a 负例）：`negative/naive_hardcode_a.py` + `hardcode_a/` + `hardcode_a_submit.zip` 齐全 ✓ **已补**
  5. `CmlMp5SweepCurrentAnalysisQA-001`（缺 hardcode_a 负例）：`negative/naive_hardcode_a.py` 存在 ✓ **已补**
- 结论：r2448 的修复真实落地，TSV 是 12-08 滞后快照，API D=0 正确。P0 真清空，无需再动。

## .75 可达性（铁律 2）
- `eda_flow.open_session(task_id=reach, eval_id=reach)` 136450ms 后返回：
  `error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
- MCP server 层返回 dict 正常（非 MCP 故障），sandbox backend `:8670` 超时 = 超时层
- **infra-block r88**（自 r2462 起持续，本轮首次实测确认）
- 记 infra，非能力结论，下轮重试

## D 工作线状态（全 CLOSED）
- DEDUP: 27/27 裁决完
- AUDIT-SELF: 128/128 自查完
- anti-hardcode: GAP=0 (696 case, REVIEW 0 open)
- CONTRACT: P1+P2+P3 全完
- LIVE-NL: 570/570，仅 `WaveCmosAvg45-001` 待 .75 waveview 升级 L2.live（本轮 .75 不可达，继续 pending）

## ledger D stats
- covered=867/35345 (2.5%)
- 已动过 2309：case 867 · deepread 0 · parked 1439 · claimed 3
- 3 claimed (mpxww-analog_context / 7z3r5-schematic_netlist[实为 C case] / a3ff8-waveform) 均需 .75 ssh fetch messages.json
- 本地 709 deepreads：r2496 已验全属别 shard 或已转 case，无 D 可合成积压

## §6 止损
- D-pure FRESH 池枯竭：next 候选需 .75 ssh 读 summary.tsv 取 match_count/domain
- 无本地可合成 deepread
- 本轮无新 case / 无 D 代码变更
- 下轮重试 .75

## 体积
- TASK=42KB（只读指令文件，不可改）
- MEMORY ≈ 32KB（本轮压缩 r2547-r2540 批次归档释体积，达标）
