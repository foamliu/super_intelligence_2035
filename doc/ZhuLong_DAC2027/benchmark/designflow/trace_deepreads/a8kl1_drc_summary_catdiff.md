# deepread: 1795691178508_a8kl1 — Calibre DRC .drc.summary 类别差异比对

- trace: `1795691178508_a8kl1.messages.json` · gokuguo @ hfeg0plg76 · mc25 (drc:208;virtuoso:10;calibre:7;.gds:2)
- 24 msgs / 13 user · 190664 bytes · 单轮 skill-less 直问
- ledger: claimed C physical_verify (r1834) · **DEBT: 深读完毕未合成，下一轮交付 case**

## 用户真实意图（原话 U#1）
> `/home/gokuguo/Desktop/Files`，对比一下这个路径下的 FS204_AA35_SVT 开头的两个文件，把差异以列表的形式给我，我只关注差异的**类别**，一些**数量差异不需要**。

两文件（Calibre DRC-H SUMMARY REPORT，`.drc.summary`）：
- `FS204_AA35_SVT_ALL_51_20_DRC_Check_1125_v1.drc.summary`（v1，已删，仅余 102_50 变体可参考格式）
- `FS204_AA35_SVT_ALL_102_50_DRC_Check_1126_v2.drc.summary`（v2，42263 行 / 3.48MB）

用户关注**类别差异**（某 layer/rule 在一个 run 出现、另一个没出现），**忽略纯数量差异**（同规则两边都有、只是 Count 不同 → 算 common 不算 diff）。

## assistant 交付（参考解 _diff_fs204.py，3730B，已抓取全文）
脚本 5 段输出：
1. **RUN IDENTITY**：Execution Date/Time / Rule File Pathname / Layout Primary Cell（逐文件取首条命中）
2. **RUNTIME WARNING 类别差异**：收集以 `PROJECTING` / `MIN(` / 含 `times:` / `SYNC property` / `segmented` / `evaluation failure` 开头/包含的行做集合，列 only-v1 / only-v2
3. **ORIGINAL LAYER 种类差异**：正则 `LAYER\s+(\S+)\s+.*Count\s*=\s*(\d+)\s*\(` 抽 layer 名做集合，列 only_in_v1 / only_in_v2 / both 数
4. **RULECHECK 规则类别差异**：正则 `RULECHECK\s+(\S+)\s+.*Count\s*=\s*(\d+)\s*\(` 抽规则名做集合，列 only_in_v1 / only_in_v2 / common 数
5. **SUMMARY 总览**：TOTAL CPU Time / REAL Time / Original Layer Geometries / DRC RuleChecks Executed / DRC Results Generated / DFM RDB Results Generated

迭代坑：header 用 `Count`（title-case）非 `COUNT`，初版正则大写 miss → 改 case-sensitive `Count`。

## .drc.summary 格式（自 102_50 v2 实抓，下一轮合成 hidden-A/B 用）
```
==================================================================================
=== CALIBRE::DRC-H SUMMARY REPORT
===
Execution Date/Time:       Thu Nov 26 16:39:27 2026
Calibre Version:           v2023.3_14.8    Mon Jul 3 16:56:42 PDT 2023
Rule File Pathname:        /proj/.../...drc_
Rule File Title:           
Layout System:             GDS
Layout Path(s):            /proj/.../...gds
Layout Primary Cell:       FS204_AA35_SVT_ALL_102_50_DRC_Check_1126
Current Directory:         /rundata/...
User Name:                 gokuguo
Maximum Results/RuleCheck: ALL
... (Maximum Result Vertices / DRC Results Database / Layout Depth / Text Depth /
     Summary Report File / Geometry Flagging / Excluded Cells / CheckText Mapping /
     Layers / Keep Empty Checks)
----------------------------------------------------------------------------------
--- RUNTIME WARNINGS
---
PROJECTING constraint only supported with PARALLEL ONLY - setting PARALLEL ONLY.
1 polygon result(s) segmented in DRC RuleCheck AA_R_31.
 Expression(s) with at least one evaluation failure:
   In rule file "..." at line 60367 (in operation DFM PROPERTY):
        4144 times:  MIN(...) undefined -- no geometries evaluated.
...
--- ORIGINAL LAYER STATISTICS
LAYER DNW_drawingi ............. TOTAL Original Geometry Count = 0     (0)
LAYER NW_drawingi .............. TOTAL Original Geometry Count = 7449  (489012)
...
    RULECHECK Mn_Dum_S_7_M2_RCM ................. TOTAL Result Count = 189     (189)
    RULECHECK LUP_6 ............................. TOTAL Result Count = 605396  (605396)
----------------------------------------------------------------------------------
--- SUMMARY
---
TOTAL CPU Time:                  820
TOTAL REAL Time:                 584
TOTAL Original Layer Geometries: 232740 (15470280)
TOTAL DRC RuleChecks Executed:   20155
TOTAL DRC Results Generated:     1791101 (7944121)
TOTAL DFM RDB Results Generated: 58600 (211084)
```
注意：LAYER 段行首无缩进；RULECHECK 段行首 4 空格缩进；两段都用 `TOTAL ... Count = <n>     (<n2>)` 尾。SUMMARY 段 `TOTAL <label>:` 后接数值（可带括号第二数）。

## 下一轮合成计划（case: DrcSummaryCatDiff-001，physical_verify L1 k≥14，LIVE-NA judge_layers=[L0,L1]）
**reframe**：analysis-QA → script-deliverable。交付 `drc_summary_catdiff.py <summary_a> <summary_b> <out_json>` 离线解析两 .drc.summary 输出结构化 JSON。

**output JSON schema**：
```json
{
  "run_a": {"execution_date":..., "rule_file":..., "primary_cell":...},
  "run_b": {...},
  "runtime_warnings": {"only_in_a":[...], "only_in_b":[...], "common":[...]},
  "original_layers": {"only_in_a":[...], "only_in_b":[...], "common_count":N, "total_a":N, "total_b":N},
  "rulechecks": {"only_in_a":[...], "only_in_b":[...], "common_count":N, "total_a":N, "total_b":N},
  "summary_totals": {
    "a": {"cpu_time":..., "real_time":..., "orig_layer_geoms":..., "rulechecks_executed":..., "results_generated":..., "dfm_rdb_results":...},
    "b": {...}
  }
}
```

**hidden-B 对**（gen_drc_summary.py 合成，与 A 不同）：
- 不同 primary_cell / date / rule_file
- runtime_warnings：A-only 1 条 / B-only 1 条 / common 1 条
- original_layers：A-only 2 个 / B-only 2 个 / common 若干（部分 Count 不同→仍算 common）
- rulechecks：A-only 3 个 / B-only 3 个 / common 若干（**关键**：含 2 条 common 但 Count 不同，防 naive quantity-diff stub 把它们误判为 diff）
- summary_totals：a/b 各 6 字段不同值

**check.py 断言（k≈16）**：
1. zip 含 .py ≥200B（空壳→FAIL）
2. 脚本 import 成功 + 含 parse/main callable
3. 跑 B 对产出 out_json 文件
4. run_a.execution_date 正确
5. run_a.primary_cell 正确
6. run_b.primary_cell 正确
7. runtime_warnings.only_in_a == A-only 期望集
8. runtime_warnings.only_in_b == B-only 期望集
9. runtime_warnings.common 含 common 期望条
10. original_layers.only_in_a == 期望集
11. original_layers.only_in_b == 期望集
12. original_layers.common_count == 期望
13. rulechecks.only_in_a == 期望集
14. rulechecks.only_in_b == 期望集
15. rulechecks.common_count == 期望（含 Count 不同的 common 规则）
16. **CATEGORY-NOT-QUANTITY**：某 common 规则 Count_a≠Count_b，断言它 NOT in only_in_a 且 NOT in only_in_b（杀 quantity-diff stub）
17. summary_totals.a.results_generated 正确
18. summary_totals.b.cpu_time 正确

**negatives（≥2）**：
- naive_stub：硬编码 A 对答案（不读 B）→ FAIL B 条件
- quantity_diff_stub：把 Count 不同的 common 规则塞进 only_in_a/only_in_b → FAIL 条件 16
- always_common_stub：only_in_a/only_in_b 全空 → FAIL 条件 7/10/13

**§4.9 trio**：empty / printonly / core_deleted 全 FAIL。

## 双查重
- git ls-files cases/C/ + grep gokuguo/a8kl1/FS204/drc.summary → 无命中（gokuguo 现有 5 case: RunsetPairCmpGen/LayermapPairAudit=layermap 对比, LvsDeckCmp=LVS deck 对比, ErcRulecheckStatsScan=erc.rep 单文件统计, ErcReconLicDiag=LVS license 诊断；均非 DRC-summary 对比）
- 跨 4-shard ledger：a8kl1 FRESH
