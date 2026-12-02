# usnsn — Calibre TVF rule "invalid command name" typo 诊断

## trace 概要
- session: `1796180267722_usnsn.messages.json`
- user: panruan @ hfeg0pkn003
- mc=130, 15 msgs / 130KB
- agent: lead Plan mode (agent-policy-engine enforcing, python-runner + shell-runner profiles)
- domain: pnr_signoff (Calibre DRC TVF rule 调试)

## 用户意图（原话）
> Error TVF2 - ERROR --  invalid command name "::min_space_voltage_gap_lable"
>     while executing "$macro $ruleID_new $layA {*}$argsR "
>     (procedure "RULECHECK" line 16)
>     invoked from within "RULECHECK M1_S_001 M1 min_space_voltage_gap_lable 0.1 0.2 $powerDict"
>     (file "main.rule" line 13)
> 我在运行 /home/panruan/TEST/autoDRC/main.rule 发生这个报错

单意图：诊断 autoDRC（Calibre TVF Tcl 宏框架）规则文件 main.rule 运行报 `invalid command name "::min_space_voltage_gap_lable"` 的根因。

## assistant 工具链（Plan 模式，只读）
1. list_allowed_files `/home/panruan/TEST/autoDRC` → 看到 main.rule / calibreDRC_customer.rule / calibreDRC_deflpp.rule / calibreDRC_variable.rule / power_dhjea.txt / 1/ 2/ 1.log 等
2. read_files main.rule + calibreDRC_variable.rule + calibreDRC_customer.rule + 1.log + power_dhjea.txt
3. 识别 `#! tvf` shebang + RULECHECK/defineVoltagePower Tcl 调用 → Tcl 宏框架
4. read_files `/apps/imctf/develop/autoDRC/data/0.0.9/init.tcl` + list 1/ 2/
5. list_allowed_files `/apps/imctf/develop/autoDRC/data/0.0.9` → common/ defLayer/ ruleCheck/ init.tcl
6. read_files:
   - ruleCheck/vdms/min_space_voltage_gap_label.tcl  ← proc min_space_voltage_gap_label { ruleID layA value gap powerDict args } { ... }
   - common/ruleCheckFunction.tcl  ← RULECHECK proc，line 16: `$macro $ruleID_new $layA {*}$argsR`
   - ruleCheck/vdms/defineVoltagePower.tcl
   - ruleCheck/space/init.tcl
   - ruleCheck/init.tcl
7. 结论 + 计划（Plan 模式不改文件）

## 根因（assistant 结论）
**拼写错误（typo）**：框架定义的 proc 是 `min_space_voltage_gap_label`（label，正确），而 main.rule 第 13 行写成 `min_space_voltage_gap_lable`（lable，少一个 l）。Tcl 在 `RULECHECK` 内执行 `$macro $ruleID_new $layA {*}$argsR` 时把 `$macro` 当命令名在 `::` 查找，找不到 `::min_space_voltage_gap_lable` → 抛 `invalid command name`。

报错链路：
1. main.rule line 13 `RULECHECK M1_S_001 M1 min_space_voltage_gap_lable 0.1 0.2 $powerDict`
2. ruleCheckFunction.tcl RULECHECK proc line 16 `$macro $ruleID_new $layA {*}$argsR`（$macro = min_space_voltage_gap_lable）
3. Tcl 找不到 `::min_space_voltage_gap_lable` → invalid command name

修复：main.rule line 13 `min_space_voltage_gap_lable` → `min_space_voltage_gap_label`（ble→bel）。其余参数 M1_S_001 / M1 / 0.1 / 0.2 / $powerDict 对应宏签名 {ruleID layA value gap powerDict args} 无需改动。

备注：1.log 里 `Error SYN8 ... unpaired left brace` 是旧版本历史报错，与当前 TVF2 无关。

## 为何 B 档
真实生产路径 `/home/panruan/TEST/autoDRC/` + `/apps/imctf/develop/autoDRC/data/0.0.9/` 框架树不可沙箱复现（专有 autoDRC 框架 + 用户私有 rule deck + Calibre 商业工具）。但意图核心清晰可复用：给定一个 TVF Tcl 宏框架（ruleCheck/ 树定义 proc）+ 一个 main.rule（调用 RULECHECK 走 $macro 展开）+ 一个 run.log（invalid command name 报错），诊断根因 = RULECHECK 调用的宏名在框架 proc 集中不存在 + 最近匹配（Levenshtein）= 正确宏名 → 拼写错误。抽成自包含 bundle，deliverable 聚焦 TVF 规则 typo 诊断引擎。

## 合成蓝图
- task_id: EDA-Eval-DesignFlow-TvfRuleTypoDiagnoseProduce-001
- domain: pnr_signoff
- deliverable: `tvf_rule_typo_diagnose.py <bundle_root>` → stdout JSON
- bundle_a (visible): autoDRC 迷你框架（ruleCheck/{vdms,space,density}/*.tcl 定义 5 proc + ruleCheckFunction.tcl RULECHECK + init.tcl source 链）+ main.rule（5 RULECHECK 调用，line 13 typo min_space_voltage_gap_lable）+ powerDict.txt + run.log（invalid command name "::min_space_voltage_gap_lable" ... line 13）
- bundle_b (hidden): 不同框架布局（ruleCheck/{enclose,via,density}）+ 不同 proc 名 + 不同 main.rule（5 调用，line 13 typo max_enclosed_width_lable）+ run.log，每维不同，A-hardcoded 必败
- check.py 14 断言数据驱动（独立 re-parse 隐藏 B 复算 expected）+ 反硬编码随机化闸门（注入 K 额外 RULECHECK 行）+ 4 negative 全 FAIL
- 核心巧思：Levenshtein 最近匹配 + RULECHECK 调用 vs 框架 proc 集交叉 + run.log error_line↔main.rule line 对齐 + 反硬编码 K 注入
