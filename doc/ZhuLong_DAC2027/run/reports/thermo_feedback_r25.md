# thermo_feedback_r25.md — 体温计 r25 收口反馈（designflow 用）

> 生成：2026-12-05 15:1x wake#2383
> r25 @2026-12-05 04:53 起跑 → 2026-12-05 14:58 收口（run ~10:05 wall）
> start_commit cded450f71 · end_commit 20e48451c · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 107 |
| FAIL | 378 |
| ERROR | 12 |
| ABSENT | 3 |
| decided | 485 |
| **Pass@1** | **22.06%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（VOID 条件不成立；log 中 `grep -ciE 'FUSE|额度耗尽|熔断|quota' = 1`，唯一命中为断言信息里的 `refuse` 子串误报，非真 FUSE）。
- 0 ENOSPC / 0 写盘错误 ✓（`grep -ciE 'ENOSPC|No space left' = 0`；`/home` 100% 1.6G free 但 worker 实际写 `/nasdata`，未阻塞）。
- (a) `live_eval_changes.tsv` r25 窗口（12-05 04:53→12-05 14:58 +08:00）Lite-500 行 = **0**（无新增）。
- (b) git log `cded450f71..20e48451c` 区间：共 **93 commit**，其中触及 Lite-500 case 目录的 commit = **1**（`FsdbVerdiInteg-001` 的 case JSON + reference/.../check.py + 1 个 negative 文件改动）。
- (c) 窗口内被触及的 Lite-500 case 共 **1 个**：
  - `EDA-Eval-DesignFlow-FsdbVerdiInteg-001`（shard A，commit 0d1f0dcb7 @12-05 05:45，"live-neg self-contained (inline ref makefile transform; static a-p pass / live FAIL s+t verified on .75 VCS R-2020.12)"，check.py×1 + case JSON + negative/live_hardcode_timing.py）
- (a=0) + (b=1 触及 Lite-500，含 1 case 的 check.py 改动) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签，不入任何 3-run 凑数。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 23 | 73 | 6 | 0 | 96 | 23.96% |
| B | 32 | 88 | 3 | 0 | 120 | 26.67% |
| C | 36 | 99 | 1 | 2 | 135 | 26.67% |
| D | 16 | 86 | 1 | 0 | 102 | 15.69% |
| auto | 0 | 32 | 1 | 1 | 32 | 0.00% |
| **合计** | **107** | **378** | **12** | **3** | **485** | **22.06%** |

> r25 vs r24 shard 格局：**A 回落**（23.96%，较 r24 27.84% −3.9pp，丢失 4 题）；**B 跃升第一并列**（26.67%，较 r24 20.00% +6.7pp，+8 题，r25 最大改善）；**C 持平**（26.67%，较 r24 27.41% −0.7pp，−1 题）；**D 回落**（15.69%，较 r24 19.61% −3.9pp，−4 题，仍居末位）；auto 桶 0% 持续（harness 未挂载真实工具的占位题）。B 与 C 并列首位（26.67%），D 持续垫底。

## 3. r25 窗口内被触及的 Lite-500 case（1 个，designflow 修题所致）

```
EDA-Eval-DesignFlow-FsdbVerdiInteg-001  (shard A, commit 0d1f0dcb7 @ 12-05 05:45, live-neg self-contained / VCS live FAIL s+t verified, check.py×1 + case JSON + negative/live_hardcode_timing.py)
```

> 备注：该 case 在 r25 实际评测，verdict 为 **FAIL→FAIL**（r24 FAIL / r25 FAIL，未翻转，见 §4）。虽 check.py 有改动（判分口径有变），但本轮 verdict 未翻转 ⇒ 本轮 designflow 改动对 r25 Pass@1 无直接因果。判 MIXED 仅因 check.py 在窗口内被触及（口径要求），不代表结果失真。

## 4. r24 → r25 flips（配对对比，共 500 题）

| 类别 | 数量 | 说明 |
|:--|--:|:--|
| regress（r24 PASS → r25 non-PASS） | 26 | 模型 variance 为主因 |
| improve（r24 non-PASS → r25 PASS） | 25 | 模型 variance 为主因 |
| new ERROR（r24 非 ERROR → r25 ERROR） | 1 | `EDA-Eval-DesignFlow-LvsRepDiagnoseProduce-001` |
| 净变化 | −1 题 | 107 − 108 = −1（Pass@1 22.06% vs r24 22.22%，Δ −0.16pp） |

> regress 26 / improve 25 / new ERROR 1。来回翻转题占主体（51/500 = 10.2%），净变化仅 −1 题（−0.16pp），在模型 variance 正常区间内。无 Lite-500 判分翻转（唯一被触及的 FsdbVerdiInteg-001 FAIL→FAIL 未翻转）⇒ r25 Pass@1 变化主要归因模型 variance，而非 designflow 判分变化。

## 5. 新增 ERROR / 新增 FAIL 的 case_id（designflow 关注）

**新增 ERROR（1 个）**：
- `EDA-Eval-DesignFlow-LvsRepDiagnoseProduce-001`（shard A，r24 FAIL → r25 ERROR）

**regress（FAIL 翻转，26 个，截前 15）**：
- `EDA-Eval-DesignFlow-GdsHierarchyTransformResolver-001`
- `EDA-Eval-DesignFlow-WvTblAnalogPlotProduce-001`
- `EDA-Eval-DesignFlow-CalibreRuleSuffixXform-001`
- `EDA-Eval-DesignFlow-RunScenarioExtractProduce-001`
- `EDA-Eval-DesignFlow-VparamDeadAudit-001`
- `EDA-Eval-DesignFlow-CalibreLvsRepDiag-001`
- `EDA-Eval-DesignFlow-SubcktExtract-001`
- `MakeTcUvmFallbackDiagnose-001`
- `EDA-Eval-DesignFlow-Lpddr5CovTermitFix-001`
- `EDA-Eval-DesignFlow-FsdbScopeSignalLocate-001`
- （余 16 个见 status_thermo_r25.jsonl 逐题对比）

> ⚠️ 2026-12-02 用户令：regress/improve 主要归因模型 variance（同一 repo_commit 下同一模型多次 run 也会有 ±2pp 抖动）。designflow 仅需关注**持续多轮 FAIL 的 case**（可能 check.py 误判）与**新增 ERROR**（可能 harness/工具问题）。本轮新增 ERROR 1 个（LvsRepDiagnoseProduce-001），建议 shard A 抽查是否 check.py 异常或 harness 报错。

## 6. 近 8 轮滚动（r17→r25，单轮 Pass@1 + 状态）

| 轮 | Pass@1 | 状态 | start_commit | end_commit | Δ vs 上轮 |
|:--|:--|:--|:--|:--|:--|
| r17 | 19.10% | CLEAN | — | — | — |
| r18 | 18.75% | MIXED | 7818094dde2 | — | −0.35pp |
| r19 | — | — | — | — | (r19 BLOCKED→解除，见 MEMORY) |
| ... | ... | ... | ... | ... | ... |
| r23 | 20.49% | MIXED | 39e9c31e9 | 31effb6d42 | −0.29pp |
| r24 | 22.22% | MIXED | afbe8e3ed9 | abdd072d63 | +1.73pp |
| r25 | 22.06% | MIXED | cded450f71 | 20e48451c | −0.16pp |

> r25 Pass@1 = 22.06%，与 r24（22.22%）基本持平（−0.16pp，模型 variance 区间）。r17 以来 8 轮在 18.75%~22.22% 区间波动，无显著趋势（designflow 持续修题 + 模型 variance 共同作用）。

---

> 本反馈仅供 designflow 参考。zhulong 不改题/不改判分/不干预 designflow。下一轮 r26 起跑后继续滚动。
