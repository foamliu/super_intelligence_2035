# LIVE-UPGRADE pool audit — r2202 (2026-12-06)

## 背景
LIVE-UPGRADE 已完成 46 条 L2.live（C shard 全量）。本审计目的：判定 lite-500 C review
中剩余 [L0,L1] case 是否还有可做通病A 升级的候选，还是已基本耗尽（剩余皆 LIVE-NA）。

## 方法
1. TSV 对账：读 137 条 lite C case 的 `metadata.judge_layers`，更新
   `live_eval_review_C.tsv` 的 `judge_layers_now`（5 条 stale 已修正：DRCKDeckOpt /
   DrcWaiveDeckGen / DummyMeas / GdsRectGen / ViaFillSvrfGen，TSV 旧记 [L0,L1] 实已
   [L0,L1,L2.live]）。
2. 对账后 lite C：14 L2.live done / 123 remaining [L0,L1]。
3. 123 remaining 中，15 条 check.py 含 `.drc/.rule/SVRF/calibre` 字样（deck 相关），
   逐条读 prompt + check.py 判 deliverable 形态。

## 逐条 probe 结论（代表样本）

| case_id | mc | deliverable | calibre 真跑? | 结论 |
|---|---|---|---|---|
| MetalOptRuleExpand-001 | 312 | JSON 报告（伪 `DRC RULE ...` 行，非 SVRF） | 否 | LIVE-NA（模板引擎，非 EDA 执行） |
| DeckIncludeResolve-001 | 915 | JSON 报告（解析 SVRF INCLUDE 依赖链） | 否（check 仅跑候选 .py 解析 JSON） | LIVE-NA（静态 SVRF 文本分析） |
| DrcPatQaDiag-001 | 330 | JSON 诊断（解析 pdkQa.log calibre 运行日志） | 否（候选解析日志，不跑 calibre） | LIVE-NA（log 诊断） |
| DrcPatCheckAudit-001 | 330 | JSON audit（审计 bad/good cell pattern check） | 否 | LIVE-NA（审计分析） |
| DrcRuleCellMatch-001 | 366 | JSON（rule→cell 匹配） | 否 | LIVE-NA（匹配分析） |
| DrcPatternPkgGen-001 | 455 | JSON pattern_package（图层映射+坐标） | 否 | LIVE-NA（结构化生成） |
| CalibreLvsRepDiag-001 | 633 | JSON 诊断（解析 LVS log） | 否（候选诊断 log） | LIVE-NA（log 诊断） |
| PGAssemblyLVS-001 | 334 | JSON plan（显式声明沙盒不可达 calibre） | 否 | LIVE-NA by design |
| LvsDeepReportAnalyzer-001 | 477 | JSON 深度诊断报告（解析 LVS run 目录） | 否 | LIVE-NA（log 诊断） |
| DrcLegacyFallback / DrcUnusedVarClassify / DrcVarMisMatchDiag / DrcLogAnalyzer / DrcMatchRca / DrcPairWaiveClassify | 300+ | JSON 诊断/分类/报告 | 否 | LIVE-NA（分析类） |
| Dummy* 系列 (CfgCheck/GeoVerify/HeaderQaResolver/QaCliNoConfig/QaDataPrep/TargetLayerCmp) | — | JSON QA 诊断 | mock calibre（部分） | LIVE-NA（mock 已足够，候选不执行真工具） |
| AutoVia* / CombCellNetlistSyn / ConvexEnclosePcellGen / SkillFlowAnalyzer 等 SKILL/.il 生成器 | — | SKILL/.il 代码 | 否 | 受阻（r2121：batch 不能 save cellview，DM license 过期 2026-11-30） |

## 总结论

**clean SVRF-deck-generator 升级池（check_live = real calibre -drc SVRF compile）已耗尽。**
已落库的 11+ 条（CalibreOverlapArea / LdrSvrfRuleGen / DRCKDeckOpt / DRCSpecGen /
DanglingDrcDeckGen / DanglingDrcDeckSkillSplit / PctAgtSpacingDeck / RdlConcaveTriRuleGen
/ DrcPgOpenRuleGen / ViaFillSvrfGen / DrcWaiveDeckGen）覆盖了所有「候选 emit SVRF deck →
静态 regex 可骗 → real calibre compile 抓」型 case。

剩余 123 [L0,L1] lite C case 的 deliverable 形态分布：
- **~85% 分析/审计/诊断类**：候选解析 log/report/deck 产 JSON 诊断，**不执行 EDA 工具** →
  LIVE-NA。判分本质是结构化文本解析，无 EDA 工具可真跑（候选不产 calibre/VCS/HSPICE 可执行产物）。
- **~10% SKILL/.il 生成器**：受 r2121 环境 blocker（batch 不能 save cellview + DM license 过期）
  阻塞，无法做 EDA-native check_live。
- **~5% plan/spec 生成器**：显式声明沙盒不可达真工具，by-design LIVE-NA。

## 后续方向（DEBT，非本轮）

1. **harder check_live（高 effort）**：对分析类 case，judge 自建 fixture 跑真 calibre LVS/DRC
   产 log，再验候选诊断是否匹配——ROI 低（fixture 重 + 候选本不跑工具，加 live 层只验「诊断
   对不对」而非「工具跑没跑」），与 Lite-500 通病A 口径（候选产 EDA 产物被静态降级）不符。
2. **转 LIVE-NL non-lite track**：C shard non-lite 502 条（LIVE-NL 任务令），含更多 calibre/
   virtuoso/pyAether 家族候选，是下一阶段 L2.live 增量的主战场。
3. **SKILL/.il 通道**：待 DM license 续期或人工预建 OA fixture（r2121 DEBT），可解锁一批
   layout_aether/pg_layout SKILL 生成器的 EDA-native check_live。

## 本轮落库
0 条（probe + bookkeeping 轮，同 r2196/r2199 模式）。L2.live 不变 = 46。
TSV 对账修正 5 stale 行（DRCKDeckOpt/DrcWaiveDeckGen/DummyMeas/GdsRectGen/ViaFillSvrfGen）。
