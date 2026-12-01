# z2g66 deepread — Timing Stress Waveform Stimulus Analysis

**trace**: 1795747479623_z2g66.messages.json (86 msgs, 525KB)
**user**: e0046686 @ hfeg0plg49, mc=73 (waveview:473/hspice:15/synopsys:44/analog:21)
**domain**: spice_sim (characterization — timing stress flow)

## 用户意图

e0046686 在 AutoSimUni 项目中对 SRAM (CXN4HD1PS128X144M1B1C1R1W1BW1RE1_FS) 做 FineSim 反标 timing stress 仿真。本轮 session 是延续性任务：验证仿真是否成功 + PWL 激励是否正确（修复 BWEB 非单调 bug 后）。

**核心动作**：
1. 用 waveview-fsdb-readerV2-2 skill 从 FSDB (172MB) 读 6 个激励信号 (clk/ceb/web/a/d/bweb) 的波形
2. 分析每个信号的边沿时间、脉冲宽度、单调性
3. 确认 BWEB 修复生效（tbwsf_abs 钳位，355ps 低脉冲，单调无回退）
4. 解码操作序列（loose w1→r1→w0→r0 + tight no_sel/w1/r1/w0/r0 交替）

## 关键技术发现

**仿真状态**：FineSim Successfully Completed at Nov 25 16:42:33，瞬态跑满 60ns，FSDB 6861 时间点。job_info "FAIL no .mt0" 是无 measure 模式下的误判。

**FSDB 波形数据**（msg 53，fscript 读取 9 个信号，6 个有数据）：
- v(clk): 20R/20F, loose 5 周期 (10/20/30/40/50ns, period=10ns, high=5005ps) + tight 16 周期 (50.46ns起, period≈0.46ns, high=190ps=clkh_fixed)
- v(bweb): 16R/17F, tight 段每周期 105ps 高脉冲 + 355ps 低脉冲, **单调无回退** (tbwsf_abs 修复生效)
- v(ceb): 24R/25F, tight 段 active/deselect 交替 (95ps/185ps/180ps 宽度)
- v(web): 16R/16F, tight 段 write/read 交替 (350ps/130ps/480ps 宽度)
- v(a): 15R/15F, tight 段地址变化 (70ps/450ps/380ps 宽度)
- v(d): 15R/15F, tight 段数据变化 (130ps/460ps/335ps 宽度)

**操作序列**：loose w1→r1→w0→r0, tight no_sel/w1/r1/w0/r0 交替

## reframe 评估

**整体非便携**：依赖 live FSDB (172MB) + /rundata 项目树 + FineSim + WaveView fscript + LSF。e0031982 无 e0046686 文件读权限。

**便携内核**：从 FSDB 提取的边沿/脉冲数据 → 波形激励分析器（单调性校验 + 时序参数提取 + 操作序列解码 + spec 合规判定）= 便携 produce GOLD。

与已有 case 区分：
- FsdbReportWriterProduce-001 (r1663): 解析 FSDB dump 写完整报告文件（report writer 内核）
- Die0CaEyeFoldProduce-001 (r1666): 采样波形→眼图折叠+SI 指标（eye fold 内核）
- **本 case**: 边沿/脉冲数据→时序参数提取+操作序列解码+合规判定（timing stress analyzer 内核，不同）

## 附件设计

- **A (visible)**: waveform_A.json (6 信号真实边沿数据) + spec_A.json (时序参数+操作规则) + format_spec.md
- **B (hidden)**: waveform_B.json (不同 SRAM/VDD/周期/操作序列) + spec_B.json + hidden_manifest.json
- SUT 写 analyze_stimulus.py (纯标准库, 读 waveform+spec → report.json)
