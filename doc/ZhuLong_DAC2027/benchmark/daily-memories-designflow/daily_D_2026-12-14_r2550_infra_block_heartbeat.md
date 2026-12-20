# r2550 infra-record 心跳轮 (2026-12-14)

## P0 forge-fix
- GET /api/fixing HTTP 200 返 1 条全 shard A(SdcUnitPsFix-001), shard D=0 维持 clear.

## .75 可达性
- open_session(task_id=reach, eval_id=reach) 134s 返 error_log "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
- sandbox backend :8670 超时 = 超时层，铁律 2 记 infra，非能力结论，自 r2462 起持续 (本轮 = infra-block r89)

## ledger D stats
- covered=867 / target=35345 (mc>=10, key=mc10)
- 已动过 2309：case 867 · deepread 0 · parked 1439 · claimed 3
- 3 claimed (mpxww / 7z3r5 / a3ff8) 均需 .75 ssh fetch
- 709 本地 deepread 全属别 shard
- trace_ledger --shard D next 输出仅排除正则无候选行 (D-pure FRESH 池枯竭复核)

## WaveCmosAvg45-001
- cases/D/EDA-Eval-DesignFlow-WaveCmosAvg45-001.json judge_layers=[L1] domain=waveform test_rationale=15 条断言
- 待 .75 waveview 解锁升级 L2.live

## 全 D 工作线 CLOSED
- DEDUP CLOSED
- AUDIT-SELF CLOSED
- anti-hardcode GAP=0 (696, REVIEW 0 open)
- CONTRACT P1+P2+P3
- LIVE-NL 570/570 (仅 WaveCmosAvg45-001 待 .75 waveview)

## §6 止损
- D 无可合成积压，无可本地完成的产出。
- 无新 case / 无 D 代码变更。
- 下轮重试 .75。

## r2549 流水（归档自 MEMORY_D 顶部）
P0 GET /api/fixing HTTP 200 返 1 条 shard A(SdcUnitPsFix-001), D=0 维持 clear. 本轮逐条核查 forge_fix_queue_D.tsv 滞后快照列的 5 条 D case 代码→全已修(DecoderLogicNetlistProduce/ClosureDeckBuilder 两处 finally rmtree ✓; AutoCellFlow/CellVerilogExtract/CmlMp5Sweep naive_hardcode_a.py ✓), 证 r2448 修复真实落地, TSV 12-08 滞后, API D=0 正确. .75 infra-block r88: open_session(task_id=reach,eval_id=reach) 136s 返 error_log "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"(sandbox backend :8670 超时=超时层, 铁律 2 记 infra, 非能力结论, 自 r2462 起持续). ledger D stats: covered=867/35345, 已动过 2309(case867/parked1439/claimed3), 3 claimed 均需 .75 ssh fetch, 709 本地 deepread 全属别 shard. WaveCmosAvg45-001 待 .75 waveview 升级 L2.live. 全 D 工作线 CLOSED[DEDUP/AUDIT-SELF/anti-hardcode GAP=0(696 REVIEW 0 open)/CONTRACT P1+P2+P3/LIVE-NL 570/570]. §6 止损: D 无可合成积压. 无新 case/无 D 代码变更. 下轮重试 .75.
