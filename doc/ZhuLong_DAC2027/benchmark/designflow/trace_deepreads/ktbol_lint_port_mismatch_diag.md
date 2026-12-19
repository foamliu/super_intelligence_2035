# deepread — ktbol — lorikx @ hfeg0pkn004 — verification (lint)

session: `/home/lorikx/.cline/data/sessions/1795757110299_ktbol/1795757110299_ktbol.messages.json`
mc=96 (verilog:659 / rtl:656 / synopsys:12 主导). 75 msgs (41 user / 34 assistant).
trace fetched via `scp` from hfeg0pkn004 → .75 workdir (531KB), parsed via pyAether.

## 用户意图（原话 m0）

> 请检查 `/proj/lacaa/TV1_TestChips/CXTV1_FS001A/frontend/work_261119/` lint 检查是否能跑通，是否有需要更新的内容
> FS 的 LINT 没问题之后开始检查 `/proj/lacaa/TV1_TestChips/CXTV1_DBC001A/frontend/work_261127`，和 FS 是类似的，基本上是可以移植过来的

跑 FS / DBC 两个 testchip 的前端 lint 流程（`vc_static_shell`，SpyGlass 类；`make lint → bsub → vc_static_shell → 报告`）。FS 能否跑通 + 有何需更新；再把 setup 移植到 DBC。

## assistant 工具链

get_agent_policy_status×1 / list_allowed_files×2 / read_files×4 / editor×17 / run_approved_command×13.
重度文件编辑 + 真命令（bsub 派发 vc_static 到 hfeg0pjn200 / hfeg0p8n001）。

## 诊断弧（关键发现，trace-faithful）

1. **FS lint 失败根因**：`AMSGrp.v:953-954` `u_process_sensor` 连接 `.VDDD/.VSS`，但 20261030 HFS 新库 `CHPSEN35HFS_TC` 只有 `VDDA/VSSA` 端口（HDBC→HFS 切换改了电源端口名，RTL 没同步）→ `UPIMI-E`（unconnected port mismatch）→ `elaborate` 失败 → `DB_COPT056: No design(s) found` → lint 空跑。
2. **两修复验证（均 make lint exit0）**：(a) RTL patch `.VDDD→.VDDA` / `.VSS→.VSSA`；(b) lint 侧规避——从 `design_rtl.list` 删 `CHPSEN35HFS_TC.v`（保留 set_blackbox，靠黑盒端口推断）。
3. **DBC 移植问题清单**：`DESIGN_TOP=CXTV1_FS001A`（应 DBC）；Makefile 用 `LINT_BLACKBOX_MODULE` 但中央 `sc_target.mk` 的 `write_lint_tcl` 只认 `BLACKBOX_MODULE` → blackbox 列表没写进 lint.tcl；`elaborate CXTV1_FS001A`（应 DBC top）；`design_rtl.list` 还指向 FS 路径；`libs/latest/AMS_IP/verilog`（小写）路径失效，实际是大写 `VERILOG`（39 个 HDBC 模型）；`AMS_vfile.list`/`blackbox_list` 40/69 文件缺失。
4. **DBC 额外不匹配**：RTL 实例化 `ANAHDBC_BUF`（20 处）但库模块名是 `ANADBC_BUF`（模块名不匹配，仿真也会踩到）→ 显式黑盒；`decoder` 实例化但无定义 → 把 `common/decode.v` 加进 list。
5. **FS 顺带发现**：`t_sensor_grp.v` 还在实例化旧 HDBC 名 `CHTSEN35HDBC_TC1-10`（HDBC→HFS 切换时 `AMSGrp.v` 更新了但 `t_sensor_grp.v` 没更新）→ 10 条 `ErrorAnalyzeBBox`。
6. **DBC run2 精修 exit0**：`ErrorAnalyzeBBox` 2→0，0 Fatal / 64 Error / 647 Warning（剩余 error 是 lint 本来要抓的 RTL 编码问题 W323/STARC05，归设计团队 triage）。
7. **同步 /proj 真实目录**：备份旧文件 → 拷入验证过的配置 → 重新生成 lint.tcl → 在 /proj 原目录跑完整 `make lint` exit0（43.95s，hfeg0p8n001）。

## 合成取角

取**可复用诊断**这一最自洽、可自包含的子任务：给定 RTL（具名端口连接 `.PORT(net)`）+ 库端口清单 manifest，检测 (a) 端口连接不匹配（UPIMI-E 类）+ (b) 模块名不匹配，输出 Levenshtein 最近修复建议。

- **L1 by construction**：`/proj/lacaa` RTL/库在 hfeg0pkn004 内网，不在 .75 沙盒；`vc_static_shell` 与「静态解析诊断」任务无关。本任务不需要也不允许调 EDA 工具（与 r1727 UvmScuWrapperTopo 同款 L2→L1 工具约束降级，非难度降级）。
- A（可见）= FS `AMSGrp` 节选：`u_process_sensor` `.VDDD/.VSS` vs `CHPSEN35HFS_TC{VDDA,VSSA,...}`（2 port_mismatch）+ 2× `ANAHDBC_BUF` vs `ANADBC_BUF`（2 module_mismatch）+ 1 clean `FSYNC_FF`。
- B（隐藏）= `TsensorGrp`：4 port_mismatch（`u_ts1`/`u_ts2` `.VDDIO/.VSIO` vs `CHTSEN35HFS_TC1/2{VDDA,VSSA,CLK}`）+ 2 module_mismatch（`u_rst RSTHDBC_SYNC`→`RSTDBC_SYNC` / `u_b0 BUFHDBC`→`BUFDBC`）+ 2 clean + 6 实例。模块名/端口名/数量均与 A 不同，防背题。
- 判分关键：check 独立重算 Levenshtein 期望 fix（防硬编码 A 答案 / 防随机取声明端口）；无假阳断言（防「全报」作弊）；(instance,port)/(instance,instantiated_module) 精确集合匹配。

## 交付

case = `EDA-Eval-DesignFlow-LintPortMismatchDiag-001`（verification L1, judge_layers=[L0,L1]）.
check.py 14 条独立断言（subprocess 真跑候选 on hidden B，解析 JSON）.
自验：ref check()→True + 3 negative（empty_shell / report_all / hardcode_A）全 FAIL + SKIP_RUN=1 结构合法（build_jsonl 568→569，attachments copied，workdir clean 无泄漏）+ harness judge 布局模拟 ref PASS.

台账 ktbol mark→case. covered 569→570.
