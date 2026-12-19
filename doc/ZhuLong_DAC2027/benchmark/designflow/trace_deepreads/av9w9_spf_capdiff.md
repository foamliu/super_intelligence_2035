# Deepread: av9w9 — SPF 电容差异分析 (schematic_netlist)

## Trace 锚点
- session: `1795759008193_av9w9` (eunicef@hfeg0pkn003, mc=193)
- scan: ssh_eda_search_20261203_130235/summary.tsv (netlist:941 dominant; pex:588; lvs:77)
- 158 msgs / 86 user msgs / 1.16MB, dated 2026-11-27

## 用户真实意图
eunicef 在 /proj/drvqa/V0/ver/ 下做 DRAM array (array12Meg_2sec_L) 的电容差异 debug：
同一份 GDS/CDL，用两套不同的 star_cmd（ITF + LVS rule 有更新）跑 StarRC PEX，
得到两份 SPF（Standard Parasitic Format）寄生网表：
- DRGSA（旧，cxmtG6 工艺，EXTRACTION:RC，1p11m1x9y1z）
- DRVQA（新，cxmtV2B 工艺，EXTRACTION:C，1p12m3x8y1z，rapid3d field solver）

用户要的是**从 SPF 结构入手，定位具体 net 具体 layer 的 CC（coupling cap）差异**，
并对指定 net（s01m0wle<5>）做逐层电容分解（"按 layer 分类，lvl1/lvl2 合并"）。

## Assistant 工具链（关键产物）
1. read_files 读两版 SPF 的 header / cap.rep / star_cmd / layer_info
2. 分析报告：工艺差异（cxmtG6→V2B）/ 提取引擎差异（xTractor→rapid3d）/ 层叠变更
3. editor 写 `analyze_net2.py`（纯 stdlib）：定位 `*|NET <net>` 段，解析
   - `C<num>_N net1 net2 value $lvl1=L $lvl2=L`（coupling，value@idx3）
   - `Cg<num>_N net 0 value $lvl=L`（ground，value@idx3）
   - 按 $lvl / (lvl1,lvl2) 聚合，输出 Cg/Cc 逐层分解 + 百分比 + CC_metric(Cg+0.5*Cc)
4. run_approved_command grep + 跑脚本验证 s01m0wle<5>：旧 0.000126pF vs 新 0.046pF（366×）

## SPF 格式要点（用于造题）
- header: `*|TECH` / `*|EXTRACTION RC|C` / `*|NETLIST_TYPE` / `*|GROUND_NET 0` / `*|LAYER_MAP lvl name ...`
- net 段头: `*|NET <netname> ; <cap.rep 值>`
- port/instance: `*|P (...) ...` / `*|I (...) ...`
- ground cap: `Cg<n>_N <net> 0 <value> $lvl=<L>`
- coupling cap: `C<n>_N <net1> <net2> <value> $lvl1=<L> $lvl2=<L>`
- 段尾: 下一个 `*|NET` 或 `*|ENDS`
- $lvl 数字经 LAYER_MAP 映射到层名（5=M1, 6=M2, 11=HLP, 12=HSP ...）

## Reframe（case 化）
- **domain**: schematic_netlist（SPF 是寄生网表格式，解析+对比是网表分析，非 PEX 流程本身）
- **deliverable**: 纯 stdlib `spf_cap_diff.py <old.spf> <new.spf> [--net N] [--top K]`
  → 解析两版 SPF，逐 net 算 Cg/Cc/total/CC_metric，算 delta，排 top-K |delta|，
  对 --net 输出两版逐层 Cg + 逐层对 Cc 分解对比，stdout 出 JSON
- **portable**: 纯文本解析，无 EDA 工具依赖，self-contained SPF 样本
- **hidden B**: 不同 net 名 / 不同电容值 / 不同层分布 / 含「只在一边出现」的 net，防硬编码 A
- **0 §7.4**（非看图题）/ **0 预喂**（只给 SPF 文件，不给答案）

## 锚点对齐
- prompt 逐字保留 eunicef 原话（电容差异 debug / 同一 gds/cdl / spf 结构入手 / 定位 net+layer）
- metadata.trace_source: eunicef / hfeg0pkn003 / 1795759008193_av9w9 / mc193
