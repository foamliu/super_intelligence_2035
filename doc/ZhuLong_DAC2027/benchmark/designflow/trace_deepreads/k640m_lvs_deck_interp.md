# Deepread: 1795670485767_k640m — LVS deck interpretation (NBTI_FinFET)

- **session**: 1795670485767_k640m
- **user**: e02141 @ hfeg0plg20
- **mc**: 197 (keywords: lvs:1281; bandgap:24; synopsys:18; pyaether:4; .gds:2; pdk:1; cmos:1)
- **domain**: physical_verify (LVS-dominant)
- **size**: 338 msgs (176 user / 162 assistant), 1.83 MB messages.json
- **agent**: zhulong (lead)
- **claimed**: r1676 (C shard)

## User intent (real task)

用户第一条消息：
```
解读deck： /proj/drgqa/V0/ver/lvs/e02141/ByCase/NBTI_FinFET
```
即：解读/分析位于 `/proj/drgqa/V0/ver/lvs/e02141/ByCase/NBTI_FinFET` 的 **Calibre LVS rule deck**（NBTI FinFET 用例）。

## Agent 工具链路

1. `list_allowed_files` 探查 deck 目录 `/proj/drgqa/V0/ver/lvs/e02141/ByCase/NBTI_FinFET`（映射到 `/rundata/drgqa/...`），列出 `n20_des.plt` 等文件。
2. 多轮 `run_approved_command` (profile=python-runner) 执行内联/脚本 Python 读 deck、改 deck。
3. 产出脚本路径：
   - `/home/e02141/agent_generated_scripts/modify_nbti_deck.py`
   - `/home/e02141/devops/NBTI_BCAT_1126/fix_deck.py`
4. 末轮仍在调试 `fix_deck.py`（exitCode=1，Traceback）—— session 末态未完全闭合。

## 关键事实（合成时用）

- deck 路径：`/proj/drgqa/V0/ver/lvs/e02141/ByCase/NBTI_FinFET`（含 `n20_des.plt` 等文件）
- 用户工作目录：`/home/e02141/devops/NBTI_BCAT_1126/`
- LVS deck 解读任务：典型 physical_verify，lvs 关键词 1281 次命中（占绝对主导）
- session 末态：agent 尝试 run fix_deck.py 失败（python-runner exitCode 1）

## 合成方向（下一轮）

- **L1 offline-Python 候选**：deliver `lvs_deck_interp.py` CLI（--deck/--out），读 Calibre LVS SVRF deck → emit 结构化 JSON 报告（header / inputs / layer_mapping / device_rules / connect_rules / check_blocks / errors / summary）。
- 需经 eda_flow 从 .75 trace session（或 `/proj/drgqa/...` 若可达）抓取真实 deck 文件节选作为 ground-truth 输入 A，清洗后保持原值。
- hidden B = 不同结构/取值的 deck（不同 layer/device 规则），反硬编。
- ≥8 断言 + 3 negatives + anti-hardcode 三假 FAIL。
- 注意：需先确认 `/proj/drgqa/V0/ver/lvs/e02141/ByCase/NBTI_FinFET` 在 .75 上是否可达；若不可达则从 trace session 抓 agent 读到的 deck 内容片段。

## DEBT

- 本轮只深读，未合成 case。下一轮交付 case。
- DEBT: 1 deepread 未合成 (k640m)。

## 订正（r1677）

**k640m 是 off-domain 误判，已 park。** 复核 trace 内容发现：deck 实为 **Sentaurus TCAD**
仿真 deck（sprocess/sdevice NBTI FinFET），非 Calibre LVS。`lvs:1281` 全部来自路径子串
`/ver/lvs/`（mc=197 的关键词统计把目录路径里的 "lvs" 算成了 LVS 关键词），实际
sdevice/sprocess/sentaurus 命中 779 次、calibre/svrf 0 次。该 trace 属 device-simulation
（最接近 B shard spice_sim/characterization 或 A eda_other），**非 C physical_verify**。
r1677 已在 C 台账标 `parked`（off-domain TCAD，交 B/A）。真正的 r1677 交付改用
nxmto（pdsong PDN DC 对比，pg_layout，见 nxmto_pdn_dc_rail_compare.md）。
