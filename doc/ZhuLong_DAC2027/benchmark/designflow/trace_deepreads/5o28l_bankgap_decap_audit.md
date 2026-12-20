# Deepread: 5o28l — frankiel BankGap_cap decap consistency audit

- slug: `1796090979032_5o28l` user `frankiel` host `hfeg0pfn120` mc 329
- agent: lead, 215 msgs, 2026-12
- domain: physical_verify (LVS schematic-vs-layout decap consistency)
- trace_source: frankiel / hfeg0pfn120 / 1796090979032_5o28l.messages.json / mc329

## 用户意图
frankiel 在 DRGQA 项目用 pyAether 审计 `drgqa_array_core/BankGap_cap` 的 schematic-vs-layout 去耦电容（decap）一致性。逐层走 schematic 与 layout 全子树，挖出 LVS rule 对 ground 网的语义短路，定位两处实锤不一致。最终尝试跑 ARGUS LVS 卡在 LSF 队列（lvs 不存在，改 pv）+ `.use_db` 需 GUI 生成 + `LD_PRELOAD libstdc++` 污染，未真跑完——但静态审计结论已成立。

## 关键发现

### Schematic 层（83 inst / 56 net）
- 14 条 decap rail，由两类电容族构成：
  - `AG_CXcap*` 8 尺寸族（multi-finger，按 width/length 变体）
  - `AG_VblhActComC_Nicap` × 6，挂在 `HB_VblhActRefCi<0..5>` net
- 含 `vbn<->vss` 2-bit 去耦（NICAP family）

### Layout 层（184 cell 全子树）
- `AG_CXcap*_gut` multi-finger tile（`_gut` 后缀 = layout-only 切片标记，需 strip 才能与 schematic family 对齐）
- NICAP 落在 `8sec` / `8sec_1` 扇区
- 7 个顶层 layout-only `Nicap_<net>` tile（schematic 无对应）

### LVS rule 语义短路（核心反坑）
LVS rule 文件把以下网声明为 ground：
- ground: `vbn!` / `vncsgn!` / `vwln!` / `vss!`
- power: `vcc!` / `vblh!` 等

→ 两端都接 ground 的电容被 LVS 语义短路（"absorbed"），不计入 mismatch。这是审计必须遵守的 rule 语义，不能简单按 raw net 名比。

### 两处实锤不一致
1. **NICAP 数量**：schematic 6 个 vs layout 3 个（缺 3）—— 顶层 `Nicap_<net>` tile 不算入扇区内 NICAP 计数，扇区内 NICAP 实际只放了 3 个，schematic 声明 6 个。
2. **7 个顶层 `Nicap_<net>` tile 是 layout-only cell**：schematic 完全没有对应 instance，是 layout 多放的。

### EDA 工具链受阻（不影响静态结论）
- ARGUS LVS：LSF 队列名 `lvs` 不存在，改 `pv` 后仍排队未跑完
- `.use_db` 需 GUI 生成（命令行无法产）
- `LD_PRELOAD libstdc++` 污染环境

→ 结论：动态 LVS 未跑通，但 pyAether 静态遍历 schematic/layout 子树 + LVS rule 语义解析已足够给出 decap 一致性判决。

## 抽离的离线可判分子任务
把 schematic / layout / LVS-rule 三份 JSON 快照喂给分析器：
```
audit_decap_consistency(sch, lay, rule) -> dict
```
返回结构化判决：
- `per_cell_family`：每个 cap family 的 sch_count / lay_count（NICAP family 用 `"Nicap" in family` 子串检测；`*_gut` 后缀 strip 后对齐）
- `multifinger_families`：multi-finger 族（AG_CXcap*）的 sch vs lay tile 数
- `ground_absorbed_caps`：两端 ground 的电容（被 LVS rule 短路，不算 mismatch）
- `mismatches`：sch/lay count 不一致的 family + detail/sch_count/lay_count
- `layout_only_top_tiles`：layout-only 顶层 tile（schematic 无对应）
- `overall_pass`：mismatches 空 且 layout_only_top_tiles 空 才 True

## 判据关键点（防假 PASS）
1. **ground 语义必须查 rule**：不能按 net 名猜 ground/power，必须读 `rule.ground_nets` / `rule.power_nets`。两端 ground 的 cap 被 absorb，不计 mismatch。
2. **`_gut` 后缀必须 strip**：layout tile 名带 `_gut`，schematic family 名不带；不 strip 则 family 对不上，假报 mismatch。
3. **NICAP family 检测用子串**：`"Nicap" in family`（大小写不敏感），不能用全等匹配（layout 用 `Nicap_<net>`，schematic 用 `AG_VblhActComC_Nicap`）。
4. **顶层 layout-only tile 单独计**：`Nicap_<net>` 顶层 tile 是 layout-only，不并入扇区 NICAP 计数，单独列 `layout_only_top_tiles`。

## case 衍生
**EDA-Eval-DesignFlow-BankGapDecapAudit-001**（physical_verify [L0,L1]，decap 一致性审计器 `bankgap_decap_audit.py`，k13）。
- A = 真实 BankGap_cap 精简快照（sch 83 inst / lay 184 cell，8 AG_CXcap* + NICAP，ground-absorb 语义，2 处 mismatch）
- B = hidden 合成 SRAM bank `SABank_8sec_cap`（NICAP 8 vs 5，缺 SA_RefCi<5..7>；5 个 Nidecap_<net> 顶层 tile；vbg↔vssa ground-absorbed）
- B2 = hidden 合成 IO bank `IOBank_cap`（NICAP 4 vs 4 matched，无顶层 tile，overall_pass=True —— clean 干扰项）
- A≠B≠B2（cell 名 / rail 名 / ref net / ground 网全不同）反硬编
