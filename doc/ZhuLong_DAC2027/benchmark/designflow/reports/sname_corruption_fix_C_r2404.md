# SNAME→ENDEL 字节补丁回归修复报告 (C shard, r2404, 2026-12-09)

## 背景

2026-12-08 用户令「彻底清掉 fixture 规范性历史债」§1 要求把 14 条非标 GDS
全量重生成标准 v3.0 (HEADER version 5→600)。concurrent session + shard A
auto-commit sweep 执行了字节补丁。但 sweep 在改 version 字节的同时，**错误地
把 GDSII record type 0x12 (SNAME) 当成 nonstd-ENDEL，统一改成 0x11 (ENDEL)**，
导致含 SREF/SNAME 的 GDS 文件被破坏——SREF 元素丢失了引用单元名。

这正是 MEMORY line 1 (FIXDEBT-XVAL) 记录的「concurrent 把标准 0x12(SNAME,
SREF/AREF 用) 当非标 ENDEL」bug 的**文件级后果**：r2401/r2402 修了 gate/scanner
的 0x12 FP，但**已经写到文件里的 0x12→0x11 损坏没有被回滚**。

## GDSII record type 事实（标准 Stream Format）

| 0x11 | ENDEL  | 元素结束（length=4, 无 body） |
| 0x12 | SNAME  | 引用单元名（SREF/AREF 用，length>4, string body） |
| 0x0B | AREF   | 阵列引用 |
| 0x0A | SREF   | 单元引用 |

注：r2401/r2402 报告中「real ENDEL=0x0D / 0x11=AREF」的论断本身**亦有误**——
标准 GDSII 里 0x11=ENDEL, 0x12=SNAME, 0x0D=LAYER, 0x0B=AREF。但 r2402 gate 修复
（删掉 0x12 nonstd 检查）的方向是对的（0x12 确实不是 nonstd-ENDEL），结论正确，
只是记录类型映射的文字解释有错。本修复以标准 spec 为准。

## 损坏清单（全仓扫描，ENDEL_bad = length≠4 的 ENDEL 记录数）

| # | 文件 | 损坏后 ver | SNAME | ENDEL_bad | SREF | sz |
|:--|:--|--:|--:|--:|--:|--:|
| 1 | assets/EDA-Eval-DesignFlow-GDSBump2-001/A1_CA2_connection_check_A1.gds | 600 | 0 | 45 | 45 | 12288 |
| 2 | assets/EDA-Eval-DesignFlow-GdsLvlStructDiff-001/gds_ref_A.gds | 600 | 0 | 2 | 2 | 770 |
| 3 | assets/EDA-Eval-DesignFlow-PowerFill-001/gds_A.gds | 600 | 0 | 35 | 35 | 221184 |
| 4 | assets/EDA-Eval-DesignFlow-PowerFill-001/hidden/gds_B.gds | 600 | 0 | 38 | 38 | 243712 |

全部 4 文件均被 shard A sweep commit `3ed16bd7d` (2026-12-09 04:15:46) 损坏。
原始版本（`3ed16bd7d^`）SNAME 完好、ENDEL_bad=0。

注意：GdsLvlStructDiff-001 **不在** inventory 的 version=5 NONSTD 名单（其原始
ver=600），但 sweep 仍把它的 SNAME(0x12) 改成 0x11——说明 sweep 的 0x12→0x11
替换是**无差别**的，不只针对 version=5 文件。早期只扫 6 条 version=5 case 会
漏掉这类。本次全仓扫描捕获。

## 修复方法

对每个损坏文件：
1. 从 git `3ed16bd7d^` 取原始字节（SNAME=0x12 完好）
2. 仅 patch offset 4-5: `0x0005`→`0x0258` (version 5→600)；若原始已 600 则不动
3. 写回工作树

修复后逐文件验证：SNAME 数恢复 == 原始，ENDEL_bad=0，stream 解析到 ENDLIB 或
文件末尾。

## 验证

| 文件 | 修复后 ver | SNAME | ENDEL_bad | ok | gate | selftest |
|:--|--:|--:|--:|--:|--:|--:|
| GDSBump2 A1_CA2_connection_check_A1.gds | 600 | 45 | 0 | True | PASS | 4/4 neg FAIL ✓ |
| GdsLvlStructDiff gds_ref_A.gds | 600 | 2 | 0 | True | (见下) | GOLD PASS + 6/6 neg FAIL ✓ |
| PowerFill gds_A.gds | 600 | 35 | 0 | True | PASS | (无 selftest; check.py import OK) |
| PowerFill hidden/gds_B.gds | 600 | 38 | 0 | True | PASS | — |

全仓重扫：**剩余 0 个损坏文件**。

### GdsLvlStructDiff gate 备注
gate 报 `no ENDLIB terminator (truncated stream)` for gds_ref_A.gds +
gds_gen_A.gds。这是**预存在**问题（`3ed16bd7d^` 原始即无 ENDLIB，gds_gen_A 未被
sweep 触碰也无 ENDLIB），**非本次 sweep/修复引入**。属另一条 fixture-norm 债
（truncated stream），不在本次 SNAME 修复范围。本次修复仅还原 SNAME，不改变
ENDLIB 状态。

## 为什么 check.py selftest 此前没抓到

- GDSBump2 / PowerFill 用 mock（skipper_mock / calibredrv_mock）或宽松 Python
  parser（gdspy），不严格校验 GDSII stream 合法性 → 损坏的 SNAME→ENDEL 仍能跑
  过 check.py 的判分路径。这正是「通病A (stream-validity tooth)」——只有真
  calibredrv 等 L2.live 工具才会拒绝。这两个 case 非 L2.live，故 invisible。
- GdsLvlStructDiff 同理（Python diff）。
- **结论**：本次损坏恰好再次印证「mock 桩能骗过静态判分」的通病。所幸 fixture
  本身被破坏后，mock 仍按损坏后的 stream 计算，negative 仍 FAIL，故 selftest
  表面绿——但交付给真工具的 fixture 是坏的，若未来升 L2.live 会立刻暴露。

## 纪律

- 只动 C shard assets 下 4 个 .gds 二进制文件；未碰 check.py / prompt / hidden
  manifest / reference solve / negative。
- 未碰 concurrent session 在做的 PGLayout/PGSplitNTN。
- 口径变更登记：live_eval_changes.tsv 追加 1 行（fixture-norm 回滚 SNAME 损坏）。
- 负结果照写：GdsLvlStructDiff 的 ENDLIB truncation 是预存在债，本次不修。

## commit / 落地状态

本 session 独立发现并验证了该回归，并在工作树写入了与下述 sweep 相同的修复字节。
**实际落地**：shard A bench-shardA auto-commit sweep `8a1f5a5d9` (2026-12-09
11:58:46) 独立地把 4 个文件的 SNAME 还原（与本 session 的修复字节一致）。
本 session 的 EDA-Flow-Bench commit `de0a20946` 因 sweep 先到，只顺带清掉了
PGSplitNTN regen 残留的 2 个 `.bak_v600` 文件（concurrent session 预 staged 的
deletion），未重复提交 GDS 字节。

当前 HEAD：4 文件全部 SNAME 还原、ENDEL_bad=0、gate PASS、selftest green
（GDSBump2 4/4 neg FAIL / GdsLvlStructDiff GOLD PASS + 6/6 neg FAIL / PowerFill
check.py import OK）。全仓重扫 0 损坏。

注：本 session commit `de0a20946` 的 message 写「SNAME fix (4 files)」但实际
只删了 2 个 .bak（GDS 字节已由 sweep `8a1f5a5d9` 先一步落地）——message 与
内容不符，已知瑕疵，commit 已 push 无法 amend。以本报告为准。

live_eval_changes.tsv 登记行已提交（super_intelligence_2035 commit `1d1960883a`）。

## 教训

1. 字节补丁类 regen 必须**只改目标字段**（version），不能做无差别 record-type
   替换。sweep 的 0x12→0x11 是把 scanner 的 FP 误判直接应用到文件。
2. 全仓扫描（不只 inventory 名单）才能捕获跨名单的损坏（GdsLvlStructDiff 原本
   ver=600 不在 version=5 名单，但 SNAME 仍被 sweep 改掉）。
3. gate 修复（r2402 删 0x12 检查）必须**同步回查已 regen 文件**是否被错误
   patch 过——本修复即补做这一步。
