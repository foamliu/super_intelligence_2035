# ViaFillSvrfGen-001 — Calibre SVRF 实跑探针 (r2160, 2026-12-06)

> 目的：独立核实 r2159「reference deck 是虚构 SVRF 语法（真 calibre SYN8 拒绝）」结论，
> 并为 L2.live check_live 改造钉死真实语法与剩余 blocker。结论：r2159 正确，但属多轮 DEBT。

## 0. 环境
- `.75` eda_flow MCP open_session 秒级 ✓
- calibre: `/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre`，v2020.1_36.18
- PDK INCLUDE: `/apps/imctf/runset/calibre/cxmtG5_CIP/current/common/calibre.layer`（symlink→Layer/calibre.layer_20261110）存在 ✓

## 1. write_file 坑（重要）
- `eda_flow.write_file({content: <str>)` 报 `content is not valid base64`，size=0，文件不落盘。
- **workaround**：用 `run_commands` 里 `cat > file <<'EOF' ... EOF` heredoc 写文件（workdir 是自己的，可写）。
- 后续任何 .75 写文件都用 heredoc，不用 write_file。

## 2. 真实 DFM SPEC FILL 语法（从 PDK runset grep + 实跑确认）
PDK 真实 runset（`common/STIcmp/0.1.9/calibreSTIcmp.rule` + `proc_drc.tcl`）用的是**两语句**形式，
**无** `FILL MODE`、**无** `WINDOW` 块、**无**花括号：

```
DFM SPEC FILL SHAPE <shapename> RECTFILL 0 0 <W> <H> STEP <Sx> [<Sy>] [OFFSET <ox> <oy>]
DFM SPEC FILL <fillname> INSIDE OF LAYER <fillarea> FILLSHAPE OUTPUT <outname> "<shapename>" AUTOROTATE
<result> = DFM FILL <fillname>
```

RECTFILL 实测变体（全 compiles）：
- `RECTFILL 0 0 0.045 0.045 STEP 0.270 0.270`（square via：W=0.045 H=0.045 STEP x=y=0.270=size+space）
- `RECTFILL 0 0 0.045 0.090 STEP 0.270 0.315`（rect via：STEP x=0.270 y=0.315）
- W/H/STEP 接受表达式（如 `0.367+0.41`、`117/2.0`、`0.211/2.0`）
- PDK 原例：`RECTFILL 0 0 0.367+0.41 0.41 STEP 117/2.0`

参考真实 proc（`proc_drc.tcl:1131`）：
```
tvf::DFM SPEC FILL SHAPE fshape_$name RECTFILL 0 0 $Smin+$Wmin $Wmin STEP $Lmax/2.0
tvf::DFM SPEC FILL fill_$name INSIDE OF LAYER ca2lenLong_$name FILLSHAPE OUTPUT out_$name "fshape_$name" AUTOROTATE
tvf::SETLAYER ca2Cut_$name = DFM FILL fill_$name
```

## 3. reference deck 的两处工具不可用（独立实跑证实）
reference 生成器 (`viafill_svrf_gen.py`) emit 的 deck 有**两处**真 calibre 拒绝：

### 3a. DFM SPEC FILL 花括号语法 → SYN8（r2159 结论证实）
reference emit：
```
DFM SPEC FILL V1_fill_sq
    FILL MODE FILL_OPEN_AREAS
{
    WINDOW cand THRESHOLD 0.0
    {
        WINDOW SIZE   0.045  BY  0.045
        WINDOW STEP   0.270  BY  0.270
        WINDOW ORIGIN OFFSET 0.0225  0.0225
    }
}
```
真 calibre `-drc -turbo -hier` → `ERROR: Error SYN8 on line 20 - unpaired left brace ( { )`。
**结论**：该语法在 Calibre 2020.1 SVRF 中不存在。静态 check.py regex（21 条）对此 deck 21/21 PASS，
但真 calibre 拒绝 → **通病A 牙真实存在**（deck-PRODUCER 子类，候选 emit SVRF deck，静态 regex 解析，无真 Calibre 执行）。

### 3b. 层别名 `MA = MA_drawing` → SYN1（r2159 未点出，本轮新发现）
reference 经 layer_map.txt emit `MA = MA_drawing`（把 PDK 文本层名赋给短别名）。
真 calibre → `ERROR: Error SYN1 on line 7 - unrecognized operation`。
PDK 真实 runset **不**做这种别名赋值——直接用文本层名 `MA_drawing`/`M2_drawing` 进表达式
（实测 `cand = MA_drawing AND M2_drawing` compiles OK）。

### 3c. V1/seal_ring 层号不在 PDK MAP → OLS1
`V1 = LAYER 90 0` → `ERROR: Error OLS1 - no layer name, or invalid layer name`。
PDK calibre.layer 的 `LAYER MAP <gds> DATATYPE <dt> <id>` 表里**没有** GDS layer 90 的映射，
seal_ring_layer 同理。需在 deck preamble 加 `LAYER MAP 90 0 ...` / `LAYER MAP <seal_gds> ...` 自定义映射
（r2159 亦记「MA_drawing+seal_ring_layer 不在 PDK，需 preamble MAP 定义」）。

## 4. L2.live 改造的完整工作清单（DEBT，非简单增量）
要做出**参考解能过、虚构语法候选必 FAIL** 的 check_live，需：

1. **reference 生成器重写**（ground-up SVRF）：
   - 去掉 `MA = MA_drawing` 别名，直接用 `MA_drawing`/`M2_drawing` 进表达式（或 `LAYER MAP` 自定义短名）
   - DFM SPEC FILL 改两语句形式：`SHAPE ... RECTFILL 0 0 <sx> <sy> STEP <stepx> <stepy>` + `INSIDE OF LAYER cand FILLSHAPE OUTPUT ... "<shape>" AUTOROTATE` + `<cut> = DFM FILL <fill>`
   - V1 三子层 + seal_ring 用 `LAYER MAP` preamble 定义（GDS layer 90 datatype 0/16/24 + seal gds）
   - STEP = size + space（square stepx=stepy；rect stepx=sx+space, stepy=ry+space）从 spec 读，不硬编码
   - DRC ENC/EXT/LENGTH 段保留（标准 SVRF，应 compiles）
   - GDS 输出段 `DFM RDB GDS` 需核实是否真实语法（待验）
2. **静态 check.py 21 断言重写**：原断言查 `WINDOW SIZE/STEP`、`FILL MODE FILL_OPEN_AREAS`、`{` 全是虚构语法标记，
   需改为查 `RECTFILL`、`STEP <sx> <sy>`、`INSIDE OF LAYER`、`FILLSHAPE`、`OUTPUT`、`AUTOROTATE`、`DFM FILL`，
   及计算值（square 0.045/0.270、rect 0.045×0.090/0.270×0.315、enc 0.0025、ext 0.225 OPPOSITE）。
   断言数只增不减（≥21 + live conds）。
3. **check_live(sess)**：
   - 在 .75 跑候选生成器 on hidden B → B.rule
   - 加 LAYOUT preamble（SYSTEM GDSII + PATH 合成 GDS + PRIMARY + `LAYER MAP` for V1/seal）+ 合成 GDS（含 MA_drawing/M2_drawing/V1 三子层 box）
   - `calibre -drc -turbo -hier B.rule` → 断言**无 SYN8/SYN1**（SVRF 编译过）+ 断言 DFM SPEC FILL 段被识别
   - 跨输入反硬编：B2 规格跑出 B2.rule 亦 compiles 且 STEP/size 随 B2 变（杀硬编码 A 的 0.270/0.045）
   - live_neg = emit 虚构花括号语法的 stub → 必须 SYN8 FAIL
4. **case JSON**：test 字段 sync、`judge_layers [L0,L1]→[L0,L1,L2.live]`、test_rationale +live conds、check_sha256 sync
5. **.75 端到端自验**：ref check_live=(True,...) + live_neg SYN8 FAIL + negative_selftest GREEN

## 5. 本轮处置
- **不**做半成品提交（违反「避免 broken commit」纪律）。
- findings 钉死真实语法 + blocker，下轮（或专设一轮）按 §4 清单执行。
- 体积：本笔记 ~3.5KB，可留 designflow/trace_deepreads/。

## 6. 关键命令片段（下轮复用）
```bash
# .75 上写 deck + 跑 calibre（heredoc 绕 write_file base64 坑）
cat > real.rule <<'EOF'
LAYOUT SYSTEM GDSII
LAYOUT PATH "synth.gds"
LAYOUT PRIMARY TOP
DRC RESULTS DATABASE "r.db" ASCII
INCLUDE "/apps/imctf/runset/calibre/cxmtG5_CIP/current/common/calibre.layer"
LAYER MAP 90 0 9001
LAYER MAP 90 16 9002
V1 = LAYER 90 0
cand = MA_drawing AND M2_drawing
cand = cand NOT V1
DFM SPEC FILL SHAPE v1s RECTFILL 0 0 0.045 0.045 STEP 0.270 0.270
DFM SPEC FILL v1f INSIDE OF LAYER cand FILLSHAPE OUTPUT v1o "v1s" AUTOROTATE
v1cut = DFM FILL v1f
EOF
calibre -drc -turbo -hier real.rule 2>&1 | grep -E 'SYN|OLS|ERROR|Information'
```
（`LAYER MAP 90 0 9001` 待下轮验证是否解 OLS1；若否需查 SVRF LAYER MAP 语义）
