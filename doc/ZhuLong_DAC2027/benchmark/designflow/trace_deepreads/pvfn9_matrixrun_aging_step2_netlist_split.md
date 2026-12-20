# pvfn9 deepread — matrixrun Perl aging step1/step2 netlist dir split

- **trace**: rongjiez@hfeg0plg58 (10.129.35.82) session `1795435608447_pvfn9` (mc18, 16 msgs, 2026-11-23)
- **domain**: characterization (FineSim aging simulation flow runner)
- **verdict**: GOLD · portable produce (pure Perl text, no EDA tool / PDK / large-file dependency)
- **status**: claimed r1642, DEBT r1643 synthesize

## 用户真实意图（trace-faithful）

U0 原话：「@matrixrun 这个脚本中有一个单独的AgingSim的功能，在aging的情况下，仿真分为step1和step2，现在这两个共用一个 `$NetlistDirName`，现在希望step1和step2的 `$NetlistDirName` 分开，增加一个输入参数 `$NetlistDirName2` 为step2所用，代码应该怎么修改，不要影响其他功能，给出修改代码，不要直接修改文件」

意图 = **produce 修改后的代码**（用户明确「给出修改代码，不要直接修改文件」），非 analysis-only Q&A。属于 characterization（aging sim）+ 写脚本意图，合规。

## assistant 解法（trace-faithful，5 处改动 + 向后兼容）

`$NetlistDirName` 在 `SetGlobalPath()` 驱动三处：`$NetlistDir`（createSimDir ln -s 的网表源）/ `$MatrixDir`（MatrixRun_…）/ `$SnapshotDir`（Snapshot_…）。aging 的 `${MatrixDir}_step1/_step2` 在循环前用**原始** `$MatrixDir` 算好存局部 `$AgingStep1Dir/$AgingStep2Dir`，循环末尾 monitor 用原始 `$MatrixDir`。

解法核心：给 `SetGlobalPath` 加**可选第二参数**（netlist dir override），**只覆盖 `$NetlistDir`**，`$MatrixDir/$SnapshotDir` 仍用全局 `$NetlistDirName` → 只换 step2 网表源，不破坏输出目录与 monitor。

5 处改动：
1. 新增 `my $NetlistDirName2 = "";` 声明（在 `$NetlistDirName` 之后）
2. GetOptions 加 `"nr2=s" => \$NetlistDirName2`
3. step2 循环里 `SetGlobalPath($ControlFileName, $NetlistDirName2 || $NetlistDirName)`
4. `SetGlobalPath` 头部加 `my $NetlistDirOverride = shift; my $NetlistDirName_eff = (defined && ne "") ? override : $NetlistDirName;`，`$NetlistDir` 行用 `$NetlistDirName_eff`，`$MatrixDir/$SnapshotDir` 不变
5. showUsage 加 `-nr2` 说明

关键 Perl 作用域论证（U2/U4 追问）：为何用 `$NetlistDirName_eff` 而非 `my $NetlistDirName` 同名遮蔽 —— ① 同名 `my` 初始化时 RHS 解析到正在声明的局部自己（undef）→ fallback 失效；② 遮蔽会让 `$MatrixDir/$SnapshotDir` 也被污染 → monitor 跑偏。`$ControlFileName` 能安全遮蔽是因为其值来自 `shift`（不引用自身名字）且函数内无其他路径依赖原始全局值。

## reframe 为 produce 便携自包含工具（next round 合成计划）

**任务形态**：给 SUT 原始 `matrixrun_original.pl`（含 `SetGlobalPath` + aging step1/step2 循环段）+ `spec.md`（加 `-nr2/$NetlistDirName2`，只覆盖 step2 的 `$NetlistDir`，`$MatrixDir/$SnapshotDir` 不变，向后兼容），交付修改后的 `matrixrun.pl`。

**check.py（≥10 cond，纯文本解析 Perl，无 EDA 依赖）**：
1. 交付件非空、是合法 Perl 文本
2. 声明了 `$NetlistDirName2`
3. GetOptions 含 `nr2=s` 选项
4. `SetGlobalPath` 接受第二可选参数（signature 有第二个 shift / `@_` >=2）
5. `$NetlistDir` 赋值用 `_eff`/override 值（不再裸用 `$NetlistDirName`）
6. `$MatrixDir` 仍用全局 `$NetlistDirName`（未被 override 污染）
7. `$SnapshotDir` 仍用全局 `$NetlistDirName`
8. step2 循环调用 `SetGlobalPath(...)` 传入 `$NetlistDirName2 || $NetlistDirName`（fallback）
9. showUsage 含 `-nr2` 帮助文本
10. **未用 `my $NetlistDirName` 同名遮蔽**（grep 反向断言：SetGlobalPath 内不出现 `my $NetlistDirName =` 同名声明）—— 抗「错误解法」
11. 向后兼容：无第二参数时 `$NetlistDirName_eff == $NetlistDirName`（逻辑等价检查）
12. 3-seed：spec 里 override 名/路径/randomize 不影响上述结构断言

**anti-hardcode B**：用与 A 不同的隐藏 `matrixrun_B.pl`（不同变量名 `$NetlistDirNameB`？不行——必须保持原变量名否则断言失效。改用不同 netlist 目录名值、不同 step1/step2 控制文件名、不同 FinesimDir 路径，结构断言不变）。B 的隐藏点 = 不同路径字符串值，断言只验结构不验具体路径值。

**negative（≥3 distinct first-fail）**：
- empty → c1 非空
- hardcode_a（打印 A 的修改补丁而不改 B 脚本）→ c4/c5 B 的 `$NetlistDir` 未用 override
- core_removed（`$MatrixDir` 也被 override 污染——错误解法）→ c6 `$MatrixDir` 用了 override 值
- wrong_shadow（用 `my $NetlistDirName` 同名遮蔽）→ c10 反向断言命中
- no_fallback（step2 调用不传 `|| $NetlistDirName`）→ c8

## 风险 / 待确认（next round 入口）

- **原始 matrixrun.pl 获取**：trace 里 assistant 引用了精确代码行但未完整贴出整脚本。next round 须从 rongjiez@hfeg0plg58 工作目录找 `matrixrun` 脚本（或从 trace tool_results 里提取 assistant 读到的完整脚本）。若脚本过大，只截取 `SetGlobalPath` + aging step2 循环 + GetOptions + showUsage 段作为 visible-A（保持 faithful）。
- **是否需要跑 Perl 解释器验语法**：check.py 可用 `perl -c` 做语法检查作为额外断言（.75 有 perl），但核心断言靠文本解析即可（便携）。
- ≥8 cond 充裕（已列 12），k_rationale == k_check ≥ 8 满足。

## 结论

GOLD · portable · characterization · 造题料合格。next round (r1643) 兑现合成 `EDA-Eval-DesignFlow-MatrixrunAgingNr2SplitProduce-001`。
