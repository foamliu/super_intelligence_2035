# deepread — 1796179424770_tdvkk (yzwang / hfeg0pkn003, mc159, physical_verify)

## trace 概览
- 118 msgs (lead agent)。`.75` scp 736KB messages.json OK。
- 项目：yzwang 在 `/home/yzwang/workspace/DRC_pattern_tool/0.7/drcpv_develop/` 维护
  DRC QA-pattern 函数库（`drcpv/function/` 33 个函数 + `manual/*.md` 每函数一份手册）。
- skill `maintain_QA_pattern_function`，create 流程 7 阶段（0→0.5→1→2(PLAN)→3(VERIFY)→4→5→6），
  阶段 0.5 = 相似 function 检测（用户确认"现有均无法满足"才能新建）。

## 用户真实任务（本 session 实际做的）
用户填好 workguide 表单 JSON（task_input.rule_id = `NCH_S_002_02`），要求：
1. 额外要求：把 guide JSON 注入回 `01_guide.html` 的 `var SAVED = null;` 行（byte-exact）；
2. **只做阶段 0.5 相似 function 检测**，结果给用户看再决定（user_note 原话）。

### rule NCH_S_002_02
- LDR: `Min - NCH space when one of the NCH width >= 5.278um, and the parallel run length
  between NCH >=31.750um    value>= 1.428um`
- ldr_interpretation: 当其中一个 NCH width>=5.278 且与另一个 NCH 平行、平行边投影长度>=31.75，
  则两 NCH 间距 >= 1.428。
- config_line: `QACELL NCH_S_002_02 space_opposite_PRL NCH1 1.428 {layer1width 5.278} {layer2width 5.278} {PRL 31.75}`
- params 解释：1.428=space；{layer1width 5.278}/{layer2width 5.278}=两侧 width；{PRL 31.75}=平行边投影长度。
- 门控语义：**width>=5.278 AND PRL>=31.75 双门控**（AND），任一不满足则规则放松。

## agent 阶段 0.5 检测结论（msg 72-91）
逐个扫 FUNCTION_CATALOG + drcpv/function/ + manual/*.md，比对 space 族：

| 候选 | 结论 | 理由 |
|---|---|---|
| **prl_space** | **强复用 (STRONG_REUSE)** | 本身即"PRL 门控最小间距 + 可选宽度条件(Minwidth=single/both)"，两种门控各一 good 行表达"条件不满足则放松"。建议 `{lengthLower 31.75} {width 5.278} {Minwidth single}`（不给 lengthUpper）。两侧同为 5.278，单一 width 可接受。 |
| space_upon_width | 部分 (PARTIAL) | 只有宽度门控，**缺 PRL**，不充分。 |
| space | 不能 (NOT_APPLICABLE) | width 只是绘制几何尺寸，不构成规则条件；无 PRL 门控。 |
| space_longSide_notConnect 等 | 不适用 (NOT_APPLICABLE) | 需要 PC/双层连接语义或其它触发（via/电位/方向…）。 |

agent 倾向复用 prl_space，生成 HTML 决策页（`temp_workguide/_similar_NCH_S_002_02_decision.html`），
self-check 全绿（3 选项 / JSON 往返 / rep 扫描）。session 在阶段 0.5 后停下等用户决策。

## 函数手册关键能力（从 manual/*.md 抽取）
- **prl_space**: PRL-gated min space + 可选 width 门控(Minwidth=single/both, width>=value 单阈值)。
  支持 PRL AND width。params: lengthLower/lengthUpper?/width/Minwidth。
- **space_upon_width**: width-band-gated min space (width in (lengthLower, lengthUpper])。
  无 PRL。params: lengthLower/lengthUpper/noUpperLimit。
- **space**: 纯 min/max/exact space。width 参数(layer1width/layer2width)是几何尺寸非门控。
  无 PRL。params: layer1width/layer2width/CheckExact/CheckMax/CheckCorner。
- **space_longSide_notConnect**: 长边不相连间距，需 PC 覆盖语义。special_semantics。
- **space_different_direction**: 方向性间距(long vs short via)。special_semantics。
- **space_var**: 可变电位 PW 间距，需 pin label 语义。special_semantics。
- **space_diff_voltage**: 不同电压/net 间距，需 net 连通性语义。special_semantics。
- **width / width_longSide**: 宽度检查，非 space 规则。
- **enclose / area / rectangle_size**: 非 space 规则。
- **line_end_space**: 线端间距，按线端边长分段(lengthUpper/lengthLower)，非 PRL/width 门控。

## case 抽离（离线可判分子任务）
**similar-function 检测器** `detect_similar_function(rule_spec, catalog) -> dict`：
- 输入：rule_spec（config_line + LDR + 已解析 conditions）+ 函数目录 JSON（每函数 capability flags）
- 输出：rule_parse（rule_id/func_name/layer/value/conditions/gate_logic）+ per_function 分类
  （STRONG_REUSE/PARTIAL/NOT_APPLICABLE + matched/missing/rationale）+ recommendation
  （name + proposed_config）+ summary
- 判分用 A=真实 NCH_S_002_02（width AND PRL → prl_space STRONG_REUSE）；
  B=hidden width-band-only 规则（→ space_upon_width STRONG_REUSE, prl_space PARTIAL）；
  B2=hidden PRL-only 规则（→ prl_space STRONG_REUSE, space_upon_width NOT_APPLICABLE）。
- A/B/B2 门控组合全不同，反硬编。
