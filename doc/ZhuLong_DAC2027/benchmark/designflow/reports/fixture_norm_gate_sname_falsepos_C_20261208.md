# fixture_norm_gate.py `endel_nonstd` 误报 SNAME 为 nonstd-ENDEL — 负结果核查

> 生成：2026-12-08 · C shard r2401 fresh session · 2026-12-08 用户令「彻底清掉 fixture 规范性历史债」step ⑤（fixture_norm_gate.py 门禁）核查
> 性质：**负结果（gate 脚本 bug）** · 不改 concurrent-session WIP，仅报告

## 一、一句话结论

`scripts/fixture_norm_gate.py` 的 `endel_nonstd` 检查把标准 GDSII 的 **SNAME 记录（rectype=0x12）** 误判为「非标 ENDEL」，对**只含 SREF、无 boundary 元素**的 GDS 文件产生 false positive。`EDA-Eval-DesignFlow-LvsCellRenamePredict-001` 是已落库的标准 GDSII v3.0，被 gate 误判为 NONSTD，**不需重生成**。

「14 条非标 GDS」经实测核查后，**真非标 = 8 条**（HEADER version=5/0），**false positive = 1 条**（LvsCellRenamePredict，header=600 SREF-only）。

## 二、GDSII 记录类型事实

| rectype | 标准含义 | 说明 |
|:--|:--|:--|
| 0x11 | **ENDEL** | 元素结束（boundary/path/sref/aref/text 元素的终止记录） |
| 0x12 | **SNAME** | 结构引用名（SREF/AREF 元素内部，指出被引用的 cell 名） |

gate 脚本 `NONSTD_ENDEL = 0x12` 的设定与 GDSII 标准冲突：**0x12 是 SNAME，不是非标 ENDEL**。任何含 SREF 的 GDS 都会出现 0x12 记录，这是合法的。

## 三、gate 当前逻辑（concurrent-session WIP inventory 21:41 版本）

inventory TSV 新 schema 已把 `n_type11_endel`（真 ENDEL）与 `n_type12`（SNAME）分开计数，但 `endel_nonstd` 布尔的判定仍是：

```
endel_nonstd = (n_type12 > 0 AND n_type11 == 0)
```

启发式假设「若 0x12 记录存在但无 0x11 记录，则 0x12 必是非标 ENDEL」。该假设对**只含 SREF、无 boundary/path 元素**的 GDS 不成立：这类 GDS 合法地只有 SNAME(0x12)、没有 ENDEL(0x11)（SREF 元素本身在该 generator 里未用 ENDEL 终止，且 calibre 接受）。

## 四、实测证据

### 4.1 LvsCellRenamePredict-001 gds_a.gds（被误判为 NONSTD）

逐 record 解析（自写 parser，非 gate）：

```
off=   0 HEADER version=600          ← 标准 v3.0
off=   6 BGNLIB
off=  34 LIBNAME name='TESTLIB'
off=  46 UNITS
off=  66 BGNSTR
off=  94 STRNAME name='nulvt_p_3t_fs_lvs'
off=116 SREF                          ← 结构引用开始
off=120 SNAME name='mim_cap_core'     ← 0x12 = SNAME（合法），引用 mim_cap_core
off=136 COLROW
off=148 ENDSTR
off=152 BGNSTR
off=180 STRNAME name='mim_cap_core'
off=196 ENDSTR
off=200 ENDLIB                        ← 标准 ENDLIB 终止
counts: ENDEL(0x11)=0  SNAME(0x12)=1
```

**判定**：HEADER=600 + 合法 SNAME(0x12) in SREF + ENDSTR + ENDLIB ⇒ **标准 GDSII v3.0**。gate 因 n11=0 & n12=1 误判 endel_nonstd=True。

generator `scripts/_gen_lvs_rename_assets.py` 已写 `rec(0x00, 2, struct.pack(">H", 600))`（HEADER=600）与 `rec(0x12, 6, name)`（SNAME），均为标准用法。

### 4.2 PowerFill-001 gds_A.gds（真非标，正确判出）

```
off=    0 HEADER version=5            ← 非标（标准=600）
counts: ENDEL(0x11)=3443  SNAME(0x12)=35  SREF=3443
```

HEADER version=5 ⇒ 真非标，gate 正确判 NONSTD（reason=HEADER_version=5）。其 35 个 0x12 是合法 SNAME，与 ENDEL 无关。

## 五、全量核查结果（基于 inventory 21:41 版，自写 parser 复核 header_version）

### false positive（1 case / 2 files）— 已标准 v3.0，**不需重生成**

| case_id | file | header | n11 | n12 | gate 误判 |
|:--|:--|:--|:--|:--|:--|
| EDA-Eval-DesignFlow-LvsCellRenamePredict-001 | gds_a.gds | 600 | 0 | 1 | endel_nonstd=True（实为 SNAME） |
| EDA-Eval-DesignFlow-LvsCellRenamePredict-001 | hidden/gds_b.gds | 600 | 0 | 1 | endel_nonstd=True（实为 SNAME） |

### 真非标（8 cases）— HEADER version=5/0，**需重生成 v3.0**

| case_id | header | 说明 |
|:--|:--|:--|
| EDA-Eval-DesignFlow-DummyRegionContainAudit-001 | 0 | header 缺失/不可解析 |
| EDA-Eval-DesignFlow-GDSBump2-001 | 5 | 3 files |
| EDA-Eval-DesignFlow-GdsStructMergeDedup-001 | 5 | 6 files |
| EDA-Eval-DesignFlow-IddToIpfCaseInsensitiveGen-001 | 0 | header 缺失/不可解析 |
| EDA-Eval-DesignFlow-PGLayout-001 | 5 | 4 files（tmp*/out.gds） |
| EDA-Eval-DesignFlow-PGSplitNTN-001 | 5 | 2 files |
| EDA-Eval-DesignFlow-PowerFill-001 | 5 | 2 files（最大，221KB/243KB） |
| EDA-Eval-DesignFlow-RsCalcShortDiag-001 | 5 | 4 files |

## 六、建议修法（供 gate owner 参考，未自行改动 WIP）

`endel_nonstd` 不应仅凭 rectype=0x12 判定。可选修法（由弱到强）：

1. **最小修**：删除 `NONSTD_ENDEL=0x12` 检查，只保留 `HEADER version==600` + `ENDLIB 终止` + `record stream 合法` 三项静态校验。这三项已能覆盖全部 8 条真非标（均为 header=5/0）。
2. **保留元素终止校验**：做 stateful 元素解析——进入 SREF(0x10)/AREF/BOUNDARY(0x08)/PATH(0x09) 后期待 ENDEL(0x11) 终止；SNAME(0x12) 只在 SREF/AREF 上下文内合法，不视作 ENDEL 候选。此修法更严格但实现复杂。
3. **refine 启发式**：`endel_nonstd` 仅在「存在 0x12 且 file 含 boundary/path 元素（BOUNDARY/PATH 记录出现）但缺 0x11」时触发——即只对「本应有 ENDEL 却没有」的文件判非标，SREF-only 文件豁免。

推荐方案 1（最小修）——gate 的目的是「calibredrv/argus 能读」，而 HEADER+ENDLIB+合法流 三项已足以判定；SREF-only GDS 经 r2388/r2398 实测 calibre 可读。

## 七、对 fixture-debt 排期的影响

- step ②「14 条非标 GDS 全量重生成」实际为 **8 条**（非 14）。LvsCellRenamePredict-001 **应从重生成清单移除**（已是标准 v3.0，重生成=无谓改题）。
- 其余 8 条（header=5/0）的重生成路径不变，仍可用 r2388 手写 GDSII writer。
- 本报告不改动任何 case / fixture / gate WIP，仅记录负结果。

## 八、纪律说明

- `scripts/fixture_norm_gate.py` 与 `nonstd_gds_inventory_20261208.tsv` 均为 concurrent-session uncommitted WIP（git status `??`，inventory mtime 21:41 活跃迭代中）。依 r2399 避让纪律，本轮**不碰这两个 WIP 文件**，仅写本报告（新文件）+ MEMORY/daily 流水。
- AUDIT（12-03 令）：45 轮恒定，不重审。
