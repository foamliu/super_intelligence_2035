# daily_D_2026-12-13_r2486_anti_hardcode_expand.md

## r2486 — anti-hardcode 审计覆盖率扩展 517→696 + §4.9 hole 修复 SPFResistorLayerDiffQA-001

**时间**: 2026-12-13 (shard D, r2486)
**触发令**: 2026-11-21 用户令「全 bench §4.9 anti-hardcode 普查」「后续轮次逐批补全」
**前置状态**: .75 infra-block 第23轮连续(r2460-r2486), eda_flow open_session timeout 600s@8670, 铁律2 记 infra, 造题/non-lite realbin 不可行降级. r2425 §6 止损不造题. 全 D 纯本地工作线已闭合(r2485).

### P0 forge-fix
- GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001), shard==D==0 → P0 维持 clear.

### .75 连通性自测
- eda_flow.open_session(task_id=reachD, eval_id=reach-2026-12-13) → timeout 600s@8670 (134s elapsed)
- 第23轮连续 infra-block(r2460-r2486), 铁律2 记 infra(非能力结论)

### 主产出: anti-hardcode 审计覆盖率扩展

**起点**: anti_hardcode_audit_all.tsv D 行 517/827 active(310 未审, 179 batch-ready 有 negative_selftest.py + 131 无/retired)

**工具**:
1. `_d_selftest_batch_r2486.py` — 批跑 179 batch-ready 未审 case 的 negative_selftest.py, classify rc+output signal, append 行到 audit TSV
2. `_d_selftest_verify2_r2486.py` — rc-based 复核 79 GAP/REVIEW case(rc=0→PASS, rc≠0→inspect output)

**批跑**: 4 batch(25+50+29+75=179 全跑完), ~57s total. 首版 classifier 误判多(success message 含 "neg pass"/"all ok" 被 hole regex 误匹配).

**rc-based 复核 79 GAP/REVIEW**: 48 PASS / 2 GAP / 1 BROKENREF / 6 INFRA / 7 REVIEW / 15 NOST

### §4.9 hole 修复: SPFResistorLayerDiffQA-001

**发现**: negative_selftest 显示 fake_empty/fake_print_expected/fake_core_deleted 全 check() PASS(exit=0) — checker 完全无牙.

**根因**: check.py check() 函数主路径末尾 `return True` 无条件返回, 忽略 23 个已计算的 results conds. 早返回路径(条件 a/d fail, hidden dir missing)正确调 `_report(results, failures)`, 但主 happy path 漏调, 直接 `return True`.

**修复**: `return True` → `return _report(results, failures)` (1 行, check.py 末尾)

**验证**:
- ref solution: PASS (23/23 conds)
- 3 fakes: 全 FAIL (rc=1)
  - empty: FAIL 3/23 (failed d-w)
  - print_only: FAIL 21/23 (failed u,w)
  - core_deleted: FAIL 16/23 (failed h,l,m,p,s,u,v)
- negative_selftest: NEG_RC=0 (all fakes FAIL, reference PASS) rc=0
- case JSON test field + test_sha256 sync (sha=323f4011c5b079453118342d301579a8bcf48575708c59cc81c783ec3ad7bbe4)
- build_jsonl --check PASS (D 812 case)
- live_eval_changes.tsv 登记 1 行

**红线遵守**: 断言只增不减(23 conds 现实际生效, 之前全被 return True 绕过), 阈值不放宽, 条件不删, 未改 prompt/assets/hidden, 未碰别 shard, 未 git add *.jsonl.

### 7 stale GAP 复验
LvsMrcBrknetDiag/NetlistPortClean/ScriptParamExplainQA/SenseAmpBuild/SimAccelCellReco/SimFailTimeoutDiagQA/XfightingDiag — audit 快照判定 GAP, 复验 negative_selftest 均 rc=0 all-neg-FAIL → 已 RESOLVED(audit TSV 判定列 patch).

### 终态 D anti_hardcode_audit_all.tsv
- 696 行 audited (517→696, +179)
- PASS=621 / RESOLVED=33 / GAP=0(全清) / REVIEW=42
  - 17 REVIEW-INFRA (timeout/import)
  - 15 REVIEW-NOST (无 negative_selftest.py, §4.4 gap, 待后续轮创建)
  - 7 REVIEW (rc≠1 broken-ref/other)
  - 3 REVIEW-BROKENREF (ref MISMATCH, 非 anti-hardcode hole)
- 剩余 131 D active case: 123 无 negative_selftest.py(§4.4 gap) + 8 retired/special

### 全 D 工作线体检
①DEDUP CLOSED 139/139
②AUDIT-SELF CLOSED 128/128
③anti-hardcode GAP=0 (696/827 audited, 131 余为 NOST/retired 待后续)
④CONTRACT P1 done + sha-sync done
⑤LIVE-NL review=570/570; 仅 WaveCmosAvg45-001 待.75 wv realbin 升级
⑥candidate pool 非饱和但 deepread 需 .75 scp 不可行

### 结论
D shard anti-hardcode GAP 清零. 1 条真 §4.9 hole(SPFResistorLayerDiffQA check.py return True 无条件)已修. 审计覆盖率 517→696/827(84%). 剩余 131 case 需创建 negative_selftest.py(§4.4 gap)或 .75 解封后处理. 唯一 .75-dependent 待办: WaveCmosAvg45 wv 升级.

守红线: 仅改 1 check.py(1 行 return) + 1 case JSON(test field sync) + audit TSV + 2 脚本 + MEMORY, 未改 prompt/assets/hidden/阈值/条件, 未碰别 shard, 未 git add *.jsonl.
