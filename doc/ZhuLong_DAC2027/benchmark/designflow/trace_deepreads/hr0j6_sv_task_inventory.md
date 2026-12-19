# hr0j6 — LPDDR6 TB task/function inventory

- session: `1795591655094_hr0j6.messages.json` (hao21l @ hfeg0pkn002, mc=147, analog:705 verilog:528)
- 291 msgs / 1.6MB。D-pure analog_context（LPDDR6 mixed-signal DRAM TB 分析）。
- 4-shard 台账 FRESH 验证通过，claim 成功（D shard）。

## 真实任务流
hao21l 在分析 dejoa LP-DDR6 测试台，从 `top.sv` 往下逐层理清整个 TB 结构。多子任务：
1. 通读 `top.sv`（1845 行 module TOP）分层解析（M0-M35）
2. `lpddr6_specdef.sv` 8566 行规格定义解读（M37-M44）
3. coverage / SDF / TWORANKSIM / reset 仲裁 / async_checker 触发链（M50-M107）
4. **`lpddr6_test.sv`（13449 行 Driver）解读 + task/function 清单整理**（M117-M136，本案取材）
5. 10 个支撑文件详解（M143-M149）

## 取材段 M104-M136
- M104-M106：通读 `lpddr6_test.sv`，按行号分区（头/include、状态assign、基础命令、寄存器更新、核心命令 tasks、频率/PPR/训练...），给出 176 行主 task/function 汇总表。
- M107-M120：用户要求「整理所有 task 成 table（task/命令/功能），变成正式可复制表格，再变成 xls」。agent 生成 CSV + Excel（8 大类 sheet + 总览，73 task）。
- M123-M127：用户问「还有 function 吗」→ agent 补 20 个纯 function（random_*/valid_row/gen_eccdqmap/LoadRefRate 等），新增 Function sheet，合计 93 项。
- M130：`lpddr6_test.sv` include 的 16 个文件清单。
- 真实 deliverable：`/home/hao21l/agent_generated_scripts/lpddr6_test_tasks.{csv,xlsx}` + `structure_lpddr6_test.py`。

## Reframe（L1 纯 stdlib，本案）
`sv_task_inventory.py <input.sv> -o <report.json>`：解析 SV 文件，剥离注释/字符串后扫描 task/endtask、function/endfunction，提取每个成员的 name/kind/line/args/category/command/counts(7类语句)/purpose，输出结构化 JSON。
- 关键防误匹配：`$display("task Active done")` 与注释里的 "task"/"endtask" 不能算成员 → 必须先剥注释+字符串。
- A 可见=26 成员（19 task + 7 function，dut_A.sv）；隐藏 B=31 成员（22 task + 9 function，dut_B.sv），名字/参数/语句计数与 A 完全不相交。
- category 8 类（bus_control/register/power_refresh/powerup_reset/training_calib/pin_drive/test_mode/core_command 兜底）+ function；command 按 JEDEC 前缀推断（DES/NOP/MRW/MRR/ACT/PRE/REF/WR/RD/SRE/PDX/POR/RST 等）。

## check.py（16 独立断言，独立 oracle 重解析 B）
① zip 可解 ② sv_task_inventory.py 存在 ③ B 上退出 0 ④ report.json 合法 ⑤ total_members==31(反硬编码 A=26) ⑥ total_tasks==22 ⑦ total_functions==9 ⑧ 名字集合==oracle(B∩A=∅) ⑨ kind 匹配 ⑩ line 匹配 ⑪ args 匹配 ⑫ category 匹配 ⑬ command 匹配 ⑭ counts 七项匹配 oracle 独立重算 ⑮ members 按 line 升序 ⑯ 缺输入非零退出

## 自验
- gold solve.py: 31 成员（22 task + 9 func），全 16 PASS
- 3 negatives 全 FAIL: empty_shell(无 report) / print_expected(A 的 26 成员名∉B，count 26≠31) / hardcode_a(A 成员名∉B)
- negative_selftest: gold PASS + 3 neg FAIL → ALL OK
- build_jsonl D=728（含本 case），无新碰撞
- SKIP_RUN=1 eval/run_one.sh: harness 加载 OK，attachments=[dut_A.sv] 复制 OK，workdir leak 自检通过，infra_fail=0；verdict=FAIL 仅因 SKIP_RUN 未跑 cline 无 submit.zip

## 收尾
- ledger mark: 1795591655094_hr0j6.messages.json → case (SvTaskInventoryProduce-001)
- eda_flow session shardD_r2049_hr0j6: scp trace + deepread + declare_done + close
