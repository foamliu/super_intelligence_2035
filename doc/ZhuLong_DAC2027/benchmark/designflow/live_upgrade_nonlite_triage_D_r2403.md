# non-Lite D LIVE-UPGRADE 三分类轮 r2403 (2026-12-09)

## 背景
- 接续 r2400 deck-gen 家族抽审（7 条：NA×5 / REQ×1 LdoTbGen-001 已 r2402 升级 / OPT×1 PostsimTbWrapperGen）。
- 本轮抽审 spice-deck 操控/生成家族 7 条（桩体检 §2.1 + compile-check-lens 判据）。

## 三分类判据（同 r2400）
- **NA**：deliverable 产物静态可全验（纯文本/JSON/解析报告；或结构重算 oracle；或 regex 命中即 HSPICE 语法合法）。
- **REQ**：deliverable = 候选合成的 SPICE deck / Verilog 网表，静态用 substring/regex 验结构（非 byte-identity），候选可造「关键字齐但 HSPICE/ncvlog 拒」的退化 deck → 需真 EDA elaboration tooth。
- **OPT**：部分算数（elaboration 牙边际收益低或 judge 造 stub 成本高）。

## 本轮抽审（spice-deck 操控家族 7 条）

| case_id | domain | 静态判据 | 判定 | 理由 |
|---|---|---|---|---|
| SpiceSweepOptimizeProduce-001 | spice_sim | 全数值重算 from B CSV（best feasible/best_objective_abs/metrics 精确 1e-9）+anti-hardcode A+determinism+空 CSV guard | NA | 产物=JSON 分析（非 deck），全数值重算，realbin=0；右形错值 stub→cond j/k FAIL |
| PwlDecodeStimGen-001 | schematic_netlist | 独立 parser 重算 PWL (t,v) 对 _pairs_match 1e-6 + decode/v_peak/scale 数值 + C cross-input + 3-run md5 | NA | PWL 对结构化重算（非 substring），realbin=0；PWL 对错值→cond d/g FAIL |
| SpiceMeasInject-001 | spice_sim | 精确 regex _has_line 验注入 .meas/.probe 行完整 HSPICE 语法 + cross-input C(XSENSE vs XTOP)+anti-hardcode A literals+robustness | NA | regex 命中即 HSPICE 语法合法，语法牙已被静态覆盖，realbin=0；错注入 token→cond f/g/h FAIL |
| OscSpDeckMigrateInclude-001 | spice_sim | 深度 .alter block 嵌套结构分析（active_trim_alters/includes_in_active_trim/commented=0）+path 计数+structural_markers+anti-hardcode A+3-run md5 | NA | .alter 嵌套结构重算（非 substring），realbin=0；错嵌套→cond h FAIL |
| SpiceMismatchSweep-001 | spice_sim | 独立 oracle _oracle_find_sweep_line/_oracle_delvto_lines 重算 replaced_index/delvto_count/line_count/filenames + manifest schema + C cross-input | NA | deck-split 变换结构重算（非 substring），realbin=0；错 split index/filename→cond d/e/n FAIL |
| ParallelMeasFanout-001 | spice_sim | shell 脚本结构（set -euo pipefail/usage guard/measure_one 内容/submit_all LSF）+anti-hardcode+nagios | NA | 产物=shell 脚本（非 SPICE deck），无 EDA 二进制可验，realbin=0；错 shell 结构→cond d/e FAIL |
| SpTestbenchParamFix-001 | spice_sim | line-anchored regex 验修复 deck 含正确 token（.param pvcc/Vvdbias 注释/.option/.tran/.probe/.end）+cross-input A/B2+anti-hardcode fix_a!=fix_b | OPT | cheat vector 边际：候选可 append .tran 满足 regex 保留原 .tran→HSPICE duplicate 拒；但 cond(e)需真实 comment 原 active Vvdbias（非 append 可过）+cond(i)Vvbn/Vvbp active dc anchored→需真实编辑；HSPICE compile 牙边际低且 deck 含 .inc chenhuiw_RowAct.netlist/.lib 沙箱缺失需 judge 造 stub，倾向 OPT 不升级 |

## 小结
- 本轮 7 条：NA×6 / OPT×1 / REQ×0。
- 累计 non-Lite D 已审 14/485（r2400 7 + r2403 7）。
- 观察：D shard spice-deck 操控家族以「结构重算 oracle / 精确 regex 命中即合法 / shell 脚本产物」为主，REQ 信号弱（与 r2400 一致）。REQ 仅出现在「spec-driven 从零合成 deck + substring 关键字验」组合（如 LdoTbGen-001）。
- 下一轮方向：转向 from-scratch deck 合成候选（TimingMeasFileGen / DqBusStimulusGen / ChPulseRespGen / SxProbeGen 等 Gen 家族），优先找 spec-driven 合成 + substring 验的 REQ。

## 心跳
- non-Lite D 三分类：本轮抽审 7（NA×6 / OPT×1 / REQ×0），累计 14/485。
