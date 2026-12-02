# trace_deepreads — 1796008694129_nfhwz (CMP runset config auditor)

- **session**: `1796008694129_nfhwz` (zhenglu @ hfeg0pkn004, mc8, 13 msgs/7 user/6 assistant, 115KB, post-scan fresh 2026-11-30 11:19)
- **domain**: eda_other (Calibre CMP DFM runset usage)
- **deliverable case**: `EDA-Eval-DesignFlow-CmpRunsetAuditProduce-001` (A shard, B 档 synthesized, L1, k=16)

## 用户意图（逐字）
> /home/zhenglu/dtech_cmp 这个要怎么用用 caliber 跑

`dtech_cmp/` 下是 **HLMC（华虹宏力）CL022UL 工艺的 Calibre CMP（化学机械抛光）分析模型** `HLMC_CL022UL_CMPmodel_Calibre_V1P0/`。

## assistant 工具链 / 关键产物
1. `list_allowed_files` 列目录 → 发现 HLMC CL022UL CMP model 目录。
2. `read_files` 读 `README` + `input_layer.svrf` + `cmpa.runset` + `script/{predefine_rls.tvf,recipe_rls.in,udhs_rls.tcl}`。
3. `run_approved_command(shell-runner)` 查 `which calibre dpgen camapy cmbranch` → calibre `/apps/mentor/calibre/2020.1_36.18/...`，dpgen/camapy/cmbranch NOT FOUND；`ls` 目录无 `.oas`/`.gds`。
4. `editor` 写 `check_calibre.py`（env checker：tools in PATH + dir contents + layout files glob）。
5. `run_approved_command(python-runner)` 跑之 → 确认 calibre 在、目录无版图。
6. 末尾给完整用法说明：这是 Calibre CMP Analyzer runset，预测 Copper_Residual/Dishing/Surface_Height/Thickness_Metal；需改 `cmpa.runset`（`*dfmLayoutPaths`/`*dfmLayoutSystem`/`*dfmLayoutPrimary`/`*dfmMGCCMPMetalLayerCount`/`*dfmMGCSimCPUCount`/`*cmnNumTurbo*`）与 `input_layer.svrf`（`LAYER MAP src DATATYPE dt dst LAYER name`）；版本不匹配（PATH 2020.1 vs deck 要求 ≥2023.2_27.15）；license 需 DRC(Hierarchical)/DFM Non-Nodal RDB/CMP Analyzer/nmBIAS。

## runset 关键字段（trace 原文）
`cmpa.runset` 第 12~26 行：
```
*dfmLayoutPaths: ./*.oas
*dfmLayoutSystem: OASIS
*dfmLayoutPrimary: Topcell
*dfmMGCCMPMetalLayerCount: 6
*dfmMGCSimCPUCount: 16
*cmnNumTurbo: 16
*cmnNumTurboLitho: 48
```
`input_layer.svrf` 第 3~5 行：
```
LAYER MAP 101 DATATYPE 1  3001 LAYER M1_IN
LAYER MAP 101 DATATYPE 2  3005 LAYER M1_DUM
LAYER MAP 101 DATATYPE 20 3006 LAYER M1_DAF
```
（M1~M6，每金属 _IN/_DUM/_DAF 三行，共 18 行）

## 为何 B 档 synthesized
真实 `/home/zhenglu/dtech_cmp` 生产路径不可沙箱复现 + HLMC CMP deck 是 SVRFencrypt 加密的 foundry IP（不可公开入库）。把核心意图（对一个 Calibre CMP runset 目录做结构化审计）抽成可复用 CLI `cmp_runset_audit.py <model_dir>` → JSON。自包含 bundle 忠实复刻 HLMC 22UL 结构（A 集 = 6 金属/无版图/Topcell/2023.2_27.15；B 隐藏 = 8 金属/有版图 DDR5_PHY_TOP/2024.1_30.2，foundry/顶层/层数/版图有无/版本每维不同）。

## 判分设计
16 独立条件数据驱动：①zip+script ②py_compile ③B 模型定位 ④exit0+合法JSON ⑤21 必需键 ⑥layout_paths ⑦layout_primary(B 非 A) ⑧metal_layer_count(B 非 A) ⑨sim_cpu_count(B 非 A) ⑩num_turbo/litho ⑪layer_map_count 独立 split-based 重算 ⑫layer_map 四元组集 ⑬metal_layers M1-M8(非 A M1-M6) ⑭layout_present+files(B 有 A 无) ⑮readme_version+license(B 非 A) ⑯反硬编码 K 注入闸门(追加 K=5 新金属 M9-M13, 候选 layer_map_count 须 +15 且 metal_layers 须长出 M9-M13) + 确定性 + A-token 不得泄漏 + summary 含 CMP/layout/metal。check 自带独立 split-based parser（与 ref 的 regex 策略不同）。4 negative(empty/noop_print/hardcode_a/delete_core)全 FAIL。
