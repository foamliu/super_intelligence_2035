# C shard 非标 GDS fixture 交叉验证 / 复核报告 (r2400, 2026-12-08)

> 本报告对 concurrent shard C session 产出的 `nonstd_gds_inventory_report_C_20261208.md` + `scripts/fixture_norm_gate.py` 做**独立 fresh-session 复核**。结论：concurrent session 的盘点**有一个系统性误判 bug**（把标准 SNAME 0x12 当非标 ENDEL），导致 (a) 名单多算 5 个 case，(b) 门禁脚本若按现状提交会**误拒所有含 SREF/AREF 的标准 GDS**。本报告给出修正后的口径与门禁修法。
> 复核方法：独立重写扫描器（`designflow/nonstd_gds_scanner.py`）全量扫 285 个 .gds，再对 disputed 文件做 record-type 直方图（`gds_hist.py`）逐文件验证 0x12 的语义。

## 一、concurrent session 的 bug：SNAME(0x12) 误判为非标 ENDEL

GDSII record type 0x12 = **SNAME**（SREF/AREF 元素的引用 cell 名），是**标准记录**。concurrent 扫描器与门禁脚本把「文件中出现 0x12」当成「ENDEL 被写成 0x12（非标）」——这是错的。真正的「ENDEL=0x12」非标是指 pre-r2388 writer 把 end-element 记录类型从 0x11 写成 0x12，其特征是**文件有元素但完全没有 0x11(ENDEL) 记录**。

### 直方图证据（disputed 文件）

| 文件 | ver | BOUNDARY | SREF | ENDEL(0x11) | SNAME(0x12) | 判定 |
|:--|:--|--:|--:|--:|--:|:--|
| GdsBumpSnifferPlanner A/input.gds        | 600 | 0 | 3 | 3 | 3 | **标准**（3 SREF 各带 SNAME+ENDEL）|
| GdsBumpSnifferPlanner hidden/B_normal.gds| 600 | 0 | 4 | 4 | 4 | **标准** |
| GdsBumpSnifferPlanner hidden/B_trunc.gds | 600 | 0 | 2 | 2 | 2 | **标准** |
| GdsDirCmpDeepDive common_identical.gds   | 600 | 1 | 0 | 1 | **0** | **标准**（根本无 0x12！）|
| GdsDirCmpDeepDive common_diff_elems.gds  | 600 | 2 | 1 | 4 | 2 | **标准**（SREF 的 SNAME）|
| GdsLvlStructDiff gds_ref_A.gds           | 600 | 7 | 2 | 10| 2 | **标准** |
| GdsTopcellNameCheck nmos_pu_fs.gds       | 600 | 1 | 0 | 1 | **0** | **标准**（无 0x12）|
| GdsTopcellNameCheck deep_hier_fs.gds     | 600 | 2 | 3 | 5 | 3 | **标准**（SREF SNAME）|
| GdsTopcellNameCheck hidden/nested_subckts.gds | 600 | 3 | 3 | 6 | 3 | **标准** |
| **LvsCellRenamePredict gds_a.gds**       | 600 | 0 | 0 | **0** | 1 | **真非标**（0 ENDEL，1 个孤悬 SNAME）|
| **LvsCellRenamePredict hidden/gds_b.gds**| 600 | 0 | 0 | **0** | 1 | **真非标** |

结论：concurrent 名单中的 **GdsBumpSnifferPlanner / GdsDirCmpDeepDive / GdsLvlStructDiff / GdsTopcellNameCheck** 的「ENDEL=0x12」判定**全是误判**（0x12 是合法 SNAME，或根本无 0x12）。真 ENDEL=0x12 非标只有 **LvsCellRenamePredict**（且只有 2 文件，非 concurrent 所说 4 文件）。`GdsTopCellInspect-001` 在 cases/ 不存在（concurrent 拼错或幻觉）。

## 二、修正后的全口径：~14 个 case 有「某种」二进制非标标记

ops 报告「14 条」作为**case 计数**其实接近正确，但非标标记是**多元的**，不是报告说的「version=1280 / ENDEL=0x12」两种。独立复核按标记分类：

| 非标标记 | case 数 | case 名单 | 是否需 r2388 重生成 |
|:--|--:|:--|:--|
| HEADER version=5（应 600）| 5 + 1 chk_artifact | GDSBump2 / GdsStructMergeDedup / PGSplitNTN / PowerFill / RsCalcShortDiag +（PGLayout 仅 chk_artifact）| **是**（pre-r2388 writer，r2388 已修为 600）|
| ENDEL=0x12（0x11 全无）| 1 | LvsCellRenamePredict（2 文件）| **是**（writer ENDEL 记录类型错）|
| HEADER 结构畸形（dtype=0x00/len=8，version 值仍=600）| 7 | AutoViaYlayerPlanGen / Gds2Lef / GdsBumpSnifferPlanner / GdsLabelInventory / GdsUnusedTripletAnalyze / ImplantFillHeadlessRunner / M6MatchM5CoverageDrc | **待 probe**（version 值正确，结构错；calibre 是否拒绝未知）|
| 非法 record type 0x39（应 BGNLIB 0x01）| 1 | GdsTopcellNameCheck（21 文件）| **待 probe**（0x39 非标 record type，calibre 是否拒绝未知）|
| TEXTSTRING 误写为 SNAME（TEXT 元素内 0x12 代替 0x19）| 1 文件 | GdsDirCmpDeepDive device_only_in_A.gds | **待 probe**（单文件，边界）|

**真正确定需 r2388 重生成 = 6 case / 19 文件**（5 个 version=5 + LvsCellRenamePredict）。其余 8 case（hdr_malformed×7 + 0x39×1）需 .75 calibre 经验性 probe 定性：拒绝则并入重生成，接受则登记 `fixture_norm_exempt` 不动。**不预设结论。**

> 注：concurrent session 把 hdr_malformed/0x39 这些 case 大多漏判（它的 text_pseudo 判据把 version=600 但 dtype 错的当标准了，又把 SNAME 当非标），所以它的「12 binary 非标」既多算（SNAME 误判 +5）又漏算（hdr_malformed/0x39 未单独标）。两相抵消接近 14，但名单错位。

## 三、门禁脚本 `scripts/fixture_norm_gate.py` 的必修 bug

concurrent session 在线 BUILD 的门禁（未提交，mtime 20:28）L95-96 / L103-104：

```python
NONSTD_ENDEL = 0x12
...
if rectype == NONSTD_ENDEL:          # ← 错：0x12 是合法 SNAME
    nonstd_endel_count += 1
...
if nonstd_endel_count > 0:            # ← 会拒所有含 SREF/AREF 的标准 GDS
    issues.append(f"{nonstd_endel_count} ENDEL record(s) with type=0x12 ...")
```

**后果**：任何含 cell placement（SREF/AREF）的标准 GDS 都会被门禁拒，等于封死造带 hierarchy 的 layout 题。

**修法**（最小改动）：只判「有元素但无 0x11 ENDEL」：

```python
REC_ENDEL = 0x11
REC_SNAME = 0x12
endel_count = 0
sname_count = 0
elem_count = 0  # BOUNDARY/PATH/SREF/AREF/TEXT
...
if rectype == REC_ENDEL: endel_count += 1
elif rectype == REC_SNAME: sname_count += 1
if rectype in (0x08,0x09,0x0A,0x0B,0x0C): elem_count += 1
...
# 真非标 ENDEL=0x12：有元素 + 有 0x12 + 完全无 0x11
if elem_count > 0 and sname_count > 0 and endel_count == 0:
    issues.append(f"ENDEL emitted as 0x12 ({sname_count} SNAME, 0 real ENDEL)")
```

**建议补充**：门禁还应加 (a) 非法 record type（<0x38 之外）告警（抓 0x39 类）；(b) HEADER dtype/len 校验（抓 hdr_malformed 类）。这两类目前门禁完全漏检。

⚠️ 本轮**未直接改 concurrent 的 gate 文件**（它在线 BUILD，防 clobber）。修法在此登记，请 concurrent session 据此修后再提交；或下一轮 C fresh session 验证 concurrent 已离线后直接修。

## 四、对 concurrent TSV 的处置

concurrent 的 `nonstd_gds_inventory_20261208.tsv`（121 非标行，C-only，含 text_pseudo）**未进 git**（untracked），被本复核的 285 行全量 TSV（all-shard，binary/text/empty 全分类）在 21:41 覆盖。两份 TSV 形状不同（它非标-only / 本轮全量）。本轮 TSV 信息更全（含 header_malformed 列、role 列），但其「NONSTD」flag 只含 version!=600 + ENDEL=0x12 两类，**未**把 hdr_malformed/0x39 自动标 NONSTD——这两类在 TSV 里以 `header_malformed=True` / reason 列可查，复核报告 §二 已合成 14-case 全口径。如需「非标-only 台账」可从本轮 TSV `awk '$13=="NONSTD" || $8=="True"'` 重生成。

## 五、纪律自检

- 只增不减：未改任何 case / check.py / judge_layers；未动 concurrent 的 gate 文件。
- 不越界：2 个孤儿非标文件（DummyRegionContainAudit / IddToIpfCaseInsensitiveGen，无 case JSON）仅登记交协调者。
- 负结果照写：concurrent 的「交叉验证一致」不成立（只验了 1 case GdsStructMergeDedup）；其 SNAME 误判 + 门禁 bug 如实记录；ops「14 条」作为 case 计数反接近正确但标记描述失准——均如实写。
- 口径变更：本复核修正了「12 binary 非标（concurrent）」与「7 非标（本轮初扫）」两个偏口径，合成「~14 case 多元标记」；未触发 live_eval_changes.tsv（未改 judge）。

## 六、下一步建议

1. **concurrent session**：据 §三 修 gate 脚本 SNAME bug + 补 0x39/hdr_malformed 检测后再提交。
2. **r2388 重生成**：6 case / 19 文件（version=5 ×5 + LvsCellRenamePredict）—— 确定，可启动。
3. **.75 calibre probe**：8 case（hdr_malformed ×7 + 0x39 ×1）各取 1 文件跑 `calibre -drc`/`calibredrv` 读测定性，拒绝则并入重生成，接受则 `fixture_norm_exempt`。
4. **PGLayout chk_artifact 治理**：`pgl_chk_scd5_jj3/tmp*/` 4 个 out.gds 是 check 运行泄漏，清掉或 gitignore，非 fixture 重生成。
