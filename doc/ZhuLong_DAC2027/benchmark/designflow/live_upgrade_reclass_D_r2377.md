# Lite-500 L2.live 升级候选 re-class (r2377, 2026-12-08)

## 背景

r2376 收口 Lite-D L2.live=37/66 剩余 29。本轮对 60 条待升名单逐条扫描 +
13 条深读 check.py/prompt/assets，确认剩余候选的通病A gap 现状。

## 方法

1. 全量扫描 60 条待升 case 的 check.py：判据 `has-gold`（独立 gold 重解析 /
   byte-identical / exact-value-set = 强静态，无 gap）vs `no-gold`（regex/count
   only = 可能弱静态，有 gap）+ deliverable 类型（deck vs report/QA）。
2. 深读 13 条候选的完整 check.py + prompt + assets + ref solution，逐条判定
   通病A gap 是否真实存在、live tooth 是否有独立牙。

## 结论：剩余 60 条分三类

### A. 强静态无 gap（confirmed NA, ~50 条）

check.py 用独立 gold 重解析 / byte-identical / exact-value-set，候选输出与
gold 逐字段对比。live elaboration 对任何过静态的候选都恒 PASS = 橡皮图章，
违反 L2.live「断言须验证真实工具产物，不能只查文件存在性」精神。

深读确认的代表：
- **NetlistTailStripProduce-001**: cond j/l `cleanedA==goldA_cleaned`
  byte-identical + cond l `cleanedB==goldB_cleaned`。候选输出逐字节等于 gold
  ⇒ cleaned 必是合法 Verilog，elaboration 恒 PASS，无增量牙。
- **MosSizeDoeGen-001**: cond e/f/g N1/N2/P 值集合==期望集合（exact string
  set）+ cond d 行数==|N1|*|N2|*|P| + cond h N_nf==floor(N1/nf_base)+1 逐行。
  CSV 被逐字段锁定到期望值集，任何过静态的 CSV 值都是合法 SPICE size
  ⇒ HSPICE .data sweep 恒 conclude，无增量牙。
- **MosfetBlockInventoryQA-001**: 17 conds，独立 gold re-parser
  (`_GT_MLINE`/`_GT_W`) 逐字段对比 candidate report（names/types/W/L/voltage/
  lib）。cheat fabricate 必被 gold re-parse 否决，HSPICE 无增量。
- **LatchListMatch-001**: 15 conds，候选匹配 list→netlist 输出 text report
  （3-line header + arrangement rows），非 deck；输出不含 .SUBCKT body，
  无可 elaborate 产物。
- **InstCdlConsist-001**: 候选分析 .inst vs .cdl 输出 JSON 一致性报告，
  非_deck；.cdl 是输入（恒合法），候选不产出 deck。
- **ErcSetupGen-001**: 候选产出 ercSetup.tcl（电压标注 TCL），非 deck；
  live 需跑完整 Calibre PERC ERC flow（需 layout DB），沙盒不可行。
- **SchWireCorridorRouteProduce-001**: 候选产出 route_wires(spec)→dict
  （几何布线 plan JSON），独立 gold 复算 channel 分配，非 deck。
- **SramHierAdapter-001**: 候选产出实例名解码 + 网表变换规划（analysis），
  非_deck。
- **LibCell-001**: 候选产出 `<Library> <Cell>` text list（lookup 表），非 deck。
- **StdcellRerunCollect-001**: 候选产出 collected errors + rerun.py
  （text processing），非 deck。
- **MBistAnalyze-001 / RasNetlistAnalyze-001**: 候选产出 JSON 拓扑/功能分析
  报告，非 deck。
- **FineSimJobMonitorImproveQA-001**: 候选分析 run5.sh 输出 JSON 报告；
  check.py 的 "finesim" 是字符串字面量（A_FORBIDDEN list），非 subprocess
  调真 finesim binary。纯静态分析任务。

### B. QA/analysis/inventory（deliverable 是报告，NA, ~3 条）

deliverable 是 JSON/CSV 分析报告（非 deck/netlist），无 elaboration 对象。
代表：HierDescend-001 / IrunLogNetlistMissingModDiagQA-001 / ReadsigCM-001 /
RsDistReport-001。

### C. 弱静态有 gap（needs deeper look, ~7 条）

check.py 无独立 gold，regex/substring/count only。candidate 产出物结构被
regex 校验但语义未被独立验证。潜在 live tooth 候选，但需逐条评估 live 牙
可行性：

- **AutoCellFlow-001** (mc340, schematic_netlist): 候选产出 9 个 TCL 文件
  （run/layers/viadefs/globals/rules/place/route/layer_functions + loss_para.log
  + flow_manifest.json）。check.py cond d-h 全 regex/substring 校验 TCL 文本
  结构（source 顺序 / tech_name / glob / folding_specs / layers ld/dt），
  **从不跑 TCL**。通病A gap 真实：候选可产结构正确但 Aether API 调用不存在
  / TCL 语义错误的 TCL 文件过全静态。**live tooth = .75 Aether run_code('tcl',
  source run.tcl) 验证 TCL 可执行 + Aether API 被识别**。可行性：需确认 .75
  Aether TCL 解释器可用 + pcell/CDL fixture 准备。**next-round 首选**。
- **MosSizeDoeGen-001**: 见 A 类（深读后确认 exact-value-set 太强，无 gap，
  从 C 移到 A）。
- 其余 5 条（HierDescend / IrunLogNetDiag / ReadsigCM / RsDistReport /
  StdcellRerunCollect）: deliverable 是 analysis/collector，live tooth 需
  评估是否有 elaborable 产物。

## next-round 行动

1. **AutoCellFlow-001**: 探 .75 Aether TCL 可执行性
   (`run_code('tcl', 'puts OK')` probe) → 若可用，建 Level-1 fixture
   （最小 pcell TCL + CDL + tech layers）→ check_live 4 conds
   (p env-skip / q run.tcl source-chain 可执行无 fatal / r cross-input A /
   s live_neg 破坏 API 名过静态但 Aether 拒)。
2. 若 AutoCellFlow Aether 不可行，转 StdcellRerunCollect-001 评估
   （collector 产出 rerun.py，可能可 pyAether run_code('skill') 实跑）。
3. 若 C 类 7 条均不可行，Lite-D L2.live 天花板≈37-40，需向用户报告
   66 目标不可达（剩余 case 静态已足够强，live 无增量牙）。

## 数据

- 全量扫描脚本: `/tmp/scan_gap.py`（60 条 has-gold/produces-deck/QA 标注）
- 深读 13 条 check.py 完整原文（见上方代表 case 列表）
- 结论：37 done 中已消耗全部 deck-gen + regex-only-gap case；剩余 60 条
  以强静态/QA 为主，C 类 7 条是最后可能的升级面。
