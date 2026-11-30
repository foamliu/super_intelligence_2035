# r1582 池复验轮 — wenjiez/3vo8k deepread + r1581 first-keyword 滤波 false-negative 分析（2026-11-30）

## 候选身份
- session: `1795589505065_3vo8k`
- user: `wenjiez`
- host: `hfeg0pfn119`
- match_count: 72
- keywords (from scan): hspice:77 / schematic:239 / netlist:217 / analog:42 / mosfet:3 / transistor:2 / bandgap:1 / aether:1
- trace file (world-readable on .75): `/home/wenjiez/.cline/data/sessions/1795589505065_3vo8k/1795589505065_3vo8k.messages.json` (385367 bytes, 40 msgs)
- scp hfeg0pfn119 → /tmp RC=0

## r1581 first-keyword-dominant 滤波如何漏掉 3vo8k（FALSE NEGATIVE）

r1581 池体检/选料轮（见 `r1581_pool_exhaustion_check.md`）的 B-spice dominant 过滤条件：
> first keyword ∈ {hspice/finesim/spectre/ngspice/spice/simulator/custom_sim}, mc≥5

3vo8k 的 scan keywords 第一项是 `schematic`（:239），其后才是 `netlist`(:217) / `hspice`(:77)。因此 first-keyword-dominant 滤波直接将其归入 "schematic-dominant 非 B"（C/A 域），从未进入 B-spice 候选池。

但深读 trace 内容证明这是 **false negative**：
- 用户实际调用的 DomainSkill 是 `sim-sp-gen`（spice 仿真 stimulus deck 生成器），而非 schematic/layout skill
- 用户提供的输入文件是 Vad2BIRef testbench 的 netlist（`/proj/dscqa/V0/workdir/wenjiez/simulation/wenjiez_Vad2BIRef_tb_schematic_ALPS/netlist`，run_dir 映射 `/rundata/dscqa/V0/simdir/finesim/...`）
- assistant 真正执行的工具调用是 `run_approved_command` 跑 `run_netlist_checks.py`（HSPICE/FineSim 静态 netlist 检查），并选了 Monte Carlo transient 模式
- 整个 trace 的核心任务是 **HSPICE/FineSim Monte Carlo .sp deck 生成**，schematic/netlist 关键词只是 testbench 文件名/路径带来的副作用（路径含 `schematic_ALPS`、文件名含 `netlist`）

### 方法论修正
池筛选不能仅看 scan summary 的 first-keyword dominance，必须 **peek 实际 trace 内容/意图**（用户命令动词如 `sim-sp-gen`、assistant tool_use 的实际命令、所选 sim 模式），才能正确判域。first-keyword 是必要初筛但非充分判据。

## trace 实际内容（40 msgs 深读）

### 用户任务上下文
- DUT: `AG_Vad2BIRef`（带隙基准电压参考，dual-domain）
- 顶层相关 cells: `AG_GlbBiasGenLoc`, `AG_Vad2BIRef`, `AG_Vad2BIRefAmpCore`
- 电源域: vdd1!(1.8V) / vcc!(1.025V) / vss!(0V)
- 用户在 Aether 内打开 Vad2BIRef testbench schematic，调用 `sim-sp-gen` skill 想生成 Monte Carlo transient .sp deck

### assistant 执行流程
1. 读 Vad2BIRef testbench netlist（路径见上）
2. 调用 `run_netlist_checks.py` 跑 R1-R6 静态 netlist 检查
3. exitCode=0，stdout 49KB（sha256 a3e05b20d95e5ce482dad69637777c58940f70841268df4689061c2235adf31f）
4. 询问用户 custom PVT path 选择
5. **session 在 msg 39 中断**（用户未回答 PVT path，trace 末尾停在 Q&A）—— **没有任何 .sp deck 被实际生成**

### R1-R6 检查报告要点（trace 嵌入的 stdout）
- R4 (spare-shortage): 16 项，最差 `invVx4` need 27
- R6 (op-amp dummy): 1 项 shortfall —— `AG_Vad2BIRefAmpCore` symload `XMM6`/`XMMP3` dum=0，need≥4

## 为何不合成 case（裁决记录）

### 障碍 1：trace 不完整
session 末尾停在 PVT-path Q&A，**核心 deliverable（.sp Monte Carlo deck）从未生成**。trace 唯一完成的真实 artifact 是 R1-R6 静态 netlist 检查报告（49KB stdout）。

### 障碍 2：netlist 不可读
sim workdir `/rundata/dscqa/V0/simdir/finesim/workdir/wenjiez/simulation/wenjiez_Vad2BIRef_tb_schematic_ALPS/` 在 .75 上 EACCES（ls/cat 全部 permission denied）。netlist + 报告文件无法直接访问，只有 trace 嵌入的 stdout 可用。

### §4 质量门风险评估
仅凭 R1-R6 静态报告合成 produce case：
- 判分会 tautological（重跑 run_netlist_checks.py 即得同报告，无独立计算空间）
- 缺 .sp deck / 缺 netlist 文件 → visible A 数据单薄，难撑 ≥8 独立断言 + ≥2 negative + §4.9 anti-hardcode 三件套
- 违反任务书「不强凑 weak/dup case」红线

### 裁决
claim + park 3vo8k，留 note 记录 false-negative + 不可读根因。**本轮 0 case**（pool-reverify 轮，可接受）。重访条件：
- (a) netlist sim workdir 在 .75 变为可读
- (b) 新 scan 产 wenjiez 更新的 sim-sp-gen session（含完整 .sp deck）

## 池状态影响

r1581「B-spice NEW-user fresh 池彻底枯竭」结论需修正：
- 严格 first-keyword-dominant 滤波下确实枯竭（除 jinyuli mc6）
- 但该滤波有 false negative（3vo8k 这类 first-keyword=schematic 但实为 sim-sp-gen 的）
- **真正的池状态**：first-keyword-dominant 池枯竭，但「peek-content B-spice 池」仍可能有零星候选，需要更宽的初筛 + 内容 peek 二次确认才能产出。下轮若仍要找 NEW-user fresh，应改用 broader hspice-present 初筛 + trace content peek 二次判域，而非依赖 first-keyword dominance。

## 产出
- ledger: `trace_ledger_B.tsv` 行 1849 (1795589505065_3vo8k, wenjiez, hfeg0pfn119, mc72, spice_sim, parked, note 见上)
- 本 deepread 笔记
- MEMORY_DESIGNFLOW_B.md r1582 round line（0 case pool-reverify + false-negative 记录）
- WAITING: 0
