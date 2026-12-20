# Fixture-norm 剩余债务 triage — C shard (r2403, 2026-12-09)

> fresh-session 独立 triage。响应 2026-12-08 用户令「fixture 规范性历史债清理」。
> 方法：`scripts/fixture_norm_gate.py --inventory cases/C` 全量重跑 + 逐 case 读 check.py GDS/SVRF 消费契约 + 二进制首记录逐字节解析。
> **docs-only 轮**：不碰 EDA-Flow-Bench case/fixture（避免与 concurrent §1 regen session clobber）。

---

## 一、§1 binary version=5 GDS 重生成：✅ COMPLETE（active case 全清）

concurrent session 已把 6 个 active version=5 case 全部 regen 到 v600（HEADER `0006 0002 0258`）：

| case | 文件数 | 状态 |
|:--|:--|:--|
| GDSBump2-001 | 3 | ✅ v600 |
| GdsStructMergeDedup-001 | 6 | ✅ v600 |
| PowerFill-001 | 2 | ✅ v600 |
| RsCalcShortDiag-001 | 4 | ✅ v600 |
| PGLayout-001 | 4 | ✅ v600 |
| PGSplitNTN-001 | 2 | ✅ v600 |

- **LvsCellRenamePredict-001**：gate FP（本就 v600，r2402 SNAME 0x12 误判已修）。
- **2 个 orphan asset 目录**（DummyRegionContainAudit-001 / IddToIpfCaseInsensitiveGen-001）：有 `assets/`+`reference/` 但**全仓无 case JSON、无 git 历史、不在任何 jsonl**——死残留文件，非 active case。其 header_malformed GDS 由 check.py 内联 `_gds_rec(0x00,0x02,struct.pack('>i',600))` 生成（length-8 HEADER + 4-byte version），但既非 active 判分对象，不影响评测。建议后续清理目录（本轮不动，避免误删）。

## 二、剩余 16 个 gate flag — 4 类

### A. 真实 active 债 — malformed GDSII，候选必须解析（6 case）

根因：check.py 内联 `_gds_rec` / 嵌入式 GDS writer 各自不同的 bug。候选若用标准解析器（gdspy / klayout / 严格 struct）会 FAIL；check.py 自带 ground-truth 解析器是 lenient struct-walk（容忍 malformation），故 check.py 自身能跑，但**测试意图变成「解析我方方言」而非「解析标准 GDSII」**——属设计缺陷。
修法 = §3-style：修 check.py writer 到标准 v3.0 + regen env_A asset + regen hidden B（若 committed）+ self-test PASS + negatives FAIL。

| case | 首记录 malformation | 涉及文件 |
|:--|:--|:--|
| Gds2Lef-001 | 流以 LIBNAME(type 0x02) 开头，**HEADER 整条缺失** | patterns/cells.gds + hidden/cells_B.gds |
| GdsBumpSnifferPlanner-001 | HEADER len=28（应 6），24-byte body | A/input.gds + hidden/B_normal.gds + B_trunc.gds |
| AutoViaYlayerPlanGen-001 | HEADER len=8 dtype=0x00（应 len=6 dtype=0x02） | mark_a.gds + hidden/mark_b/b2/b3.gds |
| GdsUnusedTripletAnalyze-001 | HEADER dtype=0x01（应 0x02；version 600 当 ASCII 写） | task.gds |
| M6MatchM5CoverageDrc-001 | HEADER len=8 dtype=0x00（同 AutoViaYlayer） | m6_test_a.gds + hidden/m6_test_b/b2.gds |
| GdsLvlStructDiff-001 | 标准 HEADER 但**无 ENDLIB**（truncated stream） | gds_gen_A.gds + gds_ref_A.gds |

注：GdsBumpSnifferPlanner 的 `hidden/B_empty.gds`(0 字节) 与 `B_notgds.gds`(文本 "NOTAGDSF...") 是**故意 negative-test 文件**，非债（gate 不应 flag 空文件/文本文件——见 D 类同因）。

### B. SVRF gate FP — LAYER 命令过匹配（5 case）

gate 的 SVRF 规则把合法 calibre 命令当 bare-LAYER-name：
- `LAYER MAP 301 DATATYPE 0 10001`（layer 映射命令）→ 误判 bare name `MAP`
- `LAYER OPERATION`（命令）→ 误判 bare name `OPERATION`
- `LAYER METAL1 = 41`（name=num 赋值）→ 误判 bare name `METAL1`

这些是合法 SVRF 语法。**真** bare-name（如 CalDrcDeckLint 的 `LAYER PG_drawing` 无 num）需独立 calibre-acceptance 评估（§2，需 .75 calibre probe）。
gate SVRF 规则需收窄（同 r2402 SNAME FP 修法）：跳过 `LAYER MAP` / `LAYER OPERATION` / `LAYER <name> = <num>` / `LAYER <name> <num>` 已带 num 的。

| case | flag 内容 |
|:--|:--|
| CalDrcDeckLint-001 | `LAYER PG_drawing`（真 bare，待 calibre probe）+ 其余命令 FP |
| DummyDeck-001 | `LAYER MAP`（FP） |
| DummyFillCoverageAnalyzer-001 | `LAYER MAP`（FP） |
| ImplantFillDeckGen-001 | `LAYER OPERATION`（FP） |
| SVRFDeckCatalog-001 | `LAYER MAP` / `LAYER METAL1 = 41`（FP） |

### C. gate FP — text-mock GDS 占位符（4 case）

`.gds` 文件是文本占位符（非二进制 GDSII），check.py 不当 GDSII 解析（用作路径/清单/结构标识）。gate 应跳过 text-content `.gds`。

| case | 文件数 |
|:--|:--|
| AutoCellKitMap-001 | 2 |
| BatchLvlGdsCmp-001 | 44 |
| DrcToolDevDirCleanupAudit-001 | 2 |
| LvlBatchRunner-001 | 6 |

### D. gate FP — 二进制 GDS 但非 GDSII 解析对象（1 case）

**DummyScriptConcat-001**：`0.3.3/layout.gds` 是 cleanup-audit 目录树里的一个文件，check.py 跑候选的脚本拼接/清理工具，**从不把 layout.gds 当 GDSII 解析**。非债。

## 三、建议下一步（优先级）

1. **gate FP 修复**（EDA-Flow-Bench，低风险，先做）：①SVRF 规则收窄跳过合法 LAYER 命令；②跳过 text-content / 0-byte `.gds`。→ 一次清掉 10/16 flag（B 5 + C 4 + D 1）。
2. **§3 check.py writer 修复**（6 个 A 类 case，逐 case 多轮）：每 case 修 `_gds_rec` 到标准 v3.0 + regen asset + self-test。GdsLvlStructDiff 最简（补 ENDLIB）；Gds2Lef 最重（补整条 HEADER + BGNLIB）。
3. **§2 calibre probe**：CalDrcDeckLint 的 `LAYER PG_drawing`（真 bare-name）在 .75 calibre/argus 是否被接受，决定该 SVRF 是否需补 num。
4. **orphan 清理**：DummyRegionContainAudit / IddToIpfCaseInsensitiveGen 两个无 case JSON 的 asset 目录，确认无引用后删除。

## 四、结论

§1（version=5 binary GDS regen）已由 concurrent session 完成全清。剩余 16 个 gate flag 中，**真实 active 债仅 6 个 A 类 case**（check.py writer bug，§3 多轮），**10 个为 gate FP**（SVRF 命令过匹配 + text-mock + 非 GDSII 解析对象）。gate 自身有 2 处 FP 规则待修（同 r2402 SNAME FP 性质）。fixture-norm 债务已从「14 条非标」收敛到「6 条 check.py writer 重写 + 2 处 gate 规则收窄」，路径清晰。

AUDIT 47 轮恒定不重审 · .75 未触（纯静态文件 triage）。
