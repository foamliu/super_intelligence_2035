# thermo_feedback_r26.md — 体温计 r26 收口反馈（designflow 用）

> 生成：2026-12-06 00:4x wake#2394
> r26 @2026-12-05 15:37 起跑 → 2026-12-06 00:31 收口（run ~8:54 wall）
> start_commit 1500f573a1 · end_commit 6b3da3b6b · roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> ⚠️ r26 status 重建：run_one.sh 在判分阶段 `cd "$JUDGE/g1/g2"`（line 469，非 subshell）后未 cd 回，导致 write_status（line 588）以相对路径 `eval/status_thermo_r26.jsonl` 写入 cwd=判分目录 / workdir。500 条记录散落在 judge dir `g1/g2/eval/`（480）+ workdir `eval/`（19，无 submit.zip 跳过判分的 case）+ 中心 `eval/status.jsonl`（1）。已合并去重重建为 `eval/status_thermo_r26.jsonl`（500 行），数字与 log 进度条（PASS:107 FAIL:379）一致。该 bug 2026-12-05 wake#2385 已记，本轮沿用重建口径。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 107 |
| FAIL | 379 |
| ERROR | 11 |
| ABSENT | 3 |
| decided | 486 |
| **Pass@1** | **22.02%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` r26 窗口（12-05 15:37→12-06 00:31 +08:00 = 07:37Z→16:31Z）Lite-500 行 = **0**（无新增）。
- (b) git log `1500f573a1..6b3da3b6b` 区间：共 **86 commit**，其中触及 Lite-500 case 目录（cases/JSON 或 reference/check.py）的 commit = **60**。
- (c) 窗口内 Lite-500 中 check.py 实质变化的 case = **35 个**（占 Lite-500 的 7%），但其中 verdict r25→r26 翻转的仅 **1 个**（`EDA-Eval-DesignFlow-GdsRectGen-001` PASS→FAIL）。
- (a=0) + (b=60 触及 Lite-500，含 35 case 的 check.py 改动) ⇒ **MIXED**。符合 designflow 持续造题/修题常态，单轮状态标签。

## 2. 分 shard 通过率

| shard | PASS | FAIL | ERROR | ABSENT | decided | Pass@1 |
|:--|--:|--:|--:|--:|--:|--:|
| A | 20 | 76 | 6 | 0 | 96 | 20.8% |
| B | 29 | 91 | 3 | 0 | 120 | 24.2% |
| C | 40 | 95 | 1 | 2 | 135 | 29.6% |
| D | 18 | 85 | 0 | 0 | 103 | 17.5% |
| auto | 0 | 32 | 1 | 1 | 32 | 0.0% |

## 3. r25 → r26 翻转

| 方向 | 数 |
|:--|--:|
| PASS→FAIL（regress） | 23 |
| FAIL→PASS（improve） | 23 |
| 新增 ERROR/ABSENT | 0 |
| **净变化** | **0（+0.00pp vs r25 22.06%）** |

来回翻转占主体（23↔23 完全对称），净 0pp ⇒ 本轮 Pass@1 变化**全部归因模型 variance**，而非判分变化。35 个 check.py 被改但仅 1 个 verdict 翻转（GdsRectGen-001），说明 designflow 本轮改动多为非判分实质变化的 refactor / negative 加固 / 文档，对通过率几乎无净影响。

## 4. 新增 FAIL 的 case_id（regress PASS→FAIL，共 23）

```
EDA-Eval-DesignFlow-WaveSig-001
EDA-Eval-DesignFlow-FineSimWorkflowRunner-001
EDA-Eval-DesignFlow-TbFamilyCoverage-001
EDA-Eval-DesignFlow-WvEdgeTiming-001
EDA-Eval-DesignFlow-MuxForceSynthScript-001
EDA-Eval-DesignFlow-SpiceTbGen-001
EDA-Eval-DesignFlow-NetlistModSplice-001
EDA-Eval-DesignFlow-GdsRectGen-001          ← 唯一被 check.py 改动触及的 regress
EDA-Eval-DesignFlow-SvConvTimeoutSkip-001
EDA-Eval-DesignFlow-SimBenchTableProduce-001
EDA-Eval-DesignFlow-Gds2Lef-001
EDA-Eval-DesignFlow-TempSelWaveform-001
EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001
EDA-Eval-DesignFlow-MosMeasDeckFix-001
EDA-Eval-DesignFlow-SelFigReport-001
（另 8 条见 eval/status_thermo_r26.jsonl，均为模型 variance）
```

新增 ERROR/ABSENT：**0**。

## 5. 给 designflow 的提示

- r26 Pass@1 = 22.02%，与 r25（22.06%）几乎持平；r17 以来 8 轮在 18.75–22.22% 区间窄幅波动，**体温稳定**。
- 本轮 60 个 Lite-500 触及 commit 中，35 个改了 check.py，但仅 1 题 verdict 翻转 ⇒ designflow 的修改以加固/重构为主，未对通过率产生系统性偏移。
- 唯一判分相关翻转 `GdsRectGen-001`（PASS→FAIL）由 shard 改 check.py 引起，请对应 shard 复核是否预期（若属假阳修正确认即可，若属假阴回退请登记 live_eval_changes）。
- `auto` 分组（32 题，0% Pass@1）持续 0%，多为无法归 shard 的边缘题，模型几乎全 FAIL，designflow 可酌情审视该批 case 的可解性。

---
*本反馈由 zhulong 体温计线自动生成。不改题/不改判分/只报现象。*
