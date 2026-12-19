# Deepread: 1795415653266_ilgqv (clarawu / hfhds201, mc=119)

## User task (msg 0 verbatim, masked)
迭代网表 netlist_delvto，IO_PreDrv{PU,PD}_Stg{3,4}_{1,2,3}pcs 中的 nlvt_ckt 管换成
nrvt_ckt 管，固定 length=30nm，迭代 width 使 tr<20ps / tf<20ps / duty 48%~52%。
真实路径: /proj/m2701/V0_DDR4/workdir/clarawu/simulation/sim_FinalDrv_wi_channel_versionD/
hspiceD/schematic/netlist/netlist_delvto (1254 行)

## Trace character
- 126 msgs, 纯 spice_sim: hspice=179 / schematic=115 / netlist=560
- clarawu 新用户 (shard B 未触), hfhds201 主机
- assistant 建 netlist_nrvt.py 编辑器 + FineSim bsub + WaveView tr/tf/duty 测量 loop
- 核心可移植切片 = 网表解析 + VT 转换 + 设备尺寸 manifest 提取 (L1 静态)
- 非便携: FineSim/bsub license + WaveView LSF 队列 (>2400s, 依赖集群)

## 12 target cells & 36 nlvt_ckt devices (real w/l/nf from trace msg 16/48)
每 cell 含 3 个 nlvt_ckt (L=30e-9), PU_Stg4 额外含 3 个 pre-existing nrvt_ckt (L=145e-9, 勿动)

| cell | inst | w | nf | multi |
|---|---|---|---|---|
| PU_Stg3_1pc | XMN10/XMN4/XMN6 | 3.2e-6/3.2e-6/2.4e-6 | 4/8/8 | 1 |
| PU_Stg3_2pcs | XMN10/XMN4/XMN6 | 4.52e-6/4.8e-6/2.8e-6 | 8/8/4 | 1 |
| PU_Stg3_3pcs | XMN10/XMN4/XMN6 | 6.39e-6/4.5e-6/3.2e-6 | 6/12/8 | 1 |
| PU_Stg4_1pc | XMN18/XMN19/XMN20 | 4e-6/4.8e-6/6e-6 | 4/8/8 | 1 |
| PU_Stg4_2pcs | XMN18/XMN19/XMN20 | 6e-6/8e-6/10e-6 | 6/8/10 | 1 |
| PU_Stg4_3pcs | XMN18/XMN19/XMN20 | 8e-6/12.8e-6/16e-6 | 8/16/16 | 1 |
| PD_Stg3_1pc | XMN7/XMN6/XMN2 | 2.5e-6/2.4e-6/2.4e-6 | 4/5/6 | 1 |
| PD_Stg3_2pcs | XMN7/XMN6/XMN2 | 3e-6/3e-6/3.2e-6 | 4/4/4 | 1 |
| PD_Stg3_3pcs | XMN7/XMN6/XMN2 | 3e-6/3.21e-6/4.8e-6 | 4/6/4 | 1 |
| PD_Stg4_1pc | XMN15/XMN14/XMN0 | 3.2e-6/3.6e-6/4.8e-6 | 4/4/4 | 1 |
| PD_Stg4_2pcs | XMN15/XMN14/XMN0 | 3.2e-6/5.04e-6/8e-6 | 4/4/8 | 1 |
| PD_Stg4_3pcs | XMN15/XMN14/XMN0 | 4.8e-6/7.2e-6/12e-6 | 4/8/12 | 2 (XMN0) |

Pre-existing nrvt_ckt (勿动, L=145e-9, w=100e-9, nf=1): PU_Stg4_{1,2,3}pcs 的 XMN4/XMN3/XMN2

## Reframe
开放式 FineSim+WaveView 尺寸迭代 (license/LSF 依赖, >2400s) ->
produce(spec-driven 网表 VT-转换 + 设备尺寸 manifest 提取器, L1 静态).
deliverable = solve.py, 读 input_dir(spec.json + netlist.sp), 解析 12 cell 的 nlvt_ckt,
按 spec 转 nrvt_ckt (保 L=30e-9, w*=0.85, 保 nf/multi), 跳过 pre-existing nrvt_ckt(L=145e-9),
输出 converted.sp + manifest.json. visible A = 真实 12 subckt (真实 w/nf);
hidden B = 合成同结构不同 w/nf (anti-hardcode).

## Verdict
A-档 (clean produce reframe, 真实网表数据, 12 cell/36 device, anti-hardcode B 有牙).
claim 已记 trace_ledger_B.tsv.
