# VssPunchRuleGen-001 — SVRF 语法病害核查探针 (r2163, 2026-12-06)

> **目的**：核验 MEMORY r2159「VssPunchRuleGen-001 likely 同病（同 ViaFillSvrfGen 虚构 DFM SPEC FILL 花括号/FILL MODE 语法）」假设。
> **结论：假设被推翻（REFUTED）。VssPunchRuleGen-001 已使用真实 SVRF 语法，非虚构语法病害 case。**

## 0. 核查方法
读 `reference/EDA-Eval-DesignFlow-VssPunchRuleGen-001/golden_B.rule`（候选需复刻的金标准 deck）
+ `golden_solution.py`（reference 生成器）+ `check.py` 16 条断言 + `assets/.../hidden/config_B.json`。

## 1. golden_B.rule 实测语法核查（逐要素对照 r2162 钉死的真 Calibre 语法）

| r2162 钉死的真语法要素 | golden_B.rule 是否符合 | 原文 |
|:--|:--|:--|
| `LAYER MAP <gds> DATATYPE <dt> <id>`（非三数字） | ✅ | `LAYER MAP 88 DATATYPE 0 8801 LAYER M1_drawing 8801` |
| 命名层声明 `LAYER <name> <id>`（非 `name = LAYER id`） | ✅ | 内联在 LAYER MAP 行（`LAYER M1_drawing 8801`） |
| `DFM SPEC FILL SHAPE <s> RECTFILL 0 0 <W> <H> STEP <Sx> <Sy>` | ✅ | `DFM SPEC FILL SHAPE "vss_via" RECTFILL 0 0 0.06 0.08 STEP 0.15 0.15` |
| `DFM SPEC FILL <f> INSIDE OF LAYER <cand> FILLSHAPE OUTPUT <o> "<s>" AUTOROTATE` | ✅（无 AUTOROTATE，但 FILLSHAPE OUTPUT 在）| `DFM SPEC FILL vss_punch INSIDE OF LAYER via_region FILLSHAPE OUTPUT "vss_via_gen" "vss_via"` |
| `<result> = DFM FILL <fillname>` | ✅ | `V1_hole = DFM FILL vss_punch` |
| DRC/DFM RDB GDS 包在 `<check_name> { ... }` 命名块 | ✅ | `out_put { DFM RDB GDS "..." M1_vss 88 0 ... APPEND _vss_punched }` |
| `CONNECT ... BY ...` 连接语义 | ✅ | `CONNECT M1_drawing M2_drawing BY V1_drawing` |
| `NET "<name>"` 网提取 | ✅ | `M1_vss = M1_drawing NET "vss!"` |
| `SIZE ... BY -<enc>` 精度坑（NUM8） | ✅ **规避** | deck 显式 `PRECISION 2000`，`SIZE ( M1_vss AND M2_vss ) BY -0.003` → 0.003×2000=6 DBU 整数，不触发 NUM8（与 ViaFillSvrfGen 默认 precision 1000 + 0.0025=2.5DBU 的坑不同） |

**虚构语法要素（ViaFillSvrfGen 病害标志）在 golden_B.rule 中 0 命中**：
- ❌ 无 `FILL MODE FILL_OPEN_AREAS`
- ❌ 无 `{ WINDOW ... { WINDOW SIZE/STEP ... } }` 花括号块
- ❌ 无 `WINDOW cand THRESHOLD`

## 2. check.py 16 断言核查
check.py 的 16 条断言（a-p）已**断言真实语法要素**：
- (i) `DFM SPEC FILL SHAPE "vss_via" RECTFILL 0 0 <w> <h>`（真语法）
- (j) `STEP <px> <py>`（真语法）
- (l) `FILLSHAPE OUTPUT "vss_via_gen" "vss_via"` + `V1_hole = DFM FILL vss_punch`（真语法）
- (m) `out_put { DFM RDB GDS ... }`（命名块，真语法）
- (f) `LAYER MAP` for M1/V1/M2（真语法）

即 check.py **不会**对虚构花括号语法判 PASS（与 ViaFillSvrfGen 旧 check.py 断言 `FILL MODE FILL_OPEN_AREAS` + `WINDOW SIZE/STEP` 的病害截然不同）。

## 3. 结论与处置
- **VssPunchRuleGen-001 不是虚构 SVRF 语法病害 case**。reference 生成器 + check.py 均已基于真 Calibre 语法。
- **不需要 reference 重写**（与 ViaFillSvrfGen 不同）。
- **L2.live 升级路径 = check_live-only 增量**（非侵入包装：原 check → `_check_static_impl` + `check_static` 收口 + `check_live(sess)` + `judge_layers [L0,L1]→[L0,L1,L2.live]`）。
- **check_live 设计**（下轮实现）：
  1. 提取候选 `gen_vss_punch_rule.py` from submit.zip
  2. 在 .75 用 python3 stdlib 合成最小 GDSII（结构 `pwr_top` + box on M1 gds88/0 + box on M2 gds91/0 + box on V1 gds90/0 + **TEXT 记录 "vss!"** on M1_pin 88/251 + M2_pin 91/251，因 `NET "vss!"` 需 text ATTACH 到 pin 层做网识别）
  3. 把合成 GDS 写到 config_B.gds_in 路径（或 sed 替换 out_B.rule 的 LAYOUT PATH）
  4. 跑候选生成器 on config_B → out_B.rule
  5. `calibre -drc -turbo -hier out_B.rule` → 断言：(r) 退出码非编译错（无 SYN8/SYN1/INP1/OLS1/LAY5/LOC2/NUM8）；(s) out_gds 文件由 DFM RDB GDS 产出；(t) B2 config 同样 compiles 且 STEP/size 随 B2 变（杀硬编码 A）；(u) live_neg = emit 虚构花括号 `FILL MODE FILL_OPEN_AREAS { ... }` stub → 必编译 FAIL
  6. 工具缺失 → env_skip（WARN），不阻塞 check_static
- **难点**：GDSII TEXT 记录合成（比 ViaFillSvrfGen 纯 box 合成多一层 texttype/string 编码），需 .75 实测验证网识别是否生效。
- **预算**：独立 dedicated 40min 周期（GDS-text 合成 + check_live + .75 自验 + 3-way sha + 登记）。

## 4. LIVE-UPGRADE pending 列表修正（r2159 → r2163）
| case | r2159 假设 | r2163 核查结论 | 待办 |
|:--|:--|:--|:--|
| ViaFillSvrfGen-001 | 虚构 SVRF 语法 | ✅ 确认（r2159/r2160 实测 SYN8） | reference 重写 + check.py 重写 + check_live（r2162 已全去风险） |
| VssPunchRuleGen-001 | likely 同病待验 | ❌ **推翻**：已用真语法 | check_live-only 增量（不需重写 reference） |

即：需 reference 重写的病害 case = **1 条**（ViaFillSvrfGen-001），而非 2 条。VssPunchRuleGen-001 是干净的 check_live-only 升级候选。

## 5. 本轮处置
- 未触任何 case JSON / check.py / reference（纯探针）。
- 推翻 r2159 假设，精简 pending 列表。
- 体积 ~4KB。
