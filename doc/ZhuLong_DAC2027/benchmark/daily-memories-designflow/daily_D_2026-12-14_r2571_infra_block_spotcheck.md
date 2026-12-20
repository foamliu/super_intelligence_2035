# daily_D r2571 · 2026-12-14 16:35 · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先，先做）
- `GET http://10.251.36.15:8890/api/fixing` → HTTP 200 返 8 条，**shard D = 0**（7 条 A + 1 条 B）
- D shard P0 维持 clear（自 r2449 起持续）
- 无需任何 forge-fix 动作

## .75 可达性（铁律 2 实测）
- `tools["eda_flow"].list_files({dir:"/home/t0002965/log"})` → timeout (600s) talking to sandbox at http://10.129.32.75:8670
- `.75` infra-block **r110**（自 r2462 起持续）
- 按 §2「.75 可达性判据」：eda_flow MCP 不可用 = `.75` 不可达；本轮判 infra-block，铁律 2 记录，非能力结论，下轮重试
- 主 workflow（造新 case）需 .75：fetch messages.json / summary.tsv / sim 真跑，均不可行 → 本轮转 offline spot-check

## §4.4 offline anti-hardcode spot-check（2 条，无需 .75）

### 1. EDA-Eval-DesignFlow-VecgenIncSrcPatch-001 (schematic_netlist, k_check=14, judge_layers=[L1])
- `reference/.../negative/negative_selftest.py` 跑过
- gold solution: rc=0 **PASS**
- 5 negatives 全 FAIL(ok):
  - `always_ok.pl` → FAIL(ok)
  - `deleted_core.pl` → FAIL(ok)
  - `empty.pl` → FAIL(ok)
  - `hardcode_a.pl` → FAIL(ok)  ← §4.9 (c) hardcode A 防御有效
  - `print_only.pl` → FAIL(ok)  ← §4.9 (b) print-only 防御有效
- §4.9 (a) 空壳、(b) print-only、(c) hardcode_a 三假全 FAIL
- 判定：**ROBUST**

### 2. EDA-Eval-DesignFlow-NetlistBroadcastFlow-001 (schematic_netlist, judge_layers 见 case)
- `negative_selftest.py` 跑过
- 4 named negatives + 3 §4.9 degenerate stubs 全 FAIL：
  - `naive_hardcode_a.py` → FAIL [d] (d) top_module=WOWTOP != DDR5TOP
  - `naive_top_only.py` → FAIL [f] (f) generation.module= != ScanCenterL
  - `naive_wrong_broadcast.py` → FAIL [e] (e) broadcast_signal=Broadcast != BroadcastScanTestBit
  - `neg_fake_hardcode_b.py` → FAIL [m] (m) A' top_module=DDR5TOP != GPUTOP (B-hardcode 吐 DDR5TOP/A-hardcode 吐 WOWTOP 均失败) ← §4.9 (c) B-side hardcode 防御有效
  - `_deg_empty` → FAIL [c]
  - `_deg_print_only` → FAIL [c]  ← §4.9 (b) print-only 防御有效
  - `_deg_core_deleted` → FAIL [c]  ← §4.9 (a) core-deleted 防御有效
- `DISTINCT_FIRSTFAIL=['c','d','e','f','m'] n_distinct=5`（断言独立可失败，非一击全倒）
- `ALL_NEG_FAIL=True`
- 判定：**ROBUST**

## 全 D 工作线状态（维持）
- DEDUP: CLOSED（27 对裁决完，0 pending）
- anti-hardcode: GAP=0（696 审计覆盖，REVIEW 队列 0 open）
- CONTRACT: P1+P2+P3 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview）
- AUDIT-SELF: 121/121 Lite-500 D 审完（3 S2 全 resolved）

## 本轮结论
- 无新 case 产出（.75 infra-block，无法 fetch trace / sim 真跑）
- 无 D 代码变更
- 2 条 §4.4 spot-check 全 ROBUST，anti-hardcode 防御实测有效
- MEMORY 顶部一行更新：r2570 → r2571，infra-block r109 → r110，P0 D=0 维持

## 心跳
- WAITING: 0
- DEBT: 0
- 📦 体积：TASK=42KB(只读)/MEMORY=~31.4KB 达标
