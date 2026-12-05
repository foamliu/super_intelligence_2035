# Deepread: 1796364913980_lha3c (joeyl @ hfeg0pkn002, mc186, spice_sim)

**r1884 revival** — parked r1846-r1863 因 "NFS purge"（r1865 证为误诊：flat glob 漏 subdir sessions/<sid>/<sid>.messages.json）。r1876 证 NFS 已恢复。本轮 ssh hfeg0pkn002 确认 subdir 可读（287KB / 36 msgs）。

## 用户意图（原话）
> `/rundata/m2701/V0_DDR4/simdir/finesim/workdir/joeyl/testbench_dqs/m2701/4_WCKTOP/ac`
> 「请看这个文件夹，可以帮我找找dc varation如此之大的跟因么」

DDR4 WCKTOP AC 仿真，6 个 PVT corner（tt/ff/ss × 温度），DC 增益跨 corner 摆 ~37dB，要根因。

## agent 方法
1. list_allowed_files 探目录 → 1_AC.sp / 5corner.sp / 1_AC.ma0.csv / 6 corner 的 .op
2. read_files 读 netlist（IO_WR_WCK_3CML，3 级电阻负载 CML，前两级 PMOS 输入对 XPM28/30 stg1、XPM1/0 stg2，输出级 NMOS XNM21/22；输入共模 VREF=0.2V；ULVT + _delvto=-0.05）
3. 写 .op parser（修 2 bug：`+ name=value` 续行格式 + 空 flag 索引），逐 corner 提取 net18/stg1n/net25/stg2n/biasp/biasn
4. 跨 6 corner 比较每级增益（cml1/cml2=vdb(stg1n,stg1p)/vdb(stg2n,stg2p)）+ 总 vdb(outn,outp)@100MHz

## 根因（msg 35 完整结论）
| corner | VCC | T | stg1 dB | stg2 dB | total dB |
| tt_45 | 0.90 | 45 | 5.76 | 11.54 | 2.68 |
| ff_m40 | 0.96 | -40 | 7.91 | 14.03 | 5.45 |
| ff_130 | 0.96 | 130 | **-4.15** | **-2.81** | **-7.50** |
| ss_m40 | 0.84 | -40 | **11.86** | **18.63** | **+29.81** |
| ss_130 | 0.84 | 130 | 2.56 | 6.83 | -0.74 |

- **主因**：前两级 PMOS 输入对压在饱和/三极管边界（输入共模 0.2V 太低 → Vsd 仅几十 mV）。ff/130℃ |Vtp| 更低 → 掉进三极管（增益<1，-4/-2.8dB）；ss/-40℃ 深饱和 → gm·R 冲到 +12/+19dB。单级摆 15-22dB（正常 CML 应只 3-6dB）。
- **次要**：偏置不恒流（biasp 0.327-0.606, biasn 0.430-0.534），WCKIbBias 运放+R 在 0.84-0.96V/-40~130℃ 下稳不住尾电流 → 各级 Vov/Vcm/Vds 跟着动。
- .op 余量：ff_130 stg1 Vsd=0.069（Vsg-|Vtp|≈0.11→triode）；ss_m40 stg1 Vsd=0.187（深饱和）。

## reframe kernel
配置驱动 AC corner 增益漂移根因分析器 `gain_var_rootcause.py --config --out`：
- 读 config（每 corner 实测增益 stg1/stg2/total + .op tail/drain + bias + vth）
- 计算每级 Vsg/Vsd（**级间耦合**：stage-0 gate=vref，stage-k>0 gate=前级 drain）
- 判 sat/triode（Vsd >= Vsg-vth ?）
- per_stage_drift = max-min；root_cause_stage = argmax drift
- mechanism: triode→saturation_margin_collapse / 无triode且bias摆>0.2→bias_drift / else gm_pvt
- 写 report.json

## Set A vs hidden B
- A = 6-corner PMOS 3CML（trace 原数据精简）→ root_cause=stg2/saturation_margin_collapse, triode=[ff_130]
- B = 5-corner NMOS 2CML（IO_READ_2CML_N, vref=0.6，全饱和，biasp 摆 0.34）→ root_cause=out/bias_drift, triode=[]
- A/B 根因不同 → 硬编码 A 答案必挂 B（anti-hardcode C12）

## 自验
- REF analyzer 跑 A: stg2/saturation_margin_collapse/triode=[ff_130]/drift=37.31 ✓
- REF analyzer 跑 B: out/bias_drift/triode=[]/drift=6.3 ✓
- negative_selftest: REF PASS + 3 neg (empty_shell/print_only/hardcoded_a) 全 FAIL ✓
- SKIP_RUN run_one: 框架部署通过（2 attachments copied, workdir leak 自检过）✓

## 注
lha3c 与 3 个既有 joeyl case 无重叠：DcaDutyTrimSweep(duty trim)/LretuneSlewMatch(slew)/VdlEqTrimTableGen(trim table) —— 本 case 是 AC 增益漂移根因分析，独立 kernel。
