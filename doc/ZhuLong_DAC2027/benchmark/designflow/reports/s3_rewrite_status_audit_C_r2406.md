# §3 Four-Rewrite Status Audit — C shard r2406 (2026-12-09)

**Trigger**: 2026-12-08 用户令「彻底清掉 fixture 规范性历史债」§3 列出四条「直接批资源重写闭环」case：NicapBlockPlanner / NicapCreatePlan / PyLibApiDocGen / CalibreRuleSuffixXform。MEMORY r2394 (2026-12-08) 把这四条全部记为 `DEFERRED redesign`。本轮 fresh session 独立核查发现 **r2394 的 DEFERRED 判定有 2 条 stale**，特此修正。

## 核查方法
逐条读 `cases/C/<cid>-001.json` + `reference/<cid>-001/{check.py,negative_selftest.py,solve.py}`，验证：(a) judge_layers 是否含 L2.live；(b) check.py 是否含 `_check_static_impl`/`check_static`/`check_live`/`check` 兼容包装（非侵入契约）；(c) reference solve 跑 check_static 是否 PASS；(d) negative_selftest 是否全 FAIL-as-expected + ref PASS。

## 逐条结论

### 1. PyLibApiDocGen-001 — ✅ 已完成（r2394 DEFERRED stale）
- judge_layers = `["L1","L2.live"]` ✅
- check.py 含完整非侵入契约：`_check_static_impl`(L396) + `check_static`(L226, try/except 收口三元组) + `check_live`(L257, 真跑 .75 pyAether `aeCreateAppForm` callable 探针 + 候选生成器 exit0 + out.json 每条 example ast.parse + pyAether/ae 引用) + `check`(L247, 兼容包装)。
- reference_submit.zip 内 `pylib_api_doc_gen.py` (9110B) → **check_static = True**（PASS）。
- negative_selftest：5 negatives (empty_shell/only_print/hardcoded_A/no_ast_validation/wrong_template_count) + §4.9(c) core-deleted **全 FAIL-as-expected**，ref PASS，SELFTEST PASS。
- check.py 修改时间 2026-12-07 16:13（早于 r2394 的 12-08 DEFERRED 判定）⇒ r2394 判定时本 case 已是 L2.live 完成态，DEFERRED 记录属 stale。
- **本轮修正**：发现 case JSON `test` 字段与 reference check.py 有 2 字符漂移（JSON docstring 写 `L0+L1 static grader`，ref 写 `L1 static grader`）⇒ 已 sync JSON→ref（`L0+L1`→`L1`，judge_layers 本就 [L1,L2.live] 无 L0，ref 正确）。sync 后 `j['test'] == open(check.py).read()` 逐字节相等。
- **结论**：无需重写。r2394 DEFERRED 记录应作废。

### 2. CalibreRuleSuffixXform-001 — ✅ 已完成（r2394 DEFERRED stale）
- judge_layers = `["L1","L2.live"]` ✅
- check.py 含完整非侵入契约：`_check_static_impl` + `check_static` + `check_live` + `check`。
- negative_selftest：4 negatives (print_only/naive_sed/hardcode_a + live_neg_corrupt_derived) **全 FAIL-as-expected**，ref PASS，`ALL GOOD`。live_neg_corrupt_derived static PASS（live tooth 才抓得到）⇒ check_live 有牙。
- trace_source = jaychen @ hfeg0pfn005 / 1795572780344_xza9c（真实，未脱敏，符合 §1.2）。
- r2394 的「DEFERRED 红线 §1.2 冲突(脱敏 forbidden)」指 forge-fix 请求脱敏某内容与 §1.2 冲突——**本 case 本身保留真实 user/host/session_file 是正确设计**，无需脱敏，case 未 broken。DEFERRED 是 forge-fix 排队状态，非 case 不合格。
- **结论**：case 本体已完成，无需重写。仅 forge-fix 那条排队理由待陈熙元裁定（与 case 重写无关）。

### 3. NicapCreatePlan-001 — ⚠️ 仍需工作，但 -001 是 LIVE-NA by design
- judge_layers = `["L1"]`（无 L2.live，无 check_live，无 _check_static_impl，仍是 monolithic check()）。
- **但 trace_source.real_task_summary 明确写**：「reframe 为纯 stdlib CSV-parse+算术+字符串模板的 planner produce-task (不调 Aether，LIVE-NA)」。prompt 也写「Do NOT call Aether / pyAether / Calibre / any EDA tool. Real cell creation is the separate `--save` flow and is out of scope.」
- ⇒ **-001 的任务意图就是离线 dry-run planner，LIVE-NA 是设计而非缺陷**。把 -001 升 L2.live 会改变任务意图（从 dry-run planner 变 real cell creation），违反「任务形态 = 用户意图」铁律。
- **正确的「重写」= 新建 -002 live case**（real `--save` cell creation flow，调 pyAether 建 schematic/symbol、替换 nc/nr/text、check&save），而非改 -001。这是多轮 BUILD（设计 doc + fixture + check_live + .75 e2e + negatives）。
- r2394「1 probe round 补 P1-P7 + 1-2 BUILD rounds」的排期成立，但对象应是 **NicapCreatePlan-002**（新 case），不是 -001 升级。

### 4. NicapBlockPlanner-001 — ⚠️ 仍需工作，同 NicapCreatePlan 模式
- judge_layers = `["L1"]`（无 L2.live / check_live / _check_static_impl）。
- r2394「design doc NicapBlockCreateLive-002 ready, API 已钉死」⇒ 同样应建 **-002 live case**（NicapBlockCreateLive-002），非改 -001。
- 多轮 BUILD，待排期。

## 修正后 §3 真实剩余工作
| case | r2394 记录 | 实际状态 | 剩余工作 |
|:--|:--|:--|:--|
| PyLibApiDocGen-001 | DEFERRED redesign | ✅ 完成 (L1+L2.live, ref PASS, neg FAIL) | 无（本轮 sync 了 test/ref 漂移） |
| CalibreRuleSuffixXform-001 | DEFERRED 红线 | ✅ 完成 (L1+L2.live, ref PASS, neg FAIL) | 无（forge-fix 排队理由待裁定，与重写无关） |
| NicapCreatePlan-001 | DEFERRED redesign | ⚠️ -001 LIVE-NA by design | 新建 NicapCreatePlan-002 live case（多轮 BUILD） |
| NicapBlockPlanner-001 | DEFERRED redesign | ⚠️ -001 LIVE-NA by design | 新建 NicapBlockCreateLive-002 live case（多轮 BUILD，design doc ready） |

## 给后续轮的明确指向
- §3 「四条重写」实际只剩 **2 条新建 -002 live case**（Nicap×2），且都是多轮 BUILD，不能在单轮 40min 内完成。
- NicapBlockCreateLive-002 design doc 已 ready + API 已钉死 ⇒ 优先级高于 NicapCreatePlan-002（后者还需 1 probe round 补 P1-P7）。
- 建议下一轮 fresh session 启动 NicapBlockCreateLive-002 的 BUILD phase 1（fixture_builder + solve skeleton），跨 2-3 轮完成。
- r2394 MEMORY 的 4 条 DEFERRED 记录应改为：PyLibApiDocGen=DONE-stale-cleared / CalibreRuleSuffixXform=DONE-stale-cleared / NicapCreatePlan=NEW-002-needed / NicapBlockPlanner=NEW-002-needed。

## 本轮产出
- 0 case 落库。
- PyLibApiDocGen-001 case JSON `test` 字段 sync 到 reference check.py（2 字符漂移修正，逐字节相等）。
- 本报告：`designflow/reports/s3_rewrite_status_audit_C_r2406.md`。
- MEMORY §3 状态修正。
- .75 未触（纯静态文件核查 + 本地 selftest）。
- AUDIT 47 轮恒定不重审。
