# DrcPgOpenRuleGen-001 — Calibre SVRF 实跑探针 r2168 (2026-12-06)

> 接续 r2167。**目的**：r2167 记「下轮先 calibre probe 各真实语法要素 compile 再重写」。
> 本轮逐元素独立实跑钉死 reference generator emit 的每一条 SVRF 语句，**推翻 r2167「整份 deck 语法虚构」的过判**，给出下轮一次性 GREEN 的重写规格。**结论：rewrite 路径已完全去风险，下轮一次性 GREEN。**

## 0. 环境
- `.75` eda_flow MCP open_session 秒级 ✓；calibre v2020.1_36.18 @ hfhds201 在 PATH ✓
- `write_file({content})` 仍不落盘（r2160 坑）→ 一律 `run_commands` heredoc (`cat > f <<'EOF'`)。
- gdspy 1.6.13 可用 → 合成 GDS（关键！手写 GDSII UNITS 易错，gdspy `unit=1e-6, precision=1e-9` 一次通过）。

## 1. 逐元素独立实跑（rigorous isolation，纠正 r2167 过判）

r2167 只做了集成探针（含 M1NET 的 minimal deck → SYN1 line 11），未逐元素隔离，据此推断「WITH WIDTH / INT <> / EXT <> 也是虚构」——**此推断错误**。本轮逐元素独立 deck 实跑结论：

| reference 语句 | calibre 结果 | 判定 |
|:--|:--|:--|
| `X = M1NET M2 INTERACT VDD_TXT` | RES2 undefined layer name: M1NET | ❌ 虚构 (M1NET 非 op) |
| `X = CONNECT M2_PG < _TRUNK` | LAY2 invalid operation assigned to layer def | ❌ 虚构 (CONNECT 非阈值过滤) |
| `X = M2_PG NOT CONNECTED M2_PG_TRUNK` | SYN1 unrecognized operation | ❌ 虚构 (NOT CONNECTED 非 op) |
| `OUTPUT DRC results database <path>` | SPC1 superfluous specification (DRC RESULTS DATABASE 已在 top 声明) | ❌ 虚构 |
| `X = M2_PG` (裸别名 `X = Y`) | SYN1 unrecognized operation | ❌ 需 `COPY`/`OR`/op |
| `X = M2 WITH WIDTH < _MINW` | ✅ COMPILE | ✅ **真** (r2167 错判虚构) |
| `X = M2 INT <> _NOTCH` | ✅ COMPILE | ✅ **真** (r2167 错判虚构) |
| `X = M2 EXT <> _SLIT` | ✅ COMPILE | ✅ **真** (r2167 错判虚构) |
| `X = M2 INTERACT VDD_TXT` | ✅ COMPILE | ✅ 真 (INTERACT 二元 op，PDK 大量使用) |
| `X = M2_VDD OR M2_VSS` | ✅ COMPILE | ✅ 真 |
| `X = AREA M2_PG < 0.5` | ✅ COMPILE | ✅ 真 (孤岛检测走 AREA) |
| `X = WITH WIDTH M2_PG >= _TRUNK` | ✅ COMPILE | ✅ 真 (trunk 识别走 WITH WIDTH >=) |
| `X = M2_PG NOT M1b_trunk` | ✅ COMPILE | ✅ 真 |
| `X = (EXPAND EDGE a OUTSIDE BY _EXT) NOT INTERACT M2_PG` | ✅ COMPILE (需括号) | ✅ 真 (EXPAND EDGE OUTSIDE BY 本身合法；NOT INTERACT 需括号包 EXPAND) |
| `X = CONNECTED M2_PG` | SYN1 | ❌ (无 CONNECTED derived op；孤岛走 AREA) |

**PDK 真实 SVRF 佐证**（grep cxmtG5_CIP runset）：
- `PTR = INTERACT PACT PG_PCH` / `PWI = AND PW ((DNW INTERACT NW) INTERACT NW_HOLE)` — INTERACT 真 op
- `CONNECT PCnet PGNET BY PCnet_PG` / `CONNECT M0 PGNET BY PCnet` — CONNECT...BY 真连通性 op
- `INT A0 < 1.875-GRID ABUT<90 REGION` / `EXT A1 < 0.348 ABUT<90 REGION` / `ENC PC1_SL SR_MT2 < ...` — INT/EXT/ENC 真 op (`<` 形式)
- `A1 = WITH WIDTH NDIF_RES == 0.440` / `GATEL_p162 = WITH WIDTH GATE == 0.162` / `M2_INI = WITH WIDTH (M2 INTERACT OVER_M2_M3) <= 0.435` — **WITH WIDTH 真 op** (r2167 错判)
- `MET_LONG_TM_02:1 = EXPAND EDGE MET_LONG_TM_02 OUTSIDE BY 0.00025` — EXPAND EDGE OUTSIDE BY 真
- `DRC RESULTS DATABASE "AAAAA.drc.results" ASCII` — 真 output 声明
- `check_offgrid { ... }` / `ANTENNA_RATIO_000_00 { ... }` — 命名 RuleCheck 块真

## 2. 完整真 SVRF deck 端到端实跑（probe9，COMPILE + RUN 全绿）

```
LAYOUT SYSTEM GDSII
LAYOUT PATH "<abs>/synth.gds"
LAYOUT PRIMARY TOP
PRECISION 1000
DRC RESULTS DATABASE "probe9.results" ASCII
DRC MAXIMUM RESULTS 100

VARIABLE _MINW 0.10
VARIABLE _NOTCH 0.50
VARIABLE _SLIT 0.20
VARIABLE _EXT 0.05
VARIABLE _ISO 0.5

LAYER MAP 11 DATATYPE 0 9001
LAYER MAP 90 DATATYPE 0 9002
LAYER MAP 91 DATATYPE 0 9003
LAYER MAP 92 DATATYPE 0 9004
LAYER M2 9001
LAYER M2_VIA1 9002
LAYER VDD_TXT 9003
LAYER VSS_TXT 9004

M2_VDD = M2 INTERACT VDD_TXT
M2_VSS = M2 INTERACT VSS_TXT
M2_PG = M2_VDD OR M2_VSS
M2_VIA_CONTACT = M2_VIA1 INTERACT M2_PG

pg_open_check {
    AREA M2_PG < _ISO
    WITH WIDTH M2_PG < _MINW
    INT M2_PG < _NOTCH
    EXT M2_PG < _SLIT
}
```
calibre -drc -hier 输出：
- `STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED` ✓
- `DRC RuleCheck pg_open_check COMPLETED. Number of Results = 0 (0)` ✓
- `CALIBRE::DRC-H EXECUTIVE MODULE COMPLETED` ✓ / `CALIBRE::DRC-H COMPLETED` ✓ / EXIT=0 ✓
- probe9.results ASCII DB 生成 ✓

## 3. GDS 合成（gdspy，去风险）

手写 GDSII UNITS 易错（曾遇 `LAYOUT PRECISION` 不生效 + UNITS 字节序困惑）。**gdspy 一次通过**：
```python
import gdspy
lib = gdspy.GdsLibrary(unit=1e-6, precision=1e-9)  # micron user unit, 1nm DBU => 1000 DBU/um 匹配 PRECISION 1000
cell = lib.new_cell('TOP')
cell.add(gdspy.Rectangle((0,0),(2.0,2.0),layer=11))      # metal
cell.add(gdspy.Rectangle((0.5,0.5),(1.5,1.5),layer=90))  # via
cell.add(gdspy.Rectangle((0,0),(0.4,0.4),layer=91))      # VDD_TXT
cell.add(gdspy.Rectangle((1.6,1.6),(2.0,2.0),layer=92))  # VSS_TXT
lib.write_gds('synth.gds')
```
check_live 用 spec 的 GDS 层号（metal/via/vdd_text/vss_text 各映射一个 GDS layer number）合成 GDS，VDD/VSS text 必须在不同 GDS layer（同层 → INP5 identical input layers for OR）。

## 4. 坑位清单（均已实测解决）

1. `X = Y` 裸别名 → SYN1。用 `X = COPY Y` 或 `X = A OR B`（PDK `PGNET = COPY PG`）。
2. `M1NET`/`NOT CONNECTED`/`CONNECTED` → 虚构。孤岛检测走 `AREA pg < iso_area`（METHOD 1），trunk 识别走 `WITH WIDTH pg >= trunk`。
3. `WITH WIDTH` / `INT <>` / `EXT <>` → **真**（r2167 错判）。重写统一用 PDK 标准 `<` 形式 (`INT pg < v` / `EXT pg < v` / `WITH WIDTH pg < v`)。
4. `EXPAND EDGE ... NOT INTERACT` 顶层 → LOC2 (NOT INTERACT 必须在 RuleCheck 块内)。解法：括号包 EXPAND `(EXPAND EDGE a OUTSIDE BY ext) NOT INTERACT pg`，并放入 `{ }` 块作为 via_err 检查。
5. `OUTPUT DRC results database <path>` → 删除；top 用 `DRC RESULTS DATABASE "path" ASCII`。
6. RuleCheck 块内：`COPY <err_layer>` → TYP4 (err layer 不可 COPY)。解法：块内直接写 bare DRC check 语句 `AREA pg < v` / `WITH WIDTH pg < v` / `INT pg < v` / `EXT pg < v`（不要赋值、不要 COPY、不要 REGION 关键字——bare REGION → INP1）。
7. RuleCheck 块内只有赋值 `x = ...` → OUT1 (never generate output)。解法：bare check 语句（无 `x =`）。
8. VDD_TXT 与 VSS_TXT 映射同一 GDS layer → INP5 (identical input layers for OR)。解法：text 层各占独立 GDS layer 号。
9. 手写 GDSII UNITS → calibre 误读 precision。解法：gdspy `unit=1e-6, precision=1e-9`。
10. `PRECISION 1000` 写在 rule top（无 INCLUDE 时显式声明，匹配 GDS 1000 DBU/um）。

## 5. reference 重写规格（下轮一次性 GREEN，无未知）

`pg_open_rule_gen.py` emit 的 deck 结构（全部实测 compile+run）：
- **preamble**（generator emit）：`LAYOUT SYSTEM GDSII` / `LAYOUT PATH "<spec.layout_path>"` / `LAYOUT PRIMARY TOP` / `PRECISION 1000` / `DRC RESULTS DATABASE "<spec.output_db>" ASCII` / `DRC MAXIMUM RESULTS 100`
- **SECTION 0 VARIABLES**：5 个 `VARIABLE _<metal>_PG_<NAME>_ <val>`（trunk/min/notch/slit/ext；可加 _ISO 第 6 个用于孤岛 area 阈值，或复用 trunk_width 派生）
- **SECTION 1 LAYER DECL**（仅 check_live 需；generator emit 时若 spec 给抽象层名 M1/VDD_TXT/M1_VIA，emit `LAYER MAP <gds> DATATYPE 0 <id>` + `LAYER <name> <id>` 自定义）。GDS layer 号分配：metal→11、via→90、vdd_text→91、vss_text→92（check_live 注入 GDS 时一致）。generator 静态输出可省 LAYER MAP/LAYER（判分时 check_live 注入 preamble）；但为 deck 自洽建议 emit。
- **SECTION 2 NET DEFINITION**（真 SVRF）：
  - `<metal>NET_<vdd> = <metal> INTERACT <vdd_text>` （drop M1NET）
  - `<metal>NET_<vss> = <metal> INTERACT <vss_text>`
  - `<metal>_VDD = <metal>NET_<vdd>` → 用 `COPY` 或直接省（下同）
  - `<metal>_PG = <metal>_VDD OR <metal>_VSS`
- **METHOD 1-4 放 RuleCheck 块** `<rule_name> { ... }`：
  - METHOD 1 ISOLATED: `AREA <metal>_PG < _<metal>_PG_ISO_` （孤岛 area 阈值；spec 加 iso_area param 或派生 = trunk_width²）
  - METHOD 2 MIN WIDTH: `WITH WIDTH <metal>_PG < _<metal>_PG_MIN_WIDTH_`
  - METHOD 3 NOTCH/SLIT: `INT <metal>_PG < _<metal>_PG_NOTCH_RATIO_` + `EXT <metal>_PG < _<metal>_PG_SLIT_WIDTH_`
  - METHOD 4 VIA-CONTACT (仅 via_layer ≠ null): via_contact = `<via> INTERACT <metal>_PG`（块外 derived）+ 块内 `(<via>_CONTACT EXPAND EDGE ... OUTSIDE BY _EXT) NOT INTERACT <metal>_PG`；via_layer==null 时整段 METHOD 4 缺席
- **NO `OUTPUT DRC results database`**（top DRC RESULTS DATABASE 已够）

spec schema 小改：加 `iso_area` param（METHOD 1 孤岛阈值，A/B/B2 各异增反硬编码），或派生自 trunk_width。A=0.5/B=0.7/B2=0.3 等。

## 6. check_live 设计（下轮实现，已无未知）

1. 提取候选 `pg_open_rule_gen.py` from submit.zip → run on hidden B/B2 spec → `B.drc` / `B2.drc`。
2. check_live 在 .75 用 gdspy 合成 GDS（metal=11/via=90/vdd_text=91/vss_text=92 boxes），写 preamble（LAYOUT SYSTEM/PATH/PRIMARY + PRECISION 1000 + DRC RESULTS DATABASE + LAYER MAP + LAYER decls）+ 剥掉候选 deck 自带的 LAYOUT/PRECISION/DRC RESULTS DATABASE/LAYER 声明（避免重复 SPC1）→ `B_full.rule`。
3. `calibre -drc -hier B_full.rule` → 断言：
   - (q) 退出码 ≠ 4-编译错（无 SYN/OLS/INP1/LAY/LOC/NUM/TYP/RES/SPC）—— **虚构 M1NET/NOT CONNECTED/OUTPUT DRC results database 候选必在此 FAIL**
   - (r) deck 含真 SVRF token：`INTERACT` + `WITH WIDTH` + `INT` + `EXT` + `DRC RESULTS DATABASE` + 命名 RuleCheck 块 `{ }`
   - (s) B2 (via_layer=null) 生成的 deck 亦 compile，且不含 via_layer 引用（杀硬编码 A 的 M1_VIA）
   - (t) known-bad 虚构 deck（emit `M1NET`/`NOT CONNECTED`/`OUTPUT DRC results database`）必 SYN1/RES2/LAY2 FAIL（env sanity；不 FAIL → env_skip）
4. 工具/calibre 缺失 → env_skip（WARN），不阻塞 check_static。
5. 通病B 自查：check_live 不切 subprocess cwd（calibre 直接 run，路径全 abspath）。通病E 自查：calibre 缺失 → env_skip 不 FAIL。

## 7. 16 静态断言重写方向（下轮）

原 16 断言 (a-p) 全 substring/regex presence（VARIABLE 名值/M1NET/CONNECT/WITH WIDTH/INT <>/EXPAND EDGE/OUTPUT DRC results database）。重写断真语法要素：
- VARIABLE 名值匹配（保留，真）
- net 定义：`<metal> INTERACT <vdd_text>` 出现（非 M1NET）
- METHOD 1: `AREA <metal>_PG <` 出现（非 NOT CONNECTED）
- METHOD 2: `WITH WIDTH <metal>_PG <` 出现（真语法，保留）
- METHOD 3: `INT <metal>_PG <` + `EXT <metal>_PG <` 出现（`<` 非 `<>`）
- METHOD 4: via_layer≠null 时 `EXPAND EDGE ... OUTSIDE BY` + `NOT INTERACT` 出现；via_layer==null 时缺席
- output: `DRC RESULTS DATABASE` + ASCII 出现（非 OUTPUT DRC results database）
- RuleCheck 块 `<rule_name> { ... }` 出现
- 确定性（md5 3 次一致）+ 防硬编（B 层名集 ≠ A，B 不含 A 层名）保留
- k_check 16→20 (16 static + 4 live q/r/s/t)，judge_layers [L0,L1]→[L0,L1,L2.live]

## 8. 本轮处置
- **未触任何 case JSON / check.py / reference**（纯探针，遵守「不强行半成品提交」纪律）。
- 全部 r2167 §4 开放问题已逐元素实测解决：5 个虚构元素确认 + 3 个 r2167 误判的真元素纠正 + 完整 deck 端到端 GREEN + GDS 合成 (gdspy) + check_live 设计无未知。
- **下轮一次性 GREEN**：按 §5 重写 generator + §7 重写 16→20 断言 + §6 check_live + judge_layers + test sha sync + .75 自验。
- **r2167 MEMORY 修正**：r2167「整份 deck 语法虚构，病害严重度 > VssPunchRuleGen」过判；实际仅 5 元素虚构（M1NET/CONNECT</NOT CONNECTED/OUTPUT DRC results database/裸别名），WITH WIDTH+INT+EXT 真。rewrite scope 小于 r2167 估计。
