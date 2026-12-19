# non-Lite D 桩体检 NA-reconfirm · r2414 (2026-12-09)

**用户令**: 2026-11-27 non-Lite-485 实跑评估改造（最高优先，造题让位）。
**本轮范围**: 接续 r2409 心跳「下一轮转 pyAether 45/aether 假阳性家族 + verdi 38 波形真跑候选」。抽审 3 条 r2-bulk LIVE-NA，按 §2.1 桩体检（右形错值 stub 复跑）复核。
**结论**: 3/3 NA-reconfirm（桩体检无 GAP，诚实离线化，§7.4 非看图降级）。无 check.py / case JSON 改动，无口径变更，不登记 live_eval_changes.tsv。

## 1. SchBoundaryGenProduce-001 (schematic_netlist, taodu mc335)

- trace 真实意图: Virtuoso SKILL `generate_boundary` 移植到 Aether pyAether，`ae.dbOpenCVByType` 打开 schematic cellview → 收集 instance+pin bbox → margin+grid-snap → 建 hardFence boundary rect。
- benchmark reframe: candidate 产「planned pyAether op-sequence」(ops_log)，judge 在 spec_A/B 上独立 gold 重算 `_expected(spec)` boundary_bbox/inst_bbox + `_bbox_close` 数值容差比对，并校验 ops_log 含 openCV/checkSchematic/getBlock/createRect/applyMargin/gridSnap/close 全序列。
- 桩体检: 右形错值 stub（返回正确 ops_log 形状但 boundary_bbox 坐标全错）→ FAIL cond f (`boundary_bbox %s != expected %s`)；A-hardcode stub（硬编码 A lib/cell/instance 名）→ FAIL A_ONLY_TOKENS scan cond n + hidden spec_B 结构不同 re-run 击穿。
- 诚实离线化: live Virtuoso GUI/dbOpenCVByType I/O 被 reframe 为 spec-driven 纯 Python op-sequence 计划，核心技能（bbox 合并/margin/grid-snap/边界生成）被真实数值校验。realbin=0 合理（produce 任务范围=产计划脚本，非真开 Virtuoso）。
- 判定: **NA-reconfirm**。round → r2410-桩体检-na-reconfirm。

## 2. CellTopoClassify-001 (analog_context, harrywu mc265)

- trace 真实意图: 为时序路径反推工具写拓扑（非名字白名单）子电路分类器，读 cell subckt 内部器件结构，归类 analog_delay / level_converter / gate_delay / pure_gate。
- benchmark reframe: 输入=已解析的 SPICE subckt JSON（cell+MOS+net 拓扑），candidate 产 `classify_cell(cell) -> {type, features}`。judge 在 hidden B（6 cell，结构不同：cell/net 名、tx 数、width 全不同）上断言每 cell 的 type + feature flag（current_mirror/cross_coupled_pmos/diff_nmos_pair/analog_charge_discharge/multi_power_domain）。
- 桩体检: 右形错值 stub（始终返回 type=analog_delay）→ FAIL cond g (LvShftCore 期望 level_converter)；错 feature stub → FAIL cond f/h/k；A-hardcode stub → FAIL A_ONLY_TOKENS scan cond m。
- 诚实离线化: 核心技能=拓扑分类逻辑（被 B_EXPECT gold 逐 cell 校验），输入=.subckt 解析 JSON（非真跑 pyAether 读 schematic）。realbin=0 合理（分类逻辑不依赖 EDA 二进制）。
- §7.4 自查: 非看图降级（文本拓扑分类，无波形图）。
- 判定: **NA-reconfirm**。round → r2410-桩体检-na-reconfirm。

## 3. FsdbTrTfGlitchExtract-001 (waveform, gallopc mc86)

- trace 真实意图: 从 FineSim FSDB 波形批量提取所有信号 tr/tf + 违例过滤 + glitch 检测；trace 用 WaveView ACE 后端 (`wv -ace_no_gui`) 把 fsdb 导出成 .tbl 文本再分析。
- benchmark reframe: 输入=已导出的 .tbl 文本表 + spec JSON，candidate 产 report JSON（per-signal mode/v_high/tr_s/tf_s/n_tr_bad/n_tf_bad + violations + glitches）。judge 在 hidden B .tbl（结构不同：constant signal、runt excursion、不同 min_swing）上用 gold `_approx` 数值容差断言（clk v_high≈1.2、bad tr_s≈8e-10、dconst v_domain、runt_up type、n_tr_bad 计数、violation 排序）。
- 桩体检: 右形错值 stub（返回正确 mode/计数结构但 tr_s 数值错）→ FAIL cond `_approx(tr_s, 8.0e-10, 2.0e-11)`；A-hardcode stub → FAIL A-token scan cond m + hidden B .tbl re-run 击穿。
- 诚实离线化: wv fsdb→.tbl 导出=trace 叙述性步骤，judged input=.tbl（prompt 明示「先用 wv 导出 .tbl...后续分析只读这个文本表」），核心技能=stable-window 电压域判定 + tr/tf 线性插值 + glitch 检测，被 hidden B 上真实数值正确性校验。realbin=0 合理（.tbl 已提供，分析逻辑不依赖 fsdb 二进制）。
- §7.4 自查: **非看图降级**——这是 .tbl 文本表的数值分析任务，非波形图视觉读取任务。trace 真实意图也是脚本化 tr/tf/glitch 测量（非人眼看图），无降级。
- 判定: **NA-reconfirm**。round → r2410-桩体检-na-reconfirm。

## 汇总

| case | domain | family | 旧 verdict | 桩体检 | 新判定 |
|---|---|---|---|---|---|
| SchBoundaryGenProduce-001 | schematic_netlist | aether/pyAether | LIVE-NA(r2) | PASS | NA-reconfirm |
| CellTopoClassify-001 | analog_context | aether/pyAether | LIVE-NA(r2) | PASS | NA-reconfirm |
| FsdbTrTfGlitchExtract-001 | waveform | verdi/fsdb | LIVE-NA(r2) | PASS | NA-reconfirm |

**累计 non-Lite D 新标准复验**: 25 → 28 / 485。aether/pyAether 假阳性家族抽审 2 条均诚实离线化（ops-sequence 计划 / 拓扑分类逻辑，核心技能被 gold 数值/flag 校验，非子串匹配）；verdi/fsdb 家族 1 条诚实离线化（.tbl 文本表数值分析，非看图降级）。无 REQ 新候选浮现。下一轮续 pyAether 45/aether 假阳性 + hspice 23 剩余 hspice_mock 复验。
