# daily D r2487 — anti-hardcode NOST 复验 + §4.9 hole 修复 RunTraceTimingDiagQA-001

**日期**: 2026-12-13
**轮次**: r2487 (shard D)
**主线**: .75 infra-block 止损轮 → 转纯本地 anti-hardcode NOST 复验 + §4.9 hole 修复

## P0 forge-fix 复核
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 返 1 条
  - case_id=EDA-Eval-DesignFlow-SdcUnitPsFix-001, shard=A, domain=pnr_signoff
- shard=='D' 过滤 → **0 条** → P0 维持 clear, 无 forge-fix 动作

## .75 连通性自测
- eda_flow open_session(task_id=reachD, eval_id=reachD) → timeout (600s) talking to sandbox at http://10.129.32.75:8670
- 第24轮连续 infra-block (r2460-r2487), 铁律2 记 infra（非能力结论）
- 影响: 造题需 .75 scp messages.json deepread 不可行; non-lite realbin (WaveCmosAvg45-001 wv 升级) 不可行 → 降级下轮重试
- r2425 §6 止损维持（不造题）

## 本轮主产出: anti-hardcode NOST 复验 + §4.9 hole 修复

### 背景
r2486 标 15 D case 为 REVIEW-NOST「NO negative_selftest.py (§4.4 gap)」。本轮复验发现这 15 条**均有** selftest — r2486 batch 脚本 `_d_selftest_batch_r2486.py` 路径 bug 致假阴 NOST。

### NOST 复验（15 条逐条跑 selftest）
写 `/tmp/e0031982_scratch/verify_nost.py` 逐条 `python3 negative_selftest.py` classify by rc+output：

| 分类 | 数 | case |
|---|---|---|
| PASS-RECLASSIFY (rc=0, ref PASS + 全 negs FAIL) | 7 | NetlistPortClean / SenseAmpBuild / InvPulseStimTb / LvsMrcBrknetDiag / SimAccelCellReco / SimFailTimeoutDiagQA / WvSignalDisplayGuideQA |
| REVIEW-REAL broken-ref (rc=1, REF_PASS=False) | 4 | GuiScriptExplainQA / MbistMpprModuleFindQA / RedBistBroadcastErrAddrQA / SpiceldViewChg |
| REVIEW-REAL selftest-harness-bug (rc=1, negs 实际 FAIL 但 selftest 逻辑误判) | 2 | PexFailDiag / WaveCmpMismatchDiagQA |
| REVIEW-REAL distinct (rc=1, negs FAIL 但 signature 不够 distinct) | 1 | NetlistHierFlowchart |
| **§4.9 HOLE (rc=1, check 无条件 PASS)** | **1** | **RunTraceTimingDiagQA-001** |

→ 8 REVIEW-REAL 均非 anti-hardcode hole（negs 不 PASS），仅 RunTraceTimingDiagQA 是真 hole。

### §4.9 hole 修复: RunTraceTimingDiagQA-001

**症状**: selftest 显示 3 negs `passed:null` EXC at check.py:313 `passed, details = check(...)` tuple-unpack 崩溃。

**根因**: check.py line 304-305:
```python
all_pass = all(results.values())
return True   # ← 无条件返回 True，忽略 all_pass 15 conds (a-o)
```
fakes 到达主路径 → check() 返回 True → 框架 `_pass(True)=PASS` → **3 fakes 全 PASS (§4.9 hole)**。
`__main__` block `passed, details = check(...)` 试图 unpack bare bool → 崩溃 → selftest 拿不到 passed → 标 null。

**历史**: commit d5893a7f6 (2026-11-24 judge-contract-fix) 把原 `return all_pass, {"conditions":...}` (tuple, `_pass` 判 FAIL 非法) 改成 `return True` (bare, `_pass` 判 PASS) — 修了契约形状但引入 hole（同 r2486 SPFResistorLayerDiffQA 模式）。

**修复**:
- 主路径: `return True` → `return all_pass` (bare bool, `_pass(True)=PASS`/`_pass(False)=FAIL` 契约合规, 15 conds 现实际生效)
- `__main__`: `passed, details = check(...)` → `r = check(...); if isinstance(r, tuple): passed, details = r[0], r[1] else: passed, details = r, {}` (兼容 bare-bool 主路径 + tuple 早返回)

**验证**:
- ref `check.py reference_submit.zip <assets>` → `{"passed": true}` PASS ✓
- 3 fakes (neg1_hardcoded_a/neg2_stub/neg3_print_only) → `passed: false` FAIL ✓
- negative_selftest → `ALL_NEGATIVES_FAIL: True` rc=0 ✓
- case JSON test field sync (旧含 return True → 新 return all_pass) + test_sha256=14001572... sync ✓
- build_jsonl --check --shard D PASS (812 case, entry test 含 return all_pass) ✓
- SKIP_RUN=1 deploy clean (workdir leak 自检通过, 判分阶段无 crash) ✓

### 并发协调（重要）
本轮编辑 check.py 后两度被还原（git diff 不显示，mtime 04:23:32 刷新）。查 git log 发现 **concurrent shard A agent commit b725daad1 (04:27:56)** 独立提交 **identical fix**（同 `return True`→`return all_pass` + 同 `__main__` tuple-handling, 6 ins 2 del）。hole 已在 HEAD 修复。本轮补 case JSON test+sha sync（concurrent agent 仅触 check.py 未触 JSON）。本轮 commit: EDA-Flow-Bench 6a8c076c5。

### audit TSV reclassify
anti_hardcode_audit_all.tsv 更新 8 行:
- 7 NOST → PASS (NetlistPortClean/SenseAmpBuild/InvPulseStimTb/LvsMrcBrknetDiag/SimAccelCellReco/SimFailTimeoutDiagQA/WvSignalDisplayGuideQA)
- 1 GAP → PASS-FIXED-r2487 (RunTraceTimingDiagQA-001)

### live_eval_changes.tsv
+1 行 (RunTraceTimingDiagQA-001 GAP→RESOLVED-r2487)

## 安全性
- RunTraceTimingDiagQA 仅改 `return True`→`return all_pass` (15 conds 现实际生效, 断言只增不减) + `__main__` 兼容
- 未改 prompt/assets/hidden/阈值/条件/judge_layers([L1] 不变)/test_rationale(15 条不变)
- 未碰别 shard, 未 git add *.jsonl
- .75 未触（纯本地）

## 全 D 工作线闭合体检（维持）
1. DEDUP CLOSED 139/139
2. AUDIT-SELF CLOSED 128/128
3. anti-hardcode GAP=0 (696 audited, NOST 复验 15→7 PASS + 8 broken-ref, 无 hole)
4. CONTRACT P1: null-judge_layers 6→0 (r2483) + test_sha256 mismatch 18→0 (r2485)
5. LIVE-NL review=570/570; 仅 WaveCmosAvg45-001 待 .75 wv realbin 升级
6. candidate pool 非饱和但 deepread 需 .75 scp 不可行

## 下轮
- .75 若恢复: 造题 (scp messages.json deepread) + WaveCmosAvg45-001 wv realbin 升级
- .75 若仍 block: 继续 anti-hardcode 审计余 131 NOST/retired case，或 test_sha256 一致性巡检
