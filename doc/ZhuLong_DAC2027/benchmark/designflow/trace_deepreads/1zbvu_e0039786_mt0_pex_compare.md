# 深读笔记 · session 1795654812488_1zbvu (e0039786 @ hfeg0plg54)

- trace_source: user=e0039786, host=hfeg0plg54, session_file=1795654812488_1zbvu.messages.json, match_count=170, domain=spice_sim
- 文件路径修正：session 存于子目录 `sessions/1795654812488_1zbvu/1795654812488_1zbvu.messages.json`（非扁平），277 msgs，690KB
- 用户意图流（user 文本 turn）：
  1. [0] 下载 TCAD 工具 → 转开源 TCAD 搭环境（偏离，不取）
  2. [132] 调试 pec_gui.py 批量任务不在指定 GLORYD_DIR 抽 glory 网表（PEX flow 调试）
  3. [139][148][151][161] HSPICE RO ring-oscillator 仿真排错：**warning** pivtol too large / singular supplies terminated to 1meg / Unable to find referenced node out；.sp 为 RO Stage Delay/Idda 仿真，.tran 10ns 40ns，.meas tran out1/out21/out22/out23 when v(OUT)='Vddp/2' cross=, period1/2/3=out2x-out1, tpd=period/(stages*2), idda avg i(VVD)
  4. [179] 看 .mt0 为什么有些结果是 failed
  5. [209][248] 给网表路径继续排错
  6. [264] **核心可便携子任务**：分析 compare/ 下两个不同 PEX 版本（pinnew Rev07 GloryEX_Encrypted vs pinold）的仿真结果，解释为什么两者 period 相差巨大
- 关键产物（agent 写的 cmp_mt0_read.sh）：cat 两个 .mt0 对比
- .mt0 真实格式（measform=1，PrimeSim HSPICE V-2023.12-SP1-1）：
  ```
  $DATA1 SOURCE='PrimeSim HSPICE' VERSION='V-2023.12-SP1-1 linux64' PARAM_COUNT=0
  $OPTION MEASFORM=1
  .TITLE '* generated for: hspice ring ro stage delay/idda simulation.'
  out1 out21 out22 out23 period1 period2 period3 tpd1 tpd2 tpd3 idda iddq temper alter#
   3.078e-08  3.168e-08  3.257e-08  3.525e-08  8.939e-10  1.788e-09  4.469e-09  7.327e-12  7.327e-12  7.327e-12 -3.648e-04 -6.520e-06  2.500e+01 1
  ```
  14 列：out1 out21 out22 out23 period1 period2 period3 tpd1 tpd2 tpd3 idda iddq temper alter#
- 真实数值（A，trace 原值）：
  - NEW (pinnew Rev07): out1=3.078e-08 out21=3.168e-08 out22=3.257e-08 out23=3.525e-08 period1=8.939e-10 period2=1.788e-09 period3=4.469e-09 tpd1=tpd2=tpd3=7.327e-12 idda=-3.648e-04 iddq=-6.520e-06 temper=25 alter#=1
  - OLD (pinold): out1=3.035e-08 out21=3.073e-08 out22=3.110e-08 out23=3.222e-08 period1=3.744e-10 period2=7.489e-10 period3=1.872e-09 tpd1=tpd2=tpd3=3.069e-12 idda=-5.355e-04 iddq=-6.519e-06 temper=25 alter#=1
  - NEW period1 / OLD period1 = 8.939e-10/3.744e-10 ≈ 2.387 → 新 PEX period 大 ~2.4x（用户说"相差巨大"）
- "failed" 测量：HSPICE 在 .meas 未触发时该列输出字面量 `failed`（非数值），用户专门问过 [179]
- 抽取的可便携子技能（合成 case）：**HSPICE .mt0 (measform=1) 测量文件解析 + 两版本(PEX)对比器**：解析 $DATA1/$OPTION/.TITLE/列名行/数据行 → 命名测量 dict；逐项 delta/%change；识别 period* 列算新旧 period 比值；超阈项打 flagged；`failed` 字面量正确处理（计 failed_count、不参与数值 delta、不进 flagged）；输出结构化 JSON。真实用户场景：RO delay/idda 仿真 PEX 版本对比（用户自己写了 cmp_mt0_read.sh 手动 cat 对比 → 自动化脚本即真实意图延伸）。
- 判分用隐藏 B：不同数值 + 注入 2 个 failed 列，threshold=5%。
- 选料结论：池并未枯竭的再证（fresh FRESH B-spice 候选 1zbvu @ mc170），但高 mc 段（≥200）hspice-dominant fresh 已基本被前 623 case + parked 覆盖，需下沉到 mc 60-180 才稳定找到 fresh。
