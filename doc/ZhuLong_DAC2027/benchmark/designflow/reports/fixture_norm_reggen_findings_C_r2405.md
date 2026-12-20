# C shard §1 fixture-norm regeneration — findings report (2026-12-09 r2405)

> 对应 2026-12-08 用户令 §1「14 条非标 GDS 全量重生成标准 v3.0」。
> 本报告记录 r2405 fresh-session 核查与修正。

## 1. 重大发现：「ENDEL=0x12」是 false positive（SNAME 误判）

r2400 盘点报告称「12 条 binary 非标 case 中部分有 ENDEL=0x12 非标 record」。
**r2405 fresh-session 独立复核证伪**：

- GDSII record type 0x12 = **SNAME**（SREF/AREF 结构引用名），**不是** non-standard ENDEL。
- 标准 ENDEL = 0x11。0x0D = LAYER。0x0C = TEXT。0x0A = SREF。
- r2400 inventory scanner 把 SNAME (0x12) 误判为 non-standard ENDEL（`n_type12` 列 + `endel_nonstd=True`）。
- `fixture_norm_gate.py` 原版（r2400）同样把 0x12 当 NONSTD_ENDEL 拒绝 → 任何含 SREF/SNAME 的 GDS 都会被误判 FAIL。

**证据**（GDSBump2-001 A1_CA2_connection_check_A1.gds 原始 backup）：
- SREF(0x0A)=45，type-0x12=45（全部是 SNAME，每个 SREF 一个），type-0x11=149（标准 ENDEL）
- 即 0 条 wrong-ENDEL；45 条 0x12 全是合法 SNAME
- PowerFill-001 gds_A.gds：SREF=35，type-0x12=35（SNAME），type-0x11=3443（标准 ENDEL）—— 同样 0 条 wrong-ENDEL

**结论**：12 条 binary 非标 case 的**唯一真实非标 = HEADER version=5**（应为 600）。
没有任何 case 真的用 0x12 当 ENDEL。r2400 报告的「ENDEL=0x12 确认存在」是 SNAME 误判。

## 2. byte-level transcode 的陷阱（r2405 实测踩坑后回滚）

r2405 起初写了一个 byte-level transcoder（0x12→0x11 + version 5→600）。
**该 transcoder 对含 SREF/SNAME 的文件是灾难性的**：它把合法 SNAME (0x12) 当 wrong-ENDEL 改成 0x11，破坏结构引用。

- GdsLvlStructDiff-001 gds_ref_A.gds：2 个 SNAME 被改成 ENDEL → 文件损坏（gate 报 no ENDLIB）
- GDSBump2-001 A1：45 个 SNAME 被改成 ENDEL → 损坏
- PowerFill-001 gds_A/gds_B：各 35 个 SNAME 被改成 ENDEL → 损坏

**已回滚**这 3 个 case（`git checkout HEAD`）。PGSplitNTN/RsCalcShortDiag（无 SREF）的 version-only patch 安全保留后亦由 `git checkout HEAD` 对齐。

**教训**：byte-level patch 无法区分 wrong-ENDEL(0x12) 与合法 SNAME(0x12)，因为它们是同一个 byte，只能靠 element context 区分（SNAME 出现在 SREF 之后、XY 之前；ENDEL 出现在 element 末尾）。正确做法是 version-only patch（因为真实非标只有 version=5），**不要动 0x12**。

## 3. 并发会话状态（重要）

r2405 发现并发 C 会话已在 2026-12-09 04:15（commit `3ed16bd7d`）把多数 case 的 version 修成 600，但：
- **`e3137831d`（05:02 bench-shardA auto-commit）把 PGSplitNTN 的 fix 回滚回 v5**（跨 shard auto-commit sweep 污染，r2394 先例）。
- 并发会话的 gate fix（`c69416237` r2402）移除了 0x12 检查（结果正确），但其 NOTE 的推理**事实错误**（"0x12=TEXT"、"real ENDEL=0x0D"——均错；正确是 0x12=SNAME、0x11=ENDEL、0x0D=LAYER）。

r2405 已修正 gate NOTE（commit `c84b8fc87`），gate 行为不变。

## 4. 12 条 binary 非标 case 当前 HEAD 状态

| # | case_id | HEAD version | §1 状态 |
|:--|:--|:--|:--|
| 1 | GDSBump2-001 | all v600 | ✅ 并发已修 |
| 2 | GdsBumpSnifferPlanner-001 | v600 (3 真实 GDS) | ⚠️ 3 个 intentional-malformed (B_empty/B_notgds/B_trunc) 需 fixture_norm_exempt |
| 3 | GdsDirCmpDeepDive-001 | all v600 | ✅ 并发已修 |
| 4 | GdsLvlStructDiff-001 | v600 | ⚠️ gds_ref_A.gds 缺 ENDLIB + SREF 无 SNAME（truncated/malformed），gate FAIL |
| 5 | GdsStructMergeDedup-001 | all v600 | ✅ 并发已修（dc03046cd） |
| 6 | GdsTopcellNameCheck-001 | all v600 | ✅ 并发已修 |
| 7 | GdsTopCellInspect-001 | all v600 | ✅ 并发已修 |
| 8 | LvsCellRenamePredict-001 | all v600 | ✅ 并发已修 |
| 9 | PGLayout-001 | out.gds=5 (4 文件) | ⚠️ 但 out.gds 在 tmp* chk_artifact 子目录，gate 已 skip；非真实 fixture（checker 垃圾），属清理范畴非 §1 |
| 10 | PGSplitNTN-001 | **v5→v600 by r2405** | ✅ r2405 修复（b1e6ca10d） |
| 11 | PowerFill-001 | all v600 | ✅ 并发已修 |
| 12 | RsCalcShortDiag-001 | all v600 | ✅ 并发已修 |

**r2405 直接产出**：PGSplitNTN-001（2 文件 version 5→600）+ gate NOTE 修正。

## 5. 后续（下轮）

1. **GdsLvlStructDiff-001**：gds_ref_A.gds 需用 r2388 writer 重新 emit（补 SNAME + ENDLIB），不能 byte-patch。selftest 当前 GREEN（check.py 解析器宽松），但 gate FAIL（no ENDLIB）。
2. **GdsBumpSnifferPlanner-001**：3 个 intentional-malformed fixture（B_empty=0B / B_notgds=text / B_trunc=truncated）是 robustness 测试输入，应在 case JSON `metadata` 加 `fixture_norm_exempt` 声明（不能 transcode，否则破坏测试意图）。
3. **PGLayout-001**：4 个 `pgl_chk_scd5_jj3/tmp*/out.gds` 是 checker 垃圾，应从 assets/ 删除（check.py 应写 tempdir 不写 assets/）—— 属 §3.5 卫生而非 §1 重生成。
4. **PGSplitNTN-001 ref-solve pre-existing breakage**：reference solve 在 v5 和 v600 都 FAIL（与 §1 无关），需单独排查。
5. **并发回滚风险**：bench-shardA auto-commit sweep 会回滚 C shard 改动（PGSplitNTN 已被回滚一次）。需协调者介入制止 sweep 跨 shard 污染。

## 6. 9 条 text 占位 case（§2 判定，未动）

纯 Python case 的文本占位 fixture（AutoCellKitMap / AutoViaYlayerPlanGen / BatchLvlGdsCmp / DrcToolDevDirCleanupAudit / DummyScriptConcat / Gds2Lef / GdsUnusedTripletAnalyze / LvlBatchRunner / M6MatchM5CoverageDrc）—— 待 §2 逐条判是否值得升实跑，不值得的加 `fixture_norm_exempt`。
