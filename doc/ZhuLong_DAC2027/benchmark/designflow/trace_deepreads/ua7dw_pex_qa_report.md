# Deepread — ua7dw (claire1l @ hfeg0plg11, mc404)

**session**: `1796276915223_ua7dw.messages.json` (1.46MB / 470 msgs) on hfeg0plg11
**user**: claire1l | **host**: hfeg0plg11 | **project**: TSI2.0b_NL_LPE_v0d5_Rev02_t01
**keywords**: pex:826 / gds:154 / lvs:147 / virtuoso:66 / calibre:109

## 用户意图

用户要做一个 **PEX QA 系统工具**，核心三大独立子系统：
1. **QA Pattern 自动生成模块**：解析 Virtuoso techfile/display/layermap/techlib → 遍历 width/space → 生成 StructureA（无下极板）/StructureB（sandwich）结构版图 → 输出标准 GDS。
2. **RC 抽取模块**：Calibre LVS 校验 GDS → 多 corner 调度 → StarRC（加载 CCI_DECK）+ QRC（加载 QCI deck）双工具 RC 提取 → 输出 SPF/DSPF 网表（按工具/corner 分类）。
3. **QA Report 模块**：解析 SPF/DSPF → 按 net 提取 Rs/Ctotal/Ctop/Cbottom/Cc → 算 Csum/Ctotal% → StarRC-vs-QRC 同节点精度比对（Rs≤3%、Ctotal≤10% 标异常）→ 文本报告 + 多 corner 对比图。

trace 470 轮迭代：plan→act 建包 `pex_qa/{gen,extract,report}` → GUI（PyQt）→ ITF 堆叠示意图（ewave/eparser ptxt2ps）→ 多轮 bug 修复（layermap 解析 `TECHNOLOGY=...` 行、width/space 单点组合爆炸、ITF 示意图布局）。

## 关键技术内容（report 子系统）

agent 实现 `pex_qa/report/`：
- **netlist.py**：`parse_spf(path)` 解析 SPF/DSPF。逐行：跳过 `*` 注释；`R<id> n1 n2 val`（n1≠n2 时 val 累加到 n1/n2 的 Rs）；`C<id> n1 n2 val`（加到 n1/n2 的 cap_components）。`Netlist.metrics(net)` 算 Rs/Ctotal/Ctop/Cbottom/Cc/Csum_ratio。
- **gen/naming.py**：`parse_net(name)` 正则 `<role>_<struct>_<layer>_W<width>_S<space>`，role∈{sig→signal,left,right,top,bot→bottom}，struct∈{A,B}，width/space 用 `d` 代替小数点。不匹配→None。
- **compare.py**：`compare_all(sr_nl, qrc_nl)` 取两网表共有的 signal net，Rs_error=|Rs_sr-Rs_qrc|/Rs_sr≤3%、Ctotal_error≤10%，超阈值标 FAIL，anomalies=FAIL net 列表。
- **report_txt.py**：`write_csv`（16 列表头）+ `write_log`（含 corner/阈值/逐 net/ANOMALIES 段）。

## 抽离的离线可判分子任务

**PEX QA Report 生成器**（physical_verify L1，纯 Python）：交付 `pex_qa_report.py` 暴露 `generate_pex_qa_report(starrc_spf, qrc_spf, corner, out_dir, rs_threshold, ct_threshold) -> dict`。解析两份 SPF → 逐 signal net 算 Rs/Ctotal/Ctop/Cbottom/Cc/Csum_ratio → StarRC-vs-QRC 比对 → 出 CSV+LOG + 结构化 dict。

判分：hidden B/B2 SPF（net/数值/结构均不同）真跑，独立 oracle 重算逐字段比对。

## 生产路径（不可从 judge 沙箱访问）

- 工作目录：`/home/claire1l/transfer/qa/pex_qa/`（report 子系统代码）
- 工艺文件：`/proj/lacaa/V0_Virtuoso/workdir/claire/TSI/virtuoso/TSI2.0b_NL/`（layer.map/tech.tf/display.drf）
- ITF：`/proj/lacaa/.../TSI2.0b_NL_LPE_v0d5_Rev02_t01/itf/cxmttsi_isc_6m5y1rdl_98C_TYP.itf`
→ 全部不可达，case 用合成 SPF fixture（格式忠实复刻真实 SPF + QA net 命名）。
