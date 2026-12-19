# r2188 PROBE — PctAgtSpacingDeck-001 通病A calibre SVRF compile 探针

**Case**: `EDA-Eval-DesignFlow-PctAgtSpacingDeck-001` (physical_verify, judge_layers=[L0,L1], k=14)
**Candidate**: `gen_spacing_drc_deck.py` — reads JSON config (layer1/layer2/layer1_map/layer2_map/target_spacing/grid) → emits Calibre-compatible SVRF DRC deck checking "external spacing between two layers NOT equal to target" (decomposed into `<target` too-close + `>target` too-far branches).
**check.py**: `_validate_deck` 14 纯 regex/text conds a-n (LAYER MAP / EXT </> / ABUT<90 / REGION / GRID / DRC block / layer names / anti-hardcode A-leak / len>200 / >=2 EXT). **从不跑真 calibre -drc SVRF compile.**
**Probe env**: .75 hfhds201, `calibre -drc` v2020.1_36.18 (`/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre`). 经 `eda_flow` MCP open_session + run_commands heredoc.

## 通病A CONFIRMED — GOLD ref passes all 14 static but FAILS real calibre compile

跑 GOLD `gen_spacing_drc_deck.py` on hidden `config_B.json` (M1/M2, maps 20/21, target 0.2, grid 0.005) → `deck_B.rule` → `calibre -drc deck_B.rule`:
```
ERROR: Error INP7 on line 16 of deck_B.rule - incomplete keyword specification: drc.
RC=4   (no "COMPILATION MODULE COMPLETED")
```
即 GOLD reference（过全部 14 静态 regex）被真 calibre SVRF compile 拒。**静态盲区 confirmed：14 条 regex 全过但 deck 一行都没法编译。**

## 7 distinct SVRF bugs enumerated (iterative fix-probe)

逐条 sed-fix → re-probe，钉死 7 个独立 SVRF 病害（全过 14 静态 regex）：

| # | calibre code | 行 | ref 输出 | 病害 | fix |
|:--|:--|:--|:--|:--|:--|
| 1 | INP7 | 16 | `DRC M1_M2_SPACING_NE_001 {` | `DRC` 不是 rule-block 引入关键字（DRC 只用于 RESULTS DATABASE/SUMMARY REPORT/SELECT CHECK）。rule block 须裸 `<name> {` | 去 `DRC ` 前缀 |
| 2 | SYN1 | 11 | `M1 = MAP 20` | `MAP` 非 layer-expression operation | `MAP` → `LAYER` |
| 3 | OLS1 | 11 | `LAYER MAP 20 DATATYPE 0` | 缺 target internal-layer 号，`LAYER 20` 无源 | `LAYER MAP n DATATYPE 0 n` |
| 4 | OLS1 | 11 | `M1 = LAYER 20` | assignment form `X = LAYER n` 不被接受为 original-layer 定义 | 改 keyword form `LAYER X n` |
| 5 | RES1 | 16 | `@ ... [value: ^_M1_M2_SPACING_NE_001_]` | `^_<name>_` 引用未定义 variable（自引用当前 block 名非法/非标准） | 去 `[value: ^_..._]` 注解 |
| 6 | **CNS3** | 18 | `EXT M1 M2 >0.205 ABUT<90 REGION` | **EXT (external spacing) 不支持 `>value` 约束**（external 无上界，`>` range improper） | "too-far" 分支不能用 `EXT >`；须改用合法 SVRF 语义表达 |
| 7 | INP2 | 19 | `NOT M1_EXP TOUCH M2` | `NOT` 是 boolean layer op（`NOT L1 L2`），不接受 `TOUCH` 修饰 | 改 `M1_EXP NOT INTERACT M2` 或等价 |

后续未探（fix6 在 bug7 处停）：`M1 TOUCH M2`、`M1 INTERACT M2 SINGULAR ONLY` 可能另有病害，implementation 轮续探。

## ⚠️ KEY FINDING — 静态 cond (f) 强制 SVRF-非法行

check.py cond (f):
```python
assert has(r"EXT\s+%s\s+%s\s*>\s*%s(?!\d)" % (L1, L2, tok_re)),  # EXT > target branch
```
**静态强制候选必须 emit `EXT L1 L2 >target` 行（否则 cond f FAIL）。但该行正是 CNS3 非法（bug 6）。** ⇒ 任何过静态的候选 deck **必然** 含一行真 calibre 必拒的 SVRF。这是通病A 的最强形态：静态判分 *迫使* 候选产出编译失败。

**Implementation 设计含义（DEBT 待决）**：
- (a) 重写 ref generator 用合法 SVRF 语义表达 "spacing != target"（如 `EXT <` 太近 + 用 derived-layer/SIZE 表达太远），并相应改写 cond (e)/(f) 检查新合法形式（语义保留「too-close + too-far 两分支均在」，≥14 conds 不减）。**侵入**：改 ref + 改 static cond e/f。
- (b) check_live judge-side transform：取候选 deck，strip/替换非法 `EXT >` 行为合法等价后再 calibre compile（同 r2184 filter-UT 思路）。**非侵入**：static 不动。tooth = 控制牙（含 `DRC <rule>{` 或 `EXT >` 必被拒）+ golden（judge 构合法 deck 必 COMPILE OK）+ 主牙（候选 deck transform 后 COMPILE OK）+ 跨输入 B2。

倾向 (b)（非侵入、与 r2184/r2187 模式一致），但 "too-far" 的合法 SVRF 等价表达需 implementation 轮先验。

## Golden-control 路径 validated

minimal 合法 deck（`LAYER MAP n DATATYPE 0 n` / `LAYER X n` / derived layer `M1_EXP = SIZE M1 BY 0.2` 移到 block 外 / 仅 `EXT M1 M2 < 0.2 ABUT<90 REGION`）：
```
--- STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED.  CPU TIME = 0  REAL TIME = 0  LVHEAP = 1/1/1
ERROR: Failure to open input file AAAAA.gds for read access.   (预期，post-compile GDS load 错，非 SVRF 错)
```
⇒ check_live "COMPILE OK" 判据 = stdout 含 `COMPILATION MODULE COMPLETED`（忽略后续 GDS load error，同 r2184 DanglingDrcDeckGen 口径）。控制牙 = 含 bug1(`DRC <rule>{`) 或 bug6(`EXT >`) 的 deck 必 **不**含 `COMPILATION MODULE COMPLETED`（SVRF-rejected）。

## 结论

- **通病A 牙 confirmed**：GOLD ref 过 14 静态但真 calibre 拒（7+ bug），静态完全盲。
- **静态 cond (f) 强制 SVRF-非法行** → 本 case 的通病A 比 DanglingDrcDeckGen 家族（3 bug）更深：ref generator 的 SVRF 语义本身多线失效，且静态判分与 SVRF 合法性直接冲突。
- **fix path 端到端 partially validated**：minimal 合法 deck COMPILE OK（golden 控制牙判据成立）；但完整 ref 重写（含 "too-far" 合法表达）待 implementation 轮先验。
- **DEBT**: PctAgtSpacingDeck-001 通病A 修复（ref 重写合法 SVRF + check_live 4 conds q/r/s/t + judge-built preamble/transform + cond e/f 协调 + .75 calibre 端到端自验 + non-invasive 包装 + k14→18+）。规模 > r2184 DanglingDrcDeckGen，建议独立 implementation 轮。

证据：本文件 + .75 calibre v2020.1_36.18 端到端 probe logs（deck_B.rule / fix1-6 / min 各 calibre -drc stderr）。
