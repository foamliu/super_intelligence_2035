# Deepread: 1796297290766_977uc — hhao waveform tr/tf/duty/delay/jitter measurement

## trace_source
- user: hhao
- host: hfeg0plg36
- session: 1796297290766_977uc (158 msgs)
- match_count: 97 (hspice:417;waveview:221;synopsys:174;analog:30;netlist:5;schematic:2;pyaether:1)
- domain: spice_sim (post-sim waveform measurement)
- ledger: claimed r2226 (B shard), status=claimed, awaiting synthesis

## 真实用户意图（3 条 user 请求，逐字 pinyin）
1. U#0: "bang mang fen xi /proj/drvqa/V0/workdir/hhao/simulation/CAIB/03_50DUTY/duty_1203 wen jian jia xia bo xing wen jian V(outt) de tr tf duty yi ji V(INN ) dao V(OUTT) de shu chu yan shi"
   = 帮忙分析 .../CAIB/03_50DUTY/duty_1203 文件夹下波形文件 V(outt) 的 tr tf duty 以及 V(INN) 到 V(OUTT) 的输出延迟
2. U#84: "ji xu fen xi bing lie chu tr0 dao tr44 de suo you ce liang zhi"
   = 继续分析并列出 tr0 到 tr44 的所有测量值
3. U#114: "bang wo ce liang path /proj/drvqa/V0/workdir/hhao/simulation/CAIB/10_Jitter/0.75_duty_drvqa_10800_1203_result tr0 dao tr44 suo you V(OUTT) zai 0.5*vddq xia de jitter"
   = 帮我测量 .../10_Jitter/... tr0 到 tr44 所有 V(OUTT) 在 0.5*vddq 下的 jitter

## 仿真上下文（assistant 核实）
- FineSim/HSPICE PrimeSim 仿真，design = io_cabuf (I/O 缓冲器，差分输入→单端输出)
- 45 个 alter 批次 (tr0.tr0 ~ tr44.tr0)，每文件 1 trace
- VDDQ = 1.1V，0.5*vddq = 0.55V
- V(OUTT) = 单端数字输出，摆幅 0V—1.1V
- V(INN) = 差分负输入端，模拟参考电压，摆幅 ~0.775V—0.875V（非满摆幅）
- .mt0.csv 已含 HSPICE .measure 结果（t_rise1/t_fall1/t_rise2/t_fall2/high_time/period/duty_outt/temper），用户要 WaveView Tcl 重测验证
- 周期 ~368ps，频率 ~2717MHz，tr~9-11ps，tf~7-8ps，duty~49%

## 测量方法（assistant WaveView ACE Tcl 实现，可复刻核心逻辑）
1. **tr (rise time 10%-90%)**: V(OUTT) 上升沿 10%→90% VDDQ 时间
2. **tf (fall time 90%-10%)**: V(OUTT) 下降沿 90%→10% VDDQ 时间
3. **duty/period/high_time**: V(OUTT) 在 0.5*VDDQ 阈值的占空比/周期/高电平时间
4. **tPLH/tPHL (传播延迟)**: V(INN) → V(OUTT) 在 50% VDDQ 阈值，上升沿-上升沿 (tPLH) / 下降沿-下降沿 (tPHL)
   - 注: trace 中 tPLH 为负值（-65 ~ -80ps）因 INN 模拟小摆幅过零点时机
5. **jitter (0.5*vddq)**: 
   - sx_meas_threshold V(OUTT) -y 0.55 -trigger rise -count all → 所有上升沿穿越时间
   - 连续周期 = rise_times[i] - rise_times[i-1]
   - 跳过初始瞬态（前 20-50%）
   - mean period / RMS jitter (cycle-to-cycle stddev) / peak-to-peak jitter (max-min period)

## 可移植 reframe 设计（下轮合成路径）
- **核心可复刻推理**: ① ASCII .tr0 解析（time + v(outt) + v(inn) 列）② 10%-90% tr/tf 计算 ③ 0.5*vddq 阈值穿越检测 + duty/period/high_time ④ INN→OUTT 传播延迟 ⑤ 上升沿穿越序列→周期→跳瞬态→RMS/p2p jitter
- **离线化披露**: trace 用 WaveView ACE Tcl (sx_meas_threshold 等 GUI-bound API，sandbox 不可批处理)；reframe 改纯 Python stdlib 解析 ASCII .tr0（HSPICE ASCII .tr0 格式真实存在），core 测量算法忠实保留
- **V(INN) 简化**: trace 中 INN 模拟小摆幅 (~0.775-0.875V) 致 tPLH 负值难判定；reframe 简化 INN 为满摆幅数字步进 (0→1.1V) 使 0.5*vddq 延迟定义清晰，披露此简化
- **自包含**: synthetic ASCII .tr0 生成器（参数化 vddq/tr/tf/period/duty/delay/jitter-per-cycle），A 集 4 文件 + B 集 6 文件不同参数
- **不可便携披露**: 真实 /proj/drvqa CAIB io_cabuf 45 批次 .tr0 + .mt0.csv 是 CXMT 内部专有
- **check.py 设计**: k≥12 断言 (a 提交合法/zip 结构 b 脚本存在可执行 c JSON schema 完整 d-f B 集 tr/tf/duty 取值容差 g period h high_time i tPLH j tPHL k RMS jitter l p2p jitter m 跨输入守卫 A≠B n 随机种子稳定); hidden B 6 文件参数完全不同; negatives: empty/print-only/hardcoded-A/ref-core-deleted 全 FAIL; 随机化 3 种子
- **deliverable**: wv_meas.py + report_B.json
- **判分类**: spice_sim L1 (纯 Python 解析，同 NetlistCmp/WvTrtfDutySummarizer 包络；真跑 WaveView 不增覆盖故非离线化退化)

## DEBT
- r2226 时间预算（40min）耗尽于 B-domain mc 80-350 选料池穷举搜索（410 pure 候选，338 cased/parked，72 FREE）+ 977uc deepread，未及合成。下轮 (r2227) 直接按本设计合成 977uc case。
