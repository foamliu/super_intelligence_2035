# trace_deepread: 1796095547810_2lwfc — RGU+WDT spec→plan→RTL→assemble→compile-fix pipeline

- **session**: `1796095547810_2lwfc.messages.json` (106 msgs, 543 KB)
- **user/host**: `e0021050` @ `hfeg0pkn005`
- **mc**: 170 (digital; rtl:680 verilog:221 synopsys:24)
- **model**: deepseek-v4-flash (cxmt provider)
- **domain**: digital (RTL design-flow orchestration)
- **status**: deepread (r1) — DEBT, case synthesis deferred to next round

## 用户真实意图（trace-faithful）

两条 user turn（原话）：
1. `<user_input mode="act">请基于当前工作区目录下的多个不同模块spec理解，并行使用spec2plan得到不同模块的设计方案，然后并使用plan2rtl得到不同模块的rtl代码，最后使用rtl-assemble汇总得到最终top合并rtl代码</user_input>`
2. `<user_input mode="act">整个任务的运行时间多久，各个环节的用时情况都说明下</user_input>`

即：读多个模块 spec JSON → 并行 spec2plan → 并行 plan2rtl → rtl-assemble 汇总 → 编译仿真验证。

## 工作区与输入

`/home/e0021050/project/rgu/rtl_design_plan_rgu_1126/` 下 4 个 spec JSON：
- `rtl_design_plan.json` — 父级总览（寄存器/端口/FSM/复位层级）
- `rtl_design_plan_rgu_top.json` — RGU_TOP 模块视图（复位源检测/优先级仲裁/复位 FSM/9 路复位域/CDC/DFT）
- `rtl_design_plan_rgu_reg.json` — RGU_REG 模块视图（18 个 RGU+WDT 寄存器/地址解码/脉冲生成）
- `rtl_design_plan_wdt_top.json` — wdt_top 模块视图（计数器/FSM/中断与复位请求/18 端口）

## agent 工具链（用户环境特有 MCP）

`list_allowed_files` / `get_agent_policy_status` / `read_files` / `subagent_spec2plan` / `subagent_plan2rtl` / `subagent_rtl_assemble` / `run_approved_command` (profiles: shell-runner / python-runner) / `editor`。

注：`subagent_*` 是该用户 cline 环境的编排子代理工具，非通用 EDA 工具——SUT 沙箱里没有这些。case 合成时须把"编排"折叠成"直接产出"或"写生成脚本"。

## 执行流（关键转折）

1. **[1]** 探查工作区 → 列出 4 个 spec JSON。
2. **[4]** 读全部 4 个 spec → 梳理出 3 个模块（RGU_TOP / RGU_REG / wdt_top）。
3. **[6]** 并行 `subagent_spec2plan` ×3 → 产出 `rtl_design_rgu_reg.json` / `rtl_design.json`(top) / wdt 用 `rtl_design_plan_wdt_top.json` 充当 plan。
4. **[12]** 并行 `subagent_plan2rtl` ×3 → 产出 `rtl/rgu_top.v` `rtl/rgu_reg.v` `rtl/wdt_top.v`。
5. **[19]** `subagent_rtl_assemble` → 组装 + 修集成 bug + 补 SDC + testbench。agent 主动识别 3 类集成问题：①大小写（`RGU_REG` vs `rgu_reg`）②位宽（`[7:0]` vs `[6:0]`）③引用工艺库门控单元。
6. **[24–92]** 编译仿真验证迭代（`validate_rtl.py`，ncverilog→vcs）：
   - testbench `$display` 多行字符串括号解析错误 → 简化为单行
   - **rgu_top.v 前向网声明缺失**（`wdt_en_sys`/`rst_mask_out_w`/`cnt_sys` 等在声明前被 always/assign 引用，ncverilog 顺序敏感 → 22 个 undeclared-identifier）→ 加前向 `wire` 声明 + 改 `assign`
   - **rgu_reg.v 地址解码位宽 bug**：`word=paddr[7:2]` 仅 6 位，WDT 寄存器在 0x100–0x120（word 64–72）被截断为 0 → 全链路 `paddr` 改 `[8:0]`、`word` 改 `[7:0]`、解码常量改 7 位
   - 同步器引用 `window_en` 但实际网名 `window_en_wdt` → 改名
   - rgu_reg 例化端口名 `wdt_int_tmo_out` vs 实际 `wdt_int_tmo` → 改例化名
   - 三文件缺 `` `timescale `` → 补 `1ns/1ps`
   - 最终：vcs compile + elaborate 全过（5 modules / 118 registers / 19 always blocks）；`ncsim` 因 license 不可用，改 vcs 跑仿真。
7. **[104]** 用户问运行时间 → agent 汇报各环节用时。

## 最终交付件（/home/e0021050/project/rgu/rtl/）

| 文件 | 行数 | 内容 |
|---|--:|---|
| rgu_top.v | 537 | 顶层：复位源同步/仲裁/FSM/CDC/DFT，例化 rgu_reg+wdt_top |
| rgu_reg.v | 189 | APB 寄存器文件 + 地址解码（RGU 0x00–0x2C + WDT 0x100–0x120） |
| wdt_top.v | 192 | WDT 计数器/4 态 FSM/中断与复位请求 |
| rgu_top_tb.v | 298 | testbench：APB 写配置 WDT、施复位、查复位域释放 |
| rgu_top.sdc | 98 | 约束 |
| 合计 | 1314 | |

VCS 可用路径：`/apps/synopsys/SRB/vcs/R-2020.12/bin/vcs`（.75 上）。无 iverilog/verilator。

## case 合成评估（为何本轮只深读）

**优点**：典型 L3 数字设计流（spec→plan→RTL→assemble→compile-fix），用户意图清晰、交付件可验（VCS 编译 + 结构断言）、真实性满分。

**难点（致 DEBT）**：
1. **hidden B**：契约要求 B 与 A 在规模/取值/结构上不同。本 trace 输入是 4 个 spec JSON；需手工造第二套（如精简 RGU/WDT）才能合规——工作量大。
2. **参考解**：最终 RTL 1314 行，是 agent 50+ 轮迭代调试的产物；要做成"SUT 产出后结构比对"的 case，参考解即这 1314 行，check 须断言模块名/端口/例化/地址解码/FSM 状态/复位优先级/编译干净——可行但 check 本身不轻。
3. **SUT 工具差距**：原 agent 用 `subagent_spec2plan/plan2rtl/rtl_assemble` 编排；SUT 沙箱没有。须 reframe：①"直接产出集成 RTL bundle"（deliver-artifact，check 结构+编译，无 hidden-B 重跑）或 ②"写 `spec2rtl.py` 生成器脚本"（deliver-script，check 在 hidden B 上跑，最合规但参考解=生成器脚本，须手写）。
4. **预算**：单轮 40 min 不足以同时完成 B-spec/生成器脚本/参考解/negatives/selftest。

**下轮 ETA**：选 reframe ②（`spec2rtl.py` 生成器，对标 McuAsmGen-001 的 deliver-script 模式），手写 1 个精简 B-spec（如 4 寄存器+2 态 FSM 的 timer 模块）+ 参考 `spec2rtl.py` + VCS 编译 check + 8+ 断言 + 2 negatives。预计 1–2 轮交付。

## trace_source（供 metadata）

```
user: e0021050
host: hfeg0pkn005
session_file: 1796095547810_2lwfc.messages.json
match_count: 170
real_task_summary: 读 RGU/WDT 4 个模块 spec JSON，并行 spec2plan→plan2rtl 生成 3 个 Verilog 模块，rtl-assemble 组装并修复集成 bug（大小写/位宽/前向声明/地址解码/端口名），vcs 编译验证通过，产出 rgu_top.v+rgu_reg.v+wdt_top.v+tb+sdc（1314 行）。
```
