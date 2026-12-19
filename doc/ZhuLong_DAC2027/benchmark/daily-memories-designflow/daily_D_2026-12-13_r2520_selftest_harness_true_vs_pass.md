# r2520 (2026-12-13) — fix 3 broken negative_selftest harnesses (True-vs-PASS)

## P0 forge-fix
唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026)
→ 返 1 条 shard A (SdcUnitPsFix-001, pnr_signoff, revise 2026-12-11 06:01)。
**shard D = 0 → P0 维持 clear，无 forge-fix 动作。**

## .75 可达性实测 (第60轮连续 infra-block)
`tools.eda_flow.open_session({task_id:"reach_r2520", eval_id:"reach_r2520"})`
→ 135s 返 `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`, workdir=""。
按任务书§2「.75可达=eda_flow MCP正常返回」判据 → **.75 不可达** (open_session 不返可用 workdir)。
第60轮连续 (r2460–r2520)。铁律2 记 infra (非能力结论)。
造题 (需 .75 ssh 698 机取 trace) / non-lite realbin / WaveCmosAvg45 L2.live 均不可行 → 降级下轮重试。
r2425 §6 止损维持 (不造题)。

## 本轮主产出 = §4.4 anti-hardcode: 修 3 个 broken negative_selftest harness

### 根因 (同一类 bug)
`check.py` 按判分契约 `return True` = PASS，`__main__` 做 `print(check(...))` → stdout = "True"。
但 3 个 negative_selftest.py 的 ref-PASS 检测只认字面 "PASS" 子串，不认 "True" →
误判 ref MISMATCH/aborted，selftest rc=1，audit TSV 标 REVIEW。

### 3 条修复 (只改 negative_selftest.py，未碰 check.py / case JSON / assets)
| case_id | k_check | 修复 | 验证 |
|---|---|---|---|
| EDA-Eval-DesignFlow-NetlistSvPair-001 | 17 | ref 检测改为 `rc==0 and any(s in out for s in ("PASS","True","'pass'","'ok'"))` | REF PASS(True) + 4 neg FAIL distinct c/f/l/m ✓ |
| EDA-Eval-DesignFlow-LvsPrfLogicDiagQA-001 | 12 | 同上 | REF PASS(True) + 4 neg FAIL distinct a/d/e/g ✓ |
| EDA-Eval-DesignFlow-SpfMosCapRatio-001 | 13 | 存 ref 结果改为 `"PASS" if is_pass`(True/dict pass/ok) 而非存裸 True 再比字符串 | REF PASS + 3 neg FAIL ✓ |

### 红线守卫
- check.py sha 三条 UNCHANGED (NetlistSvPair 38745c7cf05c / LvsPrfLogicDiagQA 0307c0f311cd / SpfMosCapRatio 010e3f58199a) ✓
- 断言条数/阈值/条件: 未碰 (只改 selftest harness) ✓
- 未改 prompt/assets/check/case JSON ✓
- 未碰别 shard 文件 / 未 git add *.jsonl ✓

### audit TSV 更新
`designflow/anti_hardcode_audit_all.tsv` 三行 REVIEW → RESOLVED-r2520 (附 note)。
D REVIEW 7→4 (余 4 为 broken-ref/broken-judge 类，需更深修复，下轮)。
D GAP 活跃 = 0 维持。

## 余债 (下轮)
- REVIEW 4 条 (broken ref/judge): LvlShftSizing-001 (oracle rc=1 + negs PASS 双重坏) / ProfCellReco-001 (distinct 3<7) / SvFmonitorFmtDiagQA-001 (wrong_counts neg PASS) / UlvtDelvtoReducer-001 (ref fails check) — 需修 check.py 或 ref solution，谨慎。
- REVIEW-NOST 7 条: 实际都有 selftest (audit stale)，但 selftest 本身也有 True-vs-PASS 同类 bug (抽验 WaveCmpMismatchDiagQA-001 REF_PASS=0 同根因) — 下轮可批量套用同类修法。
- REVIEW-INFRA 17 条: 待 .75 恢复。
- REVIEW-BROKENREF 2 条 (SpiceCapMatchFilter / CurWindowSchematicName): ref fails check — 需修 ref。

## 提交
- EDA-Flow-Bench master: `35b46775e` designflow shard D #2520: fix 3 broken negative_selftest harnesses (3 files, +9/-3)
- super_intelligence_2035 main: TSV + MEMORY + daily (本轮)

## 心跳
WAITING: 0 · DEBT: 0 · .75 infra-block r60 · anti-hardcode D REVIEW 7→4 (GAP=0)
