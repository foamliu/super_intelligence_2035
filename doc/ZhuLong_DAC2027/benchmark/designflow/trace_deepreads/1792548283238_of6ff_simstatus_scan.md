# Deepread — 1792548283238_of6ff (mengxind) SimStatusScanReport

- **trace**: `1792548283238_of6ff.messages.json` on hfeg0plg93 (10.129.8.225), 250KB / 56 msgs, agent=lead
- **user**: mengxind (mc=89, hspice:64 / spectre:22 / schematic:657 / netlist:416 — B-domain spice_sim dominant)
- **真实意图**: 用户「请帮我分析昨天的仿真状态」(analyze yesterday's simulation status)

## 环境 & 目录布局

Empyrean Aether 2025.06.sp3 + FineSim/HSpice/PrimeSim。仿真数据落在
`/home/mengxind/simulation/mengxind/commonIP*/`。两种布局：
- **Pre-sim (Spectre)**: `<lib>/<cell>/schematic/Results/<run>/netlist.log`
- **ALPS (HSpice)**: `<lib>_<cell>_schematic_ALPS/netlist.log` (内含 `Presim/`, `ihnl/` 子目录)

## agent 行为流

1. `list_allowed_files` 探 `/home/mengxind/Desktop` → 找到 `logs/simulation_panel.log`
2. `run_commands` 被禁用 ("Raw shell tool run_commands is disabled; use run_approved_command with a configured profile")
3. `run_approved_command` 用 `shell-runner`/`python-runner` profile + `-c` 内联 → 报错 "filePath must end with one of: .sh/.py" → **必须先把脚本写到 .py 文件再跑** (gotcha: 不能内联)
4. 用 `editor` 写 `/home/mengxind/Desktop/check_sim_status.py` (os.walk 扫 sim 输出文件, 按 mtime 过滤近 2 天)
5. 跑出结果: 找到 10 个 netlist.log, **无任何 .tr0/.mt0/.fsdb 波形/测量** → 仿真未实际执行, 只有网表导出
6. 读 `simulation_panel.log` → `[ERROR] Cannot create directory './runsim': a file with the same name already exists.`
7. 产出仿真状态分析报告 (markdown)

## 关键发现 (gotcha, 全部锚定为断言)

- **G1 dual layout**: Pre-sim 与 ALPS 两种目录布局都要识别 (漏任一 cell 信息残缺)
- **G2 has_results 检测**: 有 netlist.log 只代表网表导出; 必须看 `.tr0/.mt0/.lis/...` 才能判仿真器真跑过 (trace 核心发现: 7 个 IP 全部只有 netlist 导出, 无波形 → 仿真未执行)
- **G3 状态解析**: `Exit=0` success / `Exit=1` 或 `[ERROR]` fail (netlist.log 含 `Exit=<n>`)
- **G4 panel log [ERROR] 行扫描**: `simulation_panel.log` 的 `[ERROR]` 行 (Cannot create directory / License failed)
- **G5 ALPS 子目录不重复计数**: `<cell>_schematic_ALPS/Presim/`, `ihnl/` 不应被当成新 cell (slots_filled == cell_count)
- **G6 时窗 recency**: 按 `# Time` 解析 epoch 与 `now - days_window*86400` 比较; 旧仿真不算 recent (用户问"昨天", 实际最新 9 个月前 → 无 recent)
- **G7 cell 枚举**: 多 IP 变体 (DccOscIPTop/SrefOscAnlgIP/PumpOscRocIP/LvlShftVcc2VdleqRstLIP/LvlShftVcc2VwlpRstLIP/LvlShftVint2VccRstLAryIP/LvlShftVwlp2VccRstLIP) 按 cell 名唯一化
- **G8 仿真输出扩展名集合**: `.tr0/.tr1/.tr2/.ac0/.ac1/.dc0/.dc1/.sw0/.sw1/.st0/.mt0/.ma0/.md0/.raw/.fsdb/.lis/.out`

## 可移植抽象

原 deliverable 依赖 `/home/mengxind/simulation/...` 私有路径 + Aether 环境, 不可直接移植。
**可移植抽象** = 纯 Python 仿真状态目录树扫描器: `sim_status_scanner.py <sim_root> <out_json> <days_window> <now_epoch>`
→ 走 sim_root, 识别 dual layout, 解析 netlist.log 的 `# Time`/`Exit`, 检测仿真输出判 has_results,
扫 panel log [ERROR], 按 days_window/now_epoch 判 recent, 输出结构化 JSON 报告。
无 EDA 二进制依赖 (L1 judge-run, LIVE-NA)。

## 与既有 case 区分

IoMuxSimDeckGen/VcoRailTuneMeasDeckGen/OcsaSweepDeckGen (deck 生成)/NoiseCharDeckGen (.noise)/
DlyCellParalMeasDeckGen (.meas)/WvMultiFileMonPlotGen (wv)/Mt0MultilineMeasureParse (.mt0 单文件解析)/
SkewMultiLevelMinReport (skew 取 min) 全不同。本 case 独有「仿真目录树 dual-layout 扫描 +
has_results 缺失检测 + panel [ERROR] 行扫 + ALPS 子目录去重 + 时窗 recency」组合。

## 判可移植 & 三分类

判分不依赖真实 EDA 工具产物 (纯 Python 扫描隐藏目录树 B, 比对结构化 JSON) → **LIVE-NA**
(L1 judge-run, judge=[L0,L1], 不触 L2.live)。

## 旧 r434 verdict 复核

r434 标 `not-clean-B-produce` (2026-11-12)。该 verdict 反映已废弃的「analysis-only=weak」
规则 (2026-11-15 用户令已废除此规则, analysis-Q&A 是合法真实意图)。本 case 把 deliverable
做成「有牙」脚本 (16 断言 + 5 neg + §4.9 trio + cross-input + anti-hardcode), 不是 free-form
文本回答, 满足 §4 判分质量。r434 verdict 不再适用。
