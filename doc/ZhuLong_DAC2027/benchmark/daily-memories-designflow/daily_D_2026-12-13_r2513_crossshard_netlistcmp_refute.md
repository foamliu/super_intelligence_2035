# r2513 — 跨 shard 缺陷复核 NetlistCmp-001 证伪 + .75 infra-block r53

**日期**: 2026-12-13
**轮次**: r2513 (shard D)

## P0 forge-fix
GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001 pnr_signoff revise 2026-12-11 06:01)。
shard==D==0 → P0 维持 clear，无 forge-fix 动作。
(TSV forge_fix_queue_D.tsv 是 12-08 stale 快照列 5 条，API 实时返 0 条 D，以 API 为准。)

## .75 可达性实测 (infra-block 第53轮)
- eda_flow open_session(task_id=reach-test, eval_id=reach-20261213, user=shardD): 133s 后返 error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
- eda_flow list_files(dir=workdir): 同 timeout
- 连续 r2460-r2513 (53 轮) infra-block
- 铁律2 记 infra (非能力结论)，造题/non-lite realbin 不可行→降级下轮重试
- r2425 §6 止损维持不造题 (新 case 需 .75 ssh 698 机取 trace，无 .75 无法深读)

## 本轮主产出：跨 shard 缺陷复核 NetlistCmp-001 证伪

**发现来源**: live_eval_changes.tsv 末行 shard B (r2353 2026-12-13T16:10) 报：
> "CROSS-SHARD: D ACTIVE NetlistCmp-001 has SAME stale test field defect (FAILS ref cond a)"

B 在修自己 (retired) 的 NetlistCmp-001 时，stale test field (sha 0c02061c, 11089 chars) 引用不存在的 hidden/b1+hidden/b2 路径，权威 check.py 是 sha 467a427c (9839 chars)。B 假设 D 有同样问题。

**深查 D cases/D/EDA-Eval-DesignFlow-NetlistCmp-001.json**:

1. **test field vs on-disk check.py sha 对比**:
   - test field sha256 = 0c02061c (11089 chars)
   - on-disk reference/check.py sha256 = 0c02061c (11089 chars)
   - → **MATCH，非 stale mismatch** (B 的 case 是 test≠check.py mismatch，D 不是)

2. **路径引用**:
   - D check.py 引用 `hidden/B_original` + `hidden/B_modified`
   - assets/.../hidden/B_original (2347B) + B_modified (1726B) **均存在**
   - → 路径正确 (B 的 stale check 引用 hidden/b1+hidden/b2 但 B 布局缺这俩；D 用 B_original+B_modified 存在)

3. **negative_selftest.py 实跑**:
   ```
   REF: PASS (rc=0)
   fake_empty_shell.py: rc=1 (FAIL-OK)     → label [c]
   fake_print_expected.py: rc=1 (FAIL-OK)  → label [n]
   fake_core_deleted.py: rc=1 (FAIL-OK)    → label [e]
   naive_header_parrot.py: rc=1 (FAIL-OK)  → label [j]
   naive_grep_only.py: rc=1 (FAIL-OK)      → label [h]
   NEG_RC=0  distinct labels: {c,e,h,j,n} (5)
   ```

**结论**: D NetlistCmp-001 **健康**，B 的跨 shard 报告**证伪**。B 的缺陷是 B 专属 (B stale check.py 引用 hidden/b1+b2 不存在；D 的 check.py 引用 B_original+B_modified 存在)。

## case 质量复核
- domain: schematic_netlist, judge_layers: [L1], k=15 条件 (a)-(o)
- check.py 真跑候选 subprocess 于 A (netlist_AI vs netlist_pro_clean) + hidden B (B_original vs B_modified)
- 断言 removed/preserved/added subckt 集合 + 计数 (A: removed22/preserved15/added0; B: removed4/preserved5/added1)
- cross-input B 防 hardcode-A
- anti-parrot 条件 (j) 拒 "Removed 18" 误导读 pro_clean header (真实 22)
- §4.9 三假 (empty/print/core_deleted) 全 FAIL ✓
- 5 distinct failing labels (teeth 独立) ✓

## 守红线
未改 check.py/断言/阈值/条件/prompt/assets/hidden，未碰别 shard，未 git add *.jsonl。

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75)
