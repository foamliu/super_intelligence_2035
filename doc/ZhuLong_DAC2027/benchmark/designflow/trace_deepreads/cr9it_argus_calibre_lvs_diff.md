# Deepread — cr9it (Argus vs Calibre LVS differential debug)

- **session**: `1792572220632_cr9it` — hongfeil @ hfeg0pgn002, mc=383
- **size**: 1.8 MB / 276 msgs (146 user / 130 assistant), 2026-10-21..10-22
- **domain**: physical_verify (calibre:1342 / drc:350 / lvs:757, verilog=0)

## 用户意图

用户 hongfeil 在同一份 GDS/CDL/hcells 上跑 LVS，得到 Calibre=CORRECT 而 Argus=FAIL 的不一致结果，要求 debug 定位根因。多轮追问（通俗解释、整理汇报、根因详解、举具体断点例子），最后用「移除 HCELL」和「加 lvs_expand_hcell (device_promotion yes) 选项」两个 workaround 都让 Argus PASS。

## 真实工具链

- Calibre v2022.3_33.19 → `lvs.report`（CORRECT）
- Argus 2025.06.sp1.hf9 → `LP6TOP.lvs.rep`（2.8GB，FAIL）
- 同一 GDS / CDL / hcells
- 两工具各自提取布局网表：Calibre `lay.net`（626194 行）vs Argus `AF_EfuseCell.spi`（662910 行）
- agent 写 `analyze_lvs.py` / `compare_netlists.py` 分区扫描 2.8GB 报告 + 对比两份网表

## 关键发现链

1. Argus 整体 FAIL，FAIL 集中在内存阵列宏 HCELL：`m512Meg_Top`、`Array0d5G_BotL/BotR/TopL/TopR`、`XdecGap_48L/R`。其余逻辑单元两工具一致。
2. `m512Meg_Top` 内 BEFORE TRANSFORM：Ports 12464/22588、Inst 685/689（不等）；AFTER TRANSFORM：Ports 12464/12464、Nets 517950/517950、Inst 685/685（**全对齐**）→ 数量能对上，但仍 FAIL，卡在连接性错误。
3. NET ERRORS 落在 `vss!` 网上 `array11Meg_E_Top` 实例的 Yio*rc 冗余列网：版图侧 `X0/64485`（局部网名）vs 源侧 `net08220<0>`（扁平网名）——名字对不上。
4. Calibre 报告里**完全没有** m512Meg/Array0d5G/XdecGap 这些名字（没作为独立 HCELL 比较），但有大量 `o Matched Mosfets Which Have Been Unequally Reduced` + `Ambiguity points resolved arbitrarily` → Calibre 用任意消解把这些雷同连接吞掉 → CORRECT。
5. **对照实验 1**：注释掉 Argus `check_property(R(brknet) lay lay STRING)` 重跑 → 报错与之前完全一致 → **brknet 层属性（M4 vs M5）不是根因**（红鲱鱼）。
6. **对照实验 2**：从 hcells 移除 `array11Meg_*/XdecGap_48*/YioPrc*`（10 个 cell）→ Argus LVS PASS。
7. **对照实验 3**：Argus 加 option `lvs_expand_hcell (device_promotion yes)`，hcell 不改也 PASS。Calibre 没有对应 option（是默认行为）。
8. Argus 报告里**大量** `o Objects Matched BY Ambiguity Resolution:` 段（300+ 处，PASS cell 里有），但 **m512Meg 里没有这段**，直接跳到 NET ERRORS → Argus 有歧义消解，但在这几个内存宏里没覆盖到 Yio*rc 网。

## 最终根因

> Argus 把 `array11Meg_*`/`XdecGap_48*`/`YioPrc*` 当 HCELL（黑盒）匹配时，Yio 冗余列（descrambler）断点在版图侧落在 `array11Meg`、在源侧落在 `YioPrc`（**不同 cell**），Argus 在 HCELL 边界内无法把两侧断点关联起来 → Yio*rc 网匹配不上 → 连接性错误 → FAIL。移除这些 HCELL（展平）或加 `lvs_expand_hcell (device_promotion yes)` 选项后 Argus PASS；Calibre 在同样 HCELL 下能消解 → CORRECT。非版图/deck/brknet 层与数量问题。

## 抽离的离线可判分子任务

把 2.8GB 报告 diff + 网表对比 + 实验记录抽成**精简文本报告 + 实验 JSON**，判分器写通用 `diagnose_lvs_diff(argus_report, calibre_report, hcells, experiments)` 产出结构化诊断（verdict / failing_cells / after_transform_aligned / has_ambiguity_resolution / net_errors local-vs-flat 模式 / root_cause 分类 / workaround_remove_hcells / option_fix）。A=真实 LP6TOP 精简；B=隐藏 SRAM_Bank64k（BitCellArray/ColMux_64/DQLatch_Top，DQ*rc/BL*rc/SA*rc 网，同 hcell 模式）；B2=干扰项 brknet 层属性（删 check 改变结果）；B3=干扰项 net 数量不匹配（after-transform 不对齐）。反硬编：A/B/B2/B3 设计名/cell 名/net 名/根因全不同。
