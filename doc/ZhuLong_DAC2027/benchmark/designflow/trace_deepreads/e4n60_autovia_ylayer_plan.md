# deepread — e4n60 (jingy / hfeg0plg17, mc448) — AutoVia Y-layer plan

## session
- slug `1796259747176_e4n60`, user `jingy`, host `hfeg0plg17`, mc=448
- 435 msgs / 2.5MB, Dec 3 2026
- keywords: drc:1960 aether:1222 virtuoso:591 calibre:419 .gds:332 pyaether:325

## 用户真实意图
用户 jingy 在 drexp/V0 (cxmtV3) 项目用 Aether AutoVia skill 给电源 net
`jingy!` 自动插 via pcell。流程跑通后优化 skill 成平台无关(Aether/Virtuoso)
+ 项目无关 + 交互确认模板（触发后探测环境、缺失参数向用户确认、不猜），
支持 via_types 选择 / add_date_suffix / gen_top_cell。

## AutoVia 5 步流程（来自 IMCleAutoVia.py + cxmt_layout_convertYlayerToPcell.py）
1. GDS Out (asOut) — 导出目标 cell 到 GDS
2. Calibre DRC (bsub calibre -drc, autoVia deck) — 在 via 插入位置写出 mark
   矩形，落在 y 层 (GDS layer 207..216, datatype 0)
3. GDS In (asIn) — 导回带 mark 层的 GDS
4. cxmt_layout_convertYlayerToPcell — 按 y 层(GDS layer 号)→viaDef 名映射
   (依赖 process/project)，每个 mark 矩形生成一个 pcell via
5. FastXOR 验证

注：agent 最初用 Aether 原生 `aeGenerateViasFromShapes` 是错误路径，后参考
IMCleAutoVia.py 改走标准 5 步流程。

## 真实运行结果 (msg 86)
- lib=jingy_auto_via, cell=auto_via_test, power_nets=jingy!, via_types=V1..V6
- mark 矩形 65 个 + 标签 325 个；via 统计：V1_V=9(y3), V2_V=12(y4),
  V3_V=16(y5), V4_V=16(y6), V5_L_V=12(y1)，合计 65
- 结果 cell = `jingy_auto_via/auto_via_test_V6V5V4V3V2V1_jingy_VIA/layout`
- runDir = `/proj/drexp/V0/ver/autovia/jingy_auto_via/auto_via_test/jingy/`

## y 层 → viaDef 映射 (cxmtV3 + drexp + autovia)
来源：`/apps/imctf/cad/init/settings_aether/python_ae/le/cxmt_layout_convertYlayerToPcell.py`
`cxmt_layout_createAndCopyVia(TextFile, process, cv, tool)` 函数，tool=='autovia' 分支，
process=='cxmtV3' & project=='drexp'：

| GDS layer | y | viaDef | 类别 |
|--:|--|--------|------|
| 207 | y0 | V5_V | via |
| 208 | y1 | V5_L_V | via |
| 209 | y2 | CT_MT2_V | contact |
| 210 | y3 | V1_V | via |
| 211 | y4 | V2_V | via |
| 212 | y5 | V3_V | via |
| 213 | y6 | V4_V | via |
| 214 | y7 | (无规则) | unmapped |
| 215 | y8 | V4_L_V | via |
| 216 | y9 | V6_V | via |

viaDef 金属层对 (cxmtV3)：V1=M1(88)↔M2(91), V2=M2↔M3(93), V3=M3↔M4(95),
V4=M4↔M5(103), V5=M5↔M6(551), V6=M6↔top。

## 命名规则 (来自 SKILL.md)
- via_sel = 用户选定 via_types 按降序拼接 (V6>V5>...>V1)，来自 params.via_types
  不是从 GDS 实际产出推导
- result_cell = `<cell>_<via_sel>[_<date>]_<net>_VIA`，`_<date>` 段仅当
  add_date_suffix=Yes (date=今天 YYYYMMDD)
- runDir = `/proj/<proj>/<ver>/ver/autovia/<lib>/<cell>/`，netDir = runDir+`<net>/`
  (net = power_nets 去掉末尾 !)
- top_cell：仅当 gen_top_cell=Yes，`<cell>[_<date>]_VIA_TOP`
- via GDS = result_cell + `.gds`

## 抽离的离线可判分子任务
第 2 步真跑需 Calibre+集群 bsub，第 4 步真跑需 pyAether+TECHLIB，均不在离线
沙盒可达范围。抽离第 4 步的"计划+命名"核心：给定 mark GDS + params，纯 Python
实现 plan_autovia(gds_path, params)->dict（解析 mark GDS + 应用 y 层映射 +
生成 via 计划 + result_cell/runDir/top_cell 命名）。这是 skill 中可独立验证
的逻辑，A 集忠实复刻真实运行(65 vias)，B/B2/B3 在 y 层分布/via_types 子集/
date/top 上不同反硬编码。

## case
EDA-Eval-DesignFlow-AutoViaYlayerPlanGen-001 (layout_aether L1, k14)
