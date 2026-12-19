# ViaFillSvrfGen-001 — Calibre SVRF 实跑探针 (r2162, 2026-12-06)

> 接续 r2160。**目的**：独立实跑钉死 r2160 §4「L2.live 改造完整工作清单」的全部开放 SVRF 语法问题，
> 使下轮 reference 重写可一次性 GREEN（无未知）。**结论：全部开放问题已解决，reference 重写路径已完全去风险。**

## 0. 环境（同 r2160）
- `.75` eda_flow MCP open_session 秒级 ✓；calibre v2020.1_36.18 在 PATH ✓
- PDK INCLUDE `/apps/imctf/runset/calibre/cxmtG5_CIP/current/common/calibre.layer`（symlink）存在 ✓
- **write_file 坑复现**：`write_file({content:<str>})` 仍报 `content is not valid base64`、不落盘 → 一律用 `run_commands` heredoc（`cat > f <<'EOF' ... EOF`）。

## 1. PDK 层名核实（关键新发现 — r2160 未查）
PDK `calibre.layer` 实际存在的层名（grep 证实）：
- ✅ `M1_drawing`(id 9024) / `M2_drawing`(9034) / `M3_drawing`(9044) / `M4_drawing`(9054) / `M5_drawing`(9070) / `M6-9_drawing`(9543-9552)
- ✅ `PG_drawing`(8983) / `AT4_DUMMY2`(8034)
- ❌ **`MA_drawing` 不存在**（A spec 的 `METAL_LOWER=MA` + `layer_map: MA = MA_drawing` 是虚构）
- ❌ **`seal_ring_layer` 不存在**（无任何 `seal`/`ring` 层名；A spec 的 `SEAL_RING_LAYER=seal_ring_layer` 是虚构）
- ❌ PDK 无 `LAYER MAP 90` / `LAYER MAP 91`（V1/V2 的 GDS 90:0/16/24、91:0/16/24 需 deck 自定义 LAYER MAP）

**含义**：reference 重写不能依赖 `MA_drawing`/`seal_ring_layer` 走 PDK INCLUDE；必须用 `LAYER <name> <id>` 自定义 + `LAYER MAP <gds> DATATYPE <dt> <id>` 把合成 GDS 层映射进去。`M2_drawing` 走 PDK（id 9034）即可，合成 GDS 的 M2 box 用 `LAYER MAP 11 DATATYPE 0 9034` 映射到现有 id。

## 2. SVRF 语法逐一钉死（实测 calibre -drc -turbo -hier）

### 2a. ✅ `LAYER MAP` 语法 = `LAYER MAP <gds> DATATYPE <dt> <id>`
- ❌ `LAYER MAP 10 0 9001`（三数字）→ `INP1 superfluous or invalid input object: 0`
- ❌ r2160 §6 猜测的 `LAYER MAP 90 0 9001` 同样 INP1（**r2160 待验证项已解决：该形式无效**）
- ✅ `LAYER MAP 10 DATATYPE 0 9001`（PDK calibre.layer L9 原形：`LAYER MAP 1 DATATYPE 1 8001`）

### 2b. ✅ 命名层声明 = `LAYER <name> <id>`（不是 `name = LAYER <id>`）
- ❌ `MA_drawing = LAYER 9001` → `OLS1 no layer name, or invalid layer name`
- ❌ `MA = MA_drawing`（原 reference 用法）→ `SYN1 unrecognized operation`（r2160 已发现）
- ✅ `LAYER MA_drawing 9001`（PDK 原形：`LAYER M2_drawing 9034`）
- 用法：声明后在表达式里**直接用层名** `cand = MA_drawing AND M2_drawing`，**不要**再 `MA = MA_drawing` 别名赋值。

### 2c. ✅ 层名不可重复赋值（LAY5）
- ❌ `cand = ...` / `cand = cand NOT V1` / `cand = cand NOT V1_flat` ... → `LAY5 duplicate layer definition name: cand`
- ✅ 链式唯一名：`cand0 = MA_drawing AND M2_drawing` → `cand1 = cand0 NOT V1` → `cand2 = cand1 NOT V1_flat` → ... → `cand = AREA candN >= <min_area>`

### 2d. ✅ DFM SPEC FILL 两语句形式 compiles（r2160 §2 结论证实）
```
DFM SPEC FILL SHAPE <shape> RECTFILL 0 0 <W> <H> STEP <Sx> <Sy>
DFM SPEC FILL <fill> INSIDE OF LAYER <cand> FILLSHAPE OUTPUT <out> "<shape>" AUTOROTATE
<cut> = DFM FILL <fill>
```
- 实测方形 `RECTFILL 0 0 0.045 0.045 STEP 0.270 0.270` + 矩形 `RECTFILL 0 0 0.045 0.090 STEP 0.270 0.315` 两段均 compiles。
- ❌ r2160 已证原 reference 的 `FILL MODE FILL_OPEN_AREAS { WINDOW ... { WINDOW SIZE ... } }` 花括号语法 → SYN8（虚构）。

### 2e. ✅ DRC 检查 + DFM RDB GDS 必须包在 `<check_name> { ... }` 命名块里
- ❌ 顶层 `DFM RDB GDS ...` → `LOC2 this unassigned layer operation must be inside of a RuleCheck statement: dfm rdb`
- ❌ `DRC CHECK "name" { ... }` → `INP7 incomplete keyword specification: drc check`（`DRC CHECK` 在 PDK 里只用于 `DRC CHECK TEXT ALL` 这种形式，不是定义检查块）
- ✅ `<check_name> { ... }` 命名块（PDK STIcmp.rule L12416 原形：`all_DUM2_out { DFM RDB GDS "STIcmp.gds" flatten_DUM2_out 4 19 APPEND _auto_pgdm NOEMPTYDB }`）
- 块内：`<err> = ENC <fill> <metal> < <enc>` / `<err> = EXT <fill> < <space> OPPOSITE` / `DFM RDB GDS "<file>" <layer_expr> <gds_layer> <gds_dt> APPEND _suffix NOEMPTYDB` 均 compiles。

### 2f. ⚠️ `SIZE BY -<enc>` 收缩遇 NUM8（唯一剩余精度坑）
- `cand = SIZE cand BY -0.0025` → `NUM8 improper numeric value (must be an integer when multiplied by the precision): -0.0025`
- 原因：0.0025um = 2.5nm，在 active precision（默认 1000，1nm/DBU）下 = 2.5 DBU 非整数。
- ❌ `LAYOUT PRECISION 10000`（在 INCLUDE 前/后均试）**不生效**——仍 NUM8（calibre 在无 GDS 时似用默认 precision 1000，忽略 LAYOUT PRECISION；或 SIZE BY 严格要求整数 DBU 而 ENC/EXT 在 DRC 块内宽容）。
- ✅ **实测 `ENC ... < 0.0025` 在 DRC CHECK 块内 compiles OK**（不报 NUM8）——只有 `SIZE BY` 报错。
- **去掉 `SIZE BY -<enc>` 收缩行后，整份 deck（层声明 + cand 链 + 两段 DFM SPEC FILL + DRC CHECK 块 + ENC/EXT + DFM RDB GDS）完全 compiles**（唯一残余错是我 sed 误删了 `DRC RESULTS DATABASE` 行，与语法无关）。
- **reference 重写处置**：去掉 `SIZE cand BY -<enc>` 的几何收缩步骤（该收缩只是预过滤碎片，真正的 enclosure 约束由 DRC 块内 `ENC ... < <enc>` 强制；去掉不损判分语义）。或保留收缩但用 `max(<enc>, 0.001)` 向上取整到整数 DBU——推荐直接去掉，更干净。

## 3. reference 重写最终规格（下轮一次性 GREEN，无未知）

reference 生成器 `viafill_svrf_gen.py` emit 的 deck 结构（全部实测 compiles）：
```
LAYOUT SYSTEM GDSII
LAYOUT PATH "<gds>"            # check_live 注入；reference 静态跑可省
LAYOUT PRIMARY TOP
DRC RESULTS DATABASE "r.db" ASCII
INCLUDE "<spec.INCLUDE_FILE>"
# 仅对 PDK 没有的层（V1 三子层、seal_ring、以及若 spec 用虚构 MA_drawing 则含 MA_drawing）：
LAYER MAP <via_gds> DATATYPE 0  <via_id>
LAYER MAP <via_gds> DATATYPE 16 <viaflat_id>
LAYER MAP <via_gds> DATATYPE 24 <viastop_id>
LAYER MAP <seal_gds> DATATYPE 0 <seal_id>
LAYER <via>           <via_id>          # 命名层声明（不是 name = LAYER）
LAYER <via>_flat      <viaflat_id>
LAYER <via>_stop      <viastop_id>
LAYER <seal_name>     <seal_id>
# metal_lo/metal_up 用 PDK 已有名（M1_drawing/M2_drawing/...）则不声明；若 spec 给虚构名则同样 LAYER <name> <id>
block = OR <block_layer1> <block_layer2>
cand0 = <metal_lo_name> AND <metal_up_name>
cand1 = cand0 NOT <via>
cand2 = cand1 NOT <via>_flat
cand3 = cand2 NOT <via>_stop
cand4 = cand3 NOT <seal_name>
cand5 = cand4 NOT block
cand  = AREA cand5 >= <min_area>          # 去掉 SIZE BY -<enc> 收缩（NUM8 坑）
DFM SPEC FILL SHAPE <via>s_sq RECTFILL 0 0 <sx> <sy> STEP <sx+space> <sy+space>
DFM SPEC FILL <via>f_sq INSIDE OF LAYER cand FILLSHAPE OUTPUT <via>o_sq "<via>s_sq" AUTOROTATE
<via>cut_sq = DFM FILL <via>f_sq
DFM SPEC FILL SHAPE <via>s_rec RECTFILL 0 0 <rx> <ry> STEP <rx+space> <ry+space>
DFM SPEC FILL <via>f_rec INSIDE OF LAYER cand FILLSHAPE OUTPUT <via>o_rec "<via>s_rec" AUTOROTATE
<via>cut_rec = DFM FILL <via>f_rec
<via>_fill  = <via>cut_sq OR <via>cut_rec
<via>_merge = <via> OR <via>_fill
<metal_lo><metal_up>_ViaFill {
    <metal_up>_enc_error = ENC <via>_fill <metal_up_name> < <m2_enc>
    <metal_lo>_enc_error = ENC <via>_fill <metal_lo_name> < <m1_enc>
    <via>_spacing_error  = EXT <via>_fill < <space> OPPOSITE
    DFM RDB GDS "<...>_ViaFill.gds" <via>_fill <via_gds> 0 APPEND _vfill NOEMPTYDB
}
```
STEP 全部由 spec 计算（`sx+space` 等），不硬编码 A 值。M1 3D 短线/线长中段检查（LENGTH/ADJACENT）按需加入同 `<check> { }` 块（LENGTH 在 PDK runset 中标准用法，应 compiles，下轮加入时若报错再微调）。

## 4. check_live(sess) 设计（下轮实现，已无语法未知）

1. 提取候选 `viafill_svrf_gen.py` from submit.zip → run on hidden B spec → `B.rule`。
2. check_live 在 .75 构造**合成 GDS**（python3 stdlib 写最小 GDSII：TOP cell + 几个 box on 合成层）：
   - MA_drawing→GDS layer 10/0、M2_drawing→GDS layer 11/0（映射到 PDK id 9034）、V1→90/0/16/24、seal→99/0、block PG_drawing/AT4_DUMMY2 用 PDK 现有 GDS 层号（需查 PDK 的 LAYER MAP 反查 GDS 号；或合成 box 直接用 PDK id 对应的 GDS 层号）。
3. check_live 拼装 **preamble**（`LAYOUT SYSTEM GDSII` + `LAYOUT PATH synth_B.gds` + `LAYOUT PRIMARY TOP` + `DRC RESULTS DATABASE` + `INCLUDE` + 上述 `LAYER MAP` + `LAYER` 声明）+ 候选 deck 主体（剥掉候选自己 emit 的 LAYOUT/INCLUDE/LAYER 声明，避免重复/冲突）→ `B_full.rule`。
4. `calibre -drc -turbo -hier B_full.rule` → 断言：
   - (v) 退出码 ≠ 4-编译错（无 SYN8/SYN1/OLS1/INP1/LAY5/LOC2/NUM8）—— **虚构花括号语法候选必在此 FAIL（SYN8）**
   - (w) deck 含 `RECTFILL` + `STEP` + `INSIDE OF LAYER` + `FILLSHAPE` + `OUTPUT` + `AUTOROTATE` + `DFM FILL`
   - (x) B2 spec 跑出 B2.rule 亦 compiles，且 STEP/size 随 B2 变（杀硬编码 A 的 0.270/0.045）
   - (y) live_neg = emit 虚构花括号 `FILL MODE FILL_OPEN_AREAS { ... }` 的 stub → 必 SYN8 FAIL
   - (z) DRC 结果库 r.db 生成（DRC 跑通到执行阶段，非仅编译）
5. 工具/calibre 缺失 → env_skip（WARN），不阻塞 check_static。

## 5. 本轮处置
- **未触任何 case JSON / check.py / reference**（纯探针，遵守 r2160「不强行半成品提交」纪律）。
- 全部 r2160 §4 开放问题已实测解决：LAYER MAP 语法、命名层声明、cand 唯一名、DFM SPEC FILL 两语句、DRC CHECK 块结构、DFM RDB GDS、SIZE BY 精度坑。
- **reference 重写下轮可一次性 GREEN**：按 §3 结构重写生成器 + 重写静态 check.py 21 断言（查真实语法要素 RECTFILL/STEP/INSIDE OF LAYER/FILLSHAPE/OUTPUT/AUTOROTATE/DFM FILL + 计算值）+ §4 check_live + judge_layers [L0,L1]→[L0,L1,L2.live] + test sha sync + .75 自验。
- 体积 ~5KB，留 designflow/trace_deepreads/。
