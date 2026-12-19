# daily_D 2026-12-12 r2450ah — §4.9 anti-hardcode 抽样普查 4 case + EyeSetupHoldTcl 判分契约 GAP-FIX

> 文件名带 `_anti_hardcode_audit` 后缀以避碰 concurrent agent 的 `daily_D_2026-12-12_r2450.md`(DEDUP stand-down)。

## 唤醒首查 P0 forge-fix
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) 返 **7 条 cases**：1 shard A (SdcUnitPsFix) + 6 shard C (Gds2Lef/LayoutNonUniformScale/PGAssemblyLVS/SchWireRebuildGen/ScmosCrossProbeCsvGen/SkillM1ShapeDeleteAudit)。
- **shard=='D' = 0** → P0 维持 clear（r2448/r2449 已修完 8 条 D forge-fix 并回推 pending）。回到原工作流。

## 并发协调（重度 · 多 shard-D agent 共享工作树）
- bench 仓：concurrent shard-D agent 编辑 `cases/D/CmlMp5SweepCurrentAnalysisQA-001.json`(metadata k_check 17→20 sync)；B/C concurrent 编辑。
- super 仓：concurrent agent 把 `live_eval_review_nonlite_D.tsv` truncate 到 0 bytes（疑似重生成）；`live_eval_changes.tsv`/MEMORY_A/B/C 均 M 态。MEMORY_D 被 concurrent 推进至 r2453。
- **避碰决策**：不碰 nonlite TSV（重生成中）/CmlMp5Sweep（并发域）/live_eval_changes（并发写）/MEMORY_D（concurrent r2453 活跃）。选 §4.9 anti-hardcode 抽样普查（read-only on check.py，写 stale 的 anti_hardcode_audit_all.tsv）。
- 注：本轮首次写的 audit TSV 4 行 + `daily_D_2026-12-12_r2450.md` 被 concurrent agent 的 git rebase clobber，已重写 daily 用非碰撞文件名 + 重 append audit TSV 行(fcntl LOCK_EX)。

## §4.9 anti-hardcode 抽样普查 4 case（2026-11-21 用户令）
选 active 未审计 k<12 的 4 条 D case（unaudited active k<12 共 4 条，全做）：

| case_id | k | domain | anti_hardcode | 只在B | print_only | core_deleted | hardcode_a | 判定 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| AgingChk15Produce-001 | 11 | analog_context | y | y | FAIL | FAIL | FAIL | **PASS** | cond⑩name-set==B+no-A + cond⑪shuffled 9-result 泛化；A∩B EMPTY；contract return True/False 合规 |
| EyeSetupHoldTclProduce-001 | 10 | waveform | y | y | FAIL | FAIL | FAIL | **RESOLVED-r2450ah-contract-fix** | anti-hardcode PASS 但原 check() return tuple→框架杀正解；本轮 FIX |
| SimRunOutPathRewriteProduce-001 | 11 | schematic_netlist | y | y | FAIL | FAIL | FAIL | **PASS** | cond⑩renamed-B2 泛化 + cond⑪source A-token 守卫；contract 合规 |
| SkillInvProduce-001 | 11 | schematic_netlist | y | y | FAIL | FAIL | FAIL | **PASS** | cond⑥B-name-set 精确 + cond⑪A-name 守卫；contract 合规 |

三假构造法（每 case）：①print_only=硬编期望输出不读输入 ②core_deleted=空壳无核心逻辑 ③hardcode_a=硬编 A 档名/信号。每 case 跑 REF(必 PASS)+3fake(必 FAIL) 验证。

## EyeSetupHoldTclProduce-001 判分契约 GAP-FIX（主产出 · 已 COMMITTED bench HEAD）
- **GAP**：check() 原 `return (PASS if all_pass else FAIL), results` —— tuple 返回，JUDGE_CONTRACT §2.1 L36 明定 tuple 不算 PASS（即使首元素 True），通路 A 杀正解。case 在框架下**所有提交（含正解）判 FAIL** = BROKEN。
- **FIX**（只改返回值形状，断言逻辑/条数/严格度全不动，红线遵守）：
  - 4 处 tuple return → `{'pass': bool, 'conditions': results}` 字典（JUDGE_CONTRACT §2.1 明示 `{'pass': True, 'conditions': [...]}` ✅ 合规）
  - `__main__` `ok, results = check(...)` → `res = check(...); ok = res.get('pass', False) if isinstance(res,dict) else bool(res); results = res.get('conditions',{}) if isinstance(res,dict) else {}`
  - negative_selftest.py 无需改（经 `__main__` subprocess 解析 "VERDICT: PASS"）
- **验证**：direct check() 返 `{'pass': True}` ✓ / `__main__` VERDICT PASS ✓ / 3fake 全 FAIL ✓ / negative_selftest rc=0 ALL GOOD ✓ / SKIP_RUN=1 deploy OK leak-clean hook_blocks=0 ✓
- **case JSON sync**：test 字段(inlined check.py)更新 + metadata.check_sha256 `4d1400ac`→`d8da5668` + check_size 10849→11071；k_check/k_rationale=10 不变。
- **COMMITTED**：bench HEAD 含 check.py dict-return + case JSON sync（bench-shardD auto-commit sweep 落地，`git log -- check.py` 确认 HEAD 版本含 4 处 `{'pass':...}` 字典返回 + case JSON sha d8da5668/size 11071）。
- **live_eval_changes.tsv 登记**：DEFERRED —— 该 TSV 正被 concurrent agent 活跃写入，避碰不碰，下轮并发清后补登记。

## 守红线
- 断言只增不减 / 阈值不放宽 / 条件不删 / 未降级 / 未为好跑降 required ✓
- 未改题面/prompt/assets/hidden/judge_layers ✓
- 未碰别 shard 文件 ✓
- 未 git add *.jsonl ✓
- 未碰 concurrent 域（CmlMp5Sweep/nonlite TSV/live_eval_changes/MEMORY_D）✓
- .75 未触（纯本地 subprocess 审计 + 静态 check.py 编辑）✓

## 产出
- anti_hardcode_audit_all.tsv +4 行（D 513→517，已重 append after clobber）
- reference/EDA-Eval-DesignFlow-EyeSetupHoldTclProduce-001/check.py 契约 FIX → COMMITTED bench HEAD
- cases/D/EDA-Eval-DesignFlow-EyeSetupHoldTclProduce-001.json test+metadata sync → COMMITTED bench HEAD
- 本 daily（非碰撞文件名）

WAITING: 0 · DEBT: 0 (live_eval_changes 登记 deferred 待并发清)
