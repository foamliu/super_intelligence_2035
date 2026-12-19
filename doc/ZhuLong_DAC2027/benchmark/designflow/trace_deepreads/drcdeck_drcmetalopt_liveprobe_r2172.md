# DrcDeckCodegenFromDesc-001 / DrcMetalOptGen-001 L2.live 升级探针 (r2172)

**日期**: 2026-12-06 · **session**: designflowC_20261206-r2172_C-liveprobe-r2172_0
**host**: .75 hfhds201 · **calibre**: v2020.1_36.18 (`/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre`)
**目的**: 闭合 LIVE-UPGRADE pending=2 待 probe（DrcDeckCodegenFromDesc / DrcMetalOptGen），判定是否需 L2.live 升级（通病A 病害 / 难度提升空间）。

## 1. 两 case 性质判定（与 SVRF-authoring 家族的根本区别）

| case | deliverable | 候选做什么 | 候选是否 author SVRF |
|:--|:--|:--|:--|
| DrcDeckCodegenFromDesc-001 | `solve.py` (codegen 工具) | 解析 `@TYPE:layer=v1[,v2]` 描述 → 把 `{layer}/{v1}/{v2}` 代入 **给定 patterns.ev 模板** → 写 .ev + 静态校验 report.json | ❌ 不 author（模板是 input，候选只做占位符替换 + dup 段注释 + 静态校验） |
| DrcMetalOptGen-001 | `drc_auto.py` (metal-option 生成器) | 展开 **给定 B_template.rules 模板** 的 `#loop/#end_loop` + `$<var>`/`#`/`#-n`/`$` 替换 → 写 .rules | ❌ 不 author（模板是 input，候选只做循环展开 + 变量替换） |

**对比 SVRF-authoring 家族**（ViaFillSvrfGen/VssPunchRuleGen/DrcPgOpenRuleGen/PitchRuleSvrfGen）：那些 case 候选**自己写 SVRF 语句**（DFM SPEC FILL / RECTFILL / INTERACT / OR …），静态 regex 只查模式文本存在性 → 候选可 emit 文本全过但 SVRF 语法非法的 deck → 通病A 牙真实存在，check_live 高价值。

**本两 case 候选不 author SVRF**——SVRF 语法合法性是**给定模板**的属性，不是候选工作的属性。正确替换/展开一份合法模板 → 合法 deck；正确替换/展开一份非法模板 → 非法 deck（与候选技能无关）。

## 2. .75 calibre 实跑探针（逐语句隔离 + 全量确认）

preamble 用已知合法形式（`LAYOUT SYSTEM GDSII` 无引号 + `LAYER <name> <num>` 声明）。每条模板语句独立最小 deck 跑 `calibre -drc -hier`，看 SYN/INP/RES 错或 COMPILATION MODULE COMPLETED（layout-not-found = EXIT 非 0 但 SVRF 合法，不算语法错）。

### 2.1 DrcDeckCodegenFromDesc 模板（substituted）

| # | 模板语句 (substituted) | calibre 结果 | 判定 |
|:--|:--|:--|:--|
| d1 | `M0C_H = ANGLE (M0C INSIDE BS_6) == 0` | COMPILATION MODULE COMPLETED | ✅ 合法 SVRF（派生层定义） |
| d2 | `INT M0C_H < 0.034 ABUT < 90 OPPOSITE REGION` | (隔离 RES2 undefined M0C_H — 上下文 d1 定义后通过；全量 deck 见 §2.3) | ✅ 上下文合法 |
| d3 | `INT M0C_H > 0.034 < 0.055 ABUT < 90 OPPOSITE REGION` | 同上 | ✅ 上下文合法 |
| d4 | `EXT M0C < 0.051 ABUT < 90 OPPOSITE REGION` | COMPILATION MODULE COMPLETED | ✅ 合法 |
| d5 | `AREA M0 < 0.00191` | COMPILATION MODULE COMPLETED | ✅ 合法 |
| d6 | `ENC M1 < 0.014 ABUT < 90 OPPOSITE REGION` | **INP2 missing input layer for enclosure** | ❌ **非法**（ENC 需 2 层 `ENC <l1> <l2> <val>`，模板只 1 层） |

### 2.2 DrcMetalOptGen 模板（expanded, M3/M7 例）

| # | 展开语句 | calibre 结果 | 判定 |
|:--|:--|:--|:--|
| m1 | `M3_SP = INT M3 == 0.038 ABUT < 90 OPPOSITE REGION` | COMPILATION MODULE COMPLETED | ✅ 合法 |
| m2 | `VIA2_M = ENC VIA2 M3 < 0.04` | COMPILATION MODULE COMPLETED | ✅ 合法（2 层 ENC） |
| m3 | `M7_Y = M7 WITH WIDTH > 2` | COMPILATION MODULE COMPLETED | ✅ 合法 |

### 2.3 全量确认（DrcDeckCodegenFromDesc 整份 deck）

- **WITH ENC**（= 正确解产出）→ `INP2 on line 16 ... missing input layer for this operation: enclosure`
- **WITHOUT ENC**（删 ENC 行）→ `STANDARD VERIFICATION RULE FILE COMPILATION MODULE COMPLETED`（仅 layout-not-found，非语法错）

⇒ **正确解产出的 deck 因 ENC 模板而 calibre 编译失败**。

## 3. 升级判定

### DrcDeckCodegenFromDesc-001 — **硬 skip（不可升级）**
- 正确解 deck 因给定 ENC 模板（1 层 ENC，INP2 非法）calibre 编译失败 → 加 check_live 会制造**假阴性**（正确解被判 FAIL），破坏 case。
- ENC 模板是 **input assets**（patterns.ev），不是候选产出；候选被要求逐字替换模板。修模板使其合法 SVRF = 越界改 input + 偏离 trace（用户 kenwang 做的就是静态校验，模板是 description-stub 非可运行 deck）。
- trace 真实意图 = codegen-from-description + 静态校验（花括号配平 / 块无重名 / 层引用完整性），**未跑 calibre**。任务形态忠实 L1。
- check.py 12 断言（a-l）已充分覆盖替换正确性 + dup 段注释 + 静态校验 + B2 反硬编 + report.json 独立重算。通病A 牙不适用（候选不 author SVRF）。

### DrcMetalOptGen-001 — **软 skip（无实质难度提升）**
- 模板合法 SVRF（m1/m2/m3 全 COMPILE COMPLETED）→ 加 check_live **不会**假阴性（正确解 deck 编译通过）。
- 但候选**不 author SVRF**（循环展开 + 变量替换，SVRF op 来自模板逐字 copy）→ 正确展开合法模板 = 合法 deck，check_live 只复验模板合法性，**难度增量 ≈ 0**。
- 静态 check.py 已强制通用性：3 config 产 11/15/13 不同 SP 数（条件 i/d/k/l）+ `#-1` 算术（e）+ y-loop step2（f）+ `$<var>`/`$` 替换（g/h）+ 只读守卫（j）。stub 硬编码 B13 输出必在 B17/B15 挂。通病A 牙不适用。
- trace 真实意图 = 脚本通用化（用户 kenwang 问题：「包含所有 metal 层的 rule 在不同 metal option 下 metal 数量不同如何让脚本通用」），**未跑 calibre**。任务形态忠实 L1。
- 唯一可想象的 check_live = 在合成 GDS 上跑真 DRC 比对违例数 — 工程量大 + 偏离 trace 意图，过度工程，不做。

## 4. 结论

| case | 判定 | 理由 |
|:--|:--|:--|
| DrcDeckCodegenFromDesc-001 | **skip_na（不可升级）** | 候选不 author SVRF + 给定 ENC 模板 INP2 非法 → check_live 制造假阴性破坏 case；trace 忠实 L1 静态校验 |
| DrcMetalOptGen-001 | **skip_na（无实质提升）** | 候选不 author SVRF + 模板合法但 check_live 难度增量≈0 + 静态已强制通用性；trace 忠实 L1 脚本通用化 |

**LIVE-UPGRADE deck-producer 通病A 队列闭合**：4 候选全部处置完毕（DrcPgOpenRuleGen r2169 升级 / PitchRuleSvrfGen r2170 升级 / DrcDeckCodegenFromDesc r2172 skip / DrcMetalOptGen r2172 skip）。pending 2→0。

**根本判据（供后续 deck-producer 候选快速分流）**：
- 候选 **author SVRF**（自己写 DFM/INT/ENC/... 语句）→ 静态 regex 盲区 → 通病A 牙可能存在 → **必 probe**（真 calibre compile）。
- 候选 **不 author SVRF**（模板替换 / 循环展开，SVRF op 来自 input 模板）→ SVRF 合法性是模板属性 → check_live 只复验模板 → **难度增量≈0，且若模板非法则制造假阴性** → 一般 skip，除非 trace 明确跑了真 DRC 比对。

## 5. 证据
- 探针 deck: session workdir `probe.deck` / `p0-p8.deck` / `full_with_enc.deck` / `full_no_enc.deck`
- calibre 版本: v2020.1_36.18 @ hfhds201
- 本文件即结论存证；未触任何 case JSON / check.py / assets（纯探针）。
