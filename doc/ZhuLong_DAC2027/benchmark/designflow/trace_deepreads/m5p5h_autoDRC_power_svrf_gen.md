# Deepread: 1795507747215_m5p5h — Calibre DRC autoDRC power config / SVRF gen

## Trace meta
- session: 1795507747215_m5p5h.messages.json
- user: panruan @ hfeg0plg76 (10.129.8.124)
- mc: 99 (drc:480 calibre:442 pdk:9 .gds:5)
- domain: physical_verify
- size: 346KB, 45 msgs, 24 flow lines
- mode: all user msgs are mode="plan" (Q&A / debugging)

## User intent
panruan 在用 Calibre DRC autoDRC 框架（TVF = TCL Verilog Format，TCL 包 SVRF）。
- main.rule 调 defineVoltagePower.tcl，读 power 配置文件（power_dhjob.txt），生成 SVRF SETLAYER 命令做 power net layer 定义
- 用户在调试 main.rule 运行：SYN8（大括号不配对）、RES2（未定义 layer MT2NET）
- 学习 defineVoltagePower / metallist / option / connect 机制
- 纯 Q&A session（plan 模式），无 act 交付件

## 关键文件（真实内容已取）
- **main.rule** (225行 TVF/TCL): source defineVoltagePower.tcl, 调 defineVoltagePower $powerTxt $checkList powerDict, checkList=[M1 M2 M3 M4 M5 M6]; 有 RULECHECK/DEFINE_param/REPLACE_param/DRCparam proc
- **defineVoltagePower.tcl** (98行 TCL): parse_power_file + parse_connect_file + parse_option_file → 生成 SETLAYER (WITH TEXT 形式) + NET AREA RATIO; 用 #IFDEF/#ENDIF 包 metal option; label_trim_end 去 !/? 后缀
- **power_dhjob.txt** (59行): "Define Power" 段 40 个 power net（vdd1!/vcc!/vss!/vbn! 等，含负电压 vbn!=-0.1/vkb!=-0.7）+ "Define Connect" 段 6 条 connect chain（MT2-PCU-M0U / M0U-CT-M1 / M1-V1-M2 / ...）+ option（metal_net_suffix=NET, metal_pin_suffix=_pin, power_pin_level=PRIMARY ONLY）

## 合成决策
取用户「把 power 配置解析 + SVRF SETLAYER 生成做成可复用 Python 模块」的核心意图：
- **case ID**: EDA-Eval-DesignFlow-PowerNetSvrfGen-001
- **tier**: L1 离线 Python（纯标准库，不依赖真实 EDA 工具）
- **track**: B (reframe)
- **judge_layers**: [L0, L1]
- **A**: power_config_a.txt (真实 power_dhjob.txt，40 net / 6 chain)
- **B**: power_config_b.txt (14 net / 4 chain，含 VBIAS? ?后缀、VNNEG! 负电压、power_suffix _P option)
- **check.py**: 14 断言 a-n（parse/voltage gap/setlayer format/cross-input/determinism）
- **negatives**: empty / print-only / naive-grep 全 FAIL

## 与已有 case 区别
- vs AutoViaDeckPatch-001: 后者 Calibre DRC deck 宏 patch + DRC/stream-in 判读；本 case power config 解析 + SVRF 生成
- vs PrcMetalFilterRefactor-001: 后者 PRC config.table/metal_ranges token 过滤；本 case power 配置分段解析 + 电压 gap + SVRF SETLAYER
- vs SvrfKwExtract-001: 后者 SVRF 关键词提取；本 case power config 解析 + SETLAYER 生成
