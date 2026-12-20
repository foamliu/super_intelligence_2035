# Deepread — zxupk (xxchen / hfeg0plg09 / mc339)

session: `1796086268658_zxupk` — xxchen @ hfeg0plg09 — 290 msgs (146 user / 144 assistant) — single user text task.

## 用户意图（原话）

> 分析drc summary文件：
> 文件路径：/home/pdk/PDK_QA/jaychen/3DIC_DRC/try_run/3DIC_merge.drc.summary
> 要求：对比 $ruleID , CHENXIN_$ruleID 之间是否存在数量上的差距，给出对比结果和分析报告。

CXMT 3DIC 工艺 PDK QA 场景：同一份 GDS 跑两套 Calibre DRC rule deck（基线 `<ruleID>` vs 陈鑫自维护 `CHENXING_<ruleID>`），产出的 `3DIC_merge.drc.summary` 在 `RULECHECK RESULTS STATISTICS` 段同时列出两套规则违例计数。用户要逐条配对、找计数差距、出对比报告。

## 文件结构（real summary 2.9MB / 30970 行）

- `--- RUNTIME WARNINGS` (line 28)
- `--- ORIGINAL LAYER STATISTICS` (line 1583)
- `--- RULECHECK RESULTS STATISTICS` (line 2253) — **本任务目标段**
  - 4366 条 `RULECHECK <name> .... TOTAL Result Count = <cur> (<orig>)` 行（base 2115 / CHENXING 2251）
  - 末尾若干 `RULECHECK DEBUG_* .... NOT EXECUTED` 行
- `--- RULECHECK RESULTS STATISTICS (BY CELL)` (line 6758) — 第二处 RULECHECK 段头，BY CELL 明细（**不计入对比**）
- `--- SUMMARY` (line 30964)

## agent 实现（temp_drc_cmp.py）

1. 定位首段 `--- RULECHECK RESULTS STATISTICS`，到**第二处**该段头（BY CELL）止。
2. 正则 `^\s*RULECHECK\s+(?P<name>\S+)\s+\.+\s*TOTAL Result Count =\s*(?P<cur>\d+)\s*\((?P<orig>\d+)\)` 匹配；`NOT EXECUTED` 行跳过。
3. `name` 去前缀 `CHENXING_` 得 base ruleID；按 base 分组，BASE/CHENXING 两侧 cur 求和聚合（同名重复行自动累加）。
4. 分类：MATCH（两侧有且 cur 等）/ MISMATCH（两侧有且 cur 不等）/ BASE_ONLY / CHENXING_ONLY。
5. delta = chenxing_cur − base_cur；bucket 内按 `(-|delta|, ruleID)` 排序。
6. 重复检测：同一 base 在 BASE 或 CHENXING 一侧同名行 >1 → 进 duplicates。
7. 输出 JSON（totals/counts/duplicates/groups）+ CSV（MISMATCH + CHENXING_ONLY 两桶）+ HTML 报告。

## 真实数据 ground truth（A）

- totals: rulecheck_lines=4366, base_lines=2115, chenxing_lines=2251, unique_rule_ids=2251, base_violations=31397928, chenxing_violations=200943363
- counts: MATCH=1991, MISMATCH=124, BASE_ONLY=0, CHENXING_ONLY=136（全是 DEBUG_*）
- duplicates: 0
- 净差 +169545435，由 ~20 个 ruleID 主导（BORD_S_05_00 +76M / BORD_S_04_00 +76M / TDV_F_019_00 +2.9M / HLP_ENC_009_00 -2.1M）。

## 抽离的子任务（本 case）

纯 stdlib 离线可判分：SUT 写 `drc_rulecheck_compare.py`，CLI `python3 ... <summary> [--json] [--csv]`。判分用合成 B（全特征：MATCH/MISMATCH/BASE_ONLY/CHENXING_ONLY + 重复 CHENXING_ 同名行 + NOT EXECUTED + BY CELL 泄漏陷阱）+ B2（极简边界：2 MATCH + 1 BASE_ONLY + 1 CHENXING_ONLY，无 MISMATCH/无 dup，BY CELL 边界）。B/B2 ruleID 族（M1_S/M2_W/VIA_F/POLY_ENC/NW_DEN/AA_S/GT_DEN/DEBUG_* 与 ONLY_MATCH_*/LONELY_BASE/DEBUG_EDGE）与 A（3DIC BORD/HLP/M5/M1A/M2A）完全不同反硬编。

B 期望：totals(18,8,10,11,334,225)、counts(2,4,2,3)、dups=['NW_DEN_006_00']（80+70 聚合=150 vs base 200）、MISMATCH 排序 [M2_W_003_00(-100), NW_DEN_006_00(-50), VIA_F_004_00(+50), M1_S_002_00(+3)]。
B2 期望：totals(6,3,3,4,47,42)、counts(2,0,1,1)、dups=[]、BYCELL_SHOULD_NOT_COUNT 不计入。

domain = physical_verify（DRC summary 分析）。layer L1（纯 stdlib 离线判分，不真跑 Calibre）。
