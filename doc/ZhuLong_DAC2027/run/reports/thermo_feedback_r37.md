# thermo_feedback_r37.md — r37 A'回基线收口反馈

> 生成：2026-12-09 14:45 wake#2526
> 轮次：r37（ABA 设计的 A' 回基线臂）
> 模型：doubao-seed-2.0-pro-cloud · thinking low · workers=4 · 500 cases · MCP=eda_flow only

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 89 |
| FAIL | 401 |
| ERROR | 9 |
| ABSENT | 1 |
| decided | 490 |
| **Pass@1** | **18.16% (89/490)** |
| FUSE/额度/熔断 | 0 / 0 / 0 |
| start_commit | f1f638d6871a |
| end_commit | f836d3c8bf |
| **轮级状态** | **MIXED** |

### MIXED 原因（Lite-only 口径）
git log `f1f638d6871a..f836d3c8bf` 共 17 commit，其中 7 commit 触及 Lite-500 case 目录：
- AsyncFifoSim-001：check.py + case JSON（1 check.py 实质改动）
- LvsDeepReportAnalyzer-001：case JSON（prompt-only）
- CTLEAcMetric-001 / CellVerilogExtract-001：case JSON
- EmXlsModel-001：hidden 文件（hidden_manifest + xlsx）
- Backannot-001：case JSON

live_eval_changes.tsv r37 窗口（08:00~14:30）Lite-500 行 = 0。

## 2. r35 vs r37 配对检验（ABA baseline 漂移检查）

| 指标 | 值 |
|:--|:--|
| common cases | 500 |
| both PASS | 63 |
| both FAIL | 381 |
| b (r35 PASS → r37 FAIL) | 30 |
| c (r35 FAIL → r37 PASS) | 26 |
| McNemar n | 56 |
| **exact two-sided p** | **0.6889** |
| chi2 (cc) | 0.161 |
| r35 Pass@1 | 19.06% (93/488) |
| r37 Pass@1 | 18.16% (89/490) |
| Δ (r37−r35) | −0.89pp |

**结论：无显著漂移（p=0.6889 ≥ 0.05）。** r35 与 r37 baseline A/A' 稳定，r36b 可与之配对做 ABA 统计。

56 个翻转 case 中仅 1 个（CellVerilogExtract-001）属 MIXED-touched，说明 designflow 改动对 pass/fail 模式影响极小。

## 3. 新增 ERROR / 新增 FAIL 的 case_id 清单

### 新增 ERROR（r37 ERROR 且 r35 非 ERROR）
- EDA-Eval-DesignFlow-NetlistFailCellPrune-001（r35=PASS → r37=ERROR）

### r35 PASS → r37 FAIL 回归（b=30，前 15 条）
1. EDA-Eval-DesignFlow-TempSelWaveform-001
2. EDA-Eval-DesignFlow-AutoViaDeckPatch-001
3. EDA-Eval-DesignFlow-Ddr6RptCmdExtract-001
4. EDA-Eval-DesignFlow-PdkLayerLocate-001
5. EDA-Eval-DesignFlow-StdcellFixedPinPlace-001
6. EDA-Eval-DesignFlow-CalibreLvsRepDiag-001
7. EDA-Eval-DesignFlow-SpfNodeTrace-001
8. EDA-Eval-DesignFlow-EmyNetlistPostproc-001
9. EDA-Eval-DesignFlow-FineSimAutoDebugCurateProduce-001
10. EDA-Eval-DesignFlow-DelvtoNetlistShift-001
11. EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001
12. EDA-Eval-DesignFlow-McVthSpVariantGen-001
13. MakeTcUvmFallbackDiagnose-001
14. EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001
15. EDA-Eval-DesignFlow-MosMeasDeckFix-001

（完整 30 条见 status_thermo_r35.jsonl vs status_thermo_r37.jsonl 配对）

## 4. r36b 起跑状态（干预臂 B 重跑）

- r36 旧轮因 hook 白名单遗漏（`research__` 不在 MCP_PREFIXES）导致 cimi_search 全失败（44 error/0 success），已作废
- r36b 修复：cline 3.0.51→3.0.76 + hook 加 `research__` 白名单（commit 9f42e9285）
- **canary PASSED**：2 session 调用 research__cimi_search，返回真实 web 检索结果（DDR6 MR7/JEDEC 标准），非 error
- start_commit: f836d3c8bf
- mid 37/500: 7 PASS/30 FAIL, mid Pass@1=18.92%
- ⚠️ anti-cheat flag: NetlistTailStripProduce-001 cimi query 含 case_id → 收口判 cheat

## 5. 13 域分域通过率

暂不可用（status.jsonl `domain` 字段填充率不足，待 designflow 回填）。
