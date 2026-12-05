# bykva deepread — DqSamp clock-slicer FineSim measure-deck produce

trace: 1796266307642_bykva.messages.json (jiangbaol @ hfhds201, mc317, spice_sim, 621 msgs, 2.26MB)
claimed r1873.

## 真实用户意图（按轮次）

**Turn 1 (msg 7)** — 核心首轮意图，最自包含：
对 testbench `/proj/m2701/V0_DDR4/simdir/finesim/workdir/jiangbaol/simulation/001_slicer/Slicer_testbench/010_onlySlicer_DqSampBuff_m2701.sp` 添加 `.measure` 语句：
- DqSampN：tr（第2个上升沿，10%→90% vcc）、tf（第3个下降沿，90%→10% vcc）
- DqSampbb：tf（第2个下降沿，90%→10%）、tr（第3个上升沿，10%→90%）
- 功耗：DqSamp 第1个上升沿到第10个上升沿之间 vcc! 的平均电流
- 跑 FineSim 仿真验证，过程文件与结果归档到 `010_ZL_process`

agent 产 `meas_inject.py`：读 .sp → 按信号/沿类型/阈值注入 .measure → 跑 finesim → 解析 .mt0 → 写 CSV+README 归档。
参考结果（msg 438 通报）：tr_n=12.781 / tf_n=12.046 / tf_bb=10.395 / tr_bb=11.005 ps；I=149.19µA。

**Turn 2 (msg 73)** — _delvto/尺寸调优（后续轮，非首轮）：
pulvt 加 `_delvto=0.05`，nulvt 加 `_delvto=-0.05`（负值），所有 ulvt length 增到 40n；调 ulvt width 使 dqsampn/dqsampbb 的 tr/tf 与现有结果相同；重跑归档。

**Turn 3 (msg 148)** — 修正：参数名是 `_delvto`（含下划线），不是 `delvto`；nulvt 为负值。

**Turn 4 (msg 437/485)** — 三条件优化：`_delvto=-0.05/-0.03/-0.01`（更正后小幅值，负值），逐 case 定向调宽补偿 tr/tf 偏差，结果覆盖。最终 dvt=-0.03 最差误差 1.05%，功耗与参考一致 149.19µA。

**Turn 5 (msg 523)** — 跨 testbench 对比（后续轮，非首轮）：把三种优化器件参数替换到另一个 testbench `004_onlySlicer_delay_m2701.sp`（doubletail_nmoslatch）的 MP23/MP14/MN18/MN15，给 default vs 三条件 CK2Q 延迟/功耗对比。004 全链 PEX 仿真规模大，后台并发跑 4 variant。

## reframe kernel（首轮，自包含）

production testbench `/proj/m2701/...` 不可达（NFS purge + 二进制巨大 + PDK 依赖），诚实披露。
reframe = **配置驱动 FineSim measure-deck 生成器 + 真跑 + 解析**：
读 `config.json`（电路参数 vcc/W/L/cl/clock + 信号定义 inverter-chain 深度 + measure 规格：信号/沿类型(rise|fall)/沿序号/阈值分数 + 功耗 measure 的 trig/targ 沿范围 + vcc 源名）
→ 生成自包含 FineSim deck（level-1 MOS inverter 链：clk → N 级反相 → 命名信号，每节点带负载电容，产生有限 tr/tf）
→ 注入 .measure 语句（tr: TRIG v(sig) VAL=vlo*vcc RISE=n TARG v(sig) VAL=vhi*vcc RISE=n；tf: TRIG VAL=vhi FALL=n TARG VAL=vlo FALL=n；iavg: TRIG v(sig) VAL=vmid*vcc RISE=a TARG ... RISE=b AVG i(vccsrc)）
→ 跑真 FineSim（.75 V-2023.12-1）→ 解析 .mt0（$DATA CSV: name value）→ 写 report.json + measures.csv

L2.live（真 FineSim）。hidden B 与 A 差 8+ 维：信号名、沿序号、vcc、W/L、cl、tper、功耗沿范围、vcc 源名。

## 关键技术点
- FineSim `.measure tran TRIG/TARG VAL/RISE/FALL` 沿计数语法（第 n 个上升/下降沿）
- `AVG i(vsrc)` 跨沿区间平均电流
- `finesim_measout=1` option 输出 .mt0
- level-1 MOS（Shichman-Hodges）自包含模型，W/L 影响 tr/tf（驱动强度）
- inverter 链深度决定信号相位（奇=反相，偶=同相）+ 负载电容决定 tr/tf 量级

## 选料理由
B-domain spice_sim，真 FineSim measure-deck produce，配置驱动可泛化，首轮意图自包含，
与既有 B case（DcaDutyTrimSweep r1872 / TrTfRailMeasPairCmp r1868 / PvtCornerMeasRunner r1867）
同属"HSPICE/FineSim .measure deck 生成+解析"家族但内核不同（本 case = 沿计数 tr/tf + 区间平均功耗 measure，非 PVT sweep、非 rail-referenced pair、非 duty-trim linearity）。
