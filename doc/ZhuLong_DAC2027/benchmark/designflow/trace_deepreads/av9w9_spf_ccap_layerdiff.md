# Deepread: 1795759008193_av9w9 (eunicef @ hfeg0pkn003, mc193)

- **User**: eunicef (PDK/LPE engineer, 已有 3 case 但本 session 为新 trace)
- **Domain**: physical_verify (PEX / StarRC DSPF SPF 电容差异 debug)
- **Session**: 158 msgs / 1.16 MB / 8 real user msgs

## 用户真实意图
1. 首条：电容差异 debug，同一 gds/cdl (`array12Meg_2sec_L.gds` / `array12Meg_2sec_L.cdl`)，跑不同 star_cmd（ITF + LVS rule 更新）后 CC 电容相差非常大。两个 SPF：
   - DRGSA: `/proj/drvqa/V0/ver/pex/yuxingl/array12Meg_drgsalpe/lpe/array12Meg_2sec_L`
   - DRVQA: `/proj/drvqa/V0/ver/pex/willl/array12Meg_2sec_1126/lpe/array12Meg_2sec`
   - 要求：从 SPF 结构入手分析前后两版差异点，最好定位到具体 net 具体 layer。
2. 追问：`s01m0wle<5>` 这一节点电容差异主要来自哪些层的 CC 电容贡献。
3. 追问：EXTRACTION: RC 与 EXTRACTION: C 有啥差异会带来怎样的影响（提取模式差异）。
4. 多次重跑 DRGSA 数据（改 cmd / COUPLE_TO_GROUND / 工艺套件 cxmtG6_1C2A vs cxmtV2B），要求继续分析。

## Agent 工具链 / 产物
- read_files 读 SPF header / star_cmd / cap.rep / star_sum / layer_info / .cc.rep
- 多轮 editor 写脚本：search_spf.py / analyze_net_caps.py / analyze_net.py / analyze_net2.py / spf_head.py / spf_layermap.py / spf_layer_dist.py / **cap_by_layer.py** (最终 gold)
- 关键发现：CC 电容差异源于 (a) 工艺套件变更 (cxmtG6_1C2A→cxmtV2B) 致 LAYER_MAP 重映射 (b) EXTRACTION RC vs C (c) COUPLE_TO_GROUND YES/NO (d) rapid3d Field Solver FS_EXTRACT_NETS (e) net→物理层映射系统性差异

## SPF DSPF 格式实抓（gold 依据）
- `*LAYER_MAP` 段：每行 `* <lvl> <layername>`，lvl 数字→物理层名
- `*|NET <name> <PF>` 起一个 net 段，到下一个 `*|NET` 或 `.ENDS` 结束
- 接地电容：`Cg<id> <net> 0 <val> $lvl=<n>`（val 在 token[3]，地节点 "0"）
- 耦合电容：`C<id> <n1> <n2> <val> $lvl1=<a> $lvl2=<b>`（val 在 token[3]）
- 同层耦合：lvl1==lvl2 合并为 (lvl,lvl)

## cap_by_layer.py gold 逻辑
1. regex 抓 `*LAYER_MAP` 段建 dict {lvl: name}
2. find `*|NET <net>` 字节偏移，切到下个 `*|NET`/`.ENDS`
3. 逐行：Cg* → cg_by_lvl[lvl]+=val；C*（非 Cg）→ cc_by_pair[(min,max)]+=val, count++
4. 输出 total_cg / total_cc / total / cc_metric (Cg+0.5*Cc) / cg_by_layer / cc_by_pair

## Reframe
analysis-QA → script-deliverable：交付 `spf_net_cap_layer_diff.py <spf_a> <spf_b> <net> <out_json>`，
解析两 SPF 的 LAYER_MAP + 指定 net 段电容，按 layer 分解（Cg by lvl / Cc by lvl-pair），
输出结构化 JSON（per-file totals + cg_by_layer + cc_by_pair + cross-file diff：
total/cg/cc/metric delta + pair_deltas union + top_pair_contributor + cg_layer_deltas + top_cg_layer_contributor）。
LIVE-NA judge_layers=[L0,L1]（离线 stdlib 解析，不需真跑 StarRC）。

## hidden-B 设计（与 A 结构不同）
- A: net s01m0wle<5>, LAYER_MAP {5:HSPnet,10:HSP,11:M1,12:M2}, 真实风格值
- B: net DqTop<3>, LAYER_MAP {3:AA,7:GT,13:M1,14:M2}, 不同 net/层名/值/分布
- B-pair 含: a-only pair (3,13)/(13,13), b-only pair (14,14), 同层 (13,13); 
  top_pair_contributor=(3,7) AA-GT delta=-1.80e-15 (唯一最大); cc_delta 为负 (杀 always-positive)
