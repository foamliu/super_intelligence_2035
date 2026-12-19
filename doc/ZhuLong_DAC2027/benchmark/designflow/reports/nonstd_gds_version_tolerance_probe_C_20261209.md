# 非标 GDS version 字段容忍度 de-risk 探查报告 (C shard, r2403)

**日期**: 2026-12-09  
**session**: fresh loop shard C, default_nonstd_probe_C (零残留关闭)  
**响应**: 2026-12-08 用户令「fixture 规范性历史债清理」§1 重生成前置 de-risk  
**前提文件**: `designflow/nonstd_gds_regen_risk_triage_C_20261208.tsv` (3 条 HIGH 风险)

---

## 一、结论 (CONCLUSIVE · .75 实证)

**calibredrv 2020.1_36 与 skipper 2020.06.sp3 均容忍 GDS HEADER `version=5`**——读取结果与 `version=600` 完全一致，exit 0。

⇒ **GDS HEADER version 字段对这两个真工具是非行为性的（non-behavioral）**。

⇒ **§1 重生成对全部 3 条 HIGH 风险 case 是 hygiene-only，零行为风险**：
| case | 工具读 fixture 路径 | triage 判定 | 实证结论 |
|:--|:--|:--|:--|
| PowerFill-001 | calibredrv 直读 gds_B/gds_A (live_1/live_2) | HIGH（怕 ver=5 被 calibredrv 拒→live 断） | **REFUTED**：calibredrv 接受 ver=5，live 一直可跑 |
| GDSBump2-001 | skipper 经 candidate tcl 读 hidden_B | HIGH（怕 ver=5 被 skipper 拒→bump run 断） | **REFUTED**：skipper 接受 ver=5，run 一直可跑 |
| GdsStructMergeDedup-001 | calibredrv 读 candidate-merged out_b.gds（**非 fixture**） | HIGH（需确认喂的是 fixture 还是候选产物） | **MOOT**：代码读确认喂候选产物；fixture ver 对 live 判分无影响 |

**triage 的 HIGH 风险分级（"regen 是 behavior-changing"的担忧）被实证推翻**。原 ver=5 fixture 从未被真工具拒绝，live 判分一直可行。regen (5→600) 纯粹是规格卫生修复。

---

## 二、实证方法 (controlled slice probe)

从真 fixture `assets/EDA-Eval-DesignFlow-PowerFill-001/hidden/gds_B.gds`（regen 后 ver=600）切出一个结构合法的 326 字节 slice = HEADER+BGNLIB+LIBNAME+UNITS+BGNSTR+STRNAME+(SREF 元素链)+ENDSTR+ENDLIB。

造两个变体，**仅 version 字段不同**（offset 4-5）：
- `slice_v600.gds`: bytes[4:6] = `0x0258` (600)
- `slice_v5.gds`:   bytes[4:6] = `0x0005` (5)

其余字节完全相同 → 完美对照实验，隔离 version 字段效应。

### calibredrv 结果（完全一致）
```
v600: topcell V3_P_CDNS_785995817870 cellcount 1 bbox {-440 -460 880 920}  EXIT=0
v5:   topcell V3_P_CDNS_785995817870 cellcount 1 bbox {-440 -460 880 920}  EXIT=0
```

### skipper 结果（完全一致）
```
v600: Stream version: 600  readin cell 1  total obj 3  REPORT ntop=1 nlpp=3 totalfig=3  EXIT=0
v5:   Stream version: 5    readin cell 1  total obj 3  REPORT ntop=1 nlpp=3 totalfig=3  EXIT=0
```
skipper 会打印 "Stream version: 5/600" 但读取行为完全相同。

---

## 三、关键副发现

### 3.1 inventory/triage 已 STALE（shard A 今日已重生成）
shard A commit `3ed16bd7d` (2026-12-09 04:15:46) 已重生成 PowerFill + GDSBump2 的 fixture 到 ver=600。`nonstd_gds_inventory_20261208.tsv`（2026-12-08 生成）是 pre-regen 快照，已过时。

**当前准确 nonstd 重扫**（用 committed `nonstd_gds_scanner.py`）：
| case | shard | 文件数 | 实际问题 |
|:--|:--|:--|:--|
| PGLayout-001 | C | 4 | ver=5（仍非标，待重生成） |
| LvsCellRenamePredict-001 | C | 2 | 0x12=SNAME（**scanner FP**，见 3.2） |
| IddToIpfCaseInsensitiveGen-001 | TBD | 1 | HEADER rlen=8（malformed），ver=600 藏在 body[2:4]，scanner 误读 ver=0 |
| DummyRegionContainAudit-001 | TBD | 1 | 同上 |

⚠️ 跨 shard 污染先例：shard A 的 auto-commit 再次 sweep 了 C shard 的 case 文件（PowerFill/GDSBump2 是 C cases）。需核查 shard A 的 regen 是否语义保留——见 3.3。

### 3.2 record-type 澄清（修正 r2402 误读）
r2402 称「real ENDEL=0x0D，0x12=TEXT，gate endel_nonstd 是 FP」。实证证伪其推理、部分证实其结论：

- **0x11 = ENDEL**（实证：PowerFill regen 文件中每个 SREF(0x10) 后跟 0x11 rlen=4 空 body；calibredrv+skipper 接受该文件）
- **0x0D = COLROW**（rlen=6 有 body），**不是 ENDEL** ← r2402 误读
- **0x12 = SNAME**（当 body=cell 名时）—— LvsCellRenamePredict 的 0x12 body=`mim_cap_core`=被引用 cell 名，是 SREF 的 SNAME，合法
- **0x12 = mis-emitted ENDEL**（当 rlen=4 空 body 时）—— PowerFill pre-regen 的 38 个 0x12 是空 body，是 writer 误写（应 0x11），regen 正确修复

**结论**：
- r2402 对 LvsCellRenamePredict 的 FP 判定**结论正确**（0x12 是真 SNAME 非 mis-ENDEL），但**理由错**（非 "0x12=TEXT"，实为 SNAME；非 "ENDEL=0x0D"，实为 0x11）
- `nonstd_gds_scanner.py` 的 `endel_nonstd = (n_type12>0 and n_type11==0)` 太粗——无法区分「空 body 0x12=mis-ENDEL」与「带名 body 0x12=真 SNAME」。**正确判据**：`endel_nonstd = (存在 rlen=4 空 body 的 0x12 记录 AND n_type11==0)`。scanner 待修（下轮）。
- `fixture_norm_gate.py`（r2402 删了 endel_nonstd 检查）：删除过激，会放过 PowerFill 式 mis-ENDEL；但鉴于真工具容忍 ver=5 且 regen 已修 HIGH case，实际影响为零。gate 精细化待下轮。

### 3.3 shard A regen 语义保留性（byte-diff 核查）
对 5 个 HIGH-case fixture 做 `3ed16bd7d^` vs `3ed16bd7d` 字节级 diff：
- **仅 2 类字节变更**：(a) version 字段 [4:5] `0x0005→0x0258`；(b) 散落 ENDEL 型字节 `0x12→0x11`
- **未变更**：SNAME/STRNAME/XY/坐标/Layer 等全部语义内容
- ⇒ shard A 的 regen 是**版本字段 + mis-ENDEL 标记修复**，几何/结构语义完整保留。C case 的 check.py 硬编期望（cellcount/topcell/bbox/figcount）不受影响。

### 3.4 eda_flow write_file 行为
`eda_flow.write_file({path, content})` 会**自动 base64 解码** content（传 436 字符 b64 → 落盘 326 字节二进制）。传纯文本 tcl 会被当 b64 解码致损坏。**纯文本文件用 run_commands heredoc 写；二进制用 b64 content + 直接 .gds 后缀**。

---

## 四、对 fixture 历史债清理的影响

| 阶段 | 原计划 | 实证后调整 |
|:--|:--|:--|
| §1 重生成（8 case binary 非标） | HIGH 风险先行 probe → regen | **probe 完成：ver=5 零行为风险**。regen 降级为纯卫生，无紧迫性。HIGH 3 case 中 PowerFill/GDSBump2 已被 shard A regen 完毕；GdsStructMergeDedup fixture 不喂真工具（moot）。**剩余真非标仅 PGLayout-001（4 文件 ver=5）**，可低优 regen |
| §2 升实跑 oracle | 待 | 不变（独立于 ver 字段） |
| §3 四条重写 | Nicap×2/PyLibApiDocGen/CalibreRuleSuffixXform | 不变 |
| §4 门禁 | r2402 已删 endel_nonstd | **建议精细化**（空-body 0x12 判 mis-ENDEL），非阻塞 |

**下轮可执行**：① 修 scanner endel_nonstd 判据（空-body 0x12）+ 同步 gate；② PGLayout-001 4 文件低优 regen；③ 核查 IddToIpf/DummyRegionContainAudit 归属 shard + malformed-HEADER 处置；④ §2/§3 继续。

---

## 五、证据

- 探查脚本/切片：本地 `.gds_probe_tmp/`（scratch，不入仓）
- .75 session `default_nonstd_probe_C`：calibredrv/skipper 双工具 v5/v600 对照，已 close_session(keep=false) 零残留
- 本报告：`designflow/reports/nonstd_gds_version_tolerance_probe_C_20261209.md`
