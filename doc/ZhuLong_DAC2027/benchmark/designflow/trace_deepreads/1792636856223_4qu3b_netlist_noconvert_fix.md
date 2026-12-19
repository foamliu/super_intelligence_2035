# deepread: 1792636856223_4qu3b (wellesc / hfeg0pkn004 / 10.129.2.13)

- trace: `1789103655564_...` no — `1792636856223_4qu3b.messages.json`, 213 msgs, 936 KB
- mc=331, domain=schematic_netlist (netlist:1474 / verilog:651 / lvs:235 / drc:94 / schematic:15)
- D-pure, FREE across 4 shards (normalized claimed=4981; claimed in D ledger r1903)
- repo under inspect: `/home/wellesc/verilog_lib_trans` (netlist_change_v0.3 = LLM 网表转换管线) → 整理到 `/home/wellesc/verilog_lib_trans_v1`

## 项目本质
把 schematic 网表里 **在物理库 simlib 中不存在的 cell** 自动转成 `simlib_base.sv` 已有的物理单元
(`inv_base / inven_base / invhiz_base / fbs_base …`)，调 AI agent(glm-5.0) 一次性推理全部映射，
按 module 输出「第 N 行 原始实例 → 转换后实例」报告。`--offline` 走 `offline_mapping.py` 离线映射表，**不调 LLM，确定性**。

## 用户意图（10 个 user turn）
1. [0] 分析仓库完成了什么、怎么实现（analysis-only）
2. [24] 跑 `python run.py --netlist netlist_change/final_merged_netlist_stdcell.v --workers 5 --block-list`，~100 个时 API 报错
3. [59] max_tokens 别开满 120000（glm-5.0 思考型，先写满 reasoning_content），降到 2w~4w，并行度 5
4. [87] 报错了吗 / [94] 盯着每分钟看跑多少秒 / [135] 结果在哪 / [140] 这轮改动+跑了什么命令 / [144] 哪个是原始网表
5. **[149] 修复**：`block_name_stdcell.log` 是「待转换 list」，待转换 list 里的 cell 如果**无需转换**，**原样复制**进输出（当前会被整段丢弃）
6. **[167] 整理**：`/home/wellesc/verilog_lib_trans_v1` 文件太乱，把完成 verilog lib 转换任务的文件放到新目录，写项目 README

## 关键产物（assistant）
### [149] 修复 no-convert cell 原样复制
- bug 位置：`netlist_change_v0.3/run.py`，`groups = group_by_module(missing)` 之后。
  `block_list` 过滤只作用于 `missing` 实例 → "在 list 里但无 missing cell" 的 module 整段从结果消失。
- fix：新增 `no_convert_groups`（block_names 里不在 groups 的 module），离线+线上两条路径都把其**完整原文**写进报告。
  - editor @ run.py: `groups = group_by_module(missing)` 后插入 no_convert_groups 收集逻辑
  - 离线报告段：`for g in no_convert_groups: f.write(f"\n##### module {blk} ...")` 写原文
  - 线上报告段：进程池结束后、报告关闭前同样写入
- 验证：`verify.py` 编译 run.py OK；block_name_stdcell.log 368 个 module，12 个 cap_inv* 无 missing cell。
  `python run.py --netlist ../netlist_change/final_merged_netlist_stdcell.v --offline --block-list ../netlist_change/block_name_stdcell.log` → exitCode 0，报告含 12 个 no-convert module 原文。

### [167] 整理 + README
- `organize.py` 把关键文件复制到 v1/{converter,inputs,results,docs}：converter/(run.py,config.yaml,simlib_base.sv,simlib_drcoa_digital.sv,src/*.py)、inputs/、results/result_map_20261022_110019.txt、docs/
- `README.md`（5603 字）：用途/目录结构/原理/用法/配置/本次修复
- `cleanup.py`/`finalize.py`/`rm_last*.py` 删临时调试脚本，编译校验 converter OK

## case 设计方案（下轮交付 ETA：r1904）
**选 [149] 做 L1 离线确定性 case**（不依赖 LLM，可自包含、可判分）。

### 自包含裁剪思路
把 `netlist_change_v0.3/run.py` 的**离线路径**裁成一个自包含 `convert.py`（去掉 LLM agent / parallel_worker / agent_client / prompt_monitor，保留 netlist_parser+simlib_lookup+offline_mapping+report_writer 的核心逻辑）：
1. 解析 netlist → modules (name + 原文 + instances)
2. 加载 simlib（已知 cell 集合）+ block_list
3. `missing = instances 不在 simlib`，按 module 分组 = `groups`
4. `--offline`：用 offline_mapping 表把 missing cell 映射成 simlib_base cell
5. 写报告：converted modules + (buggy: 丢掉无 missing 的 module) / (fixed: 原样复制)

### case 形态
- prompt：真实场景（wellesc/verilog_lib_trans），给 buggy convert.py + netlist A + block_list A + simlib + offline_mapping，要求修 bug 使 block_list 里无 missing cell 的 module 原样复制进离线报告，交付 patched convert.py + 在 hidden B 上 `--offline --block-list` 跑出的 report。
- A (visible)：trim 后的 netlist（含若干有 missing + 若干无 missing 的 module）、block_list A、simlib、mapping
- B (hidden)：不同 netlist + block_list，无 missing 的 module 取值/结构与 A 不同
- check.py（≥8 断言）：① zip 含 convert.py + report ② report 含 B 中有 missing 的 module 的转换段 ③ report 含 B 中无 missing 的 module **原文逐字** ④ 无 missing module 的原文与 B netlist 中该 module 文本完全一致 ⑤ report 里无 missing module 数量 == B 中 block_list∩无missing 的数量 ⑥ convert.py 可独立 `python convert.py --offline ...` 跑通 B 不崩 ⑦ 防硬编码：report 内容须由 convert.py 实际跑出（用随机 seed / 结构性校验，禁止把 A 答案写死）⑧ buggy 行为回归：用 SUT 的 convert.py 跑一个「全无 missing」的 block_list 必须输出全部 module 原文（不能空报告）
- 3 fake：naive_cat（把 B 期望串 cat 出来）/ stub_empty（空 convert.py）/ hardcode_a（把 A 的报告硬编码）→ 全 FAIL
- reference：基于 r1903 抓到的真实 fix（no_convert_groups）实现

### 下轮执行清单
1. 从 10.129.2.13 拉 `netlist_change_v0.3/run.py`（已 patch 版，反推 buggy）+ `src/{netlist_parser,simlib_lookup,offline_mapping,report_writer}.py` + `simlib_base.sv` + `netlist_change/final_merged_netlist_stdcell.v` 头部样本 + `block_name_stdcell.log`
2. 裁成自包含 convert.py（buggy）+ 真实 simlib/mapping（trim 到 ~10 module）
3. 造 A/B + check.py + reference + negatives + selftest
4. ledger `mark --status case --case-id EDA-Eval-DesignFlow-NoConvertCellPreserve-001`

## 本轮处置
- trace 已 `claim`（D ledger）。**本轮 park**（case 合成需多文件裁剪，超本轮流预算；保证 §4.9/hidden B/8 断言/3 fake 质量闸门不缩水）。
- 下轮 r1904 直接按上面方案交付，ETA 1 轮。
