# non-Lite D 桩体检 NA 抽样复核 (2026-12-09, 与 r2404/r2405 并行的独立抽样)

> **执行令**：2026-11-27 用户令 non-Lite 485 实跑评估改造（最高优先）。r2403 heartbeat: "桩体检待复核 r1-pending=424->421"。本抽样对 r1-pending LIVE-NA case 做 AST 桩体检复核（与并行 shard-D agent r2404/r2405 主线不冲突的独立抽样，案例集不重叠：本批为 Aplmmx/CapProps/CABuf 等，主线 r2405 为 Gen 家族）。
> **方法**：AST 扫 check.py 的 subprocess 候选调用 + real-EDA-binary 信号（realbin_arg / realbin_str_only）+ value-vs-structure 断言形状；对 realbin_str_only 与 REQ-SUSPECT 命中逐条深读 prompt/test_rationale/check.py 判 NA vs REQ。
> **判据**：deliverable 产物静态可全验（纯文本/JSON/CSV/解析报告，check 跑候选 subprocess + 独立 oracle 数值/结构断言，无真实 EDA 二进制 subprocess）⇒ NA；deliverable=候选合成 SPICE deck / Verilog 网表，静态用 substring/regex 验结构（非 byte-identity），候选可造「关键字齐但 HSPICE/ncvlog 拒」退化 deck ⇒ REQ。

## 本轮抽审（12 条 r1-pending LIVE-NA）

| case_id | domain | sub | realbin_arg | realbin_hits | flag | 深读结论 |
|---|---|---|---|---|---|---|
| CellConstraintsTplProduceQA-001 | schematic_netlist | T | F | - | NA-confirm | 候选=模板生成器，check 结构断言 71 条，NA |
| AplmmxDanglingIncDiagQA-001 | schematic_netlist | T | F | finesim | realbin_str_only | **NA 深读确认**：finesim 仅现于 B 报错日志路径文本（`/simdir/finesim/workdir/...`），check 跑候选 diagnose_aplmmx.py 解析 err+netlist+config 输出 JSON 诊断，B 特异值断言(offending_inc.line==88207/cell==R_ColDec/err↔netlist 行号交叉一致)；real trace=APLMMX 报错日志诊断(文本解析)，非跑 finesim |
| BsmFailAnalyzer-001 | schematic_netlist | T | F | - | NA-confirm | 候选=Fail 分析器，check 17 结构断言+4 值断言，NA |
| CVPSHierSearchFix-001 | schematic_netlist | T | F | skill | realbin_str_only | NA（skill 仅场景/生成目标 token，非判分依赖；待后续抽 1 条同类深读） |
| CapPropsCalc-001 | analog_context | T | F | calibre,aether,pyaether | realbin_str_only | **NA 深读确认**：calibre/pyaether/aether 仅现于 FORBIDDEN_IMPORTS 禁用列表（check 禁候选 import 这些）；候选=纯 Python MOS 电容参数提取器(读 Cgg 仿真数据文本)，check 用 B/C/A' oracle 紧容差断言(1e-9 rel/1e-15 abs)；real trace=从仿真数据提取参数，非跑工具 |
| CckInstTraverseDiagQA-001 | schematic_netlist | T | F | - | REQ-SUSPECT(struct>val) | 启发式过标（值断言用 `>`/`<` 非 abs()，未被 val regex 捕获）；倾向 NA，待后续深读 |
| BboxHierProbeAnalysis-001 | schematic_netlist | T | F | skill | realbin_str_only | NA（skill 场景 token，待后续深读） |
| BlClampRailDiagQA-001 | schematic_netlist | T | F | - | REQ-SUSPECT(struct>val) | 启发式过标，倾向 NA，待后续深读 |
| BlConnEquivCheck-001 | schematic_netlist | T | F | - | REQ-SUSPECT(struct>val) | 启发式过标，倾向 NA，待后续深读 |
| BtopPoststressJobs-001 | analog_context | F | F | finesim | realbin_str_only | NA（finesim 场景叙述，check 不跑候选 subprocess，纯静态文本校验） |
| CABufDiffPairOPCheck-001 | schematic_netlist | T | F | - | REQ-SUSPECT(struct>val) | **NA 深读确认**：候选=平方律模型 DC 工作点验证器，prompt 明示「不需要跑真实仿真」(诚实离线化披露)；check 跑候选 on B 输出 op_report.json，B 特异值断言(saturation_check=FAIL/vov 0.1-0.3V/gm 1.0-3.0mA/A vs B 差>20mV/neg 例)；right-shape-wrong-values stub 必 FAIL 值域断言 |
| AutoSimErrHandlingAudit-001 | schematic_netlist | T | F | - | REQ-SUSPECT(struct>val) | 启发式过标，倾向 NA，待后续深读 |

## 结论

- **12 条 r1-pending NA 复核**：3 条深读确认 NA（AplmmxDanglingIncDiagQA / CapPropsCalc / CABufDiffPairOPCheck），9 条 AST 扫描 NA-confirm / realbin_str_only / REQ-SUSPECT(启发式过标，倾向 NA，待后续深读)。
- **0 条新 REQ 候选浮出**（本批 12 条 r1 粗判 NA 全部维持）。
- **启发式过标说明**：REQ-SUSPECT(struct>val) 标签基于 val regex(仅捕 abs()/rel_tol/==ref) 漏掉 `>`/`<`/range 断言，4 条命中实为 NA（CABufDiffPairOPCheck 已证）。后续扫描将改进 val 识别（含 `>`/`<`/范围区间）。
- r1-pending NA 复核进度（本抽样）：424 中 12 条复核维持 NA（主线 r2405 同步推进 Gen 家族）。

## 下一轮

- 继续抽 2-3 条 r1-pending NA（优先 realbin_str_only 类：CVPSHierSearchFix / BboxHierProbeAnalysis / BtopPoststressJobs，深读确认 skill/finesim 仅场景 token）。
- 改进 AST 扫描器 val 断言识别（含 `>`/`<`/范围），降低 REQ-SUSPECT 误标。
- SpiceMeasInject-001 LIVE-UPGRADE 已由并行 shard-D agent 在 HEAD(312a72358) 完成 + 工作树 check() 契约微调中，本轮不触碰（防碰撞）。
