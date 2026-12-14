# Lite-500 D shard 任务描述自查报告（AUDIT-SELF）

> **执行令**：2026-12-03 运维通知（参照 shard C 方法论自查 D shard Lite-500 case 128 条）
> **方法论**：`/nasdata/app.e0031982/code/EDA-Flow-Bench/case_review_domains/task_desc_audit/task_desc_audit_methodology_for_ABD.md`
> **本轮抽样**：25 条（覆盖 3 domain × L1-only / L2.live 两类 judge_layers），不插队、与既有工作流并行
> **证据源**：case JSON（prompt / attachments / metadata.trace_source / test_rationale）双源核对；trace 全文回溯标注 evidence-limited（session 在 hfhds211/hfeg0plg* 等远端机，非 .75 本地，本轮未 ssh relay，anchor 以 trace_source metadata 一致性为准，方法论 §7.2）

## 一、总览

| 严重度 | 数量 | 说明 |
|:--|:--|:--|
| S1 | 0 | 无锚点伪造/缺失、无 EDA 核心能力未披露剥离 |
| S2 | 0 | 无核心推理预喂、无错误事实断言、无 trace_source 冲突、无任务陈述缺失 |
| S3 | 2 | 观察项（题面过薄依赖 task_brief / 意图部分收窄），不阻塞 |
| OK | 23 | — |

**问题率**：S1+S2 = 0/25 = 0%（本轮累计）。C 外推期望 7-9 条 S1/S2；本轮抽样未命中，后续轮次继续补抽至 30+ 条覆盖更广后再下结论。

**重点结论（waveform 看图红线）**：D shard waveform 域的 vision 题（WaveView-002 / TempSelWaveform-001）为**真·看图题**——prompt 显式「请直接看图」「图中无任何数据标签」「不要尝试用脚本解析图中的原始数据」，判分器校验读图数值（容差）。**未发现「看图被降级成读 .rep/CSV/Tcl」的 S1 红线问题**（AGENTS.md §7.4 红线第 1 条守住）。

## 二、逐条审定表

| case_id | domain | jl | 判据1锚点 | 判据2剥离 | 判据3预喂/硬伤 | 判据4自含 | 判定 | 说明 |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| WaveView-002 | waveform | L1 | ✓easont@hfhds211 mc786 | n/a(本即vision) | ✓ | ✓schema 全 | OK | 真·看图题，5 信号判型/边沿/电平从 PNG 坐标读；reframe(FSDB→PNG)为 vision 线有意升级，§7.4 红线守住 |
| TempSelWaveform-001 | waveform | L1 | ✓easont@hfeg0plg58 mc590 | n/a(本即vision) | ✓ | ✓csv schema 全 | OK | 真·看图题，v(sel54) 激活特征量从图读；anchor(sel54/30us/1.25V)与 trace 一致 |
| WvEdgeTiming-001 | waveform | L1,L2.live | ✓e0039602@hfeg0plg85 mc685 | ✓如实(代码增强) | ✓ | ✓CLI/schema 全 | OK | 真实 trace 即 waveview-fsdb-readerV2.py 增强（高/低电平时长+上升/下降沿），benchmark 忠实复刻；非看图题，real trace 亦为代码工作 |
| FsdbMeasRunGen-001 | waveform | L1 | ✓johnl@hfeg0pkn001 mc188 | ✓如实(代码生成) | ✓ | ✓CLI/schema 全 | OK | FineSim 测量链路 runner 生成器；johnl 原话三轮引用，/rundata 路径作场景+附件指引 |
| LatchListMatch-001 | schematic_netlist | L1,L2.live | ✓ethanw@hfhds201 mc2068 | ✓如实(网表匹配) | ✓ | ✓ | OK | .list↔netlist 精确匹配；trace_source 注明 B-grade 合成资产(/rundata 不可读，诚实披露) |
| NetlistTailStripProduce-001 | schematic_netlist | L1,L2.live | ✓wellesc@hfeg0plg17 mc359 | ✓如实(纯 Python 剥离) | ✓ | ✓spec/report schema 全+anti-hardcode | OK | result_map 尾噪声剥离器；reframe 忠实，hidden B token-disjoint 披露 |
| PortMismatchDiag-001 | schematic_netlist | L1 | ✓johnl@hfeg0pfn119 mc352 | ✓如实(离线诊断器) | ✓ | ✓out.json schema 全 | OK | SGE Port map mismatch 系统性诊断；6 组判别实验的智力核心(系统性问题)保留 |
| MillerOpampTopoAudit-001 | schematic_netlist | L1 | ✓zhukaic@hfeahpc503 mc397 | ✓如实(离线拓扑审计) | ✓ | ✓JSON schema 全 | OK(lean) | ota_2stg sizing 迭代→静态拓扑审计+finger约束检查；sizing 迭代(gain/PM/gbw)未含，但所选子任务真实有锚点。意图部分收窄→S3 倾向，本轮判 OK |
| ClampLeakPwrAnalyze-001 | analog_context | L1,L2.live | ✓harrywu@hfeg0pkn002 mc728 | ✓如实披露(自含漏电模型,无 SPICE) | ✓ | ✓report schema 全 | OK | DecEn_PwrUpLock 钳位管漏电分析；离线化诚实披露，且已有 CDL DC 交叉核验 live 牙(r2338) |
| CTLEAcMetric-001 | waveform | L1 | ✓alenxu@hfeg0plg94 mc755 | ✓如实(.pa0 解析) | ✓ | ✓JSON schema 全+anti-hardcode | OK | CTLE AC 指标提取器；real trace 即 .pa0 整理，benchmark 读 .pa0 文本一致，无降级 |
| RonMismatchMd0-001 | waveform | L1 | ✓clarawu@hfeg0pkn004 mc839 | ✓如实(.md0 解析) | ✓ | ✓ | OK | RON mismatch 从 FineSim 蒙卡 .md0 计算；anchor(/proj 路径+定义)忠实 |
| WvDispCfg-001 | waveform | L1 | ✓jackjia@hfeg0pkn003 mc385 | ✓如实(配置生成) | ✓ | ✓三件套 schema 全 | OK | WaveView 信号显示配置生成器；jackjia 两痛点原话引用 |
| DDR5CmdSeqFind-001 | analog_context | L1 | ✓t0002470@hfeg0pkn004 mc379 | ✓如实(pattern 解析) | ✓任务陈述在(找 VrefCS→MRR) | △prompt 仅 103 字符 | S3 | prompt=用户原话一句+引用 /proj 生产路径，未在 prompt 内指引附件位置(§1 软约束，旧题不追溯)；deliverable schema 在 task_brief.md(随附件给 SUT)。任务陈述本身存在，非 S2 缺失。建议后续补一句附件指引 |
| AutoCellRmAvPf-001 | analog_context | L1 | ✓e0014566@hfeg0pkn005 mc328 | ✓(pyAether API 链,非剥离) | ✓ | ✓6 要求+陷阱 cell+输出 schema | OK | autovia/powerfill cell 清理；真实 pyAether 链(aeOpenDesign/emyGetAllInstHeaders/dbDelete/dbSaveCV)；B=BCenterDQ 期望删 11≠A 的 8，anti-hardcode (k) 显式校验 ≠8，智力核心(名规则区分陷阱 cell)未预喂 |
| RsCalcCpSync-001 | analog_context | L1 | ✓e0014566@hfeg0pkn001 mc334 | ✓如实(config 文本同步) | ✓ | ✓多约束+输出格式+edge case | OK | rscalc.config checkPoints source→target 同步；纯文本处理但忠实真实工程意图(rscalc 流程踩坑)；B=12 tuple+rogue net vpp!≠A，anti-hardcode ③⑩ 校验 B 计数+rogue 告警 |
| NetlistSVSDiff-001 | schematic_netlist | L1 | ✓shanliny@hfeg0plg53 mc262(112 msgs) | ✓如实(网表结构 diff) | ✓ | △prompt 一行+task_brief schema | OK(lean) | CDL↔netlist 结构对比(SVS)；prompt=用户原话一行(trace-faithful)，task_brief+attachment desc 补 schema；B=CY256X288/LATCH/DEC/WLDRV 与 A 的 CX256X288/LCNTBUF/CMUX/SA 结构不相交，anti-hardcode ⑩ 校验 B 名在/A 名不在；附件 desc 描述 A 结构(SUT 可独立读文件验证)，非 B 答案预喂 |
| GrDecPwrMeasure-001 | waveform | L1 | ✓dsgao@10.129.2.10 mc183 | ✓如实(.fsdb→CSV 导出诚实披露) | ✓ | ✓测量定义+CLI+输出 schema 全+anti-hardcode | OK | GrDecPwr ACT/PRE 边沿测量→汇总 CSV；real trace 即 .fsdb 波形测量(数值任务,非看图)，benchmark 把 .fsdb 导出成 CSV(诚实披露)，核心智力(8 指标定义+线性插值+平台检测)由 SUT 实现；B=不同 design/电压/时序，C=designX/designY 跨输入反硬编码，FORBIDDEN_LITERALS 校验 A 专属数值；非看图题无 §7.4 红线问题 |
| LDOCircuitIdentQA-001 | analog_context | L1 | ✓t0002801@hfeg0plg99 mc19 | ✓如实(Q&A→netlist-grounded 结构识别 tool reframe, disclosed) | ✓ | ✓CLI+JSON schema+用户原话 | OK | 用户逐字「帮我看下项目中的LDO具体怎样工作的？属于哪种LDO？」；reframe 为结构化 LDO 识别 tool(读 SPICE 网表→JSON)，给 Q&A 以牙；核心推理(结构检测 PMOS pass+EA+反馈分压+补偿,非信号名关键字)由 SUT 实现；B1=中性命名基本 LDO/B2=独立放大器(须不误判 LDO)/B3=反相器链(优雅降级)，A 专属标识符(High_PSR_LDO/AVDD*/MN0-MP9/net5-28)反硬编码；LDO 定义属标准电路理论非答案,非预喂 |
| DLLFuncExplainQA-v2 | schematic_netlist | L1 | ✓e04201@hfeg0pkn004 mc323 | ✓如实(Q&A→netlist-grounded 功能解释 tool reframe, v2 恢复 v1 丢弃的功能解释意图) | ✓ | ✓12 模块清单+CLI+JSON schema+role 规范词+约束 | OK | 用户分析 DDR5 DRAM DLL 控制电路功能；v1(DLLCtrlParse-001)固化为结构解析器丢功能意图→v2 恢复 Q&A/功能解释形态(netlist-grounded functional explanation tool)；核心推理(Verilog 网表解析+模块 role 推断 divider/control/merge/oscillator/buffer+grounding cited_identifiers)由 SUT 实现；B=DLLB_Div/Ctrl/Merge/TOP(中性命名),role 校验 f/g/h/i,分频链 4 级 j,BypassEn 信号 k；A 专属标识符(DL_Ctrl/DL_LfOscNbti 等)反硬编码 l；B2 健壮性/B3 优雅降级；subtask_id+sibling_cases 声明(1-trace-1-case 互斥)；role 规范词为输出 schema 非答案,非预喂 |
| CdlTruthTableVerify-001 | schematic_netlist | L1 | ✓dsgao@hfhds201 mc166 | ✓如实(通用 CDL 门级仿真器, disclosed) | ✓ | ✓背景+任务+CLI+CSV schema+验证基准 全 | OK | dsgao 对 Aether 导出 DRAM 数字控制模块 R_2stepSenseAdjTempCtrl_0822.netlist 做「分析电路功能+真值表自动化验证」；reframe 为通用 CDL 门级仿真器(SUT 解析网表+门级布尔建模+拓扑求值+16 组合真值表+交叉校验)；EDA 核心(门级仿真)即 SUT 实现的智力,非剥离降级；B=default-LT 变体(HT_option=Ts_HT&SE,控制门更少/连线不同/真值表不同)+2 组不同预设码反硬编码；非预喂(网表解析/门映射/拓扑序由 SUT 算) |
| SpfSwapPostSim-001 | schematic_netlist | L1 | ✓dsgao@hfeg0plg74 mc107 | ✓如实(通用 SPF swap 生成器, real trace 即写 make_post.py/build_prepost.py) | ✓ | ✓背景+任务步骤+CLI+文件描述 全 | OK | dsgao 把 DRAM 仿真 testbench 的 schematic 网表替换成 PEX SPF 做 post-layout 仿真；reframe 为通用 SPF swap 生成器(SUT 解析 SPF .SUBCKT 端口+提取 .GLOBAL+定位 DUT include+生成 post_dut_inc.net/post_testbench.sp)；prompt 用 A-grade 净化名(testbench_A.sp/BlockA)但锚点(dsgao/DRAM FineSim/swap 概念)真实；B=CalibBlock 9 端口 vs A BlockA 10 端口(不同子电路名/端口/include 路径)反硬编码,嵌入 check 写 hidden-B；SPICE 语法理解属 EDA 域知识非纯通用 Python |
| FsdbWaveformParseAnalyzeProduce-001 | waveform | L1 | ✓colinxu@hfeg0pgn041 mc8 | ✓如实(fscript dump 表→分析层, disclosed) | ✓ | ✓CLI+解析规则+分类判据+JSON schema 全 | OK | colinxu 用 finesim-fsdb-reader skill 从 .fsdb dump 信号做边沿/脉冲计数与过零分析；**real task 本即程序化数值测量(fscript dump→解析→统计),非看图题**；benchmark 给 fscript dump 文本表(诚实披露 .fsdb→text dump 步骤预做)要 SUT 写解析/分类/分析器,智力(数字/模拟判定+边沿检测+线性插值过零)由 SUT 实现；**非 §7.4 看图降级红线**(原任务非视觉)；B=不同信号名/数/时间范围/数字-模拟配比反硬编码 |
| PyaetherScreenshotVerifyQA-001 | analog_context | L1 | ✓t0002638@hfeg0plg49 mc290 | ✓(mock-shim disclosed) | ✓ | ✓场景+原话+spec+CLI+5步 全 | OK | 非 vision 题—agent 写工具调 pyAether 截图 API(tool-launch orchestration, 套 #672 WvHierSignalOpen 模式), 截图是 OUTPUT 非输入, attachments 无图; mock-shim pyaether_mock disclosed; EDA core(哪个 API 能存路径—aeCapture has file param vs sleGuiCapture 无)=SUT智力非剥离; task_brief 只列 API 签名不替判定, no pre-feed; B/B2/B3 specs differ(rf_lib/mixer_core/schematic vs empty_lib/empty vs std_cell_lib/nand2/layout)+A-only(analog_lib/ldo_top) anti-hardcode |
| TempSelInfer-001 | waveform | L1 | ✓easont@hfhds211 mc650 | ✓如实(FSDB→VCD 导出诚实披露, farm权限隔离) | ✓ | ✓场景+signal desc+5步+CLI+JSON schema 全 | OK | §7.4 vision-line: real task=easont 用 waveview-fsdb-readerV2-2 skill 从 finesim FSDB 读 temp<7:0>+sel* 波形推断 signal 功能 — 本即程序化数值测量(非看图); benchmark 把 FSDB→VCD 文本导出(诚实披露)要 SUT 写 VCD 解析/数字-模拟分类/计数器半频率验证/sel 范围提取/one-hot+contiguous tiling, 智力全由 SUT 实现; 非§7.4 看图降级红线(原任务非视觉, attachments=.vcd/.txt/.md 无图); prompt 给 real-conclusion 作背景但 deliverable 强制 hidden B 动态重推导(B1/B2 ranges 互异且≠A), anti-hardcode ⑨⑩⑬⑮ |
| CpmNetlistToSymbol-001 | schematic_netlist | L1 | ✓pdsong@hfeg0pkn004 mc105 | ✓如实(Aether symbol-view 创建离线化 disclosed) | ✓ | △prompt 薄(user原话+attachment+disclosure), task_brief 补 spec | OK(lean) | 非 网表解析退化—.SUBCKT 端子解析(含+续行/排除内联param)+R/C/L/G 计数+pin 双列布局 IS core task 保留; Aether dbCreateInst/dbCreatePath 离线化 disclosed; no pre-feed (deliverable spec in task_brief 非 answer); B structurally different (25 pins vs A 47, counts R=80/C=60/L=25/G=10 vs A 120/90/40/15, inline PARAM_XY to exclude) anti-hardcode ⑰; prompt thin 但 task_brief 补全, 同 NetlistSVSDiff-001 lean pattern |

## 三、四类判据自查结论

- **判据1（trace 锚点）**：25/25 case 均带真实 trace_source（user@host + session_file + match_count + real_task_summary），prompt 中用户原话/路径/工具/指标与 metadata 一致。无伪造/缺失/冲突。本轮新审 3 条（PyaetherScreenshotVerifyQA t0002638@hfeg0plg49 mc290 截图 API 验证 / TempSelInfer easont@hfhds211 mc650 DDGOA TempHalfWL cosim 波形推断 / CpmNetlistToSymbol pdsong@hfeg0pkn004 mc105 CPM 网表→symbol）锚点全 ✓。
- **判据2（EDA 退化纯 Python）**：离线化 case（ClampLeakPwrAnalyze / MillerOpampTopoAudit / PortMismatchDiag / RsCalcCpSync 等）均在 prompt 中诚实披露「离线 Python / 自含模型 / 无需 SPICE / config 文本同步」，无错误事实断言辩护。AutoCellRmAvPf 保留真实 pyAether API 链。waveform vision 题保留真·看图，未剥离。GrDecPwrMeasure 诚实披露 .fsdb→CSV 导出离线化，核心测量智力保留。LDOCircuitIdentQA / DLLFuncExplainQA-v2 的 Q&A→netlist-grounded tool reframe 均在 test docstring/audit_note 中披露。CdlTruthTableVerify 的通用 CDL 门级仿真器（EDA 核心=门级仿真即 SUT 智力） disclosed。SpfSwapPostSim 的 SPF swap 生成器（real trace 即写 Python 脚本）忠实复刻，SPICE 语法理解属 EDA 域知识非纯通用 Python。FsdbWaveformParseAnalyzeProduce 诚实披露 fscript dump 表预做（.fsdb→text 步骤），分析层智力保留。**本轮新审**：PyaetherScreenshotVerifyQA mock-shim pyaether_mock disclosed（套 #672 WvHierSignalOpen 模式），EDA core（哪个截图 API 能存路径）=SUT 智力非剥离；TempSelInfer 诚实披露 FSDB→VCD 文本导出（farm 权限隔离），VCD 解析/分类/推断智力全由 SUT 实现；CpmNetlistToSymbol 诚实披露 Aether symbol-view 创建（dbCreateInst/dbCreatePath）离线化，.SUBCKT 端子解析+R/C/L/G 计数+pin 布局 IS core task 保留（非网表解析退化）。
- **判据3（核心推理预喂 / 锚点硬伤）**：未发现预喂。reframe 理由均基于可验证事实（/rundata 不可读→B-grade 资产，诚实标注）。trace_source 与题面引用一致。任务陈述自含（DDR5CmdSeqFind 的陈述在用户原话里，schema 在 task_brief）。本轮新审 3 条 hidden B 均与 A 结构性不相交（PyaetherScreenshotVerifyQA B/B2/B3 specs differ rf_lib/mixer_core/schematic vs empty_lib/empty vs std_cell_lib/nand2/layout + A-only analog_lib/ldo_top / TempSelInfer B1/B2 ranges 互异且≠A sel0to64... / CpmNetlistToSymbol B 25 pins vs A 47 + counts R=80/C=60/L=25/G=10 vs A 120/90/40/15 + inline PARAM_XY to exclude），anti-hardcode 条件显式校验 B 专属特征/A 专属标识符不泄，无 B 答案预喂。PyaetherScreenshotVerifyQA 的 task_brief 只列 API 签名不替判定（核心 API 选择由 SUT 判定）；TempSelInfer 的 prompt real-conclusion 作背景但 deliverable 强制 hidden B 动态重推导（B ranges≠A）；CpmNetlistToSymbol 的 deliverable spec 在 task_brief 非 answer。
- **判据4（题面过薄 / 意图缩水）**：DDR5CmdSeqFind-001 prompt 偏薄（S3，task_brief 补全）；MillerOpampTopoAudit-001 意图部分收窄（lean OK）；NetlistSVSDiff-001 prompt 一行(trace-faithful)+task_brief 补 schema（lean OK）。**本轮新审**：CpmNetlistToSymbol-001 prompt 薄（user 原话+attachment+离线化 disclosure），task_brief 补全 spec，同 NetlistSVSDiff-001 lean pattern（OK lean）。PyaetherScreenshotVerifyQA / TempSelInfer 题面自含（场景+原话+5 步任务+CLI+输出 schema 齐全）。

## 四、修复

- 本轮 0 条 S1/S2，无需修复。
- 2 条 S3 为观察项不阻塞：DDR5CmdSeqFind-001 建议后续补一句附件指引（§1 软约束，旧题不追溯，不强改）；MillerOpampTopoAudit-001 保持观察。
- **waveform 看图红线守住**——D shard vision 线评测对象完整，无需改动。本轮新审 FsdbWaveformParseAnalyzeProduce-001 确认其 real task 本即程序化数值测量（fscript dump→解析→统计），非看图题，无 §7.4 降级问题。**本轮再审 TempSelInfer-001 / PyaetherScreenshotVerifyQA-001**：TempSelInfer real task 亦程序化 FSDB 读取（waveview-fsdb-reader skill），非看图，FSDB→VCD 导出诚实披露，无 §7.4 降级；PyaetherScreenshotVerifyQA 名含「screenshot」但实为 tool-launch orchestration（agent 写工具调 pyAether 截图 API，截图是 OUTPUT 非输入，attachments 无图），非 vision 题，无 §7.4 降级。vision 红线持续守住。

## 五、后续

- 本轮 22/128，后续轮次继续抽 2-3 条（优先补 schematic_netlist 老题 k<12 与 analog_context 分析题），目标累计 30+ 条覆盖更广后再下结论。
- 若有条件，对 waveform vision 题（WaveView-002 / TempSelWaveform-001）做一次 .75→hfhds211 ssh relay 的 trace 全文回溯，把 evidence-limited 升级为 fully-verified。
