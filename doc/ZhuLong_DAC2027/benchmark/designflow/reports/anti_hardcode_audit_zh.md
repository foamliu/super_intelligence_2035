# anti-hardcode 普查报告（D 线 · 2026-11-24 r1233 首版 / r1234 复测 / r1235 扩样至 20）

## 范围
`benchmarks/EDA-Eval-DesignFlow/cases/D/` 抽样 **20 条**（覆盖 11-20~11-24，k=0~15，优先 k<12 老题）。
方法：对每个 case 跑 `negative/negative_selftest.py`（REF 须 PASS，全部 negative/fake 须 FAIL）。任一假提交 PASS ⇒ GAP。
判据：§4.9 (a)空壳 (b)只 print 期望 (c)删核心逻辑 三假全 FAIL。

## 汇总
- 总数(抽样): **20**
- GAP 数: **0**
- PASS 数: **20**
- 按 shard: 全 D
- 按 k: k=0(1) k=9(1) k=11(4) k=12(12) k=15(2)
- 按年度: 11-20(1) 11-21(1) 11-23(4) 11-24(14)

## r1234 复测修正（推翻 r1233 的 2 条 GAP 判定）
1. **NetlistSimSubmitProduce-001**：r1233 误判为 GAP·严重（声称 `reference/` 整体缺失）。
   - 根因：r1233 查了带 `EDA-Eval-DesignFlow-` 前缀的路径 `reference/EDA-Eval-DesignFlow-NetlistSimSubmitProduce-001/`，而实际 ref dir 在 `reference/NetlistSimSubmitProduce-001/`（无前缀，与 cases/D/ 的 JSON 文件名前缀不一致）。
   - 复测：`cd reference/NetlistSimSubmitProduce-001/negative && python3 negative_selftest.py` → GOLD PASS + 12/12 断言 PASS + 3 neg(empty_stub/print_only_stub/core_deleted_stub)全 FAIL。
   - 结论：**PASS**，case 健康，无需修改。
2. **SpfBlCouplingClassifyProduce-001**：r1233 判 GAP·轻微（`negative_selftest.py` 相对路径 bug）。r1234 修复 3 处 bug：
   - ① `NEG_DIR`/`ref` 双重拼接 CASE 名（REF_DIR 已解析到 case dir，却又 `+ "/" + CASE`）→ 改为 `REF_DIR + "/negative"` 与 `REF_DIR + "/solve.py"`。
   - ② `exec(check_code, {"__name__": "__negtest__"})` 传入临时 dict，命名空间未捕获，`__negtest__["check"]` NameError → 改为 `__negtest__ = {"__name__":"__negtest__"}; exec(check_code, __negtest__)`。
   - ③ check() 期望 `workdir/hidden/hidden.spf` 与 `workdir/A/sample.spf`（由 eval harness 暂存），selftest 未暂存 + 未捕 AssertionError → 补 `shutil.copyfile` 暂存 hidden/A + `try/except` 捕 check() 抛出的 AssertionError 视为 FAIL。
   - 复测：REF 15/15 PASS + N1_print_only/N2_hardcode_a/N3_core_deleted 全 FAIL。
   - 结论：**PASS**。

## r1235 扩样（+16 条，累计 20，全 PASS）
新增 16 条全部 selftest rc=0（REF PASS + 全 neg FAIL），0 GAP：
| case_id | k | selftest 信号 |
|---|---|---|
| HierNameViolateCrossProbeProduce-001 | 0 | "SELFTEST OK: all negatives FAIL"（注:k=0=test_rationale 缺"N条断言",metadata 闸门 gap,非 check 无牙）|
| Ddr5ClDelayPivot-001 | 9 | "NEGATIVE SELF-TEST: ALL PASS"（5 neg 全 correctly FAILed）|
| AvcPatternCompare-001 | 11 | REF:PASS / NEG_RC=0 n_fail=6/6 |
| InvSpiceSim-001 | 11 | NEG_RC=0（3 §4.9 deg + hardcode_b 全 FAIL）|
| NetlistBroadcastFlow-001 | 11 | NEG_RC=0（deg_print_only/core_deleted FAIL）|
| Waveform-001 | 11 | REFERENCE check=True / neg_fake_hardcode_b FAIL |
| AeDelCellCurCellProduce-001 | 12 | "ALL NEGATIVES FAIL — selftest PASS" |
| CellConstraintsTplProduceQA-001 | 12 | 3 stub 全 pass=False（4/12,7/12,7/12）|
| AddrRtlGateMap-001 | 12 | rc=0（core_deleted/empty 11 conds FAIL）|
| AetherPartialNetlistExtractQA-001 | 12 | REF_PASS=True NEG_RC=0（§4.9 empty_zip FAIL）|
| AnalogDlyCellLogicDeriveProduce-001 | 12 | rc=0（core_deleted/hardcode_a FAIL as expected）|
| AutoCellRmAvPf-001 | 12 | ref PASS:True / hardcode_b FAIL(o) |
| ClcTruthTableFlowExplainQA-001 | 12 | rc=0（hardcode_a/always_ok false）|
| DbcoaZqCalCircuitExplainQA-001 | 12 | rc=0（print_only/core_deleted FAIL correct）|
| Ddr6OdtModifyMethodQA-001 | 12 | rc=0（print_only/core_deleted rc=1 FAIL as expected）|
| EccTopCircuitCompare-001 | 12 | rc=0（empty/hardcode_A/core_deleted 全 FAIL_expected）|

## 教训
- **路径前缀一致性**：cases/D/ 的 JSON 文件名带 `EDA-Eval-DesignFlow-` 前缀，但部分 reference/ 子目录不带前缀（如 `NetlistSimSubmitProduce-001`、`AvcPatternCompare-001`、`Ddr5ClDelayPivot-001`）。普查脚本必须以 case JSON 内的实际引用为准 / 双候选探测，不能假设 ref dir 名 == case 文件名。r1235 批量脚本已用 `ref_dir_for(cid)` 双候选探测，0 误判。
- **selftest 三类常见 bug 模板**：路径双重拼接 / exec 命名空间未捕获 / 未暂存 hidden 输入 + 未捕异常。后续造题 selftest 模板须含此四项。
- **selftest 输出格式不统一**：各 case 的 PASS/FAIL 摘要关键词不一（"SELFTEST OK" / "NEG_RC=0" / "ALL PASS" / "ref PASS:True"）。统一判据用 **rc==0**（selftest 自身断言通过 = REF PASS + 全 neg FAIL），最稳。
- **k=0 metadata gap**：HierNameViolateCrossProbeProduce-001 的 `test_rationale` 缺"N条断言"格式（k 解析为 0），anti-hardcode 闸门本身 PASS，但 §4.6 test_rationale 闸门有 gap——属另一条治理线，不影响本普查判定。

## 复现命令
```bash
cd benchmarks/EDA-Eval-DesignFlow
# 单条（注意部分 ref dir 无 EDA-Eval-DesignFlow- 前缀，以实际目录为准）
cd reference/<case_id>/negative && python3 negative_selftest.py   # rc=0 ⇒ PASS
```

## r1277 扩样（+3 低 k 老题 + 14-stub GAP 关闭，累计 30 条全 PASS）

DEBT:3（连续三轮无新 case）触发「转不依赖新候选产出」条款，本轮按 11-21 令做 §4.9 anti-hardcode 自查，优先 k<12 老题。

**新增 3 条**（全部 selftest 4/4 PASS：REF PASS + print_only/core_deleted/hardcode_a 全 FAIL）：

| case_id | k | selftest 信号 | 备注 |
|---|---|---|---|
| CdlTruthTableVerify-001 | 9 | 4/4 groups passed | hidden B=R_2stepSenseAdjTempCtrl_defaultLT.netlist vs A=..._0822.netlist；hardcode_a FAIL 证 B≠A |
| SpfSwapPostSim-001 | 10 | REF PASS + 3 fake FAIL | check() inline 在 JSON test 字段，hidden B 内嵌为 B_FILES(CalibBlock 9 ports vs A 不同) |
| FifoStructNetlistGen-001 | 11 | NEGATIVE SELFTEST: ALL OK | hidden B1/B2 fifo_spec vs A fifo_spec_A 结构不同 |

**14-stub GAP 关闭**：r1250 发现 14 个 D case test 字段是 stub 指针（无 `def check`，全 broken）。r1277 复测 `python3 -c "sum(1 for f in glob('cases/D/*.json') if 'def check' not in json.load(open(f))['test'])"` → **0 stub 剩余**，14 个全部已 inline 修复。audit_all.tsv 该 meta-row 判定 GAP→RESOLVED。

## 汇总（r1277 更新）
- 总数(抽样): **30**（29 case-level PASS + 1 meta RESOLVED）
- GAP 数: **0**（14-stub GAP 已关闭）
- 全部 D shard，0 跨线
- 按 k: k=9(2) k=10(1) k=11(5) k=12(13) k=15(3) k=16(1) k=0→已修 k=14(1)
- 判分契约（11-24 令）shard D 608/608 合规，0 VIOLATION（r1276 AST 审计）

## 后续
- 本轮抽样 30 条全 PASS（mc≥5 池已竭，止损转 anti-hardcode，见 MEMORY r1233~r1235/r1277）。
- 已达 §4.9 普查 ≥20 条首版目标。后续轮次可继续扩样（D 共 609 case），或转 test_rationale 补断言清单 / ledger 治理 / 跨 shard A/B/C 抽样普查（11-21 令，按职责边界只报告不改）。
- **r1236 修复**: HierNameViolateCrossProbeProduce-001 的 k=0 test_rationale gap 已修（英文 prose → `14 条断言：①…⑭`，k=14>=8 GATE PASS，test 字段未动，selftest rc=0）。
- GAP 案例按职责边界处置：D 自己的 case 直接修；A/B/C 的 case 写 discuss/board.md P0 条目（本批全 D，无跨线）。

## r1481 跨 shard A/B/C 抽样首增量（+3 条，累计 33 条全 PASS）

11-21 令授权 D 执行全 bench §4.9 anti-hardcode 普查。D 自有 30 条已闭合（r1233~r1277）。本轮在 LIVE-EVAL R1 全闭合 + 冻结窗口（zhulong r3' 进行中，禁改主树判分文件）约束下，做 **A/B/C 跨线只读抽样首增量**：每 shard 各 1 条，优先 k<12 老题，跑各自 `negative_selftest.py`（REF 须 PASS，全 neg/fake 须 FAIL）。

| shard | case_id | k | selftest 信号 | 三假(print_only/core_deleted/hardcode_a) | 判定 |
|---|---|---|---|---|---|
| B | SpiceFlowAuto-001 | 8 | ALL GOOD (REF PASS + 3 neg + 2 §4.9 fake 全 FAIL) | FAIL/FAIL/FAIL(结构: n_corners_b 强约束) | PASS |
| C | DrcCloseOpenSwap-001 | 10 | PASS (6 neg + 3 fake 全 FAIL_CHECK) | FAIL(print_expected)/FAIL(ref_core_deleted)/FAIL(hardcode_a.py) | PASS |
| A | AearTbcfgCliEnhanceProduce-001 | 10 | ALL NEGATIVES FAIL (empty/print_only/core_deleted) | FAIL/FAIL/FAIL(结构: B_LIB/B_CELL + 2-run 确定性) | PASS |

**结论**：3 条全 PASS，0 GAP。hidden B 在三例中均经结构性强约束（B config corners / B swap map / B_LIB+确定性）阻断 hardcode_a。**未改任何 A/B/C 线文件**（只读 + 跑 selftest）。

**观察（非 anti-hardcode gap，仅记录）**：A 线 `AearTbcfgCliEnhanceProduce-001` 的 check.py 用 raises-on-fail 风格（`check()` 无显式 `return`，主块 `print PASS`），与 11-24 严格判分契约（`return True/False`）口径可能不符——属 A 线契约事务，本轮不改，留 A 线核对。

**进度**：跨线抽样 A/B/C 各 1/20（首增量）。后续轮次在冻结解除 / 造题主线空闲时继续逐批补全至每 shard ≥20。冻结窗口内仅做只读 selftest 跑，不触主树 `check.py`/`cases`。

## r1734 批量扩样（D shard 全量 selftest 扫描 + 2 GAP 修复）· 2026-11-29

### 范围与方法
对 `cases/D/` 全部 690 条 case 中**此前未审计的 483 条**（已有 30 条在 r1233-r1235 审计），逐条跑 `reference/<tid>/negative_selftest.py`（或 `negative/negative_selftest.py`），单条 90s 超时。selftest 自动构造假提交并跑 check()：REF 须 PASS，全部 negative/§4.9 三假须 FAIL。任一假提交 PASS ⇒ GAP。

### 汇总（D shard 累计 513 条审计，含 r1233-r1235 的 30 条 + r1734 新增 483 条）
| 判定 | 数量 | 含义 |
|---|--:|---|
| PASS | 444 | REF PASS + 全 neg FAIL，牙齿完整 |
| GAP（FAKEPASS，已修 2） | 7 | 假提交能 PASS，check 无牙 — **待修** |
| GAP?（SUSPECT-BOOL/NECRC） | 27 | selftest 因 check 返回 bool/tuple 崩溃（疑同 Aplmmx 模式：check 末尾 `return True`）— **待逐条复验+修** |
| REVIEW / REVIEW-INFRA | 29 | selftest 自身路径/zip bug 或其他，case 状态待人工复验 |
| REF-BROKEN | 8 | 参考解自身 FAIL（非 anti-hardcode gap，但 case 不可用） |

### r1734 修复的 2 条 GAP（D 自己的 case，直接修）
两例同根：`check()` 在所有条件评估完后 `return True`（而非基于条件结果），导致任何通过 (a)(b)(c) 的假提交（打印合法 JSON）都返回 `True` ⇒ 严格契约下判 PASS。修复手法：末尾 `return True` → `return {'pass': <all_conds>, 'conds': results}`（契约合规 dict），早返回也统一为 `{'pass': False, ...}`；`__main__` 块同步读 `res['pass']`/`res['conds']`。**断言逻辑/条数未改，只改返回值形状**。

1. **EDA-Eval-DesignFlow-AplmmxDanglingIncDiagQA-001**（k=18）：`return True` → `{'pass': all(v[0] for v in results.values()), 'conds': results}`；4 处 `return results` → `{'pass': False, 'conds': results}`。修复后 selftest：5 neg(always_ok/hardcode_a/print_only/wrong_diag/empty)全 FAIL(9/18,9/18,9/18,4/18,2/18) + §4.9 三假全 FAIL；REF 18/18 PASS。`SKIP_RUN=1 eval/run_one.sh` 框架接受(workdir clean no-leak)。
2. **EDA-Eval-DesignFlow-WrTimeSameDiagQA-001**（k=15）：`return True` → `{'pass': all_pass, ...}`；2 处 `return False, {...}`(tuple) → `{'pass': False, ...}`(dict)；`__main__` `passed,details=check()` → `res=check(); passed=res.get('pass')`。修复后 selftest：3 neg(naive_hardcode_a/stub_partial/print_only)全 FAIL(correct)；REF passed=True failed=[]。`SKIP_RUN=1` 框架接受。

### 待修 GAP 队列（34 条，见 `designflow/anti_hardcode_gap_queue_D.tsv`）
- **GAP-FAKEPASS（7 条，最高优先）**：LvsMrcBrknetDiag / NetlistPortClean / ScriptParamExplainQA / SenseAmpBuild / SimAccelCellReco / SimFailTimeoutDiagQA / XfightingDiag — 假提交明确 PASS，check 无牙。
- **GAP?-BOOL（22 条）**：DeckParamSweepQA / DecqaRwaBusCount / FMFreqVsT / FsdbGrpCornerNav / InvSchemBuild / LatchFFDiagnoseQA / NlchkNetlistAudit / OtaSimReport / PvtPwrWinAvg / PwrSpVSrcBitExpand / RcNetVizRcalc / SaTransistorExtract / ScriptCompareMergeReviewQA / SpTestbenchParamFix / SpfCapResAnomaly / SpfResPathTrace / SpiceMeasGen / SpiceMeasInject / VAMSGen / VddSensTDCRootCause / WaveCmpReuseMode / WaveCmpWarnPort / WtmWriteDataReviewQA / WvVecCmpXTolAudit — selftest `AttributeError: 'bool' object ...`，疑同 Aplmmx 模式（check 末尾 `return True`），待逐条复验。
- **GAP?-NECRC（2 条）**：LdoCircuitReport / VdleqCellHierExtract — `NEG_RC=1`，待逐条复验（HierNetTrace 已证为 selftest 误报→PASS）。

后续轮次按此队列逐批修复（D 自己的 case 直接修；A/B/C 线另行处理）。修复优先级：GAP-FAKEPASS > GAP?-BOOL > REF-BROKEN > REVIEW-INFRA。

## r1735 续修 2 条 GAP-FAKEPASS · 2026-11-29

### 根因复核(34 条队列全扫)
逐条 grep 队列 case 的 check.py:全部 check() 末尾 `return True`(条件算入 conditions/results dict 但未 enforce)。按 enforce 风格分两类:
- cond_dict>0(4 条):条件明确存 dict,`return True` 忽略 ⇒ 真 hole(NetlistPortClean k=14 / ScriptParamExplainQA k=15 / SenseAmpBuild k=12 / SimFailTimeoutDiagQA k=15)。
- cond_dict=0(3 条):用 raise/早 return tuple 风格,需读 body(LvsMrcBrknetDiag / SimAccelCellReco / XfightingDiag)。

**关键发现**:NetlistPortClean/SenseAmpBuild 的 selftest 用 `try: check(); PASS except: FAIL` 判 PASS(无 raise=PASS) ⇒ 若 check 返 dict(无 raise)selftest 仍判 LEAK ⇒ 正确修法=激活已有 `_summarize(conditions)`(raises on fail),非返 dict。这与 r1734 Aplmmx/WrTimeSame(其 selftest 用 truthy/dict)不同 —— 必须按各 case selftest 约定选修法。

### 本轮修复(2 条,最清晰低风险)
| case | k | 修法 | selftest 5neg | first-fail distinct | REF | SKIP_RUN=1 |
|---|---|---|---|---|---|---|
| NetlistPortClean-001 | 14 | `return True`→`_summarize(conditions); return True` | 全 FAIL NEG_RC=0 | {a,j,d,i,f} | PASS 14/14 | 框架接受 |
| SenseAmpBuild-001 | 12 | 同上 | 全 FAIL NEG_RC=0 | {a,j,d,f,e} | PASS 12/12 | 框架接受 |

修法只激活已写 enforcement 函数(_summarize 已存在但未调用),不改断言逻辑/条数/严格度。JSON test 字段 3-way sha sync。live_eval_changes.tsv 登记 2 行(jl 不变 [L0,L1],repo_commit=ce4ec021c)。

### 累计进度
GAP-FAKEPASS 修复 4/9(r1734 修 2 + r1735 修 2),剩 5 条待修:
- cond_dict=0 三条(LvsMrcBrknetDiag/SimAccelCellReco/XfightingDiag):读 body 定 enforce 点。
- cond_dict>0 二条(ScriptParamExplainQA/SimFailTimeoutDiagQA):有早 return tuple + __main__ unpack,同 r1734 WrTimeSame 改 dict + __main__。

27 GAP?(SUSPECT-BOOL)疑同根(selftest unpack bool 崩),待修 check 返回形状后多数转 PASS 或显 hole。

## r1528 B shard 全量 WrTimeSame 普查（2026-11-30）· 0 HOLE

### 背景与动机
r1741–r1747 D shard 连续修 12 条 `WrTimeSame` / `GAP-SUSPECT-BOOL` 真洞（check 末尾 `return True` 忽略 append-without-raise 的累积条件 → 任何到达末尾的假提交 = PASS = §4.9 红线违规）。`anti_hardcode_audit_all.tsv` 显示 D 已审 513 条，A/B/C 各仅 1 条。**B shard 647 case 从未做过该模式普查** = §4.9 红线盲区。本轮填补。

### 方法（两段式：静态初筛 + 真值复核）
1. **AST 初筛**（`_scan_B_wrts.py`）：对 `cases/B/*.json` 的内联 `test` 字段解析 AST，找 `check()` 末语句为裸 `return True` 且函数体含条件累积器（`.append(` / `Name[..]=..` / `_cond|_add|_fail|...` helper 调用）且函数体内 `raise` 计数=0 的 case。
   - 结果：**109 条 SUSPECT**（647 中）。注：该启发式会误报，因为 `fail()` 等 raising helper 定义在 `check()` 外、AST 不计入 check 体 raise 数。
2. **真值复核 §4.9(a) 空壳探针**（`_probe_B_empty.py`）：对 109 条逐条 `exec` check.py 后用空 `submit.zip`（仅含 placeholder.txt）调用 `check(zp,tmp)`：
   - 返回 `True` / `{'pass':True}` ⇒ **REAL HOLE**
   - 抛 `AssertionError` / 返回 False / dict pass=False ⇒ **CORRECT**（raise-on-fail）
3. **14 条 EXC 复核**：空壳探针因 hidden B 未暂存抛 `FileNotFoundError`（= FAIL，非洞），改跑各自 `reference/<cid>/negative_selftest.py`（正确暂存 hidden B + 构造假提交）作终判。

### 汇总
| 判定 | 数量 | 含义 |
|---|--:|---|
| SUSPECT (AST 初筛) | 109 | 裸 return True + 累积器 + check 体内 raise=0 |
| REAL HOLE (空壳探针) | **0** | 无任何假提交能 PASS |
| OK-RAISES / OK-FailFalse | 95 | 空壳 → check 抛 AssertionError（raise-on-fail），return True 仅在全过路径 |
| EXC → selftest rc=0 | 14 | 空壳抛 FileNotFoundError(=FAIL)；selftest rc=0（REF PASS + 全 neg FAIL）确认正确 |
| **总 HOLE** | **0** | B shard 无 WrTimeSame 洞 |

### 关键结构性结论
**B shard check.py 一致使用 raise-on-fail 模式**：`fail(msg)` 定义为 `raise AssertionError(msg)`，每个失败条件直接 `fail(...)` 抛出，末尾 `return True` 仅在所有条件通过时到达 = 严格契约下正确 PASS。这与 D shard 的 `_cond/_add` append-without-raise 家族根本不同——后者才是 WrTimeSame 真洞温床。**B 的 `return True` 不是洞，是合规的 raise-on-fail 收尾。**

### 产出
- `designflow/anti_hardcode_audit_B.tsv`（109 行，全 PASS，含 k_check / probe 信号 / selftest rc / note）
- 0 check.py 修改（无洞可修），0 JSON test 字段同步
- `.75` eda_flow MCP 未触发（纯静态 AST + 本地 exec 复核）

### 后续
- B shard WrTimeSame 普查闭合。剩余 A(1)/C(1) 仍未做全量普查，按职责边界由各 shard agent 接续（本轮只读不改他人 shard）。
- B 仍可继续扩样其它 §4.9 变体（如 dead-code 模式 r1747 TrimMuxInvDiff、NECRC selftest-infra 模式），但本轮空壳探针已覆盖最主流 FAKEPASS 路径，0 洞 ⇒ B §4.9 红线当前健康。
