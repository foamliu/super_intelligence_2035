# lqhs3 — mingyu1l@hfeg0plg100 — 后仿 SPF 寄生未打上诊断

## trace
- session: 1795153023362_lqhs3.messages.json (670KB / 52 msgs)
- user: mingyu1l, host: hfeg0plg100, mc=110, domain=spice_sim (B)
- .75 eda_flow open_session 秒级 + ssh hfeg0plg100 scp (session 在子目录 1795153023362_lqhs3/ 下)

## 两个用户任务
1. **msg 0-24**：「帮我查一下 si.inp 是怎么处理 switch 的」— Q&A。assistant 读 si.inp(73-84行 switch_NORMAL/switch_TSV/CDM_Diode_2/switch_close 定义) + control 模板 + si.out 日志("use the latter one" 重名 subckt 语义)。143MB 网表 + 1.97GB 连接文件无法 grep(沙箱未启动)。结论：switch 定义在 .inc netlist 之后，后定义覆盖先定义。
2. **msg 25-51**：「检查一下为什么我的后仿出问题，怎么解决？现在不是报错是数据有问题」— debug 诊断。**本轮 GOLD 来源**。

## 任务2 深读（GOLD 内核）
- 场景：trimnand2_RdColPlsGenNewB_dly 后仿(schematic vs ALPS)对比 study，16 trim code × 5 corner，FineSim。
- 路径：/rundata/drvqa/V0/simdir/finesim/workdir/mingyu1l/simulation/mingyu_study_trimnand2_RdColPlsGenNewB_dly_schematic_ALPS/test/
- Baseline(presim 原理图) vs Mingyu_RESULT_DRVQA_5_vdbias_261120_1318(后仿)
- assistant 发现的异常（真实数值，交叉确认）：
  | 项 | presim Baseline | postsim 1318 | 异常? |
  |---|---|---|---|
  | MOSFET | 90 | 90 | - |
  | Resistor | 23 | 23 | - |
  | Capacitor | 273 (4e-16~4e-15 各异) | 192 (全=1.86723e-15, Min=Max) | ✓ 占位值 |
  | tr | 448ps | 277ps | ✓ 后仿反更快 |
  | imax_vcc | 2.0e-5 | 4.5e-5 (2.25x) | ✓ 电流涌 |
  | empty subckt | 无 | switch_open (netlist:15) | ✓ |
  | SPF | 无 | .inc spf_RCC + dlybias_gut duplicated use-the-latter | - |
- 根因：SPF(spf_RCC)寄生参数未有效打上 → 后仿电容全为同一占位值(1.86723e-15)、数量反降 → 后仿电路实为原理图 → tr 反快、电流异常。
- 用户连续催「继续」「请找出问题并给出解决方案」，trace 在 msg 51 截断（未完全收敛到修复方案，但诊断已明确）。

## reframe
- 整体非便携：依赖 /rundata 项目树 + 143MB 网表 + 1.97GB 连接文件 + SPF + 生产 log（.75 e0031982 无读权限 mingyu1l 文件）。
- 便携内核：解析 FineSim presim/postsim log → 提取器件统计 + 电容分布 + tr/imax_vcc + empty subckt → 按诊断规则检测异常 → 结构化 diagnosis.json + 根因分类。
- GOLD：PostsimSpfDiagProduce-001。附件 A = 真实异常 trace 数值（faithful）；hidden B = 健康 postsim（caps 412 vary, tr 512p slower, verdict OK）证非硬编码。

## 产物
- cases/B/EDA-Eval-DesignFlow-PostsimSpfDiagProduce-001.json
- assets/.../presim_log_A.txt + postsim_log_A.txt + spec_A.json + format_spec.md
- reference/.../check.py (14 断言) + solve.py + hidden/ (B) + negative/ (4) + negative_selftest.py
- selftest: ref PASS + 4 neg FAIL ✓ ; SKIP_RUN=1 框架自验 4 附件部署 + workdir clean 无泄漏 ✓
- ledger claim+mark case ✓ (B status=case 685)
