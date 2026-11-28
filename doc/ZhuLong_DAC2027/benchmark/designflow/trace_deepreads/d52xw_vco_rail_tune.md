# 深读笔记 — d52xw (wnyu VCO BIAS+RING 联合仿真)

**session**: 1795138308774_d52xw.messages.json (wnyu@hfeg0pkn003, mc257, 868KB/217msgs/3 real user_inputs, agent=lead)
**取回**: 2026-11-29 eda_flow open_session → ssh hfeg0pkn003 scp (10.129.2.12)

## 用户意图

wnyu 在 m2701 DDR4 项目做 **VCO BIAS + VCO RING 联合仿真**。原设计 VCO RING 电源接 **VRING**（VCO_BIAS 内源跟随器 XNM7/XNM9 跟随 VCTRLH 的尾端电平）。用户问：**VDDAI（XPM5 pass 管稳压轨）能否直接灌给 VCO RING？** 在 `/home/wnyu/VDDAI_VRING/` 搭 testbench 跑 FineSim 验证。

3 条 user_input：
- U1[0]: "VCO BIAS+RING"
- U2[6]: "我准备在这儿联合仿真VCO BIAS和VCO RING，现在还在解决单个模块的问题"
- U3[30]: "/proj/m2701/V0_DDR4/workdir/wnyu/simulation/sim_VCO_BIAS_1p085_rvt/ 读下这个的网表，如果VDDAI直接灌给后一级VCO RING，可以吗？你在/home/wnyu/ 这个路径建文件夹 VDDAI_VRING,把tb和结果放在这个路径下试试"

## 助手工作流（217 msgs，大量 run_approved_command + editor）

1. 读 VCO_BIAS 网表 + VCO_ring 网表，合并 dut_combined.sp
2. 写 testbench：VCTRLF→VDDAI 反馈，ring 电源接 VDDAI 直接，VRING 轻载
3. 跑 FineSim → ring 没起振（measure 失败）
4. 诊断 DC op（.op 是 WDF 二进制，用 .dc sweep + strings 提取）
5. 修 measure + .ic + tran 窗口，反复迭代
6. VDDAI-fed vs VRING-fed 对比 sweep VCTRLH
7. 结论 + 写 README

## 6 个 gotcha（从 trace 用户/助手亲抓 bug 提取）

### G1 测量窗口 vs 跨越数不匹配 (A[100])
`.measure` 要 rise=200→300（100 个跨越事件 ≈ 100 周期 ≈ 14 ns @7GHz），但 tran 只跑 8 ns → "trig not found"。**失败原因是窗口不够，不是不振荡**。正确：N×period < tran_stop − trig_delay。

### G2 f_period 误当单周期 (A[113])
`.measure` 报 `f_period=5.16ns` 是 **50 个跨越的累计耗时**（rise 50→100），不是单周期。单周期 = 5.16ns/50 ≈ 103ps → ~9.7 GHz。`.measure PARAM='1/f_period'` 标签误导。正确：per_cycle = elapsed/N，freq=1/per_cycle。

### G3 阈值近 rail 顶 (A[123]/A[129])
VRING-fed ring 摆幅 0~0.514V，阈值 val=0.5V 接近 rail 顶 → 几乎不跨越 → "trig not found"。降到 val=0.2V（摆幅内）才工作。正确：threshold = swing 中点，严格在 (lo, hi) 内。

### G4 .ic 超 rail 锁死 (A[163]/A[169])
`.ic v(P180I)=1.0V` 对 VDDAI-fed（rail 0.78V）能起振，但对 VRING-fed（rail 0.51V）1.0V 超过 rail → 锁死不振荡。正确：ic_v ≤ rail（超过则钳到 rail−headroom）。

### G5 VDDAI 稳压致 flat 丢调谐 (A[159]/A[169])
VDDAI 是**稳压轨**（~0.78V 恒定，XPM5 pass + 反馈）→ freq 不随 VCTRLH 变（9.91→10.05 GHz，flat）。VRING = VCTRLH−Vgs（源跟随）→ freq 随 VCTRLH 变（tunes）。**结论：VDDAI 直灌丢失频率调谐**。

### G6 rise=600 不可达 (A[135])
8 GHz、30 ns 只有 ~240 周期，rise=600 永远到不了。正确：rise=N→N+1 小计数。

## 关键数值（trace 实测）
- VDDAI = 0.778V（稳压），VRING = 0.514V（跟随，VCTRLH−Vgs，Vgs≈0.29）
- VDDAI-fed ring ~9.9 GHz flat（swing 0.05→0.93V）
- VRING-fed ring tunes with VCTRLH（需高 VCTRLH 0.85-0.95 抬高 VRING）
- ring period ~103ps

## 判可移植
原 deliverable 依赖 /proj/m2701 netlist + FineSim + PDK → 不可直接移植。

## 可移植抽象
纯 Python VCO rail-feed 测量 deck 生成器 + 调谐分析器：输入 config.json → 每 scenario×VCTRLH 生成 measure deck（G1/G3/G4/G6 正确的 N/threshold/ic/rise）+ tuning_report.json（G2 per_cycle=elapsed/N）+ verdict.json（G5 flat/tunes 判定）。freq 模型 freq=base×√(rail/nominal)。无 EDA 二进制依赖。

## 与既有 case 区分
NoiseCharDeckGen(.noise 频扫 deck)/DlyCellParalMeasDeckGen(并行 dlycell .meas)/SkewMultiLevelMinReport(skew 取 min)/Mt0MultilineMeasureParse(.mt0 解析)/Tr0FoldedAsciiParse(.tr0 解析) 全不同算法/数据源，无「VCO rail-feed 跨越数窗口+阈值摆幅中点+ic 钳 rail+稳压/跟随 flat/tunes 调谐判定」类。
