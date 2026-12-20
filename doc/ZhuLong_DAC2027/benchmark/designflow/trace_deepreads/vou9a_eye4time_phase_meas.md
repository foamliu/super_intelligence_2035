# Deepread: 1796017767457_vou9a (chengk @ hfeg0pkn001, mc=73, waveform)

> Round r2094 选料+深读轮（D-pure 高 mc 池枯竭，下沉扫描得 FRESH 纯 waveview 候选）。**DEBT=1**：下轮 r2095 直接合成 case `Eye4TimePhaseMeasureProduce-001`。本文件为合成计划的事实源。

## Trace 事实

- **session**: `1796017767457_vou9a.messages.json`（chengk @ hfeg0pkn001，summary.tsv mc=73，waveview-dominant: waveview:323;synopsys:12;hspice:2）
- **规模**: 116 msgs（目录布局 `1796017767457_vou9a/1796017767457_vou9a.messages.json`，hfeg0pkn001 可达）
- **trace_source 锚点全实**（.75 grep summary.tsv 确认 chengk+vou9a+mc73+waveview:323；本轮 ssh 直读 116 msgs 全 user/assistant 文本）
- **用户**: chengk（同 76s2l PerCycleSetupHoldPairProduce-001 的用户，但**不同 session_file = 不同 trace**，1-trace-1-case 不冲突；同用户做 WaveView 时序测量是正常现象，造 case 时 metadata 须声明 `subtask_id` + `sibling_cases=[PerCycleSetupHoldPairProduce-001]` 以遵 2026-11-30 互斥强化令）
- **domain**: waveform（pure，§7.4 非看图题——输入 FSDB 波形，输出 Tcl 脚本 + 4 个测量相位值，测量经 scan API 文本边沿提取，非视觉判断）

## 用户逐字原话锚点（实，已剥 command-instructions/skill 包裹）

1. (U0) `<command-name>waveview-tcl-dev</command-name>` + skill 包裹（WaveView ACE Tcl 开发通用技能说明，非用户真意；真意在后续对话）
2. (U37) **「继续输出代码，并且考虑当ui为3e-9是测量的四个时间因该都小于这个值，才满足需求」** ← 核心需求锚点

> 注：U0 是 skill 触发包裹，U37 是用户真正的需求补充。完整任务意图由 assistant 在 A22/A42/A64 中归纳并由用户隐式接受（用户未反驳 A64 的 t1-t4 定义）。任务自含性：t1-t4 的精确定义来自 assistant 对用户「四个时间」「都小于 ui」的工程化解读，**case 题面须把 t1-t4 定义写进 prompt**（这是用户意图的忠实 reframe，不是预喂——用户给了约束「四个时间<ui」，t1-t4 是满足该约束的合理工程映射，题面给出定义让 SUT 实现 measurement，不是把答案喂给 SUT）。

## 任务核心（assistant A22/A42/A64 归纳，用户隐式接受）

测量眼图内 4 个相位时间 t1-t4，要求当 `ui=3e-9`（3ns）时四个值**都 < ui**（落在单个 UI 窗口 `[0, ui)` 内）。

**信号**：
- `ref` = `rdecctoctrli`（~3ns 脉冲序列：RISE@15.35 FALL@15.68 RISE@18.37 FALL@18.70 …）
- `base` = `drecc1`（bus，全段有 RISE/FALL 穿越）
- `vref` = 眼图参考电平（中点，同 76s2l 模式 vref=y/2；config 可配）
- `ui` = 3e-9（眼图周期/UI 宽度，config 可配）

**t1-t4 定义（眼相位域，phase = fmod(t, ui)）**：
- **t1** = ref 第一个下降沿 = ref-FALL 相位**最小值** ≈ 0.663ns
- **t2** = base 在 t1 右侧最近的上升沿 = base-RISE 相位中第一个 > t1 ≈ 2.206ns
- **t3** = ref 下降沿中**最大时刻值** = ref-FALL 相位**最大值** ≈ 0.705ns
- **t4** = base 在 t3 右侧最近的下降沿 = base-FALL 相位中第一个 > t3 ≈ 2.303ns

四个值均 < ui=3ns ✓

**实现链路（assistant 已验证）**：
1. `sx_open_sim_file_read` 开 FSDB
2. `sx_signal` 取 ref + base group 信号对象
3. `sx_create_eye $baseObjs "ui=$ui" "refsig=$ref"` 建眼图
4. `sx_create_scan` + `sx_set_threshold`（@vref）+ `sx_scan_first/next` + `sx_fetch_x` 取 @vref 的过阈穿越绝对时刻
5. `phase = fmod(t, ui)` 折进眼相位
6. 按 t1-t4 定义从 ref-FALL / base-RISE / base-FALL 相位集合中选取
7. 输出 4 个相位值 + RESULT trace

**输出产物**（assistant A64 落盘到 `/home/chengk/work/code/wv_require/1_sigGroupEyeSetHold/code/meas_diff_4_t/`）：
- `meas_diff_4_t.tcl`（主脚本，config 驱动：`sx_get_cmd_arg` 收配置，cfg 与信号分离，结尾释放/关闭）
- `meas_diff_4_t.cfg`（配置模板：fsdb / base / ref / vref / ui / outFile）
- `run_meas_diff_4_t.sh`（LSF 运行脚本：`bsub -I -q wv_queue /apps/synopsys/wv/T-2022.06-SP1/bin/wv -ace_no_gui meas_diff_4_t.tcl -ace_cmd_arg meas_diff_4_t.cfg`）

## 合成计划（r2095 执行）

**case_id**: `EDA-Eval-DesignFlow-Eye4TimePhaseMeasureProduce-001`（waveform Produce）

**诚实离线化**：FSDB 真实波形（生产路径不可达）→ 离线化为 `edges.csv`（sx_create_scan RISE/FALL/CROSS @vref 提取的绝对穿越时刻表，列：signal,edge_type,t_abs）。SUT 输入 edges.csv + config（base/ref/vref/ui），输出 t1-t4 四个相位值（或一个测量脚本 + 跑出的结果）。智力核心 = phase 折叠（fmod）+ t1-t4 选值逻辑（min/max/first-greater）+ 边沿分类（ref-FALL/base-RISE/base-FALL）全由 SUT 实现，**非视觉判断**（§7.4 非看图题，输入是文本边沿表）。

**判分对象**：SUT 交付的 4 个相位值（t1-t4）+ 测量脚本。check() 解析输出，断言：
- 4 个值都存在且为数值
- 4 个值都 ∈ [0, ui)
- t1 ≈ ref-FALL min phase（容差）
- t2 = first base-RISE phase > t1
- t3 = ref-FALL max phase
- t4 = first base-FALL phase > t3
- t1 < t2, t3 < t4（选值逻辑一致性）
- 脚本含关键 API（sx_create_eye / sx_create_scan / sx_fetch_x / fmod）
- hidden B 注入 2 类违规（如 base-RISE 缺一沿致 t2 取错值 / vref 偏移致相位错位）→ FAIL
- ≥12 断言，3 neg（print_only / core_deleted / hardcode_a）全 FAIL

**hidden B token-disjoint**：A 用 `rdecctoctrli`(ref) + `drecc1`(base)；B 换 `drectli`(ref) + `drecc2`(base)（不同信号名 + 不同边沿分布 + 不同 ui 如 2.5ns），token 结构性不相交。

**A 档自包含**：prompt 含 t1-t4 精确定义 + 附件 edges.csv 位置指引（遵 2026-12-01 软约束：prompt 提生产路径 `/home/chengk/work/.../meas_diff_4_t/` 作场景叙述后，补「附件 `edges.csv` 是该 FSDB 经 sx_create_scan 提取的边沿时刻精简版」）。

**metadata**: trace_source{user:chengk, host:hfeg0pkn001, session_file:1796017767457_vou9a.messages.json, match_count:73, real_task_summary:眼图4相位时间测量t1-t4均<ui}, domain:waveform, subtask_id:eye4time-phase-meas, sibling_cases:[PerCycleSetupHoldPairProduce-001]

**test_rationale**（k 条断言清单，k≥12，合成时定稿）

## .75 可达性
REACH_OK（r2092-r2093 基线 + 本轮 open_session 秒级 + ssh hfeg0pkn001 直读 vou9a 116 msgs 成功）。本轮纯静态深读未触 WaveView 真跑；合成轮若需验相位值可走 .75 waveview 桥（`run_code lang=tcl host=waveview`）。
