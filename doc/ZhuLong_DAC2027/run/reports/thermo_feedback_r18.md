# thermo_feedback_r18.md — 体温计 r18 收口反馈（designflow 用）

> 生成：2026-12-02 05:13 wake#2254
> r18 @12-01 19:40 起跑 → 12-02 ~05:06 收口
> start_commit 7818094dde2 · roster_sha 11a4e1d1 · model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 90 |
| FAIL | 390 |
| ERROR | 17 |
| ABSENT | 3 |
| decided | 480 |
| **Pass@1** | **18.75%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态** | **MIXED** |

**MIXED 依据**（Lite-only 口径，中段 wake#2247 已锁，judgment 单调不再复算）：
- 本轮期间 designflow shard C commit `a912edc0f`（batch check_static wrapper for 120 eval-broken C cases）+ `b0777d7eb` 触及 Lite-500。
- 证据二：check.py 实质变化 = 4（ERCFilter-001 / LayoutAnalyzeReport-001 / PGLayout-001 / StarrcReleaseNoteGen-001，均 shard C Lite-500，总 sha256 049f4d581b→3328d98396 不同）。
- 证据一：live_eval_changes 48h 内 0 Lite-500 行（designflow 未登记，过程缺口，但判据以 git log 为准）。
- ⇒ MIXED，不入 3-run CLEAN。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|
| A | 21 | 74 | 7 | 95 | 22.11% |
| B | 24 | 93 | 6 | 117 | 20.51% |
| C | 29 | 105 | 3 | 134 | 21.64% |
| D | 16 | 87 | 0 | 103 | 15.53% |
| auto | 0 | 31 | 1 | 31 | 0.00% |

> 注：`auto` shard 为 build_lite.py 自动归类的 case（无 owner_shard 或 owner 缺失），全 FAIL，建议 designflow 核查这 31 条的归属。

## 3. ERROR case 清单（17 条，建议 designflow 排查判分/环境）

```
EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2
EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2
EDA-Eval-DesignFlow-LvsRepDiagnoseProduce-001
EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001
EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001
EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2
EDA-Eval-DesignFlow-DevFourTermMeasGen-001
EDA-Eval-DesignFlow-ABMatchPlacementCheck-001
EDA-Eval-DesignFlow-SimProgressCheck-001
EDA-Eval-DesignFlow-HspiceSweepWatchRender-001
EDA-Eval-DesignFlow-SvPackedFlatten-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
EDA-Eval-DesignFlow-DrcSyntaxTest-001
EDA-Eval-DesignFlow-Tr0FoldedAsciiParse-001
EDA-Eval-DesignFlow-NetlistFailCellPrune-001
EDA-Eval-DesignFlow-LibCellList-001
EDA-Eval-DesignFlow-PortClsFix-001
```

## 4. ⚠️ r19 起跑受阻（infra · 已 standby 等用户裁定）

r19 起跑前置 `build_lite.py`（2026-12-01 用户令）失败：
```
AttributeError: 'dict' object has no attribute 'encode'
  at build_lite.py load_all_cases() line 74
```
**根因**：`cases/D/EDA-Eval-DesignFlow-OcCtrlOptLogicProduce-001.json` 的 `test` 字段是 dict（含 mode/entry_point/check/negative_selftest/negative_dir）而非 str。全仓仅此 1 条 bad case。

**处置**：build_lite.py 是 designflow 脚本（🚫 本线不改）。按 2026-12-01 用户令「build_lite.py 失败 ⇒ 不起跑，记 infra + standby 等用户裁定」执行，r19 不起跑。需 designflow shard D 修复 OcCtrlOptLogicProduce-001.json 的 test 字段形状（或 build_lite.py 兼容 dict test）后本线方可续跑。

## 5. 3-run CLEAN 状态

| 轮 | repo_commit | Pass@1 | 状态 |
|:--|:--|--:|:--|
| r3 | 924a14db | 16.29% | CLEAN |
| r4 | 8ca2f941 | 14.78% | CLEAN |
| r17 | cdd8b41b | 19.10% | CLEAN |
| **3-run mean±std** | — | **16.72±2.19%** | **跨 repo_commit · 非 paper-eligible** |

论文需「同一 repo_commit 下 3 个 CLEAN 轮」，尚未达成。r19 起跑受阻，待 designflow 修复后继续循环。
