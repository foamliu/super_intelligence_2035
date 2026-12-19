# daily D r2485 — test_sha256 sync 收尾（18 case mismatch→0, r2483 P1 延伸）

**日期**: 2026-12-13
**轮次**: r2485 (shard D)
**主线**: .75 infra-block 止损轮 → 转纯本地 test_sha256 一致性收尾

## P0 forge-fix 复核
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 返 1 条
  - case_id=EDA-Eval-DesignFlow-SdcUnitPsFix-001, shard=A, domain=pnr_signoff
- shard=='D' 过滤 → **0 条** → P0 维持 clear, 无 forge-fix 动作

## .75 连通性自测
- eda_flow list_files(dir="/", pattern="home") → timeout (600s) talking to sandbox at http://10.129.32.75:8670
- 第22轮连续 infra-block (r2460-r2485), 铁律2 记 infra（非能力结论）
- 影响: 造题需 .75 scp messages.json deepread 不可行; non-lite realbin (WaveCmosAvg45-001 wv 升级) 不可行 → 降级下轮重试
- r2425 §6 止损维持（不造题）

## 本轮主产出: test_sha256 sync 收尾（r2483 P1 延伸）

### 发现
全量扫 844 D case, 比对 JSON `test_sha256` vs `sha256(reference/<id>/check.py)`:

| 分布 | 数量 | 说明 |
|---|---|---|
| ok | 107 | test_sha256 正确 |
| null_sha | 699 | test_sha256=None（meta-only 约定可接受, 709 桶） |
| **mismatch** | **18** | test_sha256 存在但不匹配 → 真实 sync gap |
| no_ref | 20 | 无 reference/check.py（retired/special） |

### 18 mismatch 三类
- **A (stale sha, test==ref)** ×5: BitlineLeakDeckAssembleProduce / LvsDiscrimDiagnoseProduce / NetlistTailStripProduce / SelFigReport-001 / SkillToAether-001
  → test 字段已==check.py, 仅 sha 过时, 重算即可
- **B (test field 漂移/placeholder, sha==sha(test)≠sha(ref))** ×11: DivVerifyProduce / IOBufTune-001 / InvCSOpt-001 / RebuildEmbedProduce / SacapSigRenameProduce / SineZeroCrossFreqPeak-001 / Sram2pTilingPreflightProduce / SramButterfly-001 / WvShiftChainAuditProduce / MetalJumpSignalReportProduce / (1 more)
  → check.py 曾更新但 JSON test 字段未 sync（多为 import-shim 委托 check.py, 或 36c placeholder）, sync test←check.py + 重算 sha
- **C (both stale)** ×2: AetherPrecheckTimeDiagnoseProduce / EdgeLatchWindowCheckProduce
  → test=placeholder + sha 过时, sync test←check.py + 重算 sha

### 修复手法（同 r2483 P1）
对每条: `d['test'] = open(reference/<id>/check.py).read()` + `d['test_sha256'] = sha256(test)` + 写回 (indent=2, ensure_ascii=False, 保留 key 顺序)

### 验证
- 18/18 reload 后 test==check.py exact + test_sha256==sha256(check.py) ✓
- mismatch 18→0, ok 107→125 ✓
- build_jsonl --check --shard D: PASS (D 812 case built, 17 retired skipped) ✓
- git diff: 18 files, 55 ins / 46 del, 仅 test+test_sha256 字段（含 trailing newline）✓
- git diff 抽查 DivVerifyProduce-001: 旧 test=import-shim(330c) → 新 test==check.py(9816c), judge_layers=[L1] 不变, test_rationale 不变 ✓

### 安全性
- eval 框架 run_one.sh:186,389 用 reference/check.py, **不读 JSON test 字段** → eval 行为不变
- 旧 test 多为 `def check(...): sys.path.insert(...); from check import check as _c; return _c(...)` import-shim（委托 check.py）→ 新 test 直接==check.py, 功能等价
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / judge_layers / test_rationale
- 未碰别 shard, 未 git add *.jsonl

## 全 D 工作线闭合体检（维持）
1. DEDUP CLOSED 139/139
2. AUDIT-SELF CLOSED 128/128
3. anti-hardcode GAP queue 34/34 RESOLVED
4. CONTRACT P1: null-judge_layers 6→0 (r2483) + test_sha256 mismatch 18→0 (r2485)
5. LIVE-NL review=570/570; 仅 WaveCmosAvg45-001 待 .75 wv realbin 升级
6. candidate pool 非饱和但 deepread 需 .75 scp 不可行
7. trace_deepreads 709 条, 近期多为 L2upgrade/forge_fix notes, 无可本地合成新 case

## 结论
D shard 所有纯本地工作已闭合, 唯一待办 WaveCmosAvg45-001 wv 升级需 .75 解封.

## 守红线
- 仅改 18 case JSON test + test_sha256 字段（metadata-only）
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden
- 未碰别 shard, 未 git add *.jsonl
