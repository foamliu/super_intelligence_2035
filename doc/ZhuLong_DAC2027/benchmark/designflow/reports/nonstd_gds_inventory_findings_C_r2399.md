# C shard 非标 GDS fixture 名单盘清报告 (r2399, 2026-12-08)

> 任务书 2026-12-08 用户令 item 1：「先扫 `cases/C/` + `assets/` 列出全部 `ENDEL=0x12` 或 `HEADER version=1280` 的 GDS fixture 名单到 `designflow/nonstd_gds_inventory_<date>.tsv`（运维报告只说 14 条没给名单，C 必须自己盘清）」
> 产物：`designflow/nonstd_gds_inventory_20261208.tsv`（全量 285 个 .gds 文件逐条分类）+ `designflow/nonstd_gds_scanner.py`（可复用扫描器，兼 `scripts/fixture_norm_gate.py` 基底）
> 方法：纯本地二进制 record-walk 解析（不依赖 .75），每文件逐 record 读 HEADER version / 统计 0x11(ENDEL) / 0x12 记录数。

## 一、一句话结论

运维报告「14 条 / `ENDEL=0x12` / `HEADER version=1280`」是**粗估且部分失准**。C 全量盘清后：

- **没有任何文件 version=1280**。报告的「version=1280」是误述——实际普遍的非标 version 是 **5**（21 个文件 / 6 个 case）。
- `ENDEL=0x12` 确认存在，但只在 **1 个 case**（LvsCellRenamePredict-001，2 文件），并非普遍。
- **C shard 真正需"重生成标准 v3.0"的非标二进制 GDS case = 6 个**（不含 PGLayout，见下），不是 14 个 case，也不是 14 个文件。
- 另发现 2 个孤儿非标文件（无 case JSON，跨 shard 越界，C 不动）+ 17 个 HEADER 结构畸形但 version=600 的二进制文件（报告未提及，需经验性 probe 定性）+ 168 个 text_mock 假桩（pure-Python NA case 用，非重生成目标）。

## 二、全量分类（285 个 .gds 文件）

| file_type | 数量 | 说明 |
|:--|--:|:--|
| binary    | 114 | 真二进制 GDSII record 流 |
| text_mock | 168 | 文本假桩（`%GDS% mock…` / `GDSII FAKE…` / `GDSII\x00…` 占位），属 pure-Python NA case，**不是**「非标 GDSII 需重生成」范畴 |
| empty     |   3 | < 4 字节（BatchLvlGdsCmp/GdsBumpSnifferPlanner 的 `broken.gds`/`B_empty.gds`，判分用空文件，设计性）|

version 分布（binary）：v=600 ×81（标准）/ v=5 ×21（非标）/ v=0 ×2（孤儿）。

## 三、C shard 非标二进制 GDS case 名单（重生成目标）

> nonstd 判定 = (HEADER version != 600) OR (ENDEL=0x12，即 n_type11==0 且 n_type12>0)。`0x12` 在标准 GDSII 里是 SNAME（SREF/AREF 元素），故「既有 0x11 又有 0x12」是正常的，不判非标。

| case_id | n_files | canonical(A) | hidden(B) | chk_artifact | 非标根因 | 重生成动作 |
|:--|--:|--:|--:|--:|:--|:--|
| GDSBump2-001                | 3 | 1 | 2 | 0 | version=5 | 用 r2388 writer 重写 3 文件 |
| GdsStructMergeDedup-001     | 6 | 2 | 4 | 0 | version=5 | 重写 6 文件 |
| PGSplitNTN-001              | 2 | 2 | 0 | 0 | version=5 | 重写 2 文件 |
| PowerFill-001               | 2 | 1 | 1 | 0 | version=5 | 重写 2 文件 |
| RsCalcShortDiag-001         | 4 | 1 | 3 | 0 | version=5 | 重写 4 文件 |
| LvsCellRenamePredict-001    | 2 | 1 | 1 | 0 | ENDEL=0x12（version=600 正确，但 ENDEL 记录类型被写成 0x12）| 改 writer 的 ENDEL 记录类型 0x12→0x11（或整体 r2388 重写）|
| **小计（真重生成目标）** | **19** | 8 | 11 | 0 | — | 19 个 canonical/hidden 文件 |
| PGLayout-001                | 4 | 0 | 0 | 4 | version=5 **但全是 `pgl_chk_scd5_jj3/tmp*/out.gds` 检查器运行产物**，非候选接收的 fixture | **不是 fixture 重生成**——是 check.py 内部 GDS writer 用了 pre-r2388 非标写法；改 check.py writer 或直接清掉这些 chk_artifact。canonical fixture (mos_a/res_a/mos_b/res_b) 均为标准 v=600，无需动 |

**结论**：C shard 真正需要 r2388 重生成的 canonical+hidden fixture = **6 个 case / 19 个文件**（PGLayout 排除，它是 check-artifact 治理问题）。

## 四、报告未提及的新发现：HEADER 结构畸形（version=600）— 需 probe

17 个二进制 GDS 文件（7 个 C case）HEADER 记录结构非标：rec-len=8、dtype=0x00（标准应为 len=6、dtype=0x02），但 version 字段值仍 = 600（前 2 字节 `0258`）。

| case_id | n_files |
|:--|--:|
| AutoViaYlayerPlanGen-001    | 4 |
| Gds2Lef-001                 | 2（其中 cells.gds version 字段也为空，更破）|
| GdsBumpSnifferPlanner-001   | 3 |
| GdsLabelInventory-001       | 2 |
| GdsUnusedTripletAnalyze-001 | 1 |
| ImplantFillHeadlessRunner-001 | 2 |
| M6MatchM5CoverageDrc-001    | 3 |

version 值正确（600），但记录结构畸形——**calibre/argus 是否拒绝未知**。归入 item 2「升实跑 oracle」前的经验性 probe：取 1 个文件到 .75 跑 `calibre -drc`/`calibredrv` 读，若拒绝则并入重生成队列，若接受则仅登记不动。**不预设结论。**

## 五、跨 shard 越界 / 孤儿（C 不动，仅登记）

| case_id | 文件 | 问题 | 处置 |
|:--|:--|:--|:--|
| DummyRegionContainAudit-001    | design_A.gds | version=0，且 `cases/{A,B,C,D}/` 无对应 case JSON（孤儿资产）| 登记交协调者，C 不动 |
| IddToIpfCaseInsensitiveGen-001 | design.gds   | 同上 | 同上 |

## 六、与运维报告「14 条」的差异说明

| 运维报告口径 | C 盘清实测 | 解读 |
|:--|:--|:--|
| 14 条 | 6 个 case（19 文件，排除 PGLayout chk_artifact）/ 7 个 case（23 文件，含 PGLayout）| 「14」是粗估，无精确口径；既不等于 case 数也不等于文件数。user 令已预见（「运维只说 14 没给名单，C 自己盘清」）|
| version=1280 | **0 个**；实测 version=5 ×21 + version=0 ×2 | 报告「1280」误述，实际非标 version=5 |
| ENDEL=0x12 普遍 | 仅 LvsCellRenamePredict 1 case / 2 文件 | ENDEL=0x12 是局部问题，version=5 才是主因 |

## 七、下一步（item 1 续 + item 2 衔接）

1. **r2388 重生成 6 case / 19 文件**（GDSBump2 / GdsStructMergeDedup / PGSplitNTN / PowerFill / RsCalcShortDiag / LvsCellRenamePredict）：逐 case 取原 fixture 语义 → r2388 writer 重写 → 校验 version=600 + ENDEL=0x11 → check.py 自验 PASS。每条独立自验，逐条落库。
2. **PGLayout chk_artifact 治理**：确认 `pgl_chk_scd5_jj3/tmp*/` 是否该进 git（疑似本地 check 运行泄漏），清掉或 gitignore；若 check.py 内部有 GDS writer 则迁 r2388。
3. **HEADER 畸形 probe**（item 2 前置）：1 个文件 .75 calibre 读测，定性 17 文件是否需重生成。
4. **`scripts/fixture_norm_gate.py`**（item 4）：基于 `nonstd_gds_scanner.py` 改写——reject nonstd GDS（version!=600 / ENDEL=0x12）+ 拒绝 text_mock 假桩冒充 binary + HEADER 畸形告警。造题/改题门禁必跑。

## 八、纪律自检

- 只增不减：本报告只盘清名单，未降任何判据 / 未删断言 / 未改任何 case 或 check.py。
- 不越界：C 只动 C shard；2 个孤儿文件仅登记交协调者。
- 负结果照写：报告「version=1280」失准、PGLayout 实为 chk_artifact、HEADER 畸形新发现——均如实记录。
- 口径变更：本报告修正了「14/1280/ENDEL 普遍」三处口径，登记到 MEMORY；未触发 `live_eval_changes.tsv`（未改 judge_layers / 未改 check）。
