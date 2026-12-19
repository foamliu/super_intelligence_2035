# Deepread: fqrc2 + 8xpl1 (fresh C-domain peek, r1566) · 0 case · 2 park

> 2026-11-29 r1566 选料轮。task card 求 1 case；non-Lite-502 live-eval 全收口不变。
> 扫 .75 ssh_eda_search_20261129_091957 summary.tsv → C-domain strong(drc/calibre/lvs/pex/dbcreaterect/layout/techfile) mc100-660 候选 → 本地滤 4-shard ledger(5501 claimed) → 6 fresh。peek 首 4 user msg → fqrc2/8xpl1 最具体，深读后均 park。0 case。

## fqrc2 — structurally hard park
- session: `1794919784130_fqrc2` e0039786@hfeg0plg54, mc436, 509 msgs/2.28MB, physical_verify
- keywords: virtuoso:946;pex:788;hspice:486;.gds:359;dbcreaterect:356;drc:168;lvs:159;calibre:89
- 多任务 session（CFET垂直堆叠 PLCM 设计流：HSPICE 测试网表 / DUT pcell / GDS↔IL 工具链 / 层号修正 / DRC 清理）。本轮聚焦 msg1 子任务。
- **真实意图（msg1）**：「根据 /home/e0039786/Desktop/PARA_inverter2.drc.noM1.txt 展示的 DRC 报错，修改 PARA_inverter2.il 使它不再产生这些 DRC 报错」
- **输入产物**（.75 hfeg0plg54:/home/e0039786/Desktop/）：
  - `PARA_inverter2.drc.noM1.txt`（103KB，calibre DRC results，20000 violations，已 filter_drc.py 去除 M1+ 规则块，保留 CB_W_1/CB_E_5_1/CB_E_6/GT_EX_3/MGC_R_18_3/M0_EX_5_1/M0_L_1_1/PSR_EN_3_2 等低层规则，含 `<ENCRYPTED LINE>` 加密块）
  - `summarize_drc.py`（agent 写：按 date_pat 切块 → 规则名/违例计数/@描述表）
  - `filter_drc.py`（agent 写：从 drc.results 删除 M1+ 规则块 → noM1.txt）
  - `PARA_inverter2_fix.il`（agent 产出：8202B，参数化 pcell `paraBuild(cv ox oy sx sy)`，~50 dbCreateRect 跨 GT/M1/M0C/M0/V0G/GFW35/V0D/AMN/AA/DEV/BORD/CM1B/CM1A/SDB/VT/PSR/NSR/NW 层，pcDefinePCell list）
- **park 根因（结构性难）**：
  1. **原始 buggy PARA_inverter2.il 未保留**（Desktop 仅存 post-fix 版），无法 diff 出修复逻辑；要造 case 须 reverse-engineer 一个 buggy 版 → 反硬编码弱（A/B 共享 pcell 结构，hardcoded coordinate patch 可绕过「读 DRC report 推修复」）
  2. L2.live 验证需完整 PDK + calibre deck + GDS export（.75 有 calibre 但需全套资产链）
  3. 同 r1554 6z0ga park 类（"no pre-refactor code/git on disk"）
- revisit 条件：获得保留的 buggy .il（或 git history），可造 L2.live DRC-fix case。
- ledger: claimed + parked (r1566)

## 8xpl1 — skill-authoring meta-task dominant park
- session: `1795659509089_8xpl1` miccao@hfeg0plg37, mc287, 216 msgs, physical_verify(skipper)
- keywords: skipper:831;lvs:108;.gds:63;aether:56;pex:54;calibre:50;drc:28
- 多任务 session，msg0-1 = skipper-expert skill 注入。real user act：
  - ACT6: 给 GDS+ITF「帮我写一个」（截断，疑 rule file / layer map）
  - ACT30: 「ITF + layer map，材料够的话帮我写一个 P2P 的 layer map 模板」← 唯一真实 EDA 子任务
  - ACT35: 不要中文注释
  - ACT43: 给 skill 加踩坑台账功能（/home/miccao/skill_log/<skill>/<user>.md 777）
  - ACT80-111: skill.md upload version / version 字段 / description 改写
- **park 根因**：skill-创作 meta-task 主导（ACT43-111 全在改 skipper-expert skill.md），同 r1564 td5sc park「skill-creator meta-task」。真实 EDA 子任务 ACT30（P2P layer map 模板）单薄：deliverable=fuzzy template，anti-hardcode 弱（A/B 共享 ITF 结构，模板 hardcoded patch 可绕过「从 ITF 派生 layer map」）。
- ledger: claimed + parked (r1566)

## 池观察
- fresh C-domain strong 候选（mc100-660）仅 6 条，其中 4 条为 xinqiaoz pdkQaSystem（judgment/workflow-heavy, over-covered）或 e0039786/junxu multi-task complex。clean single-turn fresh 候选趋薄，与 r1550-r1563「pool 耗尽」观察一致。
- 下一轮：继续 mc<300 或换 keyword 角度（如纯 dbcreaterect layout_aether 单工具主导）peek；或转 §4.9 anti-hardcode 复审（r1543-r1553 已跑 11 轮，可换命名族）。
