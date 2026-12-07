# DE-RISK · DrcResultsItemCollect-001 LIVE-ONLY-C via Calibre DRC reuse · r2387

**日期**: 2026-12-08 · **shard**: C · **轮次**: r2387 (3rd bounded-upgrade exhaustion confirm + de-risk)
**状态**: DE-RISK GREEN (implementation staged for next round, NOT yet implemented)

## 1. 背景

r2384/r2386 确认 C shard 有界单轮升级耗尽（14 NEEDS-PROBE 全多轮 BUILD，29 NA 静态判读）。
本轮 r2387 做 fresh-eyes NA 复核 + .75 工具路径实证，发现 DrcResultsItemCollect-001
存在一条**可复用 r2385 已验证 Calibre DRC 场景**的 LIVE-ONLY-C 升级路径。

## 2. 关键发现：格式兼容（DE-RISK GREEN）

**DrcResultsItemCollect-001 fixture 格式**（`second_check.drc.results`，真实 Calibre RVE DRC results）：
```
DNW_F_012_00 10000            <- <top_cell> <precision>
CHECK1
4 4 1 Nov 22 16:13:27 2026    <- 4 ints + date
Rule File Pathname: ...
p 1 12                        <- polygon <id> <npoints>
29999 -914000                 <- coordinate pairs
30000 -914000
...
```

**r2385 PostLayoutFlowVerdict-001 bundled_min.drc deck**（已在 .75 端到端验证 GREEN）：
```
DRC RESULTS DATABASE "drc.results" ASCII
DRC SUMMARY REPORT "drc.summary"
DRC MAXIMUM RESULTS 10000
...
```
→ 产出 `drc.results` = **同一 Calibre DRC results ASCII 格式族**。

**结论**：r2385 的 Calibre DRC 场景（bundled_min.drc + strmout GDS + layer.map + calibre 2020.1_36.18@.75）
产出的 `drc.results` 与 DrcResultsItemCollect-001 候选解析的 `second_check.drc.results` 同格式。
可复用该场景产出 LIVE-ONLY-C 真实 results（不同 cell / 不同 violations，token-disjoint A/B）。

## 3. 通病分析（升级依据）

DrcResultsItemCollect-001 现状：16 条静态断言全在 hidden B 上跑候选 `qa_results.py`。
B-memoriser 可硬编码 B 的具体 item 值（cell 名 / CHECK 名 / polygon 计数）通过全部静态。
**无 LIVE-ONLY-C 输入** → B-memoriser 不可被静态层击败。这正是 r2151/r2348/r2150 的 LIVE-ONLY-C 模式适用场景。

## 4. 升级设计草案（next round 实施依据）

**LIVE-ONLY-C tooth**：judge 在 .75 用 Calibre DRC 跑一个 token-disjoint 的小场景
（复用 r2385 bundled_min.drc 或微调，换一个 target cell 名 + 不同 violation 几何），
产出真实 `drc.results`；候选 `qa_results.py` 必须在 C 上跑通产正确 report_live.json
（cell 名 / CHECK 名 / item 计数 / polygon 解析）。B-memoriser 输出 B 硬编码值 → C 上 cell 名不匹配 FAIL。

**check_live 4 conds (p-s)**:
- (p) env-skip: sess None / Calibre 缺失 / .75 不可达 → env_skip（通病 E）
- (q) Calibre DRC 跑通产 C `drc.results`（judge 侧 deck+GDS 上传，run_commands calibre，return_files 取回）
- (r) MAIN TOOTH: 候选 qa_results.py 在 C real drc.results 上跑通产 report_live.json，cell/CHECK/item 计数匹配 gold
- (s) control: judge 构造一个 results 文件首 polygon 坐标截断（pass 静态 shape）→ 候选必须 FAIL（若通过 → env_skip）

**只增不减**：原 16 静态断言（_check_static_impl 一字不动）+ 4 live conds → k_check 16→20。
**非侵入包装**：CONTRACT_REFORM_GUIDE §3 模板。
**sum.report 限制**：DrcResultsItemCollect 还解析自定义 `sum.report`（qadrc QA 格式，非 raw Calibre summary）。
LIVE-ONLY-C 仅覆盖 `.drc.results` 解析断言面；`sum.report` 断言维持静态（诚实偏离，记入 task_context）。

## 5. 实施估时（next round fresh session）

| 步骤 | 估时 |
|---|---|
| 复用/微调 bundled_min.drc + 建 C target GDS（strmout 或最小手写 GDSII） | 8 min |
| check_live 4 conds 编写（含 Calibre run + return_files + oracle） | 12 min |
| 参考解 qa_results.py 验证在 C real results 上跑通 | 5 min |
| live_neg（B-memoriser）+ negative_selftest | 5 min |
| .75 端到端自验 + 3-way sync + SKIP_RUN=1 deploy | 8 min |
| **合计** | **~38 min**（fresh session 全预算） |

风险：strmout 建 C target cell 需 OA 库（r2385 用了现有 target cell AF_invMx2/AbusTriDrv）。
若 C 需新建 cell → 走最小手写 GDSII（argus/Calibre 读标准 GDSII v3.0）或复用 r2385 现有 cell 改 deck。

## 6. 本轮其他 NA 复核证据（3rd confirm）

| case | 复核结论 | 证据 |
|---|---|---|
| CalibreLvsRepDiag-001 | NA-confirmed | fixture=真实 Calibre LVS rep；LIVE-ONLY-C 需跑真 Calibre LVS → 需完整 PDK LVS rule deck（非自包含可建） |
| LvsDeepReportAnalyzer-001 | NA-confirmed | argus -lvs 需 calibreLVS.rule（PDK LVS deck）+ GDS + CDL + hcells；fixture run.sh=`argus -lvs -hier .calibreLVS.rule.use_db -hcell ./hcells`；PDK deck 不可自包含建 |
| LVSDiag-001 | NA-confirmed | 同上，真实 Calibre LVS rep，需 PDK LVS deck |
| LVSLogFilter-001 | NA-confirmed | argusLVS.log 解析；reproduce 需 argus -lvs + PDK deck |
| DrcDensityParseJudge-001 | NA-confirmed | hidden `den_max.SVRF_88.chip` 是 density-print **DATA 文件**（数值行 `200.0 300.0 300.0 400.0 0.51`），非可执行 SVRF deck；无可重跑的 rule deck |
| DrcResultsItemCollect-001 | **UPGRADEABLE** (next round) | fixture=真实 Calibre RVE drc.results；r2385 Calibre DRC 场景同格式可复用 → LIVE-ONLY-C（本文件 §2-5） |
| DrcUnusedVarClassify-001 | NA-confirmed | 解析 PDK_QA 自定义 report（variableUnusedDrc 分类），非 raw DRC results；reproduce 需 PDK_QA tooling |

**3rd confirm 结论**：bounded 单轮升级耗尽确认（3rd）。但 DrcResultsItemCollect-001 是一条
**新发现的可升级 case**（r2384 静态判读漏判 NA，本轮 .75 格式实证推翻）——同 r2184/r2185/r2186
"静态判读 NA 被 .75 实证推翻"模式。next round r2388 fresh session 全预算实施本草案。

## 7. 不做（本轮）

- 本轮不实施 DrcResultsItemCollect 升级（40-min 预算不足以完整实施+自验，强做会产出 incomplete case 违铁律）。
- 本轮不动其他 NA case（证据已足够，不需逐条 .75 跑）。
- 本轮不碰 forge deferred（8 pending-review blocked / 10 deferred 含造题-paused + 脱敏-conflict）。
