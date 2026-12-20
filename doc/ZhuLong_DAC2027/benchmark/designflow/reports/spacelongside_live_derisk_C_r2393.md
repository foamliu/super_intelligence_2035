# SpaceLongSideNotConnectGen-001 LIVE-ONLY-C de-risk — r2393 (C shard)

**Date**: 2026-12-08 · **Verdict**: NA-CONFIRMED (calibre 1nm precision < case checkStep) · **0 落库**

## 0. 候选定位

SpaceLongSideNotConnectGen-001 (physical_verify/drc_pattern_space_longside, L1-only, in 43-case re-audit pool). 候选 = DRC QA pattern **生成器** (输出 4 个 pattern JSON: 2 good gap=value + 2 bad gap=value-checkStep)。

**tongbing-A gap 确认**: 18 static conds 全跑 hidden config_b → B-memoriser 硬编 B 的 4 pattern (B.value/B.lay2size/B.layers) 过全 18 static (cond5/8/10/12/16/17/18 全 ✓ B 值)。静态层无法区分真生成器 vs B-memoriser → 有 LIVE-ONLY-C 升级空间。

## 1. 拟用 tooth (LIVE-ONLY-C, calibre -drc 生成器验证)

judge 持 hidden config C (token-disjoint from A/B), 跑候选 → patterns_C.json → judge 侧转 GDSII (master/other rects) → real `calibre -drc` SPACE rule (threshold=C.value) → 断言 good pattern cells=0 violation / bad pattern cells>=1 violation。B-memoriser (硬编 B) 在 C 上输出 B 的 gap → B.value != C.value → good pattern 误触 violation → FAIL。

## 2. .75 实测 (session designflowC_r2393-probe_SpaceLongSide-probe_0, 已零残留关闭)

### 2.1 工具盘存 GREEN
- calibre 2020.1_36.18 @ /apps/mentor/calibre/2020.1_36/...
- `gdspy` Python lib 可用 (本想用来生成 GDSII)

### 2.2 gdspy-generated GDS 与 calibre UNITS 不兼容 (REFUTE)
用 gdspy(unit=1e-6, precision=1e-10 或 2.5e-10) 生成 GDSII + LAYOUT PRECISION 4000/10000:
- calibre 无 "precision not consistent" 错 (编译过)
- 但 **WIDTH < 0.05 on 0.01um narrow rect → 0 violations** (应 ≥1)
- **EXT m_a m_b < 0.12 on gap=0.10um → 0 violations** (应 ≥1)
- 所有 DRC check 恒 0 violation → gdspy UNITS 字节被 calibre 误读, 坐标尺度错位

**结论**: gdspy 生成的 GDS UNITS 与 calibre 不兼容, 不能用 gdspy 生成 calibre 可用的 GDSII。必须用 r2388 手写 GDSII (struct.pack + AF-proven UNITS bytes)。

### 2.3 r2388 AF-proven UNITS → calibre 内部精度 = 1000 (1nm)
读 `reference/EDA-Eval-DesignFlow-DrcResultsItemCollect-001/gen_live_gds.py`:
- UNITS bytes: UU=9.5367431640625e-10, MM=8.271806125530277e-34 (copy from strmout-produced AF_invMx2.gds)
- 注释明示: "internally uses precision 1000, so 0.080um -> 80 DB, 0.050um -> 50 DB"
- 即 calibre 可用精度天花板 = **1 nm (1000 db/um)**

### 2.4 致命: case checkStep (0.1-0.2 nm) < calibre 1nm 精度
- config_a: checkStep=0.0001 um = 0.1 nm
- config_b: checkStep=0.0002 um = 0.2 nm
- bad pattern gap = value - checkStep = 0.12 - 0.0002 = 0.1198 um
- calibre precision 1000: 0.12 um = 120 db, 0.1198 um = 119.8 → round 120 db
- **good (120 db) 与 bad (120 db) 在 calibre 1nm 精度下不可区分** → bad pattern 不触发 SPACE violation → "assert bad>=1 violation" 对正确候选也 FAIL → live tooth 不可用

## 3. 结论: NA-CONFIRMED

SpaceLongSideNotConnectGen-001 的几何精度 (checkStep 0.1-0.2 nm) 低于 calibre 在 .75 的可用精度 (1 nm), real `calibre -drc` 无法区分 good (gap=value) 与 bad (gap=value-checkStep) pattern → LIVE-ONLY-C tooth 不可行。r2182-era NA 旧判 (purePython-generator) 在 LIVE-ONLY-C lens 下**仍成立**, 但理由更新为 "calibre 精度天花板不足" (非单纯 purePython)。

## 4. 可复用发现 (供后续候选筛选)

1. **gdspy GDS UNITS 与 calibre 不兼容** → GDS-based live tooth 必须用 r2388 手写 GDSII (struct.pack + AF-proven UNITS), 不能用 gdspy。
2. **calibre .75 精度天花板 = 1 nm** (r2388 UNITS, precision 1000) → 任何 case 的几何量 (gap/width/step) 若 < 1nm, calibre -drc LIVE-ONLY-C tooth 不可行。筛选候选时先查 checkStep/value 量级。
3. **EXT self-copy (EXT L Lcopy) 不触发** → intra-layer spacing 需把两 shape 放不同 GDS layer 再 EXT L1 L2, 或用其他 SVRF 操作。
4. **calibre SVRF 语法要点** (r2385/r2388 proven): `LAYOUT SYSTEM GDSII` (非 GDS), `LAYER MAP <gds> DATATYPE 0 <cal_num>` + `LAYER <name> <cal_num>`, width=`layer WITH WIDTH < val`, inter-layer space=`EXT L1 L2 < val`, 无 trailing bare `DRC`, `DRC SUMMARY REPORT` (非 FILE)。
