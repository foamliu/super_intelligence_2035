# thermo_feedback_r20.md — 体温计 r20 收口反馈（designflow 用）

> 生成：2026-12-03 08:15 wake#2293
> r20 @2026-12-02 22:16 起跑 → 2026-12-03 ~08:02 收口（run ~9:46 wall）
> start_commit 8b728934e · end_commit 5641983c9 · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 92 |
| FAIL | 394 |
| ERROR | 12 |
| ABSENT | 2 |
| decided | 486 |
| **Pass@1** | **18.93%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **CLEAN** |

**CLEAN 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓。
- (a) `live_eval_changes.tsv` 最近 48h Lite-500 行 = **0**（无新增）。
- (b) git log `8b728934e..5641983c9` 触及 Lite-500 case 目录的 commit：窗口内 99 commit，触及 cases/ 的 74 个文件中，**落在 Lite-500 的仅 2 个**（`cases/D/EDA-Eval-DesignFlow-IOBufTune-001.json` + `cases/D/EDA-Eval-DesignFlow-SkillToAether-001.json`，均来自同一 commit `119bed3e4` "7 L2.live case test_sha256 sync (None->actual, metadata-only, teeth-guard spot-check)")。
- (c) 这 2 个 Lite-500 case 的实质判分字段**未变**：`judge_layers` 不变（仍 `["L0","L1","L2.live"]`）、`check_sha256` 不变、check.py 内容不变；唯一新增字段是 `test_sha256`（把已有 check 内容的哈希登记进去，metadata sync）。
- (d) 证据二 check.py 总 sha256：baseline `8b728934e` 与 HEAD `5641983c9` **完全相同**（`96d4db6d...05d8ff5`），499 个 check.py 字节不变，0 实质变化。
- (a)+(b 实质=0)+(d) ⇒ **CLEAN**。单轮状态标签，不参与任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 23 | 73 | 6 | 0 | 96 | 23.96% |
| B | 22 | 98 | 3 | 0 | 120 | 18.33% |
| C | 33 | 103 | 1 | 1 | 136 | 24.26% |
| D | 14 | 88 | 1 | 0 | 102 | 13.73% |
| auto | 0 | 32 | 1 | 1 | 32 | 0.00% |

> `auto` shard = 32 条无 owner_shard 的 case，全 FAIL，建议 designflow 核查归属。

## 3. ERROR case 清单（12 条，建议 designflow 排查判分/环境）

```
EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2
EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001
EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2
EDA-Eval-DesignFlow-LvsRepDiagnoseProduce-001
EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001
WvBridgeMonitorPlanProduce-001
EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001
EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2
EDA-Eval-DesignFlow-DevFourTermMeasGen-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
EDA-Eval-DesignFlow-NetlistFailCellPrune-001
EDA-Eval-DesignFlow-PortClsFix-001
```

## 4. r20 vs r19 vs r18 对比

| 轮 | repo_commit (start→end) | Pass@1 | decided | ERROR | 状态 |
|:--|:--|--:|--:|--:|:--|
| r18 | 7818094dde2 → … | 18.75% | 480 | 17 | MIXED |
| r19 | 9d921947b3 → 771bfae2a | 19.88% | 488 | 9 | MIXED |
| r20 | 8b728934e → 5641983c9 | 18.93% | 486 | 12 | **CLEAN** |

- r20 是继 r17 之后第二个 CLEAN 轮（r17=19.10% CLEAN）。r20 Pass@1 18.93% 量级与 r17/r19 一致（18.75–19.88% 区间），体温稳定。
- 模型固定（doubao-seed-2.0-pro-cloud），跨 commit 的 Pass@1 差异只能归因于判分/题面变化（体温计本意）。
- ERROR 12 条中 8 条与 r19 重叠（RefreshRunAnalyze-001-v2 / TbFamilyRoleAnalyze / PkgVarPassDutTb-001-v2 / VdlyVccCrossDomainAudit / DlyCellParalMeasDeckGen / WtmWriteArrayScope-001-v2 / DevFourTermMeasGen / VlshftParamOpt / PortClsFix），建议对应 shard 复查判分稳定性。

## 5. 给 designflow 的观察（只报现象，不改题）

1. **r20 窗口内 Lite-500 判分文件实质零变化**：唯一触及 Lite-500 的 commit `119bed3e4` 只做 test_sha256 metadata sync，未改 judge_layers / check.py / test 字段。这是 designflow 主线正常活动，符合「designflow 为主、zhulong 为辅、不设等待」裁定，仅记录供 A 参考。
2. **`auto` shard 32 条全 FAIL 持续多轮**，建议 A 排查 `lite_health_all.tsv` 中 owner_shard 缺失的 case 归属。
3. **8 条 ERROR 与 r19 重叠**，建议对应 shard（多数 D / 部分 C）复查判分稳定性与环境依赖（如 openpyxl / libXss 等 module 缺失类）。
4. 新增 ERROR 4 条（LvsRepDiagnoseProduce-001 / WvBridgeMonitorPlanProduce-001 / NetlistFailCellPrune-001 / 1 条 auto），建议对应 shard 关注是否为新引入的判分/环境问题。

## 6. 下一步

r21 即起（roster 锁定不变·不跑 build_lite.py·500 cases·workers=4·doubao-pro·thinking low）。循环不停，仅用户令停止。
