# trace_deepreads/q6c1s_sdf_missing_diag.md — SDF 缺失根因诊断

- session: 1795524485471_q6c1s.messages.json
- user: sijialv @ hfeg0pkn004
- mc: 180 (schematic_netlist)
- cwd: /ai_sandbox/drvqa/V0/agentdir/sijialv
- model: deepseek-v4-flash
- nmsgs: 82, size 688KB
- started: 2026-11-24T12:48:05Z

## 用户原始意图

对比两次 `./bin/vsim_aether -m -n --sdf --merge` run：
- A=wangyoukang `V0_WOWTOP_1C2A_2026Nov23.172830`（生成了 `pt_dir/WOWTOP_1C2A.sdf.gz`）
- B=lhtian `V0_WOWTOP_1C2A_2026Nov23.164511`（同命令，未生成 SDF）

分析前者能生成 SDF、后者不能的原因。

## agent 工具链 / 关键产物

1. readableRoots 探测 → 根目录可读，两 target 目录可访问（`/proj` 解析为 `/rundata`）。
2. 列两目录顶层 + `pt_dir` 文件清单（size/lines）。
3. 对比 `emy.log` / `pt.log` / `pt_dir/emy.log` / libsdb symlink。
4. 写 `compare_sdf.sh`（policy 要求新 .sh 落 /home/sijialv）+ `tail_emy.sh` 抓日志尾。
5. 定位 smoking gun：lhtian 顶层 `emy.log` 仅 1216B，含 `NETLIST ERROR` + `Unbound pin`。

## 根因（GT 证据链）

| 检查项 | wangyoukang（成功） | lhtian（失败） |
|---|---|---|
| 顶层 `emy.log` | 7745 行，`Finished: emy2verilog`，0 errors | 1216B，`NETLIST ERROR` |
| 顶层 `netlist` | 35MB present | **缺失** |
| `pt_dir/pt.log` | 20915 行，pt_shell 跑完 | **0 字节** |
| `pt_dir/pt_shell_command.log` | 47MB present | 缺失 |
| `pt_dir/WOWTOP_1C2A.sdf.gz` | 114MB present | **缺失** |
| `pt_dir/transition_v.log`/`capacitance_v.log`/`sdfgen.log` | present | 全缺失 |
| `pt_dir/netlist_pt`（PT 输入子导出） | present, clean | present, clean（**子导出反而成功**） |

lhtian 顶层 `emy.log` 原文：
```
ERROR:The following designs have not been saved and checked.
Unbound pin "fnCompWrbypassrc" in "drvqa_cmos_core/CCRTop24_Com/symbol", when exporting inst "I_CCRTop24_Com_4Sec_1" in "drvqa_cmos_core/m512Meg/schematic".
Unbound pin "fnCompWrbypass" in "drvqa_cmos_core/CCRTop24_Com/symbol", when exporting inst "I_CCRTop24_Com_4Sec_1" in "drvqa_cmos_core/m512Meg/schematic".
NETLIST ERROR: Netlist isn't produced due to errors reported before. Please fix the errors and netlist again.
```

根因：lhtian source 设计 `drvqa_cmos_core/CCRTop24_Com/symbol` 存在未绑定 pin `fnCompWrbypass`/`fnCompWrbypassrc`，在 `m512Meg/schematic` 的实例 `I_CCRTop24_Com_4Sec_1` 触发未绑定检查 → Aether 顶层导出中止 → 顶层 `netlist`/`netlist.mapping` 缺失 → `vsim_aether -m -n --sdf --merge` 流水线在此中断 → PrimeTime SDF 阶段未执行（pt.log 空）→ 无 sdf.gz。命令与 `sdf.tcl` 两边一致，非根因。

## reframe

spec-JSON 驱动纯 Python `diagnose_sdf_missing.py`（spec.json→report.json），LIVE-NA judge[L0,L1]，剥离 vsim_aether/Aether/PrimeTime 工具依赖，纯目录快照+日志文本解析判分。同族 r1697-r1712（spec-JSON 驱动 analyzer 族）不同对象（SDF 缺失根因诊断 vs warning 分类/cone 剪枝/include 改写/输入校验）。

核心 R1 文件存在性判定 sdf_present/failed_run R2 top_emy NETLIST ERROR+Unbound pin 解析 R3 root_cause_category 证据判定 R4 unbound_pins/symbol/instance/scope 提取 R5 top_netlist_present/pt_log_empty/pt_executed 逐 run R6 pt_dir_netlist_pt_present_both（区分上游坏 vs PT 输入坏）R7 is_command_or_script_root_cause（命令/sdf.tcl 相同⇒false）R8 determinism_md5(13 结构化字段 canonical)。

A visible spec_A.json（allenw vs sijialv 真实 run，a=success b=fail）/ hidden-B spec_B.json（DDR6 token-不相交，**a=fail b=success 互换**，unbound pin auxClkGateP/auxClkGateN in ddr6_phy/ClkGateTop/symbol，实例 I_ClkGateTop_Sec0_2 in ddr6_phy/TopDq/schematic）。

20 conds a-t（独立 gold split/index 解析，不同参考 regex）；5 neg(empty→e/report_only→g/core_deleted→j/hardcode_a→c/wrong_fields→h)全 FAIL 5-distinct，§4.9 trio{e,g,j} 3-distinct；check() 返回 {'pass':bool,'detail':str,'conds':[...]} 严格契约；REF PASS 20/20 + negative_selftest 5-FAIL 5-distinct；test sha 7a40eef1 3-way sync；SKIP_RUN=1 eval/run_one.sh 框架接受(D jsonl 656→657 judge_layers=[L0,L1] workdir clean no-leak infra_fail=0 hook_blocks=0 FAIL only from no submit.zip)。

ledger q6c1s→case（covered 710→712 含 c4c4w 清理）; ywyc1 仍 claimed 待下一轮。
