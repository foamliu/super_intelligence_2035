# daily_D_2026-12-13_r2492_contract_audit_inspect.md

## r2492 流水（.75 infra-block 第32轮 + 判分契约审计 r2491 遗留收口, 2026-12-13）

### 唤醒首查 P0
- GET /api/fixing (Bearer forge-agent-2026) 返 1 条 shard A(SdcUnitPsFix-001), shard==D==0 → P0 维持 clear, 无 forge-fix 动作。
- designflow/forge_fix_queue_D.tsv 的 5 条(12-08 打回)已于前轮修完回推 forge，API 实时确认 D=0。

### .75 infra-block（第32轮连续 r2460-r2492）
- eda_flow list_files("/") timeout 600s@8670。
- 铁律2 记 infra（非能力结论）。造题需 .75 scp messages.json deepread 不可行；non-lite WaveCmosAvg45-001 realbin 待办不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题。

### 本轮主产出：判分契约审计 r2491 遗留「~54 旧式 check() success-path 可能非契约形状」人工 inspect 收口

**关键发现 1**：旧 `scripts/audit_check_returns.py` 在非字符串 test 字段（OcCtrlOptLogicProduce 的 test 是 dict）上 `ast.parse(src)` 崩溃 TypeError → 全 shard 0 VIOLATION 输出是**假象**（脚本崩溃而非真无违规）。

**关键发现 2**：框架 `run_one.sh:398` 执行 `reference/<tid>/check.py`（非 case JSON `test` 字段）；`run_one.sh:515-555` 对 `check_static` 返回 3-tuple 做 unpack(`ok,errs,stage=r`)，仅对旧式 `check()` 才 `_pass(r)` 严格契约。所以 tuple 返回只对「无 check_static 的旧式 check()」是 broken，对 check_static 是 expected。

**关键发现 3**：`task_id`（无 `EDA-Eval-DesignFlow-` 前缀）≠ reference 目录名（有前缀）→ 审计需 prefix-strip fallback（同 run_one.sh:100）。

**审计脚本**（提交 commit a7cb4dbbf）：
- `scripts/audit_d_check_returns_robust.py`：reference/<tid>/check.py 优先（匹配框架），fallback test 字段。
- `scripts/audit_d_refined.py`：区分 check_static（3-tuple 框架 unpack OK）vs 旧式 check()（`_pass` 严格契约），含 task_id↔reference 目录名 prefix-strip fallback，ifexp 双分支 + helper-call 透传解析。

**refined 审计 844 D case 结果**：OK=815 / VIOLATION=15（全 false-positive）/ suspicious=26 / errors=20。

**15 VIOLATION 全是 AST 保守误判（运行时 OK）**：
1. `return ok/passed/allok` 其中 `=all(...)` → bool True → `True is True` → PASS（BusNameBitExpand/AgingBtop/CcrNetList/ErcSetup/FFLatch/ModuleFunc/RasVintcore/RunTraceTiming/all_pass/NetToggle/SignalSource）。
2. `return results`（dict）带 `results["pass"]=True`（RcNetVizRcalc L235 / VddSensTDCRootCause L365）→ PASS。
3. `return _check_impl(...)[0]` 返回 bool → PASS（WaveformEdgeDiff/Wr2dqEdge/Wr4thCkMeas）。

**真正 broken 的 4 case**（成功路径返回运行时结构性非 True）：
- GenBoundarySkill-001 / RemSchBoundaryAetherProduce-001 / SnapOriginSkill-001：`return "PASS"`（str）→ `_pass("PASS")`=False → FAIL。
- HierAliasBatchProbeGen-001：`return list(RESULTS)`（list）/ `return fails == 3, fails`（2-tuple）→ `_pass(list/tuple)`=False → FAIL。

**处置**：
- 这 4 case 的 `reference/check.py` + `test` 字段**已被并发 agent commit `77c868100`（"designflow shard A bench-shardA" 2026-12-13 08:06）修复**（return "PASS"→return True；return list(RESULTS)→return True if all(...) else list(RESULTS) + _selftest ok 行兼容 True）。
- 我独立验证修复正确：HierAlias gold(hier_alias_probe.py)→check() return True PASS + 3 fakes FAIL + negative_selftest PASS（fails==3）；3 str case py_compile OK + test 字段 return True。
- 我 sync 4 case 的 test 字段与 reference 一致 → 已 match HEAD（无 diff，并发 agent 已同步 test 字段）。
- 提交 2 审计脚本（commit a7cb4dbbf push OK to EDA-Flow-Bench master）。

### 遗留
- 20 errors（NO_RETURN/NO_SRC/PARSE_ERROR）：多为 stub-delegate test 字段（`return _c.check(...)`）→ reference/check.py 真源，需单独 inspect 确认契约合规。
- 26 suspicious（OK 但 failure-path 有 variable/tuple/list 形状）：运行时正确 FAIL（failure 应 FAIL），不影响 Pass@1，低优先。

### 守红线
- 仅审计返回值形状（未改 check.py 逻辑/断言/阈值/条件/prompt/assets/hidden/metadata）。
- 未碰别 shard 文件，未 git add *.jsonl。
- 4 case 的实际修复由并发 agent 完成（commit 77c868100），我仅做验证 + test 字段 sync（已 match）+ 审计脚本。

### 全 D 工作线
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+sha done P3 76/755 / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75 wv realbin）。

📦 体积：TASK=收敛 / MEMORY=达标。WAITING: 0 DEBT: 0。
