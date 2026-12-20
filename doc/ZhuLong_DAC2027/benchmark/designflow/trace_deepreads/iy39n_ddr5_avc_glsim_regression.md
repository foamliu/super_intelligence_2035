# 深读笔记 · 1796209352741_iy39n · DDR5 AVC 门级 sim regression (flow-driving/debug)

- **trace**: `1796209352741_iy39n.messages.json` (1.49MB, 425 msgs)
- **user/host**: e0046952 (ZhangYale, PDC/PTE/PE Speed/RSG) @ hfeg0pkn001 (10.129.2.10)
- **mc**: 532 · **keywords**: verilog:1345; netlist:723; pyAether:141; aether:70; waveview:60; cadence:59; schematic:24; analog:16
- **scanned**: 2026-12-10 r2420 (D force-claim → cross-domain reassess → parked)

## 真实意图（用户在做什么）

**DDR5 AVC pattern 门级 timing regression（Xcelium 2023.09 xrun + SDF）+ 多日 flow-driving debug**。
项目 `drvsa_avc_1027`，脚本 `./runSim_v2.sh in_type=AVC period=125`，30 支 AVC pattern 串/并行重跑。

主线 arc（跨 12-03→12-08 多日）：
1. MR2 0x88 MaxPowerSaving bug fix 后下载 30 支新 AVC（Workspace guid=565450805507870726）
2. 跑 30 支 → 0 PASS / 17 FAIL (DQ_Err:178) / 13 EXCKILLED
3. 用波形（simvisdbutil SHM→CSV/VCD）证实失败机制：DQ 驱动正确数据(0xAA/0x55)但 burst 截断(~22ns)后掉 z；DQS 从 2783.7537µs 开始 toggle
4. 推报告到 Workspace（wscli 缺失，浏览器上传）
5. 二分测试：恢复 array_netlist.bk → 0cd797 基线 PASS（DQ_Err:0）→ 根因闭环：array_netlist 寄生 RC 版本被换
6. 串/并行重跑 30 支；round 4 出现新签名 DQ_Err:671（4 支不同 pattern/seed 完全一致 = 系统性，非随机）；老批次 178→新环境 671，失败模式随环境修复而变
7. wave 提取 b2b（1208_0456 / log_2026121a5b2bS80D64Q8）定位 671 窗口

**核心发现**：array_netlist 寄生 RC 版本换 = 178 失败根因；恢复 bk 后失败模式变 671（系统性，4 支一致）。

## 工具链

- Xcelium 2023.09 xrun + SDF；LSF (verilog/simvision queue, bsub/bjobs/bkill)；runSim_v2.sh
- **simvisdbutil** (`/apps/cdsmgr/CRB/XCELIUM2309/tools.lnx86/simvision/bin/simvisdbutil -64BIT`)：
  `-CSV` / `-VCD` / `-RANGE` / `-SCOPE` / `-SIGNAL` / `-PERIOD`（单位必须显式如 `10ns`）；DB 时间单位 ns；登录节点 libc 过旧必须 bsub 到计算节点跑
  - SCOPE: `TOP.A_pin_if`（pad 信号 DQ/DQS/CA/CS_n/DQ_model）、`TOP.A_pattern_gen`（TB 内部 181 信号含 crc_err/crcwincnt/dq_out/dq_out_pre）
- setsid+pty 无人值守流水线（watch_parallel_v2.sh / stage2 自动补跑）；DRVSA 单 sim ~338GB 内存必须串/小并行

## 可发布产物（shippable artifacts，.75 路径）

- `/home/e0046952/agent_generated_scripts/b2b_wave/pads_coarse.csv` (280KB, 1µs 采样 pad 信号, SimTime+DQ[15:0]+DQ_model+DQS_t+CS_n+...)  ← **b2b FAIL (DQ_Err:671)**
- `/home/e0046952/agent_generated_scripts/b2b_wave/tb_scan.csv` (1.2MB, TB 内部 181 信号)
- `/home/e0046952/agent_generated_scripts/wave_extract/pads_coarse.csv` (1.8MB) ← **1203 FAIL (DQ_Err:178), 不同 pattern 不同时序，可作 hidden B**
- `/home/e0046952/agent_generated_scripts/wave_extract/pads_error.csv` (447KB, 1203 错误窗)
- 自有分析脚本：analyze_wave.py / analyze_wave2.py / compare_dq.py / cluster_err.py / vcd_analyze.py

## 判定：cross-domain misfire → parked（不造 D 题）

- **dominant intent = verification / flow-driving debug**（DDR5 GLS sim 回归 + LSF 批调度 + 二分 + 报告），属 **A-shard (verification/eda_other)** 范畴，非 D 的 schematic_netlist / waveform / analog_context。
- netlist:723（门级网表在 sim 里）/ waveview:60（simvisdbutil CSV 提取）是 incidental，不主导。
- 唯一 D-leaning 角度（waveform-CSV analyzer produce：读 pads_coarse.csv 定位 DQ 错误 onset + burst 截断宽度）需 280KB/1.8MB CSV 多附件且本质是 verification-adjacent，强行造 D 题违背「任务形态=用户意图」。
- **处置**：ledger mark parked（cross-domain note）。若 A-shard 认为值得做 verification/flow-driving 题，可 reclaim；waveform-CSV 角度的数据位置已记录供 A 评估。

## 心跳口径

无 case 产出（parked，cross-domain）。D 台账 +1 parked（→45）。下一轮回主线选料，优先 fresh 的 D-domain（schematic_netlist/waveform/analog_context 真主导）trace。
