# daily_D 2026-12-12 r2476 — DEDUP case 级去重裁决 3 对全 SUBTASK_KEEP

## 唤醒首查（P0 forge-fix）
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 1 条 case: shard A `EDA-Eval-DesignFlow-SdcUnitPsFix-001` (pnr_signoff, revise 12-11 06:01)。
- shard=='D' 过滤 → **0 条**，P0 维持 clear，无 forge-fix 动作。
- `designflow/forge_fix_queue_D.tsv` 仅 header，交叉参考一致。

## 工作流选择
- r2425 §6 止损维持（mc≥5 fresh 池饱和不造题）。
- .75 infra-block（list_files timeout 600s 历史），DEDUP 纯本地 realbin=0 不阻塞。
- 2026-11-30 用户令 DEDUP：每轮 2-3 对，本轮选 3 对。

## pending 重算（normalize 双侧 case_id 加 EDA-Eval-DesignFlow- 前缀）
- 17 真 pending D-involved 对，全 SAME_TRACE_SUBTASK，全 check_same_sha=0。
- 按 prompt_jaccard 降序选 top 3。

## 3 对裁决（全 SUBTASK_KEEP，metadata-only D 侧补双向链接）

### ① VTTFLayerMap-001 [C/physical_verify] ↔ ScriptDirComprehendQA-001 [D/schematic_netlist]
- 同 session `1791958525711_f1fik.messages.json`（chengleiy, mc 504/12）。
- **不同子任务**：
  - C = `genLayermap_definition.py` 把层表 TSV（4 列 layerNumber/layerName/purposeName/purposeNumber）转 Virtuoso `layer.map` 文件（VTTF PDK techfile/layer.map/display.drf 生成流水第一步）。15 断言。
  - D = `script_dir_comprehend_parser.py` 读 `/home/chengleiy/scripts` 全脚本目录，理解每个脚本功能+脚本间关系，产 `out_A.json`（Q&A 类）。12 断言。
- 不同 deliverable（layer.map 生成 vs 脚本目录理解 JSON 报告）+ 不同能力（TSV→layer.map 格式转换 vs 跨语言 Python/SKILL/Perl 脚本静态分析）+ 不同 hidden B（C: hidden lay_B.tsv 层表 vs D: hidden scripts_B 快照+question_B）。
- C 已挂 `subtask_id=f1fik-vttf-layermap-gen` + `sibling_cases=[EDA-Eval-DesignFlow-ScriptDirComprehendQA-001]`。
- D 加 `subtask_id=f1fik-script-dir-comprehend-qa` + `sibling_cases=[EDA-Eval-DesignFlow-VTTFLayerMap-001]` 完成双向。
- test sha `a64d5819d819fe97` UNCHANGED（metadata-only）。check_same_sha=0。

### ② Mt0ParseFix-001 [B/spice_sim] ↔ DpMuxSimRank-001 [D/analog_context]
- 同 session `1794202410355_ps4q9.messages.json`（yifansun, mc 3/137）。
- **不同子任务**：
  - B = 修复 `parse_results.py` 的 .mt0 解析 bug（=分隔符→空格列式，FineSim .mt0 无 = 号导致量测全零）。14 断言。parser-fix。
  - D = 分析 FineSim `sim_result.txt` 按 (PVT,Speed) 分组 + 变体排名（t_delay/电流分类 + 加权电流排名）。21 断言。data-analysis/ranking。
- 不同 deliverable（修复解析脚本 vs 生成分析排名报告 JSON）+ 不同能力（.mt0 列式解析 bug 修复 vs 多维分组+加权电流排名）+ 不同 hidden B（B: hidden .mt0 量测文件 vs D: hidden sim_result_B.txt）。
- B 已挂 `subtask_id=ps4q9-mt0-parse-fix` + `sibling_cases=[EDA-Eval-DesignFlow-DpMuxSimRank-001]`。
- D 加 `subtask_id=ps4q9-dp-mux-sim-rank` + `sibling_cases=[EDA-Eval-DesignFlow-Mt0ParseFix-001]` 完成双向。
- test sha `c00cbe241719ba86` UNCHANGED（metadata-only）。check_same_sha=0。

### ③ ProbeFailDiag-001 [B/spice_sim] ↔ SpiceMeasGen-001 [D/analog_context]
- 同 session `1793869755608_ho5p2.messages.json`（jiangbaol, mc 97/138）。
- **不同子任务**：
  - B = 诊断 .sp 无法 probe slicer_out/slicer1st_out 根因（CLKBuf→CLKbuf 大小写不匹配 + internal node exclusion `*:*`）。15 断言。debug。
  - D = 生成 `.measure tran` 语句追加到 .sp deck（功耗/穿越/定点电压测量）。19 断言。generation。
- 不同 deliverable（诊断 out.json vs gen_spice_meas.py+measures.sp+report.md）+ 不同能力（probe 失败根因诊断 vs .measure 语句语法生成）+ 不同 hidden B（B: hidden .sp+netlist_B vs D: hidden spec_B.json）。
- B 已挂 `subtask_id=ho5p2-probe-fail-diag-fix` + `sibling_cases=[EDA-Eval-DesignFlow-SpiceMeasGen-001]`。
- D 加 `subtask_id=ho5p2-spice-meas-gen` + `sibling_cases=[EDA-Eval-DesignFlow-ProbeFailDiag-001]` 完成双向。
- test sha `3cd2db0e662c059a` UNCHANGED（metadata-only）。check_same_sha=0。

## 验证
- 3 JSON valid（json.load 通过）。
- test sha before==after UNCHANGED（3 个均未动 test 字段）。
- build_jsonl.py：D 813 case，3 case 均 IN active（status=active，subtask_id+sibling_cases 反映到 jsonl）。
- verdict_D.tsv：133→136 行（+3 行，fcntl LOCK_EX 追加）。
- live_eval_changes.tsv：+3 行（fcntl LOCK_EX 追加）。

## 守红线
- 仅 D 侧 metadata-only（加 subtask_id + sibling_cases）。
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden。
- 未碰别 shard（只读 B/C case JSON 裁决，3 对 other-side 均已挂双向闭合）。
- 未 git add *.jsonl。
- .75 未触（纯本地）。

## DEDUP 进度
- total=139（D-involved）
- done=125（D-involved）/ 136（verdict rows）
- RETIRE_ONE=44 · SUBTASK_KEEP=91 · pending=17→14
