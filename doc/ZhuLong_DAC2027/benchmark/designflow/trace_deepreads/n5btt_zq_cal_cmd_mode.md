# Deepread: n5btt — xflin ZQ_1DP calibration command-mode patch

- session: `1796383159008_n5btt.messages.json` (76 msgs, 388KB)
- user: xflin (Lin Xiaofeng, E0038433, PDC/DE-DDR/Design-DT3/DT9/DT9b) @ hfeg0pkn002 (10.129.2.11)
- match_count: 128 (netlist:253 schematic:209 hspice:128 spectre:1 pyAether:1)
- domain: spice_sim
- trace_source: real

## User intent (evolved)

1. U[0]: "我在做电路仿真，请帮我看看 ZQTX 这个信号为什么是周期性脉冲的，我想只让他触发一次，我该找哪几个信号呢？" (cwd: `/proj/dfvrt/V0_CMOS/workdir/xflin/simulation/ZQ_1DP/hspiceD/schematic/netlist/netlist`)
2. U[37]: sim file = `/rundata/dfvrt/V0_CMOS/simdir/finesim/workdir/xflin/simulation/ZQ_1DP/hspiceD/schematic/netlist/sim_DP/sim_1DP.sp`; 激励 ZQCalStart=0, ZQTx/ZQRX 短接
3. U[54]: "我现在想变成命令模式，发送开始也就是 start，他才开始校，然后 ZQtx 只触发一次" ← **最终意图 = 修改 sim_1DP.sp 切换到命令模式 + 单次触发**

## Assistant produce

- 分析 netlist (6295 行) ZqCalibrateIP 状态机: ZqTxO = ~net188 = ~~net198, net149 传播; 顶层 `XI_ZqM6IPTop_162` (line 6291) 端口 MdZqMode 连 `cm0_io_ZqMode`.
- 根因: `MdZqMode=0` (line 108 `vMR28<5> cm0_io_ZqMode 0 pwl(0 0)`) → background 模式 → 周期重触发; `ZqCalStart=0` (line 89) → 命令路径不触发.
- 交付: `sim_1DP_cmd_mode.sp` (经 make_patch.py 生成, copy_sp.py 复制到 /rundata), 2 处修改:
  - MdZqMode: `vMR28<5> cm0_io_ZqMode 0 pwl(0 0)` → `vMR28<5> cm0_io_ZqMode 0 dc=pvcc` (命令模式)
  - ZqCalStart: 改成一次性脉冲 (start 触发单次校准)

## 可判分性 (理论)

L2.live spice_sim 候选: deliverable=修改后的 sim_1DP.sp; check_live 跑真 HSPICE on (netlist + 修改后 .sp) 断言 ZQTX 只触发一次 (非周期). ≥8 conds 可构造 (MdZqMode 行/ ZqCalStart 单次/ 无其它改动/ SPICE 语法合法/ HSPICE 干净/ ZQTX 单脉冲/ 无周期重触发/ ZQRX 短接保留).

## ⛔ Park 原因 (prod-coupling + file-not-recoverable)

- netlist (6295 行) + sim_1DP.sp 在 `/proj/dfvrt/` + `/rundata/dfvrt/` (生产路径, e0031982 ssh perm-denied).
- trace 内 `read_files` tool_results 全部 policy-stripped empty (text_len=0) — 文件内容未持久化进 messages.json (IP redaction).
- 仅有 grep 片段 (~48KB netlist snippets) + assistant 引用的 3 行 sim_1DP.sp (line 86/89/108), 不足以忠实重建可移植 attachment.
- 无法 self-contained → SUT 沙箱访问不了 /proj/dfvrt, 需附件包作业但附件不可得.
- 同 2vqsp/orx9y/zj3zh park 模式. **Viable L2.live case 但 prod-coupling 阻断, park.**

## 结论

r2024: n5btt parked (prod-coupling + file-not-recoverable). 这是 r2015 "top9-14 parked" 扫描中漏掉的一个 (95zls 也漏, 见 MEMORY). 真实意图合法 (debug-Q&A → produce 修改 .sp, 2026-11-15 令允许), 但生产文件不可恢复.
