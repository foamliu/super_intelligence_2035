# r1581 池体检/选料轮 — B-spice 池真 exhausted 复验（2026-11-30）

## 动机
dedup 82/82 + non-Lite-500 472/472 全收口后主线恢复造题。r1576-r1580 连续 5 轮靠 .75 broad B-spice scan 找到 NEW-user fresh 候选（clarawu/lvyy/joeyl/vincentz/weiyue）。本轮复验池是否仍能产出 NEW-user fresh B-spice 候选。

## 方法
1. .75 eda_flow open_session 秒级（hfhds201, hspice/finesim 在 PATH）→ close_session cleaned
2. 用最新 scan summary `/home/t0002965/log/ssh_eda_search_20261130_041358/summary.tsv`（57688 行，今日 04:13 生成，r1580 同源）
3. B-spice dominant 过滤（first keyword ∈ hspice/finesim/spectre/ngspice/spice/simulator/custom_sim, mc≥5）→ 270 unique candidates
4. 去重 vs trace_ledger_B.tsv（robust normalization: strip `.messages.*$` 后缀，1705 touched）
5. NEW-user 标记（user 不在已 case 用户集 209 人）

## 结论：B-spice NEW-user fresh 池真 exhausted
fresh B-spice dominant candidates 共 19 条，按 NEW-user 标记：
- **NEW-user 仅 1 条**：jinyuli/l4u5f (mc6, hspice:18, hfeg0plg91) — mc 太低，trace 太薄，非可造料
- **used-user 18 条**，全部是已覆盖任务的 dup 簇：
  - **vincentz plg58 簇（9 条, mc 201-249, hspice:1749-1824）**：全是 G5CIP noise/id trend char（同 3yr6a→HspiceLisNoiseIdExtractProduce-001 + isu4j→HspiceNoiseIdTrendDeckGeneratorProduce-001，0vqhs 已 parked 标「Avoid vincentz plg58 cluster (all same task)」）。cmp5v/x8n0m/4ixd8/p47wg/mezc6/2s9ef/8den0/pdjoc/gs0un 全部同任务。
  - **adaml TSPC 簇**：e6pwy (mc51, hspice:141) = TSPC_RVT tSetup/tHold/tCK2Q/reset char，已在 **shard D** 台账 parked（跨 shard 互斥，D-domain 非 B）。adaml TSPC_RVT 任务已有 4 个 B case（d93sy TspcFfTimingDeckManifestProduce-001 + 8n60f TspcTimingBisecTbGen + fw07i ShBisecCrossSolve + gsmj2 TspcNetlistAnalyze）。
  - **weiyue G5CIP 簇（8 条, mc 14-39）**：snjhv (mc39) = weiyue「两个 G5CIP 版本 Vtsat/Idsat 对比图」MEDIUM dup vs o4dqv (VtsatIdsatFitExtractProduce-001 r1576, 同 weiyue G5CIP Vtsat/Idsat 域)。ageg2/c74c3/awp8e/h41l8/hvfqa/a4rbo/we5b7 同 weiyue G5CIP 域。snjhv 本轮 claim+parked 留 note（deliverable=对比图 vs o4dqv=拟合提取，不同 deliverable，若后续池仍枯竭可深读裁决）。
  - kaixuanx/6ijvq (mc7, hspice:42) — 低 mc，kaixuanx 已 case（xwken/qetcj/2tuxj/6nte7）。

## cands_deep.tsv 交叉验证
1107 B-spice 候选（broader: hspice/finesim present 不要求 dominant）去重后 fresh+NEW-user 共 ~404 条，但全部 hspice 非主导（drc/layout/verilog/aether/schematic-heavy，仅 minor hspice），属 C/D/A domain 非 B。B-spice 主导的 NEW-user fresh = 0（除 jinyuli mc6）。

## 与 r1541/r1543 一致
r1541「top-mc hspice fresh 11 全 Q&A/绘图/non-B 4 轮确认 exhausted」+ r1543「池真 exhausted 验尽」。r1576-r1580 靠 broad scan 续命 5 轮后，本轮（第 6 轮 broad scan 复验）确认 NEW-user fresh B-spice 池彻底枯竭。

## 依据
- scan summary 20261130_041358（r1580 同源，今日最新）
- 现有 B case 660 files, covered 647 trace, 209 已 case 用户
- vincentz G5CIP 簇 / adaml TSPC 簇 / weiyue G5CIP 簇均已多 case 覆盖

## 下一步建议
1. 触发新一轮 698 机 cline trace 扫描（scan summary 04:13 至今 ~15h，可能有新 session）产出新 summary.tsv
2. 或下沉到 mc5 以下 / 非主流 spice 工具（SiliconSmart/CustomSim/eldo）候选
3. 或接受 B-spice 池饱和，转 ledger 治理 / 池扩（spec §4.9 自查）

## 本轮产出
- 0 case（池枯竭，不强凑 weak/dup case）
- 1 parked（snjhv, 留 next-round 裁决 note）
- eda_flow open/close session cleaned, .75 可达确认
- DEBT: 0（无未合成深读）
