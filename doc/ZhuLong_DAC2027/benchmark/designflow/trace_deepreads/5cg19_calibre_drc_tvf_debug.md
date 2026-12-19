# Deepread: 5cg19 — Calibre DRC main.rule 调试 + TVF defineVoltagePower 函数讲解

## Trace source
- session: `1795507740391_5cg19.messages.json`
- user: panruan @ hfeg0plg76
- mc: 99 (calibre:442 / drc:480 / pdk:9 / .gds:5 / cmos:4 / gdsii:2 / verilog:1)
- domain: physical_verify (Calibre DRC rule debug + TVF 函数语义)
- msgs: 45 (1.1MB? 实测 345KB), 模式 plan（Q&A 为主，无文件写入交付）
- 采集: r1700 选料轮，.75 eda_flow MCP ssh hfeg0plg76 scp

## 用户意图（真实任务流）
1. `/home/panruan/TEST/autoDRC/main.rule` 怎么跑 → Calibre DRC `calibre -drc main.rule`
2. 跑出 `ERROR SYN8 on line 28 - unpaired left/right brace` → 调试花括号配对
3. 修完 SYN8 → `ERROR RES2 on line 15 of SVRF generated from TVF - undefined layer name parameter: MT2NET` → 调试层名未定义
4. 追问 `defineVoltagePower` 函数的具体执行过程（传参 configPath/metalList/pDict）
5. 追问 `metallist` 是否没用上 → 实际在 args option 分支用到
6. 追问 `option` 和 `connect` section 各自作用
7. 追问 `connect` 再详细介绍

属 debug-Q&A + doc-search 意图（合法真实意图）。无文件交付，交付物=解释/诊断结论。

## 关键文件（已从 .75 ssh 抓取原文）

### main.rule（/home/panruan/TEST/autoDRC/main.rule）
```tcl
#! tvf
source /apps/imctf/develop/autoDRC/data/0.0.9/init.tcl
set runsetDir "[file dirname [file normalize [info script]]]"
set checkList [list M1 M2 M3 M4 M5]
set powerTxt $runsetDir/power_dhjob.txt
defineVoltagePower $powerTxt $checkList powerDict
#RULECHECK ... (注释掉的样例行)
RULECHECK   M0A_S_005_00_p      M0A         min_space_45degree             0.0790          {region PERI}  {otherLayA "M0A:0"}
puts ">>>>DEBUG: $powerDict"
```
注意：main.rule 顶部是 `#! tvf`（Tcl-based 规则文件标记），`tvf::VERBATIM{}` 块在此版本已无（早期版本 line1 有空 VERBATIM 引发 SYN8 误判，实际根因见下）。

### defineVoltagePower.tcl（/apps/imctf/develop/autoDRC/data/0.0.9/ruleCheck/vdms/defineVoltagePower.tcl）
```tcl
proc defineVoltagePower { configPath metalList pDict args} {
  upvar $pDict powerDict
  set powerDict    [parse_power_file   $configPath]   ;# Define Power section
  set metalDict    [parse_connect_file $configPath]   ;# Define Connect section
  set optionDict   [parse_option_file  $configPath]   ;# Define Option / inline option
  set power_suffix [dict_get $optionDict power_suffix]        ;# !
  set net_suffix   [dict_get $optionDict metal_net_suffix]   ;# NET
  set pin_suffix   [dict_get $optionDict metal_pin_suffix]   ;# _pin
  set pin_level    [dict_get $optionDict power_pin_level]    ;# PRIMARY ONLY
  # args option 分支：metalList.$key = concat $metalList $value（这里 metalList 被用到）
  foreach optionInfo $args { if {[llength $optionInfo]==3 && [lindex $optionInfo 0]=="option"} { set key [lindex $optionInfo 1]; set value [lindex $optionInfo 2]; set metalList.$key [concat $metalList $value] } }
  # optionList = metalDict 非 default 的 key
  # 主循环：对每个 powerName × defaultDict 中每个 metalName：
  #   tvf::SETLAYER $powerName.$metalName = WITH TEXT $metalName$net_suffix "$powerName$power_suffix" $metalName$pin_suffix $pin_level
  #   即生成 <power>.<metal> = WITH TEXT <metal>NET "<power>!" <metal>_pin PRIMARY ONLY
  #   lappend powerMetalList / powerMetalList_$powerName
  # option 分支：对 optionList 每个 key × power × 该 key 下 metal，再 SETLAYER（去重）
  # 最终：tvf::SETLAYER $metalCheck.$powerName = NET AREA RATIO $metalCheck$net_suffix OVER [powerMetalList...] > 0
  #   metalCheck 来自 $metalList（checkList {M1 M2 M3 M4 M5}）
}
```
辅助 proc：`label_trim_end`（去末尾 ! 或 ?）、`parse_power_file`/`parse_connect_file`/`parse_option_file`（三个 section 解析器）、`dict_get`。

### power config（power.txt 模板 / power_dhjob.txt 实际）
三 section 结构：
```
Define Power
option power_suffix !
option power_pin_level PRIMARY ONLY
vdd1  1.8  1.8
vddq  1.1  1.3
...（30+ power domain）

Define Connect
option metal_net_suffix NET
option metal_pin_suffix _pin
M1-V1-M2
M2-V2-M3
M3-V3-M4
M4-V4-M5
M5-V5-M6
M6-HLV-HLP
HLP-HSP
HSP-HSV-M3A
M3A-V2A-M2A
M2A-V1A-M1A
M1A-CTA-M0C
M1A-TDV-M4A
M4A-FPA-FPZ
```

## 两个错误的根因（assistant 诊断结论）

### SYN8（unpaired brace, line 28）
- 错误码 SYN8 = SVRF 语法解析器报花括号不配对。
- 根因：早期 main.rule line1 有空的 `tvf::VERBATIM{}`，导致后续 Tcl 代码（proc/set/source）被 Calibre 当 SVRF 解析，brace 配对逻辑错乱。
- 关键认知（用户纠正 assistant）：`tvf::VERBATIM{}` **外面是 Tcl**，**里面是 SVRF**。空 VERBATIM = 没有 SVRF 块，纯 Tcl 驱动脚本。
- 修复：去掉空 VERBATIM 或在 `#! tvf` 标记下正确组织 Tcl/SVRF 边界。

### RES2（undefined layer name MT2NET, SVRF line 15 from TVF）
- 错误码 RES2 = SVRF 引用了未定义的 layer name。
- 根因：`defineVoltagePower` 主循环遍历 `metalDict` 的 **default** 字典中**所有**金属（来自 Define Connect 的 M1/M2/M3/M4/M5/M6/HLV/HLP/HSP/M3A/M2A/M1A/M0C/M4A/FPZ...），对每个 metal 生成 `$metalName$net_suffix` = `<metal>NET` 层（如 M1NET/M2NET/.../MT2NET）。
- 但 `checkList = {M1 M2 M3 M4 M5}` 只含 5 个金属，connect 文件里的金属名是 `M1..M6` 等（非 MT2）。错误信息里的 `MT2NET` 说明实际 power 文件中金属名是 `MT2` 而非 `M2`（不同 runset 命名），而 `calibre.layer` 未定义 `MT2NET` 层。
- 修复：在 calibre.layer / layer definition 中补上 `MT2NET` 等所有 `<metal>NET` 层定义，或修正 power 文件金属名与 layer 文件一致。

## defineVoltagePower 函数语义（assistant 讲解结论）
- 签名：`defineVoltagePower configPath metalList pDict ?args?`
  - configPath: power 配置文件路径（含 Define Power / Define Connect / inline option 三 section）
  - metalList: 待做 power-ratio 检查的金属列表（checkList {M1 M2 M3 M4 M5}），用于最终 `NET AREA RATIO` 检查
  - pDict: 输出 powerDict（upvar），存 parse_power_file 结果
  - args: 可选 `{option key value}` 三元组，扩展 metalList 为 metalList.$key（用于 ifdef/else 分支检查）
- 流程：
  1. parse 三个 section → powerDict / metalDict(connect) / optionDict
  2. 读 option: power_suffix(!) / net_suffix(NET) / pin_suffix(_pin) / pin_level(PRIMARY ONLY)
  3. args option 分支：metalList.$key = concat metalList value（**metalList 在这里被用到**，用于按 option 分支扩展检查金属）
  4. 主循环：每个 power × default 段每个 metal → `SETLAYER <power>.<metal> = WITH TEXT <metal>NET "<power>!" <metal>_pin PRIMARY ONLY`，收集 powerMetalList
  5. option 分支：对 optionList(非 default key) 每个 key × power × 该 key 下 metal，去重后 SETLAYER
  6. 最终检查：`SETLAYER <metalCheck>.<power> = NET AREA RATIO <metalCheck>NET OVER [powerMetalList] > 0`（metalCheck 来自 metalList / metalList.$key）

## option vs connect section 作用（assistant 讲解结论）
- **Define Power section**: 列出所有 power domain 名 + 典型/烧入电压（vdd1/vddq/vcc/vss...），被 parse_power_file 解析为 powerDict。
- **inline option（Define Power 内）**: `power_suffix !`（power 名后缀，如 vdd1!）/ `power_pin_level PRIMARY ONLY`（pin 级别筛选）。
- **Define Connect section**: 金属连通链（M1-V1-M2 表示 M1 经 V1 via 连到 M2），被 parse_connect_file 解析为 metalDict（default 段 = 全部连通对；可有多段按 option key 分组）。`metal_net_suffix NET` / `metal_pin_suffix _pin` 是 inline option。
- **connect 作用**: 定义哪些金属在物理上连通属于同一 power 网络，defineVoltagePower 据此为每个 power×metal 生成 SETLAYER，再用 NET AREA RATIO 判断某金属 net 是否覆盖该 power 的所有连通金属 → 用于 power 完整性/DRC 检查。

## Cast 计划（下轮 synth，DEBT）
- 类型：produce-task L1（纯 stdlib，离线解析），physical_verify
- 交付：`drc_tvf_debug_report.py` CLI，读 main.rule + defineVoltagePower.tcl + power 配置 → 输出 debug report JSON
- report 字段：
  - `syn8_errors`: [{line, code:"SYN8", cause, fix}]（识别空 VERBATIM / Tcl-SVRF 边界 / brace 不配对）
  - `res2_errors`: [{svrf_line, code:"RES2", undefined_layer:"MT2NET", source_metal, cause, fix}]（识别 defineVoltagePower 主循环生成 <metal>NET，metal 来自 connect default 段，layer 未在 layer-def 定义）
  - `define_voltage_power`: {signature, params:{configPath,metalList,pDict,args}, flow:[...], metalList_usage}
  - `sections`: {power:{domains, options}, connect:{chains, options}, option_semantics}
  - `corrected_rule`: 修复后的 main.rule 文本（去空 VERBATIM / 补 layer def）
- A 输入: 真实 main.rule + defineVoltagePower.tcl + power.txt（节选/清洗，保持原值）
- B 隐藏输入: 不同 bug 组合（不同 error line/code，不同 undefined metal 如 M6NET，不同 checkList，反硬编码）
- k≥12 断言：SYN8 识别 / RES2 识别 / undefined layer 名 / source metal 来源 / defineVoltagePower 签名 / metalList 用法 / 3 section 解析 / power_suffix / net_suffix / connect 链解析 / corrected rule 去空 VERBATIM / corrected rule 补 layer
- 3 neg: naive_stub(硬编码 A 的错误行) / always_pass_stub / core_deleted(不解析 connect，漏 RES2)

## 备注
- assistant 在 IDX 11 用了 ask_question 工具确认 Calibre 解析模式（用户选"直接 calibre -drc, VERBATIM 外 Tcl 内 SVRF"）。
- 无文件写入交付，纯 Q&A → cast 为 produce-task 需把"诊断结论"物化为 JSON report，teeth 来自具体错误码/行号/metal 名/函数签名的结构化校验。
- main.rule 实际只有 ~30 行有效内容，defineVoltagePower.tcl ~90 行，power.txt ~60 行 → 资产体积小，适合 self-contained。
