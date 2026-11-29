# Deepread — 1792131505353_x1ldy (wellesc @ hfeg0plg17, mc=9)

- shard D, domain analog_context, claimed+deepread r1720
- source: `.75:/home/t0002965/log/ssh_eda_search_20261129_105751/summary.tsv`
- live trace: `hfeg0plg17:/home/wellesc/.cline/data/sessions/1792131505353_x1ldy/1792131505353_x1ldy.messages.json` (22 msgs)
- keywords: netlist:140;waveview:37;analog:2;synopsys:1;mosfet:1 (netlist/waveview kw from AutoDebug src/.tbl files, false-signal; true domain = analog voltage-level calc)

## Real user intent
1. "在我的workspace平台创建AutoDebug的Voh Vol计算文档" → 在 `/home/wellesc/AutoDebugWithPassRef_V3/` 工程中创建/补全 Voh/Vol（输出高/低电平）计算文档。
2. 隐含：文档已存在 (`doc/AutoDebug_VohVol计算文档.md`)，但 §6 是占位/示例数字，用户要的是用真实仿真数据算出的 vol/voh 值填进去 → 文档真正完整。

## Assistant tool chain / key artifacts
- `list_allowed_files /home/wellesc/AutoDebugWithPassRef_V3` → 工程根（白名单沙箱）。
- `read_files doc/AutoDebug_VohVol计算文档.md` → 已有文档 §1-§6，§6=占位数字。
- `search_codebase` (queries: `[Vv]oh|VOH|VOL`, `voh.*vol`, `output_high|output_low|high_level|low_level`) → 定位实现。
- `read_files doc/AutoDebug_VohVol计算文档.md` (L94-260) → 核对 §6 占位。
- `search_codebase` (queries: `def self_calibrate|def normalize|def rail_norm|def represent|def noise_floor|def extract_edges|MIN_SWING_V`) → 定位算法实现 `src/divergence/measurement.py`。
- `read_files src/divergence/measurement.py` + `tools/compute_delta_global_standalone.py` → 核对文档与源码一致（自校准/rail_norm/normalize/noise_floor/extract_edges/MIN_SWING_V）。
- `list_allowed_files logs/run_20260920_105047_v3_b0dq0` → 真实 `.tbl` 仿真数据存在。
- `run_approved_command compute_delta_global_standalone.py` → **被用户在 desktop approval 拒绝** (msg20: "Tool call rejected from desktop approval prompt")。
- `read_files delta_global_result.json` → **也被用户拒绝** (msg21)。
- session 截止 msg21，**INCOMPLETE**（用户拒绝运行，未产出最终填值的文档）。

## 关键结构（用于合成）
- 文档分 §1-§6：§1-§5 方法论（Voh/Vol 定义、self_calibrate、rail_norm、normalize、noise_floor、extract_edges、MIN_SWING_V 阈值），§6 真实计算结果表（vol/voh 值，应来自 `compute_delta_global_standalone.py` 跑 `.tbl` 数据 → `delta_global_result.json`）。
- 算法管线（measurement.py）：self_calibrate → rail_norm(轨对轨归一化) → normalize → noise_floor(噪声底) → extract_edges(边沿提取) → MIN_SWING_V(最小摆幅阈值) → represent → Voh/Vol(高低电平)。
- standalone 工具：`compute_delta_global_standalone.py` 读 `.tbl` 仿真波形 → 算 delta_global + vol/voh → 写 `delta_global_result.json`。

## Case synthesis 计划（下一轮 r1721 合成，LIVE-NA L0/L1）
- case-id 候选: EDA-Eval-DesignFlow-VohVolDocProduce-001
- domain: analog_context, L1-boundary produce（无 live 仿真器；spec-JSON 驱动纯 Python 文档生成器 + 结构/数值校验 + hidden B）
- 核心：SUT 产出参数化 Voh/Vol 计算文档生成器 `vohvol_doc_gen.py`，读 `spec.json` → 写 `report.json`（结构化文档：sections + computed vol/voh values + determinism_md5）。
- 关键算法序列（剥离 .tbl I/O 与 standalone 工具依赖，纯结构化计算判分）：
  - R1 spec 解析（voh/vol 算法参数：VDD/driver_strength/load/trip_high/trip_low/MIN_SWING_V/noise_floor + 波形样本序列）
  - R2 self_calibrate（基线对齐）
  - R3 rail_norm（轨对轨归一化）
  - R4 normalize（摆幅归一）
  - R5 noise_floor（噪声底估计）
  - R6 extract_edges（线性插值过阈边沿）
  - R7 compute_voh_vol（高/低电平 = 边沿后稳态窗均值 ± swing 判定）
  - R8 build_doc_sections（§1-§6 结构 + §6 计算值表）
  - R9 determinism_md5（canonical 排除自身 round6 sort_keys）
- conds ≥15（独立 gold index-based 重算 vs reference；数值容差 1e-6）。
- A visible `spec_A.json`（一组 voh/vol 参数 + 真实风格波形样本）/ hidden-B `spec_B.json`（token-完全不相交：不同 VDD/负载/阈值/不同波形样本）。
- 5 neg（empty/print_only/core_deleted/wrong_fields/hardcode_a）全 FAIL 5-distinct，§4.9 trio 3-distinct。
- check() 返回 `{'pass':bool,'detail':str,'conds':[...]}` 严格契约。
- 同族 r1705/r1708/r1710/r1712/r1714/r1716/r1719 analyzer/spec-gen 族，不同对象（Voh/Vol 计算文档 vs nicap 统计 / sdf 诊断 / warning 分类 / 眼图切片）。

## 待办（r1721）
- 合成 `cases/D/EDA-Eval-DesignFlow-VohVolDocProduce-001.json` + assets(inputs/hidden) + reference(solve + 5neg + negative_selftest)
- 自验 REF PASS + 5neg distinct + 3seed md5 + 3way sha sync + SKIP_RUN=1
- ledger x1ldy → case（covered 714→715）
