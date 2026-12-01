# trace deepread — 2ek13 (max7c@hfeg0pkn004, LPDDR6 decqa Nov09 report_1126)

- session_file: `1795677038173_2ek13.messages.json` (229KB, 30 msgs, 2026-11-26 15:10~15:25)
- user: max7c (productive verification engineer; also did gfd5i/SimReportDiff-001 r1837)
- host: hfeg0pkn004 (10.129.2.13)
- match_count: 17 (verilog:60; analog:22; cmos:21)
- model: deepseek-v4-flash, cwd /home/max7c/Desktop

## 用户意图（原话）

msg0: 「把 `/rundata/decqa/V0/simdir/verilog/max7c/verilog.lpddr6.decqa.Nov09/report_1126/final_report.csv` 中被 `.../final_report.csv.waive` 去掉后的部分里的 waveform path 列的内容给我」

msg23 (follow-up): 「很好，async risk 和 timing and async risk 的 waveform path 或在一起」

→ 即：(1) 用 waive 文件从 final_report.csv 中滤掉豁免行，(2) 提取剩余行的 `waveform path` 列，(3) 按 type 聚合分布，(4) 把 async risk + timing and async risk 两类合并后给出 waveform path 的合并去重计数。

## assistant 工具链

1. `get_agent_policy_status` + `list_allowed_files` 探查 report_1126 目录 → 看到 final_report.csv, final_report.csv.waive, .bak 等
2. `read_files` 读两文件头部 → CSV header `num,hierpath,inst,instName,type,not_covered_pin,timing violation,waveform path,rising edge gap,falling edge gap,high pulse,low pulse`；waive 文件无 header、`#` 注释、逗号分隔、字段顺序为 (hierpath, inst, instName, ...)
3. `list_allowed_files /home/max7c` → 发现既有脚本 `cmp_waive.py` / `cmp_waive2.py` / `check_wave_report.py`
4. `read_files` 读既有脚本 → 复用其匹配键约定: waive key=(p[0], p[2])=(hierpath, instName)；CSV key=(r[1], r[3])=(hierpath, instName)
5. `editor` 创建 `/home/max7c/waveform_nonwaived.py`：csv.DictReader 解析 CSV，逐行 split(',') 解析 waive，按 (hierpath, instName) 集合差，输出非豁免行的 `waveform path` 列（index 7）
6. `run_approved_command` 跑 → 3187 CSV 数据行 − 582 waive = 2605 非豁免；按 type 分布: async risk 2330 / partial cover 266 / timing and async risk 9
7. follow-up: 创建 `combine_waveform_path.py` 合并 async risk + timing and async risk (共 2339 行) 的 waveform path 计数 → Active_0/Active_1=1767, ca_parity_0/ca_parity_1=153, ...

## 关键技术点（造题点）

- **跨文件 schema 不一致**：CSV 有 `num` 列（12 列），waive 无 header 无 num（字段顺序 hierpath,inst,instName,...）→ 不能用同一组索引；正确做法是 CSV 用列名（`waveform path`、`hierpath`、`instName`），waive 用索引 (0, 2)
- **匹配键 = (hierpath, instName)**：必须双字段（hierpath 有重复，instName 也有重复，组合才唯一）
- **waive 文件有 `#` 注释行**：解析时须跳过
- **waveform path 列为第 8 列（index 7）**：partial cover 类该列为空字符串
- **type 聚合 + 跨类合并**：async risk 与 timing and async risk 的 waveform path 要 union 计数（含 timing 类带 `|` 分隔的复合路径如 `Active_0 | Active_0/Active_1`）

## 数据规模（真实）

- final_report.csv: 3188 行（1 header + 3187 数据）
- final_report.csv.waive: 583 行（1 注释 + 582 数据）
- 非豁免 2605 = 3187 − 582
- type 分布: async risk 2330 / partial cover 266 / timing and async risk 9
- 合并 async+timing 2339 行的 waveform path 分布: Active_0/Active_1=1767, ca_parity_0/ca_parity_1=153, FsPgm_FuseRow_B0_0/FsPgm_FuseRow_B0_1=138, SreSrxRefabActWr24Rd24Pre_0/SreSrxRefabActWr24Rd24Pre_1=109, cas_0/cas_1=40, ca_parity_check_blocking_0/ca_parity_check_blocking_1=36, alert_0/alert_1=24, sppr_0/sppr_1=21, FsPgm_FuseCol_B0_0/FsPgm_FuseCol_B0_1=12, CA_ROC_0/CA_ROC_1=8, dbi_0/dbi_1=6, ism_0/ism_1=4, tm_multirow_0/tm_multirow_1=4, Active_0 | Active_0/Active_1=4, mpc_0/mpc_1=3, refresh_0/refresh_1=2, ism_0 | Active_0/Active_1=2, ...

## 造题方案（B 档 synthesized）

- **task**: 写 `wavepath_nonwaive.py`，接口 `python3 wavepath_nonwaive.py <final_report.csv> <final_report.csv.waive> <out.json>`，输出结构化 JSON
- **JSON 字段**: summary{total_csv_rows, waived_count, non_waived_count, orphan_waive_count}, non_waived_by_type{type→count}, waveform_path_distribution{type→{path→count} 排序}, combined_async_risk{path→count 排序}, non_waived_sample[前N条 {hierpath,instName,type,waveform_path}], orphan_waive[未匹配的 waive key 列表]
- **A=assets**: final_report_A.csv (60 行, 5 type) + final_report_A.csv.waive (15 行含 2 注释 + 1 orphan)
- **B=hidden**: final_report_B.csv (75 行, 不同 type 分布, 不同 waveform path 取值) + final_report_B.csv.waive (22 行, 不同 orphan 集)
- **A≠B**: 全维度不同（行数/type 分布/waveform path 值/orphan 集合）
- **13 断言**: ①zip+compile+>200B ②B exit0+JSON+顶层键集 ③B summary 4 计数精确 ④B non_waived_by_type 精确 ⑤B waveform_path_distribution 每 type Counter 精确 ⑥B combined_async_risk 精确(含 timing 类复合路径) ⑦B non_waived_sample 前 N 条精确 ⑧B orphan_waive 精确 ⑨交叉 A 守卫(A≠B 反 hardcode_b) ⑩确定性 2 runs 字节一致 ⑪waive 解析鲁棒(`#` 注释 + 无 header + 索引(0,2) 而非(1,3)) ⑫退化守卫(空 waive → non_waived=total; 空 CSV → 0) ⑬列偏移守卫(CSV 用列名 `waveform path` 而非 index 7 硬编码, 反 index-hardcode)

## dedup 声明

- trace 2ek13 ≠ gfd5i (不同 session, 不同产品 LPDDR6/decqa vs LPDDR5/ddjoc, 不同时间 report_1126 vs report_1123+report_0413_1)
- subtask 不同: 2ek13 = waive-filter + waveform-path 列抽取 + type 聚合 + async/timing 合并; gfd5i/SimReportDiff-001 = 两份 final_report.csv 结构化 diff
- sibling_cases: ["SimReportDiff-001"]
- subtask_id: "wavepath-nonwaive-extract"
