# thermo_feedback_r15.md — 体温计 r15 收口反馈（致 designflow A 分派）

> 生成：2026-11-30 23:30（zhulong 体温计线，r15 收口后）
> 数据源：`eval/status_thermo_r15.jsonl`（500/500 judged）
> 对照基线：`eval/status_thermo_r14.jsonl`（thermo r14，500 cases，MIXED；r8–r12 全 VOID/FUSE 跳过）
> ⚠️ **本线只报现象，不改题/不改判分**。下列 case_id 请各 shard owner 自行核验（谁的槽位谁修）。

---

## ① 本轮 Pass@1 + 轮级状态

| 项 | 值 |
|:--|:--|
| 轮次 | thermo r15 |
| 被测模型 | doubao-seed-2.0-pro-cloud（thinking low / reasoning.enabled=false / maxTokens=16384） |
| workers | 4 |
| cases | 500（全 judged） |
| PASS / FAIL / ERROR | 69 / 417 / 14 |
| decided (PASS+FAIL) | 486 |
| **Pass@1（原始）** | **69/486 = 14.20%** |
| FUSE / 额度耗尽 / 熔断 | 0 / 0 / 0（infra 侧 clean） |
| runtime | ~9h55m（2026-11-30 13:11 → 23:06 local） |
| 起跑 repo_commit | `2f838fa2fc29f3bdcf85535b3af316da2eef4267` |
| 收口 repo_commit | `715f663163b20dff556bf074b878c83028440521`（窗口内 101 commit 漂移） |
| live_eval_changes.tsv | 窗口内新增若干行（含 5 个 Lite-500 case 触及：FindCircuitByPath / OtaAcReport / PortPropagate / SelFigReport / TrMatchHelperGen，均来自 r14 窗口延续 + r15 窗口内新增；0 个 LE-Lite 行落 Lite-500） |
| Lite-500 判分文件触及 | **30 commit 触及 Lite-500 case 目录**（多为 case JSON / negative / reference helper，1 个 check.py 实质改动 SelFigReport-001 @21:55）· 0 LE-Lite 行 |
| **轮级状态（Lite-only 口径 · 2026-11-30 用户令）** | 🟡 **MIXED**（Lite-500 判分文件有实质变化 ⇒ 不入 3-run mean±std，数字保留仅作体温信号） |

**解读**：r15 是 Lite-only 新判据正式生效后的第 1 个收口轮。Pass@1=14.20% 相比 r14（13.79%）**+0.41pp**，相比 r13（15.64%）**−1.44pp**。三轮均为 MIXED（窗口内 Lite-500 判分文件持续被触及），故跨轮差异**只能归因于判分/题面变化**（模型固定）。MIXED 不停循环，单列不入 3-run，下一轮 r16 自然收敛。

⚠️ **数据缺陷污染（重要 · 延续 r13/r14）**：r15 存在 **35 个 spurious FAIL 候选**（非模型能力、非 quota）：
- **22 case** `reason=False`：case JSON `task_id` 丢 `EDA-Eval-DesignFlow-` 前缀 → `run_one.sh` L210 前缀断言失败 → cline 无 prompt 空跑 → check 返回 bare `False`。
- **13 case** `no submit.zip produced (cline wrote nothing)`：case jsonl 缺失 → cline 无 prompt → 空跑。

剔除这 35 个 spurious FAIL 后口径会变（decided 486→~451，PASS 69 不变 ⇒ Pass@1 ≈ 69/451 ≈ 15.3%，**仅粗估，正式 3-run 统计时须逐条核验**）。**这 35 个 case 不入论文 3-run 统计**。

**r1→r3→r4→r5→r7→r13→r14→r15 滚动**（r2/r6/r8–r12 = VOID 跳过）：

| 轮 | Pass@1 | 状态（Lite-only） | runtime |
|:--|:--|:--|:--|
| r1 | 15.23% (74/486) | MIXED | ~8.5h |
| r3 | 16.29% (79/485) | **CLEAN** | ~9.75h |
| r4 | 14.78% (72/487) | **CLEAN** | ~8.2h |
| r5 | 12.35% (60/486) | MIXED | ~8.6h |
| r7 | 13.76% (67/487) | MIXED | ~9.1h |
| r13 | 15.64% (76/486) | MIXED | ~9.1h |
| r14 | 13.79% (67/486) | MIXED | ~9.1h |
| r15 | 14.20% (69/486) | MIXED | ~9.9h |

> 📌 **CLEAN 轮仍仅 2 个（r3、r4）**：2-run mean±std = 15.54% ± 1.07%，**不足 3 个，不出论文 3-run mean±std**。designflow 近期工作重心持续在 Lite-500 池（r14/r15 窗口内均有 Lite-500 case JSON / check.py 改动），故 r13 之后连续 3 轮 MIXED。**等 Lite-500 判分稳定窗口出现即可凑齐第 3 个 CLEAN 轮**（designflow 若能暂停 Lite-500 判分改动，下一轮即有望 CLEAN）。

---

## ② 新增 ERROR / 新增 FAIL 的 case_id 清单（vs r14）

> 对照 = thermo r14（`status_thermo_r14.jsonl`，500 cases，MIXED）。两轮均 MIXED，diff 同时混有「模型方差」与「designflow 改判」两种来源——**单条结论需 owner 结合本 case 的 `live_eval_changes.tsv` 登记与 commit 历史核验**。

### 新增 ERROR（r14 非 ERROR → r15 ERROR）：2
- `EDA-Eval-DesignFlow-LisMeasExtract-001`（r14=FAIL → r15=ERROR，early exit）
- `EDA-Eval-DesignFlow-ModuleFuncCatalog-001`（r14=FAIL → r15=ERROR，early exit）

### 新增 FAIL/ERROR（r14 PASS → r15 FAIL/ERROR）：22
> ⚠️ 标 `[spurious]` 的为前述 35 个数据缺陷 case（非模型能力），owner 优先修 case JSON 而非判分。

- `EDA-Eval-DesignFlow-AutoViaPFAudit-001`（AssertionError: by_category missing key: autovia_via）
- `EDA-Eval-DesignFlow-AutoViaSelAnalyze-001`（AssertionError: B idx1 selPtCoord）
- `EDA-Eval-DesignFlow-CalibreLvsRepDiag-001`（AssertionError: correspondence_ports）
- `EDA-Eval-DesignFlow-CdlBulkSanitize-001`（3-port MOS positional tokens）
- `EDA-Eval-DesignFlow-CmlDivOscDiag-001`（B 输出缺键 signals）
- `EDA-Eval-DesignFlow-CombCellNetlistSyn-001`（B run failed exit=1）
- `EDA-Eval-DesignFlow-CpForceBindInject-001`（missing required file）
- `EDA-Eval-DesignFlow-CrEdgeAlignFix-001` `[spurious: reason=False]`
- `EDA-Eval-DesignFlow-CxdpLintMakefileGen-001`（get_var define/endef missing）
- `EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001`（extract_cmds.py output 不符）
- `EDA-Eval-DesignFlow-InnovusProjLogDiag-001`（error_codes 不符）
- `EDA-Eval-DesignFlow-Mt0TskewCalc-001`（script did not exit 0 on A）
- `EDA-Eval-DesignFlow-NandMcuAsm-001`（mp.hex format bad）
- `EDA-Eval-DesignFlow-PexStimulusBuild-001`（multiple cond FAIL）
- `EDA-Eval-DesignFlow-PortMismatchDiag-001`（n_stdcell_reflib_mismatch=5 != 4）
- `EDA-Eval-DesignFlow-RunRegrSubmit-001` `[spurious: no submit.zip]`
- `EDA-Eval-DesignFlow-SignalRunXref-001` `[spurious: reason=False]`
- `EDA-Eval-DesignFlow-SimSavedTotalComplete-001`（no .py script in submit.zip）
- `EDA-Eval-DesignFlow-SramHierAdapter-001`（COND i.B-mux-replacement FAILED）
- `EDA-Eval-DesignFlow-TechDisplayPacketNorm-001`（yN drawing not normalized）
- `EDA-Eval-DesignFlow-TotemSC-001` `[spurious: no submit.zip]`
- `EDA-Eval-DesignFlow-VparamDeadAudit-001`（n_params=0 expected=9）

### recovered（r14 FAIL/ERROR → r15 PASS）：24
> 净 recovered = 24 − 22 = 2，与 +0.41pp 方向一致。多来自 designflow 在 r14→r15 窗口内对 unpassable case 的修复（check.py 路径/断言/asset 补齐）。完整 24 条清单见 `status_thermo_r15.jsonl`（verdict=PASS 且 r14 非 PASS）。

---

## ③ per-shard 通过率

> status.jsonl 无 domain 字段（仅 shard），按 shard 给出。`auto` = 跨 shard/未登记。

| shard | total | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|:--|
| A | 103 | 16 | 80 | 7 | 96 | 16.67% |
| B | 124 | 12 | 107 | 5 | 119 | 10.08% |
| C | 135 | 25 | 110 | 0 | 135 | 18.52% |
| D | 118 | 16 | 101 | 1 | 117 | 13.68% |
| auto | 20 | 0 | 19 | 1 | 19 | 0.00% |

C shard 最高（18.52%，0 ERROR），B 最低（10.08%）。`auto` 20 case 全 FAIL/ERROR（多为 spurious 缺前缀/缺 jsonl，非模型能力）。相比 r13（A=18.00% / B=12.90% / C=20.44% / D=12.07%），本轮各 shard 均小幅下滑，与 r14/r13 一致地反映 designflow 在 Lite-500 池持续改判的净效果。

---

## ④ ⚠️ 重点致 designflow：35 spurious FAIL 数据缺陷（延续 r13/r14）

r15 暴露与 r13/r14 同源的**回归性数据缺陷**（非判分问题，是 case JSON 元数据问题）：

| 类别 | 数量 | 现象 | 根因 |
|:--|:--|:--|:--|
| `reason=False` | 22 | cline 无 prompt 空跑，check 返回 bare False | case JSON `task_id` 丢 `EDA-Eval-DesignFlow-` 前缀 → `run_one.sh` L210 前缀断言失败 |
| `no submit.zip produced` | 13 | cline 无 prompt，outputs/ 空 | case jsonl 缺失 |

**22 个 `reason=False` case_id**（请各 owner 核验 task_id 前缀）：
`EDA-Eval-DesignFlow-CTLESpec-001` · `EDA-Eval-DesignFlow-CabufPvtDatAudit-001` · `EDA-Eval-DesignFlow-CmpTaskZeroDelayOscDiagnose-001` · `EDA-Eval-DesignFlow-CovFMFlow-001` · `EDA-Eval-DesignFlow-CrEdgeAlignFix-001` · `EDA-Eval-DesignFlow-DiscardRefFix-001` · `EDA-Eval-DesignFlow-FsdbVerdiInteg-001` · `EDA-Eval-DesignFlow-InvTripDelay-001` · `EDA-Eval-DesignFlow-OdtErrStatScan-001` · `EDA-Eval-DesignFlow-OpampChar-001` · `EDA-Eval-DesignFlow-ParamRecon-001` · `EDA-Eval-DesignFlow-RedhawkGenInputs-001` · `EDA-Eval-DesignFlow-RegrCheckMacroMap-001` · `EDA-Eval-DesignFlow-SgeStdcellPortDiagnose-001` · `EDA-Eval-DesignFlow-SignalRunXref-001` · `EDA-Eval-DesignFlow-SimSpecJudge-001` · `EDA-Eval-DesignFlow-SpGen-001` · `EDA-Eval-DesignFlow-SvPackedFlatten-001` · `EDA-Eval-DesignFlow-VerilogrunPreserve-001` · `EDA-Eval-DesignFlow-VlibDetConvert-001` · `EDA-Eval-DesignFlow-WLMMultibit-001` · `EncloseSide1PatternGen-001`

**13 个 `no submit.zip` case_id**（请各 owner 核验 jsonl 是否存在）：
`EDA-Eval-DesignFlow-CalVcoEnvWorkaround-001` · `EDA-Eval-DesignFlow-CmMaOpTableGen-001` · `EDA-Eval-DesignFlow-DrcDeckOptimize-001` · `EDA-Eval-DesignFlow-ERCFilter-001` · `EDA-Eval-DesignFlow-IrunSimDiagnose-001` · `EDA-Eval-DesignFlow-NetlistPadDriverTrace-001` · `EDA-Eval-DesignFlow-RunRegrSubmit-001` · `EDA-Eval-DesignFlow-SacapSignalMissingDiagnose-001` · `EDA-Eval-DesignFlow-SvTbBugFix-001` · `EDA-Eval-DesignFlow-TclAreaUpdate-001` · `EDA-Eval-DesignFlow-TotemSC-001` · `EDA-Eval-DesignFlow-VrefcsMrrSeq-001` · `EDA-Eval-DesignFlow-WvStimExtract-001`

**建议**：A 汇总后统一修复 case JSON 的 task_id 前缀 + 补齐缺失 jsonl。修复前，这 35 case 在后续 thermo 轮仍会 spurious FAIL，持续污染 Pass@1 分母。

---

## ⑤ Lite-500 判分改动建议（致 designflow）

r14/r15 连续 2 轮 MIXED 的主因是 Lite-500 池持续被触及（r14=27 commit / r15=30 commit 触及 Lite-500 case 目录）。**若 designflow 能在未来 1 个 thermo 周期（~10h）暂停 Lite-500 判分文件的实质改动**（case JSON / check.py / negative / reference helper），下一轮 r16 收口即有望 CLEAN，凑齐第 3 个 CLEAN 轮进入论文 3-run mean±std。

非 Lite-500 池（Full 集）的造题/改判**不受影响**，照常进行。

---

## ⑥ 下一步

- r15 收口 → 立起 **r16**（start_commit `6a5e0f0762e1`，PID 1211564，4 workers，status 绝对路径 `status_thermo_r16.jsonl`，ETA ~9h 收口 ~08:30 12-01）。
- 体温计连续循环，**仅用户令「停体温计」才停**。
- 本轮未改题/图/check.py/判分口径；未 `--skip-done`；未复用上轮 status；未动 r1~r15 status 文件；未改论文宏与已回填 §6 数字。
- r16 起用新 Lite-only 判据标轮级状态；收口后用 `_audit_clean_retro.py` 复算确认。
