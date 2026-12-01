# 0ih7a — sim-sp-gen R5 报告优化（fold_expr + minterm 真值表）· deepread

## trace 元数据
- session: `1795504365706_0ih7a.messages.json`（subdir 布局：`/home/tongni/.cline/data/sessions/1795504365706_0ih7a/`）
- user/host: tongni @ hfeg0pkn001 (10.129.2.10)  [fresh 池 host 列写 hfeg0plg65 是别名/旧名；summary.tsv 真实 host=hfeg0pkn001]
- mc=105, 147 msgs, 1.15MB, spice_sum=142 (hspice:142/netlist:355/analog:246/schematic:200)
- skill: sim-sp-gen（testbench netlist → HSPICE/FineSim .sp 生成 + R1-R6 静态检查）
- 落台账: r1636 claim (spice_sim)

## 两个用户任务
### Task 1 (msg 0-19): R1-R6 跑表 + 落盘
- user 跑 `run_netlist_checks.py` 对 `dscqa_analog_AG_VisoLTClpRef_schematic.netlist` 做 R1-R6 静态检查，报告落 `000_AI_Check/AG_VisoLTClpRef_R1R6_20261124/`。flow-driving，非算法，不作造题料。

### Task 2 (msg 20-41): **GOLD produce 料** — 优化 R5 报告脚本 `r5_functional_report.py`
user（经 skill-creator skill 触发）要求两处行为修改：

**① 布尔表达式截断 → 折行**
- 原 bug：`r5_functional_report.py` 第 1072 行 `out.append("      %s = %s" % (net, e[:110]))` 硬截断 110 字符 → `net47 = !(...) & !!` 显示不全
- 要求：新增 `_fold_expr(expr, first_width=110, cont_width=100)`，超长表达式按 ` & `/` | ` 分隔符边界折行续行，**不破坏 token、可复制还原**（re-join segments == 原 expr）
- 验证：`net47`/`VisoActDis` 等超长表达式不再截断，按 ` & `/` | ` 边界折行

**② 真值表爆炸 → minterm-only**
- 原 bug：`if len(vs) > 6:` 对 ≤6 变量穷举 2^n 全表（5 变量 32 行/表 × 几十个输出）
- 要求（trace Nov-24 版）：
  - **≤3 变量**：保留全表穷举（≤8 行，可读性优先）
  - **>3 变量**：只列输出=1 的行（minterm），表头注明 `k/2ⁿ`（如 `op1 : 5 vars, 全表 32 行过大 -> 仅列输出=1 的行 (4/32)`）
  - **超 32 个 minterm**：截断并指向 [2] 简化式
  - **输出恒 0**：注明"无 minterm"，不渲染空表
  - **常量输出（无变量）**：不渲染空表
- SKILL.md 同步 2 处（约束 3 + 输出格式注释）

## ⚠️ 关键发现：host 现网文件已与 trace 分叉
- trace 日期：2026-11-24
- host 现网 `r5_functional_report.py`：**2026-11-30 18:23**（晚于 trace 6 天，已演化）
- 分叉点：
  | 行为 | trace (Nov-24) | 现网 (Nov-30) |
  |---|---|---|
  | 全表/minterm 阈值 | ≤3 全表 / >3 minterm | **≤5 全表 / >5 minterm**（line 1218 `if len(vs) <= 5:`）|
  | >32 minterm | 截断 + 指向 [2] 简化式 | **全量列所有 ones**（line 1231 注释"Previous cap at 32 rows truncated ... user-required: full enumeration"）|
  | `_fold_expr` | 已加（msg 24 diff） | 仍在（line 295）✓ |
- ⇒ **现网文件不能直接当 reference solution**（阈值与 trace 任务不符）。next round 须重建 Nov-24 行为。

## r5_functional_report.py 结构（造题所需）
- 1686 行，仅 `import os/re/sys`（**自包含，无 sibling 依赖**）
- 入口：`main()` line 1656，`sys.argv[1]`=netlist 路径，可选 `--truthtable <file> --signal <name>`
- netlist 格式：标准 CDL — `.SUBCKT name ports...` ... `Xinst cell pins...` ... `.ENDS`
- stdcell 识别 `classify_stdcell`（line 35）：cell 名形如 `invx1`/`nand2x1`/`nor3x0`/`and2x1`/`or2x1`/`xor2x1`/`xnor2x1`/`bufx1`，正则 `^([a-z]+?)(\d*)([lstfvywbnm]?)x(\d+...)$` → func=inv/buf/nand/nor/and/or/xor/xnor
- instance：`X` 开头或 `I` 开头(>2 char)；`cell_name` 取最后一个非参数 token；输出 pin = 最后一个非 rail 信号
- 报告分节：`--- R5 [0] Top-Level I/O ---` / `[1] Boolean reduction chain` / `[2] Simplified equations` / `[3] Truth table` / `[4] Verification` / `[5] Internal Logic Subcircuit` / `[6] USER TRUTH TABLE`
- 渲染函数：`_fold_expr`(295)、`truth_table_rows`(933)、`vars_in`、`expr_to_str`、`eval_expr`、AST 节点 AND/OR/NOT/XOR
- truth table 渲染块：line 1196-1238（top-level）+ 1581-1614（internal [5]）

## next-round 合成计划（DEBT r1637 兑现）
**case 形态**：produce 代码改造（同 CcompBiasInterfaceProduce-001 模式）
- **A (visible)**：`r5_original.py`（Nov-24 pre-edit 版：`e[:110]` 截断 + `if len(vs) > 6:` 穷举）+ `spec_A.md`（trace 的 ≤3/>3 + >32 truncate 要求）+ `task_brief_A.md` + 小 CDL netlist_A
- **B (hidden, embedded in check.py)**：不同的小 CDL netlist_B（不同 logic 输出 / 不同变量数 / 不同表达式长度 / 含常量输出）— anti-hardcode
- **deliverable**：改造后的 `r5_functional_report.py`
- **reference solution**：从现网文件重建 Nov-24 行为（threshold 5→3、恢复 >32 minterm cap）— 或直接按 trace 3 diffs 在 original 上 apply
- **check.py**：在独立 tmpdir 解 candidate zip → `python3 r5_functional_report.py netlist_B` → 解析 R5 [1] 表达式段 + [3] 真值表段，≥8 条独立断言：
  1. [1] 长表达式（>110 char）未截断（含完整末尾 token）
  2. [1] 长表达式按 ` & `/` | ` 边界折行（多段）
  3. 折行段 re-join == 完整表达式（copy-paste safe）
  4. [3] ≤3 变量输出：全表 2^n 行（含 0 和 1）
  5. [3] >3 变量输出：仅输出=1 行（minterm）
  6. [3] >3 变量表头含 `k/2ⁿ` 标注（如 `(4/32)`）
  7. [3] 输出恒 0：含"无 minterm"，无空表行
  8. [3] 常量输出（无变量）：`常量输出 = 0/1`，无 2^0 空表
  9. （可选）>32 minterm：截断 + 指向 [2]
  10. 3-seed：netlist_B 随机打乱 instance 顺序 / 输出 pin 顺序，3 次结论一致
- **negative_selftest**：3 个错解 distinct FAIL（empty→无产出 / hardcode_a→用 netlist_A 的输出名/表达式硬编码 ≠ B / core_removed→仍 `e[:110]` 截断或 >6 穷举）
- **netlist 合成要点**：需构造覆盖 ≤3 / >3 / 长表达式 / 常量 四类输出的 CDL。例：
  ```
  .SUBCKT chk A B C D E F G OUT
  Xn1 n1 A nand2x1
  Xn2 n2 n1 B nand2x1        ; OUT = NAND(NAND(A),B) ~ 2-var
  Xn3 o3 C D E nand3x1       ; 3-var full table
  Xn4 o4 A B C D E and5x1    ; 5-var -> minterm (Nov-24 spec >3)
  Xn5 o5 A B C D E F G nor7x1 ; 7-var long expr + minterm
  Xn6 o6 vss invx1           ; constant 1
  ...
  .ENDS
  ```
  （需验证 cell 名能被 classify_stdcell 识别；输出 pin = 最后非 rail net）

## 风险
- classify_stdcell 正则对自造 cell 名（and5x1/nor7x1）的识别须 next round 实测确认（可能需用真实 stdcell 名或调整命名）
- 现网文件 Nov-30 演化使 reference 重建需手工 revert 2 处（threshold + minterm cap），不能直接 scp 当 ref
- netlist 合成需保证 R5 能导出布尔功能（不走 analog/level-shifter/pass-through 分支）
