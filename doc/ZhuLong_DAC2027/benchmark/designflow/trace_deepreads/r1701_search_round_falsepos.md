# r1701 搜索轮：top-150 D 域候选开采 · 5 false-positive 记录

**Scan**: /home/t0002965/log/ssh_eda_search_20261129_074602/summary.tsv (.75 hfhds201)
**方法**: cand.awk (D 域关键词 mc>=5) → top-150 unique → 4-shard 台账逐条 grep 去重 → tools 列(真实工具调用)筛查 produce 证据 → 候选 scp messages.json 深读 user_input
**结果**: top-150 池中 mc>=10 的强候选经深读全部为非 produce 任务，5 条 false-positive 已 park 入 D 台账

## 5 条 false-positive（已 park，含 reject 理由）

### 1. 1795166421741_1lqep — chuanqiz@hfeg0pnd001 mc32
- keywords: virtuoso:236;netlist:72;.cdl:39;schematic:38 / tools: 192 virtuoso 72 netlist 35 schematic 10 cellview 5 dbCreateRect
- **reject**: Q&A/explanation session。user 问「逐行解释 preinst.pl」「skill-creator 怎么用」「virtuoso-cli skill 三层分得对不对」。245 netlist 工具调用全是 read 来解释，非生成。无 deliverable。

### 2. 1793944646737_eb49z — chuanqiz@hfeg0pnd001 mc213
- keywords: verilog:969;analog:636;netlist:245 / tools: 245 netlist 8 schematic 2 hspice 1 cellview
- **reject**: Q&A/analysis session。user 问「分析 dejoa 目录各文件作用」「wrrd_sequence 用例如何实现」「top.sv 614 行啥意思」「hcells_merge_CVPS 什么错」。netlist 工具调用全是 read 解释 dejoa verilog 验证环境。无 deliverable。（supersedes r611 ssh-timeout park note）

### 3. 1794987555129_579yv — adaml@hfhds201 mc162
- keywords: schematic:602;virtuoso:346;lvs:245;calibre:174 / tools: 578 schematic 287 virtuoso 162 calibre 104 cellview 79 netlist 7 dbCreateInst
- **reject**: skill-optimization meta-work。user 调 virtuoso-sch-editor skill 打开 TSPC_RVT schematic 截图，再调 ai-skill-optimizer 复盘优化 skill（「这个 skill 不需要生成版图的功能，越界了」）。schematic 工具调用是评估 skill 时的探索，非产出 schematic deliverable。

### 4. 1795593122716_e6pwy — adaml@hfhds201 mc51
- keywords: hspice:141;netlist:87;schematic:79 / tools: 82 netlist 76 schematic 64 hspice 29 virtuoso
- **reject**: spice_sim (B 域)。user 调 spice_tb_stimulus skill 撰写 HSPICE testbench 激励(.sp)。属 B shard spice_sim，非 D schematic_netlist/waveform/analog_context。

### 5. 1794968719744_90j7n — e0025768@hfeg0pnd001 mc25
- keywords: aether:298;pyaether:209;drc:173;lvs:88;schematic:43 / tools: 167 pyAether 36 schematic 25 dbGet 23 netlist 9 calibre 8 dbCreateRect 8 dbCreateInst
- **reject**: meta/analysis task。user 问「分析当前目录下所有历史会话 json/jsonl，总结工程师做了什么，写 .md」。pyAether/schematic/netlist/dbCreate 关键词来自 agent 读历史会话文件做摘要，非实际 schematic/netlist 生产。

## 其他强候选去向（未深读，已确认占用/锁定）

- **sinanz schematic-build 族**（f86ll/3y3vq/6c7d2/2m2ja/dmk4f）：全部已 CASE（DecoderNetlistGen/FullAdderSchemBuild/StdcellFullAdderBuild/DelayChainCmp/GateNetlistBuildVerify 等）。sinanz 是可靠 produce 源但已耗尽。
- **1793843002439_53nr3** (sinanz mc164, 343 schematic/77 dbCreateInst)：C 台账 parked「schematic view full-adder stdcell instantiation; wrong shard (schematic not layout); SKIP」，且 C 注明与 2m2ja 同 sinanz circuit-edit/Skills context = **D shard 2m2ja FullAdderSchemBuild-001 的同上下文 duplicate**。跨 shard 互斥锁（C parked）D 无法 claim。**不要碰**。
- **1795858290871_8kbls** (dandans mc58, netlist:4464)：tools 列仅「4 netlist 4 calibre 1 hspice」=9 真实调用 → LSF job-monitoring false-positive（同 3r5l4 pattern，netlist 关键词来自 MatrixRun_Netlist_SpfBA_* 目录名）。未 claim。
- **dandans netlist-heavy 族**（ifj1a/oclzn/3r5l4/8kbls）：均 LSF live job monitoring false-positive（B 台账 ifj1a parked「lsf live job monitoring」佐证）。netlist 高计数来自路径名非生成。
- **waveview 族**（qx7gd/y6sbk mc18-108）：D 台账已 parked「single-tool-invocation: open input.fsdb in WaveView; not produce」。
- **chuanqiz 族**（1lqep/eb49z/oyqvh/prsvc）：oyqvh/prsvc 已 CASE（SchemTruthTableExtractProduce/IOStaticLogicDeriveProduce），1lqep/eb49z 本轮 park 为 Q&A false-positive。chuanqiz 倾向分析/解释非 produce。

## 下一轮方向建议

1. **mc<10 tier**：本轮筛 mc>=10。低 mc 池（5-10）可能有未开采的 produce 任务（如小型 netlist 修正、waveform 测量脚本生成）。
2. **netlist-generation-via-shell produce**：本轮 dbCreate 过滤偏向 pyAether schematic 创建。应补「write_file/run_command 生成 .sp/.cdl/.v 网表文件」类 produce（如 r1700 NetlistTailStripProduce=verilog 流水线文本处理、r1697 VlogIncludeRewrite=verilog include 改写、r1695 WvSxSessionGen=waveform 会话文件生成）。这类 produce 不依赖 dbCreate，关键词信号在 write_file/run_approved_command 工具调用。
3. **新用户开采**：sinanz/chuanqiz/adaml/e0025768/dandans 已饱和或偏 Q&A。关注 mc 5-30 的 NEW 用户（如 steveny/oshen/jason17w/clarawang/mwxi 的未 park 子集）。
4. **避免重审**：本 5 条 false-positive 已 park，next 轮勿重复深读。

## .75 可达性
- eda_flow MCP open/run/scp 秒级正常（workdir=/proj/train/AI/workdir/e0031982/eda_sandbox_flow/sessions/default_shardD-r1701_shardD-r1701_0）
- hfeg0pnd001 (10.129.32.189) ssh/scp 免密可达：成功 scp 1lqep(185KB)/eb49z(854KB)/579yv(845KB)/e6pwy(657KB)/90j7n(254KB)
- hfhds201=10.129.32.75=.75 本机，adaml session 直接在 .75
