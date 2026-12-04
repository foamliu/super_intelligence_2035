# reaq6 — lein@hfeg0plg73 — irun.log print-type categorizer (verification)

session: 1796001396476_reaq6 (mc=130, 180 msgs, 716KB)
user: lein   host: hfeg0plg73   domain: verification (A)
scan: ssh_eda_search_20261204_132326   kw: verilog:448;netlist:267;cadence:47;systemverilog:29;analog:28;cmos:6;aether:6;rtl:4

## 真实任务（trace-faithful）

lein 在 DECQA LPDDR6 门级 SDF 仿真跑出一份 ~15GB / 2.68 亿行的 Cadence `irun`(64) 15.20-s024 仿真日志
`/rundata/decqa/V0/simdir/verilog/lein/1113/1103_lp6tb/test_log/prac_acu_shift.x24/irun.log`。
U#0 原话：「分析此文件的打印类型 分别有哪些」。

agent 因 15GB 无法整读，写流式 `grep -c / awk` 分段扫描，最终（A#36）给出全文打印类型分类：

### 真实分类结果（A#36，全文实测）

1. **Cadence CMS 消息**（`工具名: *级别,编号:` 前缀）— 全文只有 `*W`（Warning）一种级别；无 `*E/*F/*N/*I`
   | 编号 | 条数 | 说明 |
   |---|---|---|
   | TRTDECAY | ~597 万 | SDF 时序 decay 告警 |
   | SDFNG2 / SDFNEP / SDFNDP / SDFINF / SDFINC | 各 ~500 | SDF 文件注释解析告警 |
   | SDFNSB | 60 | SDF 接口告警 |
   | SDFDIP | 2 | SDF 相关 |
   | PRPASZ | 18 | 参数尺寸告警 |
   | MXWARN | 7 | 环境混淆告警 |
   | PRFRTNEV | 1 | 例行事件告警 |
   | BADPRF | 1 | irun 启动 -linedebug 性能告警 |
   | MACNDF | 1 | ncvlog 编译期 DEFF 宏重复定义 |

2. **时序违例**（Timing violation）— 占日志主体，共 41,678,781 行
   格式：`Warning!  Timing violation` + `$checker(...)` + `Scope:` + `Time:`
   - `$width` ~4164 万（绝对多数）
   - `$setup` ~2.86 万
   - `$removal` 4185
   - `$recovery` 728
   - `$hold` 486
   - `$setuphold/$recrem/$period/$reject/$skew/$nochange` = 0

3. **工具横幅 / 环境信息**
   - 启动横幅：`irun(64) 15.20-s024 ...`、`TOOL: irun(64) Started on ...`
   - ncvlog 编译结果：`module/package worklib.xxx: errors: 0, warnings: 0`
   - ncsim 提示符：`ncsim> `、`ncsim: *W,...`
   - 结束信息：`Simulation complete via $finish(1) at time ...`、`ncsim: Memory Usage ...`、`ncsim: CPU Usage ...`、`TOOL: irun(64) ... Exiting on ...`、`Job: ... is done`

4. **测试台打印**（`$display/$fdisplay/$sformatf`）— ~14 行来源
   - `$display(":%0t temprature_i...`
   - `$sformatf("DADAGUA_Debug %0t: error_fault_location is ...")`
   - `$fdisplay(fd_summary,"Final random number : %0d",...)`

5. **空行 / 分隔行** — 大量空白分隔每条告警块

后续轮次（U#37~）是 $width 抑制方法诊断 / TRTDECAY 根因分析 / real_prac_q 监视器代码追溯 — 非本轮造题主线。

## 造题方向（A 档 trace-faithful + B 档离线化诚实披露）

- **deliverable**: `categorize_irun_log.py <log_file> -o <out_json>` — 流式扫描 irun/ncsim 仿真日志，
  产出结构化 JSON：按 5 大类（CMS warnings / timing violations / tool banner&env / testbench prints / blank）
  分类，每类含子项编号或检查器名 + 计数 + 首条样本行 + 涉及文件/行号。纯 Python stdlib，逐行流式不整读。
- **核心智力点**: (a) 区分 Cadence CMS `tool: *L,CODE:` 前缀（仅 *W 级别判定 + 编号提取）vs
  时序违例块（多行结构 `Warning! Timing violation` + `$checker(...)` + `Scope:` + `Time:`，须按检查器名归类计数）
  vs 工具横幅 vs TB `$display`； (b) 时序违例是「块」结构，$checker 名在第二行，不能只按单行 grep 计数
  （否则 `Scope:`/`Time:` 行也被算进 timing 类）； (c) TB print 与 ncsim 自身 `*W` 都不是 timing violation，
  朴素 grep "Warning" 会把 CMS warning 和 timing violation 混在一起 → 必须按结构区分。
- **A 档**: lein U#0 原话 + 真实 /rundata/decqa 路径场景叙述 + 附件 irun_log_A.log（按 A#36 真实分类结构采样重建精简版，
  含全部 9 个 CMS 编号 + 5 个 checker + 横幅 + TB print + 空行；规模缩小到 ~数百行但保留所有类别与边界）。
- **B 档离线化诚实披露**: 生产 /rundata/decqa 15GB 日志沙箱不可达 → assets 按真实分类结构重建精简样本，
  prompt 内披露；判分为纯 Python 流式分类，无真实 ncsim 依赖。
- **hidden B 反硬编**: 3 变体日志，CMS 编号集合 / checker 分布 / TB print 内容 / 横幅版本号全异于 A；
  候选硬编 A 的 TRTDECAY/SDFNG2 编号或 $width checker 名则在 B 上 FAIL。
- **独立 oracle**: check.py 用与 ref 不同的解析策略（ref=逐行状态机把 timing 块聚合；oracle=正则 finditer + 块边界正则 + Counter），
  避免同 bug 自证。
- **judge_layers**: [L0, L1]（纯 Python 离线分类，无真 EDA 工具依赖；ncsim 不在判分侧执行）。

## DISTINCT vs 已有 case

- vs DcLogErrCategorizeProduce-001 (r2001, lorikx, dc.log error 归因): 本case=irun/ncsim **仿真**日志打印类型分类
  （CMS warning 编号 + timing violation checker + TB print + 横幅 5 大类，Cadence 仿真日志语义），
  不同工具（irun/ncsim vs dc_shell）、不同日志结构（块状 timing violation vs 单行 error）、不同分类轴。
- vs SramVcsLogDiagnose-001 / VsimpdArgSim-001: 那些是 VCS 命令行参数 / sim log 诊断 Q&A，本case是 irun 日志
  **全文打印类型普查**产出结构化 JSON 报告，不同 deliverable。
