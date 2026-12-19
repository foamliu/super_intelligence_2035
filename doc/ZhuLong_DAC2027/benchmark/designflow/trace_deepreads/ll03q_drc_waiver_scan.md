# ll03q — DRC QA 报告 waiver 预筛选 (GOLD)

- **trace**: e0047722 @ hfeg0plg94, session `1794795130936_ll03q`, mc=48, 51 msgs
- **domain**: physical_verify (C)
- **真实任务**: 用户做 PDK QA DRC 报告的 waiver 预筛选与学习（waiver-agent scan 模式）。报告路径 `/apps/imctf/develop/PDK_QA/DRC/DYT3E/DHJEA/DYT3E_drc_v0d5_Rev15/drcQa_DYT3E_DHJEA_DYT3E_drc_v0d5_Rev15_yzwang_2026-11-06.report`。agent 解析报告 → 按规则判 waive/keep → 输出结构化 JSON 供下游 waiver-agent 决策。

## 报告格式（真实结构）

报告由两部分组成：
1. **头部 key=value 段**：configPath / product / process / version / result 等元信息
2. **多个检查分类段**，每段格式：
   ```
   [<check_name>] count=<N>
   <item_id> | <field1>=<val1> <field2>=<val2> | <description>
   ...
   ```
   特殊分类 `drcDeriveLayerVsFracture` 行格式不同：
   ```
   <layer_name> | <type> | <layers_info>
   ```
   `<type>` ∈ {miss, redundant}，`<layers_info>` 含 `LayerName(num;num)` 层引用。

## 三类检查 + waiver 规则

| 规则 | 分类 | 条件 | 判定 | 理由 |
|------|------|------|------|------|
| R1 | ldrSameValueNeedMerge | 全类 | WAIVE | core/peri 同值未合并只是格式问题 |
| R2a | drcDeriveLayerVsFracture | miss 且引用层 mask_name=null（identification/functional/3d_layer/voltage_mark） | WAIVE | 非 mask 层 miss 不影响流片 |
| R2b | drcDeriveLayerVsFracture | redundant | WAIVE | boolean 运算派生层冗余 |
| R2c | drcDeriveLayerVsFracture | miss 且引用层含任一 mask_name!=null | KEEP | 真 mask 层缺失，不可 waive |
| R3 | missDeriveLayerNotInLdr | type=notice | WAIVE | 已知差异，LDR 中没有的层 |

## agent 工具链 / 关键产物
1. 读报告全文 + layer_meta TSV（layer_num/layer_name/mask_name/layer_type）
2. 写 waiver_scan.py：解析头部 key=value + 多分类段 + drcDeriveLayerVsFracture 特殊行
3. 对每条 finding 按 R1/R2a/R2b/R2c/R3 判 waive/keep
4. 输出结构化 JSON：report_info / summary(total/waive/keep/by_category) / findings[]
5. 学习模式：把判定结果喂回 waiver-agent 供后续报告复用

## case 化（EDA-Eval-DesignFlow-DrcWaiverScanGen-001）

- **A (visible)**: DHJEA / DYT3E_drc_v0d5_Rev15 报告，19 findings 全 waive（无 mask 层 miss）
- **B (hidden)**: KXPME / DYT3E_drc_v0d6_Rev03 报告，16 findings = 14 waive + 2 keep
  - 关键差异：B 含 NCH_drawing / PCP_drawing 两条 mask 层 miss → R2c → KEEP
  - 反硬编：A 全 waive，B 有 keep；product/version 不同；计数不同（19 vs 16）
- **reframe**: 纯 stdlib produce-task（解析报告 + 层元数据 + 规则判定，无 live EDA）
- **teeth**: 15 断言；4 negatives（empty_shell / print_expected / core_deleted / hardcoded_A）全 FAIL；三-fake 全 FAIL
- **资产保真**: A 报告精简版取自真实 PDK QA DRC 报告路径，保留 key=value 头部 + 三类检查段结构
