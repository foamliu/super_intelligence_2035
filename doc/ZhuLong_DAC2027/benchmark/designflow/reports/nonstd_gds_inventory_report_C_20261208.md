# C shard 非标 GDS fixture 盘点报告 (2026-12-08)

> 对应 2026-12-08 用户令 §1：「14 条非标 GDS 全量重生成标准 v3.0」。
> 运维报告只说 14 条没给名单，本报告由 C 自行盘清。

## 1. 扫描方法

扫描器：`/tmp/scan_nonstd_gds_v3.py`（纯 Python，GDSII record-stream 解析）。
扫描范围：C shard 全部 case 的 `assets/` + `reference/` 下所有 `.gds/.gdsii/.gds2` 文件。
盘点输出：`designflow/nonstd_gds_inventory_20261208.tsv`（121 行非标 + 1 行表头）。

GDSII record 结构（正确口径）：
- 2 bytes: record length (big-endian)
- 1 byte: record type
- 1 byte: data type
- (length-4) bytes: data

非标判据（任一命中即非标）：
- **text_pseudo**：非合法 GDSII 二进制起始（first record ≠ HEADER type=0x00 dtype=0x02）→ 文本占位符/损坏
- **bin_nonstd_header**：合法二进制但 HEADER version ≠ 600（标准 GDSII 版本为 600）
- **bin_nonstd_endel**：合法二进制但 ENDEL record type = 0x12（标准为 0x11）
- **toosmall**：文件 < 6 字节

## 2. 关键发现：ops「14 条」实为 12 条 binary 非标 + 9 条 text 占位

ops 报告说「14 条非标 GDS（ENDEL=0x12 或 HEADER version=1280）」但没给名单。实测：

- **HEADER version 实际值 = 5**（不是 ops 说的 1280）。ops 的「1280」是字节序误读：version=5 大端 = 0x0005，小端读 = 0x0500 = 1280。GDSII 规范是大端，正确值是 5。标准应为 600。
- **ENDEL=0x12**：确认存在，来自同一手写 GDSII writer（pre-r2388）。
- **binary 非标 case 数 = 12**（ops 说 14，实少 2）。

### 2.1 binary 非标 case 名单（12 条，需 r2388 writer 重生成 v3.0）

| # | case_id | 非标文件数 | 类别 | header_ver | ENDEL=0x12 |
|:--|:--|--:|:--|:--|:--|
| 1 | EDA-Eval-DesignFlow-GDSBump2-001 | 3 | header+endel | 5 | 是 |
| 2 | EDA-Eval-DesignFlow-GdsBumpSnifferPlanner-001 | (binary 部分) | endel | 600 | 是 |
| 3 | EDA-Eval-DesignFlow-GdsDirCmpDeepDive-001 | 3 | endel | 600 | 是 |
| 4 | EDA-Eval-DesignFlow-GdsLvlStructDiff-001 | 1 | endel | 600 | 是 |
| 5 | EDA-Eval-DesignFlow-GdsStructMergeDedup-001 | 6 | header | 5 | — |
| 6 | EDA-Eval-DesignFlow-GdsTopcellNameCheck-001 | 21 | endel | 600 | 是 |
| 7 | EDA-Eval-DesignFlow-LvsCellRenamePredict-001 | 4 | endel | 600 | 是 |
| 8 | EDA-Eval-DesignFlow-PGLayout-001 | 4 | header+endel | 5 | 是 |
| 9 | EDA-Eval-DesignFlow-PGSplitNTN-001 | 2 | header | 5 | — |
| 10 | EDA-Eval-DesignFlow-PowerFill-001 | 2 | header+endel | 5 | 是 |
| 11 | EDA-Eval-DesignFlow-RsCalcShortDiag-001 | 4 | header | 5 | — |
| 12 | GdsTopCellInspect-001 | 1 | endel | 600 | 是 |

两类根因同源：pre-r2388 手写 GDSII writer 写了 version=5 + ENDEL=0x12。r2388 AF-proven writer 已修为 version=600 + ENDEL=0x11（v3.0 标准）。重生成用 r2388 writer 即可。

### 2.2 text 占位 case 名单（9 条，纯 Python case，fixture 是文本占位非真 GDSII）

| # | case_id | 占位文件数 |
|:--|:--|--:|
| 1 | EDA-Eval-DesignFlow-AutoCellKitMap-001 | 2 |
| 2 | EDA-Eval-DesignFlow-AutoViaYlayerPlanGen-001 | 4 |
| 3 | EDA-Eval-DesignFlow-BatchLvlGdsCmp-001 | 44 |
| 4 | EDA-Eval-DesignFlow-DrcToolDevDirCleanupAudit-001 | 2 |
| 5 | EDA-Eval-DesignFlow-DummyScriptConcat-001 | 1 |
| 6 | EDA-Eval-DesignFlow-Gds2Lef-001 | 2 |
| 7 | EDA-Eval-DesignFlow-GdsUnusedTripletAnalyze-001 | 1 |
| 8 | EDA-Eval-DesignFlow-LvlBatchRunner-001 | 6 |
| 9 | EDA-Eval-DesignFlow-M6MatchM5CoverageDrc-001 | 3 |

这 9 条是纯 Python case（判分不跑真 GDS 工具），fixture 是文本占位（如 `GDS buf cell content v1`）。是否需重生成取决于 §2「升实跑 oracle」判定：能补层映射跑真 DRC 的应升，纯静态判分且无升档价值的可保留但需在 case JSON metadata 声明 `fixture_norm_exempt`。

## 3. 与门禁脚本的关系

`scripts/fixture_norm_gate.py`（concurrent C session 在线 BUILD 中）做静态非标 reject，与本盘点口径一致（交叉验证 GdsStructMergeDedup 6 文件 version=5 一致）。本盘点 TSV 是存量台账，门禁脚本管增量。

## 4. 下一步（后续轮次）

1. **12 条 binary 非标重生成**：用 r2388 AF-proven writer 逐条重写 fixture（version 5→600, ENDEL 0x12→0x11）。优先 PowerFill（221KB，最大）+ GdsTopcellNameCheck（21 文件，最多）。
2. **升实跑 oracle 判定**：12 条 binary 非标逐条查 check.py 是否跑真 calibre/argus。能补层映射跑真 DRC 的升 L2.live oracle（§2）。deck-LINT 类（deck 故意含 undefined 引用）保持 COMPILE/NA 但写明依据。
3. **9 条 text 占位**：逐条判是否值得升实跑，不值得的加 `fixture_norm_exempt` 豁免声明。
4. **4 条重写闭环**（NicapBlockPlanner / NicapCreatePlan / PyLibApiDocGen / CalibreRuleSuffixXform）：批资源多轮 BUILD，本轮不启动。

## 5. 负结果照写

- ops「14 条」实测为 12 条 binary 非标（ops 多算 2 条，可能把 text 占位也算进去了——若 text 占位也算则 21 条）。
- ops「HEADER version=1280」实为 version=5（字节序误读，GDSII 大端正确值 5）。
