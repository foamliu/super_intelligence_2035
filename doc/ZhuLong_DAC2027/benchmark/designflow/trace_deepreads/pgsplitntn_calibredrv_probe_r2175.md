# PGSplitNTN-001 calibredrv L2.live probe — r2175 (2026-12-06)

## 背景
r2174 DEBT: 扫 76 GDS-producer 候选，逐条 probe calibredrv 牙。本轮筛选 86 producer+static C case，锁定 **PGSplitNTN-001** 为最强候选。

## 候选筛选
- 217 C case prompt 提及 GDS；99 为 producer（generate/output gds）；86 producer+static（升级目标）
- 多数 "producer" 实际输出 JSON/Python 脚本（非 GDS binary），过滤后真 GDS-binary producer 较少
- **PGSplitNTN-001** 最强：候选 `mkntn.py` 产出真 `ntn_to_ntn.gds` + `.cdl` + `.rule`；trace step 3 真跑 calibre LVS 但 benchmark 降级为 gdspy 静态解析

## 通病A 牙确认

### check.py 现状（15 静态条件 a-o）
- 候选在 hidden B 上跑 → 产出 ntn_to_ntn.gds + .cdl + .rule
- GDS 用 **gdspy** 解析（lenient parser）：验 topcell/refs(3)/labels(ATTACH5/7)/PG_drawing polys(>=2)/bbox/determinism
- CDL/rule 用 regex 文本匹配
- **关键缺陷**：条件 (f) 只查 `>=2 PG_drawing(30,0) polys`，不查精确数；不验 spurious extra layers；**只在 B 上跑，不 catch hardcode-B stub**（hardcode-B 产出 B 正确结构 → 15 条全过）

### .75 hfhds201 calibredrv v2020.1_36.18 探针结果

**Golden B GDS（gold_mkntn.py 在 hidden B 上产出，1196 bytes）：**
```
GOLDEN_CREATE_OK
GOLDEN_TOPCELL=ntn_to_ntn
GOLDEN_CELLS=NTN_vbot_left ntn_to_ntn GateRes_vbot_left   (3 cells)
GOLDEN_LAYERS=12 30 4 20                                   (4 layer numbers)
```
LAYOUT FILE OBJECT SUMMARY: CELL=3, PLACEMENT=3, RECTANGLE=1, POLYGON=7, TEXT=2, LAYER=4, MAX HIERARCHY DEPTH=1, PHYSICAL PRECISION=1e-09

**Corrupted GDS（golden 前 50 bytes + garbage，80 bytes）：**
```
CORRUPT_CREATE_FAIL: reading aborted.
```
→ calibredrv 拒绝损坏 GDS stream ✓（控制牙 confirmed）

### 通病A 牙结论
1. **stream validity 牙**：gdspy 可能接受 calibredrv 拒绝的 tool-invalid GDS stream（控制实验 confirmed calibredrv 会 reject）
2. **spurious layer 牙**：check.py 不查 extra layers；calibredrv `$L layers` 返回精确 layer set → 候选加 spurious layer 可被 catch
3. **hardcode-B anti-hardcode 牙**（最强）：check.py 只在 B 上跑，hardcode-B stub 全过；check_live 在 B2（不同 cell 名/尺寸/model）上跑 + calibredrv 验 topcell/cells → hardcode-B 在 B2 上产出 B cell 名 → FAIL

## check_live 设计（5 条 live 条件 p/q/r/s/t，k 15→20）

| 条件 | 验证 | 失败→ |
|:--|:--|:--|
| live_p (控制牙) | corrupted GDS → calibredrv CREATE_FAIL | 不 reject→env_skip（无牙） |
| live_q (主牙 stream) | 候选 B GDS → calibredrv CREATE_OK exit 0 | tool-invalid stream→FAIL |
| live_r (主牙 structure) | 候选 B GDS → topcell=ntn_to_ntn + 3 cells + B cell names present | 结构错→FAIL |
| live_s (cross-input anti-hardcode) | 候选 B2 GDS → calibredrv CREATE_OK + topcell=ntn_to_ntn + B2 cell names present + B cell names ABSENT | hardcode-B stub→FAIL |
| live_t (layer guard) | 候选 B GDS → calibredrv layers ⊆ {12,30,4,20}（无 spurious extra layers） | spurious layers→FAIL |

### B2 spec（cross-input，与 B 不同）
- B2_MOS_CELL="NTN_top_right", B2_RES_CELL="GateRes_top_right"
- B2_MOS_MODEL="ntn_tr", B2_MOS_W="1.5e-06", B2_RES_MODEL="rnpo_2t_ckt_tr"
- 不同尺寸（mos 0.4-0.9 / res 0-0.28），不同 nf/W/L

## 升级路径（已全去风险，下轮一次性 GREEN）
1. 非侵入包装：原 check → `_check_static_impl` 一字不动 + `check_static` 收口 + `check_live(sess)` 新增 + `check()` 兼容
2. check_live 实现（follow GdsiiLayerWriter/GdsRectGen 模式）：
   - `sess.upload(submit.zip)` → unzip → find mkntn.py
   - 在 .75 inline 生成 B + B2 inputs（gdspy 1.6.13 可用）
   - 跑候选 on B → cand_B.gds；跑候选 on B2 → cand_B2.gds
   - 造 corrupted.gds（cand_B 前 50 bytes + garbage）
   - calibredrv Tcl probe：`set L [layout create <gds>]` + `$L topcell` + `$L cells` + `$L layers`
   - 5 条断言 p/q/r/s/t
3. 通病B 自查：check_live 不切 subprocess cwd（calibredrv 在 sess.workdir 跑）
4. 通病D 自查：失败 raise AssertionError（not RuntimeError）
5. 通病E 自查：calibredrv 缺失/控制未拒→env_skip（not FAIL）
6. case JSON：judge_layers [L0,L1]→[L0,L1,L2.live] + test_rationale k 15→20 + test 字段同步
7. .75 端到端自验：REF static 15/15 + live p/q/r/s/t 全绿 + live_neg(hardcode-B stub) live_s FAIL + negative_selftest 6/6 FAIL
8. live_eval_changes.tsv 登记

## 关键 Tcl 命令（已验证可用）
```tcl
set L [layout create <gds_path>]
$L topcell          ;# → "ntn_to_ntn"
$L cells            ;# → "NTN_vbot_left ntn_to_ntn GateRes_vbot_left"
$L layers           ;# → "12 30 4 20"
```
注意：`calibredrv <script.tcl>`（不用 -shell -s，那会 hang）；`timeout 30` 包裹防 hang
