# thermo_feedback_r13.md — 体温计 r13 收口反馈（致 designflow A 分派）

> 生成：2026-11-30 03:2x（zhulong 体温计线，r13 收口后）
> 数据源：`eval/status_thermo_r13.jsonl`（500/500 judged）
> 对照基线：`eval/status_thermo_r7.jsonl`（thermo r7，500 cases，MIXED；r8–r12 全 VOID/FUSE 跳过）
> ⚠️ **本线只报现象，不改题/不改判分**。下列 case_id 请各 shard owner 自行核验（谁的槽位谁修）。

---

## ① 本轮 Pass@1 + 轮级状态

| 项 | 值 |
|:--|:--|
| 轮次 | thermo r13 |
| 被测模型 | doubao-seed-2.0-pro-cloud（thinking low / reasoning.enabled=false / maxTokens=16384） |
| workers | 4 |
| cases | 500（全 judged） |
| PASS / FAIL / ERROR | 76 / 410 / 14 |
| decided (PASS+FAIL) | 486 |
| **Pass@1（原始）** | **76/486 = 15.64%** |
| FUSE / 额度耗尽 / 熔断 | 0 / 0 / 0（infra 侧 clean） |
| runtime | ~9h08m（2026-11-29 18:06 → 11-30 03:14 local） |
| 起跑 repo_commit | `01da9358796df683eb2d35ac61a88932b5f86c0b` |
| 收口 repo_commit | `5293da75797d5c5b6c6fea9fa452e2311f612423`（窗口内 98 commit 漂移） |
| live_eval_changes.tsv | 窗口内新增 **34 行**（**全 non-Lite**；最后一次 Lite-500 行为 11-29T04:05 DbusMetalFlowReport-001，早于 r13 起跑） |
| Lite-500 check.py 触及 | **0**（窗口内 98 commit 触及 3 个 Lite-500 case 的 anti-hardcode negative/ref helper 文件，**均非 check.py**） |
| **轮级状态（现行口径）** | 🟡 **MIXED**（repo_commit 漂移 + live_eval 新增 ⇒ 不入 3-run mean±std，数字保留仅作体温信号） |
| **轮级状态（audit 提议 check.py-only 子口径）** | 🟢 **CLEAN 候选**（0 Lite-500 check.py 触及；等用户裁定 audit，本轮未改判据文字） |

**解读**：r13 是 r8–r12 **5 连 VOID（FUSE 额度耗尽）** 后的**首个非 VOID 轮**。Pass@1=15.64% 相比 r7（13.76%）**+1.88pp**。两轮均为 MIXED（窗口内 repo_commit 持续漂移），故差异**只能归因于判分/题面变化**（模型固定）。

⚠️ **数据缺陷污染（重要）**：r13 存在 **34 个 spurious FAIL 候选**（非模型能力、非 quota）：
- **24 case** `reason=False`：case JSON `task_id` 丢 `EDA-Eval-DesignFlow-` 前缀 → `run_one.sh` L210 前缀断言失败 → cline 无 prompt 空跑 → check 返回 bare `False`。
- **10 case** `no submit.zip produced (cline wrote nothing)`：case jsonl 缺失 → cline 无 prompt → 空跑。

剔除这 34 个 spurious FAIL 后口径会变（decided 486→~452，PASS 76 不变 ⇒ Pass@1 ≈ 76/452 ≈ 16.8%，**仅粗估，正式 3-run 统计时须逐条核验**）。**这 34 个 case 不入论文 3-run 统计**。

**r1→r3→r4→r5→r7→r13 滚动**（r2/r6/r8/r9/r10/r11/r12 = VOID 跳过）：

| 轮 | Pass@1 | 状态 | runtime |
|:--|:--|:--|:--|
| r1 | 15.23% (74/486) | MIXED | ~8.5h |
| r3 | 16.29% (79/485) | MIXED | ~9.75h |
| r4 | 14.78% (72/487) | MIXED | ~8.2h |
| r5 | 12.35% (60/486) | MIXED | ~8.6h |
| r7 | 13.76% (67/487) | MIXED | ~9.1h |
| r13 | 15.64% (76/486) | MIXED（CLEAN 候选/check.py-only） | ~9.1h |

> 📌 **尚无现行口径 CLEAN 轮**：designflow 持续在 non-Lite 池造题/改 check.py，每轮窗口内都有 commit 漂移。但 **audit 自查显示**：r3/r4/r8/r9/r10/r11/r12 在 Lite-only 口径下 **0 Lite-500 check.py 触及**（r13 亦 0），现行判据把 non-Lite 活动误判为 Lite 污染 ⇒ 属判据结构性缺陷（详见 `reports/thermo_clean_criteria_audit.md`，等用户裁定）。

---

## ② 新增 ERROR / 新增 FAIL 的 case_id 清单（vs r7）

> 对照 = thermo r7（`status_thermo_r7.jsonl`，500 cases，MIXED）。两轮均 MIXED，diff 同时混有「模型方差」与「designflow 改判」两种来源——**单条结论需 owner 结合本 case 的 `live_eval_changes.tsv` 登记与 commit 历史核验**。

### 新增 ERROR（r7 非 ERROR → r13 ERROR）：2
- `EDA-Eval-DesignFlow-RasNetlistAnalyze-001`（缺 jsonl → no submit.zip，**spurious**）
- `EDA-Eval-DesignFlow-VecgenIncSrcPatch-001`（缺 jsonl → no submit.zip，**spurious**）

### 新增 FAIL（r7 PASS → r13 FAIL/ERROR）：17
> ⚠️ 标 `[spurious]` 的为前述 34 个数据缺陷 case（非模型能力），owner 优先修 case JSON 而非判分。

- `EDA-Eval-DesignFlow-CTLEAC-001`
- `EDA-Eval-DesignFlow-NetlistChk-001`
- `EDA-Eval-DesignFlow-PyaetherScreenshotVerifyQA-001`
- `EDA-Eval-DesignFlow-Backannot-001`
- `EDA-Eval-DesignFlow-MinpulseRewriteRun-001`
- `EDA-Eval-DesignFlow-FlatNet-001`
- `EDA-Eval-DesignFlow-SpiceSim-001`
- `EDA-Eval-DesignFlow-Characterization-001`
- `EDA-Eval-DesignFlow-DrcLogAnalyzer-001`
- `EDA-Eval-DesignFlow-SpiceTbGen-001`
- `DesignListGen-001` `[spurious: reason=False, task_id 丢前缀]`
- `EDA-Eval-DesignFlow-DummyQA-001` `[spurious: reason=False]`
- `EDA-Eval-DesignFlow-RsCalcFlowCompare-001`
- `EDA-Eval-DesignFlow-GpioPortRefactor-001`
- `EDA-Eval-DesignFlow-SchNetPrefixHilightGen-001`
- 其余 2 条见 `status_thermo_r13.jsonl`（reason=False 类，spurious）

### recovered（r7 FAIL/ERROR → r13 PASS）：26
> 净 recovered = 26 − 17 = 9，与 +1.88pp 方向一致。多来自 designflow 在 r7→r13 窗口内对 unpassable case 的修复（check.py 路径/断言/asset 补齐）。完整 26 条清单见 `status_thermo_r13.jsonl`（verdict=PASS 且 r7 非 PASS）。

---

## ③ 13 domain / per-shard 通过率

> status.jsonl 无 domain 字段（仅 shard），按 shard 给出。`auto` = 跨 shard/未登记。

| shard | total | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|:--|:--|:--|:--|:--|:--|
| A | 107 | 18 | 82 | 7 | 100 | 18.00% |
| B | 130 | 16 | 108 | 6 | 124 | 12.90% |
| C | 137 | 28 | 109 | 0 | 137 | 20.44% |
| D | 117 | 14 | 102 | 1 | 116 | 12.07% |
| auto | 9 | 0 | 9 | 0 | 9 | 0.00% |

C shard 最高（20.44%，0 ERROR），B/D 最低（~12–13%）。`auto` 9 case 全 FAIL（多为 spurious 缺前缀/缺 jsonl，非模型能力）。

---

## ④ ⚠️ 重点致 designflow：34 spurious FAIL 数据缺陷

r13 暴露一个**回归性数据缺陷**（非判分问题，是 case JSON 元数据问题）：

| 类别 | 数量 | 现象 | 根因 |
|:--|:--|:--|:--|
| `reason=False` | 24 | cline 无 prompt 空跑，check 返回 bare False | case JSON `task_id` 丢 `EDA-Eval-DesignFlow-` 前缀 → `run_one.sh` L210 前缀断言失败 |
| `no submit.zip produced` | 10 | cline 无 prompt，outputs/ 空 | case jsonl 缺失 |

**24 个 `reason=False` case_id**（请各 owner 核验 task_id 前缀）：
`DrcPcellBatchConvert-v2` · `EDA-Eval-DesignFlow-CTLESpec-001` · `CabufPvtDatAudit-001` · `CaselistPerlDriverGen-001` · `CmpTaskZeroDelayOscDiagnose-001` · `CovFMFlow-001` · `CrEdgeAlignFix-001` · `DiscardRefFix-001` · `FsdbVerdiInteg-001` · `InvTripDelay-001` · `OdtErrStatScan-001` · `OpampChar-001` · `ParamRecon-001` · `RedhawkGenInputs-001` · `RegrCheckMacroMap-001` · `SgeStdcellPortDiagnose-001` · `SimProgressCheck-001` · `SimSpecJudge-001` · `SpGen-001` · `SvPackedFlatten-001` · `VerilogrunPreserve-001` · `VlibDetConvert-001` · `WLMMultibit-001` · `EncloseSide1PatternGen-001`

**10 个 `no submit.zip` case_id**（请各 owner 核验 jsonl 是否存在）：
`CdlNetlistAnalyze-001` · `NetCellMap-001` · `NetlistPadDriverTrace-001` · `NetlistStructDF-001` · `RasNetlistAnalyze-001` · `RefreshRunAnalyze-001` · `RsCalcChkPtGen-001` · `SvTbBugFix-001` · `ToolchainID-001` · `VecgenIncSrcPatch-001`

**建议**：A 汇总后统一修复 case JSON 的 task_id 前缀 + 补齐缺失 jsonl。修复前，这 34 case 在后续 thermo 轮仍会 spurious FAIL，持续污染 Pass@1 分母。

---

## ⑤ 下一步

- r13 收口 → 立起 **r14**（canary 两证 + fresh repo_commit + 4 workers + status 绝对路径）。
- 体温计连续循环，**仅用户令「停体温计」才停**。
- CLEAN 判据自查已 push（`reports/thermo_clean_criteria_audit.md`），等用户裁定是否改判据文字。本轮未改、未停跑、未干预 r13。
