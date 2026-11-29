# 9erb8 · 眼图波形切片 + CSV 产出 · 深读笔记

## Trace 溯源
- session: `1795517202787_9erb8.messages.json`
- user: yy1chen · host: hfeg0plg05 · match_count: 8 · domain: waveform
- 23 msgs / 297KB · 2026-11-24 (ts 1795517203300)

## 用户真实意图 (U0 原文)
> /proj/drjoa/V0/workdir/yutongy/simulation/Eye_waveform/SPF/temp-40ff/OUT，这个路径下有一个眼图的原始波形文件,比特速率是3.2G。UI=1/比特速率=312.5ps。从原始波形的第1835ps开始切片，每隔0.5UI切一次，每个切片的长度为1个UI，请按照 WaveView 软件眼图的生成原理完成波形切片，根据边沿触发对齐原理，将所有截取到的波形片段的局部时间轴统一映射并对齐到 [0, 1*UI] 的公共参考区间内。画出其对应的眼图。并把处理后的我能自己进行眼图绘制的数据以csv格式在相同路径下新建一个文件夹保存下来，csv文件中第一列是横坐标时间，后面的每一列是每一个切片对应的电压。

## 核心任务
眼图（eye diagram）生成：从原始仿真波形文件中，按指定参数切片 → 边沿触发对齐 → 输出 CSV（第一列时间，后续每列一个切片的电压），供用户自行绘制眼图。

## 关键参数
- 比特速率: 3.2 Gbps → UI = 312.5 ps
- 切片起点: 1835 ps
- 切片步长: 0.5 UI = 156.25 ps
- 切片长度: 1 UI = 312.5 ps
- 对齐方式: 边沿触发对齐，映射到 [0, 1*UI]

## 原始波形文件格式 (agent 探查结果)
- "Custom WaveView" 表格格式：时间(秒) + 电压，每行一个采样点
- 60001 个采样点，t = 0 → 60000 ps（6e-08 s），均匀 1 ps 步长
- 电压范围: vmin ≈ -0.0229 V（负过冲），vmax ≈ 1.1147 V
- 稳态低电平 ≈ 0.00013 V，稳态高电平 ≈ 1.0999 V，中阈 ≈ 0.55 V

## 切片数学
- 切片起点序列: 1835, 1835+156.25, 1835+2*156.25, ...
- 最后一个切片要求 start + 312.5 ≤ 60000 → start ≤ 59687.5
- 切片数: floor((59687.5 - 1835) / 156.25) + 1 = floor(57852.5/156.25) + 1 = 370 + 1 = **371 个切片**
- ⚠️ 156.25ps 步长非整数，1ps 采样 → 切片起点不在采样点上 → 需插值或就近取点
- ⚠️ 312.5ps 长度非整数 → 切片端点也不在采样点上

## Agent 行为流
1. list_allowed_files 探查路径 → 发现 /proj/drjoa/V0/ 映射到 /rundata/sim_drjoa/drjoa_verify/finesim/workdir/
2. 发现已有 3 个先前尝试目录: eye_csv_2bit_raw_1ps / eye_diagram_csv / eye_csv_1UI_window（参数匹配）
3. read_files 读 OUT 文件 → 大文件（50000+行），Custom WaveView 表格格式
4. 写 inspect_wave.py → run_approved_command 执行 → 确认 60001 samples, 0→6e-08s, 1ps step, vmin/vmax
5. ask_question 问用户"边沿触发对齐"具体定义（3 选项）→ **session 在此截止，用户未回答，任务未完成**

## 关键歧义（agent 识别）
"边沿触发对齐"有 3 种标准做法，agent 询问用户：
1. 整段波形时钟/相位恢复：窗口仍从 1835ps 起切，再检测全局数据边沿统一平移
2. 逐切片边沿对齐：每个切片各自检测过阈边沿，独立平移到固定位置
3. 触发起点锚定首条边沿：以 1835ps 后第一条过阈边沿为原点

→ benchmark 合成时须**选定一种**精确定义（推荐选项1：全局相位恢复，最符合 WaveView 原理且可独立验证）

## Reframe 方案（拟）
spec-JSON 驱动纯 Python eye_diagram_slice.py(spec.json→report.json) LIVE-NA judge[L0,L1]
- 剥离 WaveView/.tr0/二进制波形 I/O，纯结构化时间-电压采样对 + 参数化切片判分
- 输入 spec.json: { waveform:{n_samples, t_step_ps, voltages:[...]} OR {gen:{seed,bit_pattern,...}}, params:{bit_rate_gbps, ui_ps, slice_start_ps, slice_step_ui, slice_len_ui, align_method, v_thresh}, }
- 输出 report.json: { n_slices, time_axis_ps:[...], slices:[[v,...],...], slice_starts_ps:[...], align_offsets_ps:[...], determinism_md5 }
- A visible spec_A.json / hidden-B spec_B.json token-完全不相交（不同 seed/不同 bit pattern/不同参数）
- 核心 R1 切片数 R2 切片起点序列 R3 时间轴 [0,312.5] R4 每切片电压数组长度 R5 边沿对齐偏移 R6 CSV 结构(第一列时间+后续列电压) R7 中阈/稳态电平 R8 determinism_md5
- 需生成真实波形: PRBS 驱动的 NRZ 波形（seed → bit 序列 → 每bit 占 UI 个采样点 + 升降沿 + 抖动），保证可复现

## 状态
- deepread 完成，合成待下一轮（DEBT: 1 deepread 未合成）
- claim 已登记台账
