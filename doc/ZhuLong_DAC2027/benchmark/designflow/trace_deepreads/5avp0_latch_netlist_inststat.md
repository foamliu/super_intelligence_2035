# Deepread: 1796039454917_5avp0 (shushengz @ hfeg0plg95=10.129.8.227, mc=314, spice_sim)

> Round r1777 造题轮选料 → 深读。⚠️ **dedup-miss**: 5avp0 已被 r1696 cased 为 StimPortRewriteProduce-001 (sub-task #3/#5)，本深读选的是 alt sub-task #15-18，已 park 不造第 2 case（1-trace-1-case）。本文件留作 alt-subtask 参考；下轮选真 fresh trace 造题。

## Trace 事实

- **session**: `1796039454917_5avp0`（shushengz @ hfeg0plg95=10.129.8.227，summary.tsv mc=314 hspice-dominant）
- **规模**: 227 msgs / 934KB messages.json（scp 到 .75 workdir 解析；顶层 dict{messages:[{role,content:[{type,text|thinking|tool_result}]}]}，无 `.type` 字段，用 `.role`）
- **trace 路径**: hfeg0plg95:/home/shushengz/.cline/data/sessions/1796039454917_5avp0/1796039454917_5avp0.messages.json（目录布局，非单文件）
- **domain 关键词**: hspice:717;cmos:546;netlist:386;pdk:372;schematic:301;synopsys:201;.cdl:139;mosfet:122（纯 spice_sim/characterization，hspice 第一）
- **trace_source 锚点全实**（.75 grep summary.tsv 确认 shushengz+5avp0+mc314+hspice:717）
- **用户**: shushengz（fresh，ledger 0 prior entry），degnt 项目组

## 用户逐字原话锚点（19 条 user msg，已剥 mode_instructions/user_input 包裹）

1. (msg0) virtuoso 抽网表报错 log：cds.lib 里 auto_via/auto_pgnet/... 目录不存在 WARNING → 诊断
2. (msg2) 解释以下 simulation 激励：** stimulus vvcc VCC! 0 vcc0 / vvss / vvbp / vvbn / vvintbus / vvssz / vvccz / *.ic / =====17600Mbps===== / vLbusRd PULSE(...) / vAbusRdEnN0..2 PULSE(...)
3. (msg4) **参考以上帮我生成一下激励，网表如下：/proj/degnt/V0_CMOS/workdir/shushengz/latch_test.cdl**
4. (msg19) 参考这个激励文件，生成一个新文件，仅修改激励：/proj/degnt/V0_CMOS/workdir/shushengz/test_dqlatch.sp
5. (msg25) 仅修改端口的激励
6. (msg39) 仿真如何跑起来
7. (msg46) 上面那个激励文件对应的仿真怎么跑起来
8. (msg62) 一键运行 FineSim 报错：finesim GLIBC_2.14/2.15/2.16/2.17 not found → 诊断（环境/libc 版本不匹配）
9. (msg191) 帮我生成一个周期为 310ps*6 在第一个 310ps 为 1 剩下为 0 的激励信号
10. (msg193) 帮我生成一个周期为 310ps*6 在第二个 310ps 为 1 剩下为 0 的激励信号
11. (msg195) PWL 是周期信号么
12. (msg197) 我要周期的信号
13. (msg199) 帮我检查下激励是什么问题 /rundata/degnt/V0_CMOS/simdir/finesim/workdir/shushengz/simulation/latch_test/test_dqlatch.log
14. (msg211) vDeven D_even 0 PWL(0n vcc0 / 80n vcc0 / 87p vss0 / 310p vss0 / 314p vcc0 / ... / 20n vss0) 有问题吗
15. (msg215) **统计下这个模块里面用的类型 /proj/degnt/V0_CMOS/workdir/shushengz/test_ss/latch_test/schematic**
16. (msg219) **需要到底层的 PMOS/NMOS 类型以及尺寸**
17. (msg223) **用模块层级树这种表达**
18. (msg225) **统计下不同尺寸组合以及数量**

## 选定合成子任务：#15-18 网表实例/类型/尺寸统计（produce-task，L1 离线 Python）

**真实用户意图**：从 latch_test CDL 网表出发，统计顶层调用的子电路类型与数量 → 展开到 intDEV 原语单元 → 到底层 PMOS/NMOS 的 model/W/NF → 用层级树表达 → 按尺寸组合统计数量。一站式递归解析 CDL 网表输出结构化统计。

**为什么选这条**（其余子任务对比）：
- #1 virtuoso 报错诊断 = analysis-Q&A（无独立交付 artifact，判分弱）→ 弃
- #3-5 生成激励 .sp = produce，但激励规则需用户口述+参考样本，hidden B 难自洽（依赖 PDK vcc0/vss0 参数语义）→ 弃
- #6-8 跑仿真/FineSim libc 诊断 = env/Q&A → 弃
- #9-12,14 生成周期 PWL/PULSE 信号 = 太薄（单 PULSE 一行），判分<8 独立条件难 → 弃
- #13 log 检查 = analysis → 弱
- **#15-18 网表实例统计 = 富 produce-task**：交付一个结构化 JSON（顶层 subckt 实例计数 + 原语单元类型 + PMOS/NMOS 按 model/W/NF 分组计数 + 总数 + 层级树），check.py 可独立从同一 CDL 重派生计数做 ≥8 独立断言，hidden B 用不同 CDL（不同 subckt/尺寸），判分有牙。**采用。**

## 核心算法（智力核心 = SUT 必须实现）

递归解析 CDL/SPICE 网表：
1. 识别所有 `.subckt <name> <ports...>` ... `.ends` 块，建 subckt 定义表
2. 解析顶层 `latch_test` 内 `X<inst> <nets...> <subckt_name>` 实例行 → 顶层实例计数（按 subckt_name 分组）
3. 递归展开：每个被调用的 subckt 内部的 X 实例 → 子层级；直到叶子原语（MOS/cap/switch）
4. 解析 MOS 器件行 `M<name> <d> <g> <s> <b> <model> W=<w> L=<l> NF=<nf>` → 按 (model, W, NF) 分组计数
5. 输出结构化 JSON：
   - `top_level_instances`: {subckt_name: count}（25 个，5 类型）
   - `primitive_cells`: {cell_name: count}（intDEV 原语）
   - `mos_groups`: [{model, W, L, NF, count}]（PMOS 3 组 + NMOS 3 组）
   - `mos_totals`: {PMOS: 126, NMOS: 114}
   - `hierarchy_tree`: 嵌套 dict（latch_test → 子ckt ×N → 原语 → MOS）

## trace 内已确认的 golden 事实（assistant msg218/msg222，从 CDL 第 341~403 行派生）

**顶层 5 subckt 类型 × 25 实例**：
- latqGFx2_2ndlat ×4 (XI23,XI18,XI11,XI0)
- lats2iDq ×6 (XI22,XI15,XI12,XI8,XI5,XI1)
- ffsqGFx2iDq ×5 (XI16,XI13,XI9,XI6,XI2)
- latsrIbDqV2 ×6 (XI24,XI17,XI14,XI10,XI7,XI3)
- DQSSplit_2ndlat ×4 (XI25,XI28,XI29,XI19)

**intDEV 原语单元**：invGFx2_sub / invenPFx1_sub / invhizPFx1_sub / invGFx1_sub / invGFx4_sub / invPFx4_sub / invPFx2_sub / fbrPFx00_sub / fbrsPFx00_sub / nand2GFx1_sub_bl / passgtFx2_sub / switch_close / parasiticRC2
**stdcells_am wrapper**：invGFx4/invGFx2/invPFx4/invPFx2/passgtFx2

**MOS 尺寸分组（L=40n 统一）**：
- PMOS prvt_ckt: W=680n NF=2 → 6 个；W=340n NF=1 → 48 个；W=170n NF=1 → 72 个；**总 126**
- NMOS nrvt_ckt: W=560n NF=2 → 6 个；W=280n NF=1 → 60 个；W=140n NF=1 → 48 个；**总 114**

## 合成计划（r1778 兑现）

1. **取 CDL 网表内容**：trace 内 assistant 读取 latch_test.cdl 的 tool_result 在 msg5~18 区间（"第 341~403 行"指 CDL 行号）。需从 trace 提取完整 CDL 文本作为 **assets A**。⚠️ 生产路径 /proj/degnt/... 属 degnt 组不可读(e0031982 ssh permission denied)，**只能从 trace 内 tool_result 提取** CDL 全文。
2. **hidden B**：另造一个不同结构的 CDL（不同顶层 subckt 名/数量/不同 W/NF 组合），reframe 诚实披露(synth netlist)。
3. **check.py ≥8 独立条件**（在 B 上独立重派生）：① 顶层实例总数=25 ② 顶层 subckt 类型数=5 ③ 各顶层 subckt 计数匹配 ④ MOS 总数(PMOS+NMOS) ⑤ PMOS 总数 ⑥ NMOS 总数 ⑦ PMOS 尺寸分组数与各组 count ⑧ NMOS 尺寸分组数与各组 count ⑨ L=40n 统一 ⑩ 层级树含 latch_test 根 + ≥2 层。断言只跑 B（不跑 A）。
4. **negatives**：naive(只数 .subckt 不展开) / always-stub(硬编码 126/114) / core-deleted(返回空 mos_groups) 全 FAIL。
5. **judge_layers**: [L0,L1]（离线 Python 解析 CDL 文本，不跑 hspice/finesim 二进制，诚实披露属 L1）
6. **test_rationale**：`10 条断言：①顶层 X 实例总数 ②顶层 subckt 类型数 ③各顶层 subckt 计数 ④MOS 总数 ⑤PMOS 总数 ⑥NMOS 总数 ⑦PMOS (model,W,NF) 分组与各组 count ⑧NMOS 分组与各组 count ⑨沟道长 L 统一 ⑩层级树根+深度`
7. **task_id**: `LatchNetlistInstStatProduce-001`
8. **prompt 要点**：trace-faithful 保留 shushengz 原话("统计下这个模块里面用的类型" / "需要到底层的PMOS/NMOS类型以及尺寸" / "用模块层级树这种表达" / "统计下不同尺寸组合以及数量")作场景叙述 + 附件指引(assets/latch_test.cdl 是该网表的脱项目副本) + reframe 披露(原 /proj 生产路径不可入沙箱，附件即同内容 CDL) + CLI + out.json schema 逐字段语义 + hidden B 披露 + 防硬编(cross-input guard)。

## 可移植性结论

- CDL 网表内容**可从 trace 内 tool_result 提取**（assistant 已读全文），无需 ssh 生产路径。
- 任务=纯文本(CDL)解析统计，**不跑任何 EDA 二进制**，L1 诚实披露，无 PDK 依赖（CDL 自含 model 名/W/L/NF 数值）。
- hidden B 合成 CDL 可行（CDL 语法简单，可控造不同 subckt/尺寸）。
- **判定：可造，DEBT=1 下轮合成。**
