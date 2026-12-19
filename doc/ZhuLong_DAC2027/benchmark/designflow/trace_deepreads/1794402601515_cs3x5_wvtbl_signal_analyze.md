# deepread 1794402601515_cs3x5 (deniss @hfhds201, mc163, waveform)

## trace 概要
- 用户 deniss 在 dscqa_sim DDR6 仿真项目，用 waveview-fsdb-readerV2-2 技能读取 finesim .fsdb 信号
- 目标：测 RdEnNBot 等信号的 tr（上升时间）/tf（下降时间）
- FSDB 路径：`/rundata/dscqa_sim/V0/simdir/finesim/dscqaF2/MatrixRun/MatrixRun_Netlist_SpfBA_.../nanospice.Golden008_Perbank_ActWrRd_Dqtoogle_...fsdb`
- 信号全路径：`XI_DDR6TOP_R.XI_Array32GTop_0.XI_Array16G_PSD0.XI_Array2G_PSD0_BGAB.XI_Array2G_PSD0_BGTopX2.XI_Array0p5G_BG0BK0.RdEnNBot`

## 对话流（136 msgs）
1. msg0-21: 用户首次问"读取boxing"，agent 找 FSDB 文件 `/home/deniss/LP6_WAVE/finesim.fsdb`，找 V2-2 脚本位置，未真正执行
2. msg22-39: 用户给出生产路径的长 FSDB，agent 逐层 list_allowed_files 导航到文件（是个 symlink）
3. msg40-58: 环境问题：python-runner 的 Python 3.7 坏了（ModuleNotFoundError: encodings），shell-runner 只能跑 /home/deniss 下的 .sh；PYTHONHOME 指向 Aether Python3.9 污染环境
4. msg59-75: 找到 base reader `waveview_fsdb_reader.py` @ `/home/e0039602/Documents/waveview-fsdb-reader/`；创建 wrapper .sh 清理环境后跑 → WaveView license 不可用（init.tcl 找不到），bsub 也失败
5. msg76-93: bsub 跑起来了但报 `signal not found`；agent 读控制文件发现根因：整个 bank `XI_Array0p5G_BG0BK0` 被 `finesim_ignore` 忽略，所以内部信号（含 RdEnNBot）根本不在 FSDB 里
6. msg94+: 尝试列举 FSDB 信号找正确 hierarchy

## V2-2 分析逻辑（从脚本提取）
- `detect_signal_type`: digital 当且仅当同时在 v_min 和 v_max 附近各 ≥5% 样本驻留且 swing≥0.25V
- digital: detect_edges(25% swing 阈值) → rise/fall 计数; detect_pulses; reference_levels(5%/95% 分位数); level_durations(50% mid 穿越算 high/low 时长); transition_times(rise=25%→75%, fall=75%→25%)
- analog: analog_stats(v_min/v_max/v_mean); zero_crossings(线性插值)
- .tbl 导出格式：`#format table` 注释 + `XVAL sig1 sig2 ...` 头 + 每行 `time v1 v2 ...`（所有信号共享时间网格）

## case 合成（WvTblSignalAnalyzeProduce-001）
- reframe：把 V2-2 的逐信号分析逻辑复刻到 .tbl 导出上（沙箱无 WaveView license，直接用导出的采样点）
- A（可见）：5 信号（3 数字时钟 + 1 正弦 + 1 斜坡），5ns 周期 6 周期 50ps 步长，Vddq=0.92V
- 隐藏 B：7 信号（4 数字时钟 + 2 正弦 + 1 斜坡），8ns 周期 5 周期 40ps 步长，Vddq=1.2V，信号名/规模/电压全不同
- check.py 跑 candidate on B，断言 14 条（4 时钟各 6 条 + ramp 3 条 + 结构 2 条 + 总数 1 条 = 实际 ≥14）
- 纯 stdlib，L0/L1 层

## 重要发现
- r2036/r2037 的"automount 集群级失效"是**路径错误**：cline session 存储为目录 `<sid>/<sid>.messages.json`，不是扁平文件 `<sid>.messages.json`。automount 一直正常。
