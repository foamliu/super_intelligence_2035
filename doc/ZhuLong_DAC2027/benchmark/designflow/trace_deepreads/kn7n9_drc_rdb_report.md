# Deepread Note — kn7n9 (Calibre DRC RDB 解析报告生成)

- **session**: `1796262193002_kn7n9.messages.json`
- **user/host**: e0047722 / hfeg0plg107
- **match_count**: 169
- **domain**: physical_verify
- **case_id**: `EDA-Eval-DesignFlow-DrcRdbReportGen-001`
- **status**: case (2026-12-04)

## 真实任务还原

用户 e0047722 在 Aether 平台用 **drc-automation skill** 对版图单元 `stdcells_ac/bufCSx3_test_Roy/layout` 跑了一轮 Calibre nmDRC。运行目录 `/home/e0047722/drc_run_calibre_20261203_094610/` 下产出：

- `drc.results`（RDB ASCII，848KB）— 每条违例规则名 + 描述 + 违例多边形顶点坐标（DBU 整数）；
- `drc.summary`（183KB）— 运行元信息 + RULECHECK RESULTS STATISTICS + BY CELL 汇总。

本轮 DRC：**60 条违例 / 54 个规则 / 24 个非零规则**，未收敛（converged=False）。agent 还用 Argus 工具交叉校验，结果与 Calibre 一致。

agent 在 trace 里实现了 `parse_calibre_results_rdb` + `write_rve_report` 两个函数，把上述两份原始产物解析成结构化报告（逐规则计数、多边形坐标、RVE 风格编号文本）。

## 抽离的离线可判分子任务

把「Calibre DRC `.results`(RDB ASCII) + `.summary` → 结构化报告」抽成独立 Python 模块 `drc_rdb_parser.py`，暴露：

```python
def parse_drc_results(results_path: str, summary_path: str) -> dict
```

返回 dict 含 cell / precision / calibre_version / layout_primary / total_violations / n_nonzero_rules / n_total_rules / per_rule_counts / summary_counts / cross_check_ok / cell_total / converged / rules(含 polygons) / report_text。

判分要点：解析 .results 首行 header、逐规则块（规则名→count 行→描述体→多边形 p/CN/coords）、.summary 元信息 + RULECHECK 统计段 + BY CELL 段；交叉校验两源计数一致；DRC clean 判定 total_violations==0。

## fixture 设计

- **A（可见）**：真实 Calibre DRC 输出精简版（`drc_a.results` 20KB + `drc_a.summary` 9KB），保留全部 24 个非零规则 + 30 个零规则 + NOT EXECUTED + BY CELL + SUMMARY，cell=bufCSx3_test_Roy，precision=10000，total=60。
- **B（hidden，反硬编主）**：合成 `InvChain2_test`，precision=2000，15 violations / 5 nonzero / 10 total rules，NOT converged。5 非零规则：M2_S_001_00=3 / VIA_F_002_00=5 / NW_W_003_00=2 / POLY_S_004_00=4 / CTM_F_005_00=1。M2_S_001_00 有 3 个多边形，首个 4 顶点首坐标 [100,200]。
- **B2（hidden，clean 路径）**：合成 `NorX1_clean`，precision=5000，0 violations / 0 nonzero / 5 total rules，converged=True。

A≠B≠B2（cell/规则/计数/精度全不同），硬编码 A 必被抓；B2 验证 converged=True 路径。

## 判分（check.py，k=13）

a zip 卫生（≤64KB/py_compile/无穿越）/ b B cell=InvChain2_test（反硬编≠A）/ c B precision=2000（反硬编≠10000）/ d B calibre_version 含 v2022.3 + layout_primary / e B totals 15/5/10 / f B 五条非零规则计数精确 / g B cross_check_ok=True / h B cell_total=15 + converged=False / i B M2_S_001_00 多边形 3 个 + 首个 4 顶点 + 首坐标[100,200] / j B report_text 5 行含 Polygon / k B2 converged=True + 0/0 / l B2 cell=NorX1_clean + precision=5000（反硬编≠A≠B）/ m B 连跑 3 次确定性。

## 自验

- reference 对 A：cell=bufCSx3_test_Roy/precision=10000/total=60/n_nonzero=24/n_total=54/cross_check_ok=True/cell_total=60/converged=False，report_text 24 行 ✓
- reference 对 B/B2：check.py PASS（True）✓
- negative_selftest RC0：reference PASS + 3 negatives 全 FAIL distinct（empty_shell→b/None，print_expected→b/bufCSx3 硬编 A，core_deleted→i/polygon 0≠3）✓
- §4.8 leak 自检：prompt 无 B 字面量（InvChain2_test/NorX1_clean/2000/5000/drc_b），attachments 无 hidden/reference 泄漏 ✓
- build_jsonl C：788→789，case 入 C.jsonl ✓

## trace_source

user=e0047722, host=hfeg0plg107, session_file=1796262193002_kn7n9.messages.json, match_count=169。
real_task_summary：用户 e0047722 在 Aether 平台用 drc-automation skill 跑 Calibre DRC 检测 stdcells_ac/bufCSx3_test_Roy/layout，60 条违例 24 个 check，解析 .results RDB + .summary 生成 RVE 报告并判定收敛。
