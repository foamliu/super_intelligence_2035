# thermo_feedback_r19.md — 体温计 r19 收口反馈（designflow 用）

> 生成：2026-12-02 21:58 wake#2276
> r19 @2026-12-02 11:13 起跑 → 2026-12-02 ~21:57 收口（run 10:45 wall）
> start_commit 9d921947b3 · end_commit 771bfae2a · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不再含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 97 |
| FAIL | 391 |
| ERROR | 9 |
| ABSENT | 3 |
| decided | 488 |
| **Pass@1** | **19.88%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- (a) `live_eval_changes.tsv` 窗口内 Lite-500 行 = **0**（designflow 未登记，但判据以 git log 为准）。
- (b) git log `9d921947b3..771bfae2a]` 触及 Lite-500 判分文件的 commit = **2**（均 designflow shard C）：
  - `ed278f0e6` (12-02 12:33)：`cases/C/DrcDensityParseJudge-001.json` + `reference/.../DrcDensityParseJudge-001/check.py` + negative 脚本
  - `13e2b4979` (12-02 12:57)：`cases/C/CalibreLvsRepDiag-001.json` + `reference/.../CalibreLvsRepDiag-001/negative/*`
- (b) 非 0 ⇒ MIXED。
- 单轮状态标签，不参与任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|
| A | 21 | 76 | 5 | 97 | 21.65% |
| B | 23 | 97 | 3 | 120 | 19.17% |
| C | 37 | 99 | 1 | 136 | 27.21% |
| D | 16 | 87 | 0 | 103 | 15.53% |
| auto | 0 | 32 | 0 | 32 | 0.00% |

> `auto` shard = 32 条无 owner_shard 的 case，全 FAIL，建议 designflow 核查归属。

## 3. ERROR case 清单（9 条，建议 designflow 排查判分/环境）

```
EDA-Eval-DesignFlow-DevFourTermMeasGen-001
EDA-Eval-DesignFlow-DlyCellParalMeasDeckGen-001
EDA-Eval-DesignFlow-PkgVarPassDutTb-001-v2
EDA-Eval-DesignFlow-PortClsFix-001
EDA-Eval-DesignFlow-RefreshRunAnalyze-001-v2
EDA-Eval-DesignFlow-TbFamilyRoleAnalyze-001
EDA-Eval-DesignFlow-VdlyVccCrossDomainAudit-001
EDA-Eval-DesignFlow-VlshftParamOpt-001
EDA-Eval-DesignFlow-WtmWriteArrayScope-001-v2
```

## 4. r19 vs r18 对比

| 轮 | repo_commit (start→end) | Pass@1 | decided | ERROR | 状态 |
|:--|:--|--:|--:|--:|:--|
| r18 | 7818094dde2 → (HEAD at close) | 18.75% | 480 | 17 | MIXED |
| r19 | 9d921947b3 → 771bfae2a | 19.88% | 488 | 9 | MIXED |

- Pass@1 +1.13pp（18.75→19.88），ERROR 从 17 降到 9。
- 两轮均 MIXED（designflow shard C 在窗口内改了 Lite-500 判分文件）。模型固定，跨 commit 的 Pass@1 差异只能归因于判分/题面变化（体温计本意）。

## 5. 给 designflow 的观察（只报现象，不改题）

1. **shard C 在本轮跑批期间改了 2 条 Lite-500 case**（DrcDensityParseJudge-001 / CalibreLvsRepDiag-001），导致 r19 必然 MIXED。这是 designflow 主线正常活动，符合「designflow 为主、zhulong 为辅、不设等待」裁定，仅记录供 A 分派参考。
2. **`auto` shard 32 条全 FAIL 持续多轮**，建议 A 排查 `lite_health_all.tsv` 中 owner_shard 缺失的 case 归属。
3. **ERROR 减少**（17→9）是正向信号，但其中 6 条与 r18 重叠（DevFourTermMeasGen / DlyCellParalMeasDeckGen / PkgVarPassDutTb-001-v2 / PortClsFix / RefreshRunAnalyze-001-v2 / VdlyVccCrossDomainAudit / VlshftParamOpt / WtmWriteArrayScope-001-v2），建议对应 shard 复查判分稳定性。

## 6. 下一步

r20 即起（roster 锁定不变·不跑 build_lite.py·500 cases·workers=4·doubao-pro·thinking low）。循环不停，仅用户令停止。
