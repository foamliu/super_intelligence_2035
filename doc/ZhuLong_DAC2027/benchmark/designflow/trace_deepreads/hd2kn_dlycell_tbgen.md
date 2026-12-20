# Deepread — 1795856590712_hd2kn (chloezh@hfeg0pkn002, mc=171)

## trace 概况
- session: `1795856590712_hd2kn.messages.json` (1.47MB / 315 msgs / 166 user + 149 assistant)
- domain: schematic_netlist (cmos:711;netlist:707;lvs:589;schematic:280;pex:126;synopsys:85)
- 真实工作: cas_ydec delay-cell 仿真自动化，多个子任务串行

## 用户原话任务序列（human user messages）
1. (msg0) 改 measure.sp / measure_TrimDly.sp 对齐 netlist (`input.sp`/`input_TrimDly.sp`)；规则：`trimbuf_AbusEnPlsDly`=fall，`trimbuf_RdSaPlsRFDly` code<3:0> 低位00高位00-11→fall、高位00低位00-11→rise；改好直接提交仿真
2. (msg53) gate delay 的 measure.sp 还没按实际电路改好
3. (msg142/143) 写 .py 处理仿真结果：按 cell 建子文件夹、trim 画 delay-vs-code 折线图、gate 输出 excel 可复制表格、标注 cell 名 + rise/fall
4. (msg170) 参考 codemap.csv 格式生成整齐表格
5. (msg204-208) 表格里 gate0-gateN 改成对应 gatecell 名字（与 schematic 一致）
6. (msg238/255) 写脚本把 result_delay 下所有 csv 机械串联到一个文件
7. (msg272) **核心大任务**: 参考"最终处理过程"在 temp/ 写两个 .py（注释全英文）——(a) 处理仿真数据做表画图 (b) 机械串联所有表格；要求自动识别 delaycell、改电路后可直接用；**顺便写一个根据 netlist 自动生成 delay cells 仿真 testbench.sp/measure/stimulus/run 的脚本**，手动填充项(corner/pdk/spf/idbias)做英文标注 + readme

## assistant 实际产出 (msg273-314)
- 读了 netlist_org / measure.sp / measure_TrimDly.sp / stimulus.sp / run / input.sp
- 在 temp/ 下产出 4 文件: `generate_tb.py`(~9.7KB) / `gen_codemap_tables.py`(~10.3KB) / `concat_csv.py`(~1.2KB) / `README.txt`
- `generate_tb.py` 解析 netlist 的 `Delaycell_Gate`(25 gate cell, `XI# In# ... Out<#> ... dlyg<name>`) 与 `cas_delaycell_trim`(7 trim cell, `XI# ... Code<0..3> ... trim<name>`)，自动生成 input.sp/measure.sp/measure_TrimDly.sp/stimulus.sp/run/dly.list
- `gen_codemap_tables.py` 含 MEAS_DB：`trimbuf_RdSaPlsRF_dly` → fall(codes{0,4,8,12})+rise(codes{0,1,2,3})；其余默认 rise；`trimbuf_AbusEnPlsDly` 在用户原话里是 fall
- 关键解析逻辑: `find_subckt_lines(text, name)` 找 `.SUBCKT <name>...ENDS` body；`parse_gate_cell_names` regex `XI\d+\s+In(\d+)\s+.*?Out<\d+>\s+.*?\s+(dlyg\S+)`；`parse_trim_cells` regex `XI\d+\s+(.*?)\s+(trimbuf_\S+|trimnand\S+)$`，code_width = 数 `Code<\d+>` 个数

## reframe 选型
- 选 msg272 的"netlist → delay cell 发现 + delay rule 推导"子任务（最核心、最确定性、纯 stdlib 可离线）
- 收窄到只输出**结构化 manifest JSON**（不生成 sp 文件，避免大量模板文本断言）
- 工具: `gen_dlycell_manifest.py <netlist> <spec.json>` → stdout 一个 JSON manifest
- spec 驱动: subckt 名 + gate/trim 实例正则 + Code<#> 正则 + delay_rules(有序子串匹配 first-match-wins) 都从 spec 读
- codes 缺省 → 按 code_width 全量展开 `0..2^cw-1`（cw=0 → `[0]`）；显式 codes 原样
- gate cell 按 Out<#> 索引排序补齐，n_gate=max+1

## fixture 设计
- A (可见): netlist_A.sp = 25 gate(dlyg_buf_a..y) + 7 trim(RdSaPlsRF拆分 + AbusEnPlsFall + 5 默认rise)，全 4 位 Code<3:0>；spec_A 用 pattern "RF"/"Fall"
- B (隐藏): netlist_B.sp = 16 gate(dlyg_inv_p0..p15) + 5 trim(WrRdSPLIT拆分 + ClkEnDOWN + Dq2Dq + trimnand2_Rd2Wr + StaticBias cw=0)；spec_B 用**不同** pattern "SPLIT"/"DOWN" → A-hardcoder 写死 RF/Fall 在 B 上退化
- B 含 cw=0 static cell → 测 codes 缺省展开 `[0]` 边缘（写死 range(16) 会失败）
- 19 独立断言(a-s)，gold 用 token-based str.split 独立重算(不同于 regex 参考)

## 验证
- 参考 solution 在 A/B 都输出正确 manifest
- negative_selftest: 参考 PASS，3 neg(print_only/hardcode_a/core_deleted) 全 FAIL
- 嵌入 test 字段(11283 chars)与 reference/check.py 一致: 参考 PASS + 3 neg FAIL
- SKIP_RUN=1 green: infra_fail=0, attachments(task_brief.md/spec_A.json/netlist_A.sp) 复制 OK, hidden/ 未泄漏, leak 自检通过
- build_jsonl D 737→738 无新碰撞
- ledger mark hd2kn → case，covered 786→787
