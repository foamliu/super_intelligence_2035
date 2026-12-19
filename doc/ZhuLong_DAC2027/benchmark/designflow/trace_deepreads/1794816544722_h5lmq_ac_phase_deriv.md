# h5lmq — AC 相位曲线求导 (group delay) deck 补全

- session: 1794816544722_h5lmq (live dir form: /home/xflin/.cline/data/sessions/1794816544722_h5lmq/)
- user: xflin @ hfeg0pkn001 (B shard, spice_sim; xflin 1 prior B case)
- mc=4 (hspice:57/netlist:10/schematic:3/waveview:2/analog:2) — r1685 mc5-50 fresh 池
- msgs: 6 (短会话, assistant 中途 read_files 后未在捕获的消息里给出最终 deck; 用户意图清晰)
- claimed: r1685 (status=claimed, 待合成)

## 用户原话
> 这个文件我需要对ac仿真的相位曲线进行求导操作，请帮我补仓完成这个文件，并给我kan

附件: T_coil1x.sp (FineSim AC 仿真 deck, 74 行)。

## T_coil1x.sp 结构 (真实, 可便携)
```
.option finesim_mode=spicehd / finesim_output=fsdb / finesim_model=4 / measdgt=3 / measform=3 measfile=1 ...
.include '/proj/m2701/V0_DDR4/workdir/xflin/simulation/S11_with_T_coil2/hspiceD/schematic/netlist/netlist'
.lib '.../model.sp' top_tt  / .lib '.../model_thick.sp' tt_vodka  / .temp 25
.param VVDD=0.88 VVDDQ=0.5 l11=60p l22=240p k=0.3 M=k*sqrt(l11*l22) L1=(l11+M) L2=(l22+M) CB=10f
vDRZQNDT0..5  ZqPd0..5 gnd! dc='0|1*VVDD'   (6 个 ZQ pull-down 设置)
vvddq vddq! 0 0.5 ; vvss vss! 0 0
VVin Vin 0 DC 0.5 AC 1
.ac lin 200 0.1G 20G SWEEP l22 60p 600p 20p    (AC 200 点 0.1-20G, 扫 l22 60p-600p step20p)
.probe ac vdb(*)
.probe ac vp(DQ<7>)
.probe ac vp(DQ_RX<7>)
.probe ac Gain='vdb(DQ<1>) - vdb(SOC<1>)'      (★ 重复名 Gain, 第2行覆盖第1行)
.probe ac Gain='vdb(DQ_RX<1>) - vdb(SOC<1>)'   (★ dup)
.probe ac Gain2='vdb(DQ<7>) - vdb(SOC<1>)'
.probe ac Gain3='vdb(DQ_RX<7>) - vdb(SOC<1>)'
*.measure tran ... (注释掉的 tran 测量模板)
.end
```

## assistant 思路 (msg 1/4 thinking, 未给出最终 deck)
- 识别需求 = 对 AC 相位曲线求导 → group delay (群时延 -dφ/dω, 秒) + phase derivative (dφ/df, deg/Hz) + phase delay (-φ/ω)
- 计划: ① 修 dup `.probe ac Gain` 名 (line58 覆盖 line57) ② 加 `.meas ac` group_delay / phase_deriv / phase_delay ③ 可选 .probe deriv()
- 查 reference: audit_skills.py / copy_skills.py (env-config skill 管理, 与本任务无关)

## reframe (便携 produce GOLD, L1 纯文本, 无 EDA binary)
真任务 = 修改 .sp deck: 对每个被 probe 的相位信号 (vp(sig)) 补 phase-derivative (group delay) `.meas ac` 语句 + 修 dup probe 名 + 保 .ac sweep / .param / .option / netlist 不变。
- 活体路径 (/proj/m2701/...) + FineSim license 不可整体搬 SUT 沙盒, 但 .sp deck 是纯文本可便携。
- check() 在 hidden B deck (不同相位信号 / 不同 sweep / 不同 param) 上验证 SUT 产出的 modified deck:
  ① 对每个 vp(sig) 都有对应 `.meas ac <name> group_delay v(sig)` (或 deriv 形式)
  ② group_delay / phase_delay / phase_derivative 三类 meas 齐全
  ③ dup `.probe` 名已去重 (每个 .probe 名唯一)
  ④ .ac lin/log + sweep 行保真 (频率点/扫变量/范围/步进)
  ⑤ .param 全保留 (l11/l22/k/M/L1/L2/CB/VVDD/VVDDQ)
  ⑥ .option finesim_* 保留
  ⑦ .include / .lib / .temp 保留
  ⑧ vDRZQNDT* / vsource 保真
  ⑨ .end 存在且唯一
  ⑩ anti-hardcode: B deck 信号名/sweep 与 A 全异, SUT 须自适应 (从 B 的 .probe vp(sig) 推导要加 meas 的信号)
- 真跑候选: 可选 L2.live — 在 .75 上跑 FineSim 验 deck 语法, 但 group_delay meas 需真实 sim; 本 case 判分不依赖真跑 (纯 deck 文本结构验证) → NA, judge_layers=[L0,L1]
- 桩体检: Q1 语义保真 (group delay = -dφ/dω, FineSim .meas ac group_delay v(sig)); Q2 错解判过? 4 neg (空壳/原样返回未加 meas/加错信号/硬编 A 信号) 全 FAIL, hidden B 信号集零重叠兜硬编

## 与已有 case 区分
- FineSimMeasureDeckGenProduce (r1664 s97eu): 生成独立 measure deck .scp (从 .mt0 spec 生成 meas 语句). 本 case = 修改已有 AC deck, 对其 .probe vp(sig) 补 group-delay meas + 修 dup probe 名. 输入 artifact (完整 .sp deck vs mt0 spec) + 内核 (in-place 补 meas vs 从 spec 生成 meas deck) 全异。
- SpDeckCrossTreeAdaptProduce / SmIncludeRewriteProduce / MismatchIncTreeInsertProduce: .inc/.lib 路径改写或 INSERT, 非 meas 补全。本 case 是 meas 语句补全 + probe 去重, 内核不同。

## 下轮合成 ETA
DEBT: 1 deepread 未合成。下轮 r1686 直接合成 (assets A=T_coil1x.sp+spec.md+prompt, hidden B=不同信号/sweep deck, ref solve.py=parser+meas inserter, check.py ≥10 断言, 4 neg, selftest)。
