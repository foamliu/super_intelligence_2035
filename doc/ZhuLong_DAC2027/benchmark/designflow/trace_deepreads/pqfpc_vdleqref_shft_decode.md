# Deepread — pqfpc: AG_VdlEqRef Shft-code 电压/数字控制信号 推导

- **session**: `1796127234749_pqfpc.messages.json`
- **trace_source**: user=`tongni`, host=`hfeg0plg65`, match_count=142, domain=`spice_sim`
- **ledger**: `trace_ledger_B.tsv` row 2013, status=claimed (2026-12-03 19:08)
- **judge_layers**: [L0, L1]（纯离线网表推理，无仿真 — 用户明确要求"不需要仿真，根据连接情况分析，不要猜测"）
- **deepread round**: r1767 (DEBT=1，本轮仅深读，case 合成留 r1768)

---

## 1. 用户真实意图（4 条 user message 逐条）

| msg | 用户原话（节选） | 意图 |
|---|---|---|
| #1 | `.../dscqa_analog_AG_VdlEqRef_schematic_ALPS/dscqa_analog_AG_VdlEqRef_schematic.netlist再分析一下cm0_ag_ShftVdleq<3:0>输出的信号电压情况和输出的数字控制信号,比如VdlEq2Vcc哪个code 使能` | 分析 4-bit Shft code → 输出电压 + 所有数字控制信号（举例 VdlEq2Vcc） |
| #55 | `shft code 没有给出输出电压的电压值和标准电压的压差，并且之给出了clamp2Vcc，没有给出其他的数字信号控制` | 补全：每 code 的 Vout 数值 + 与标准(1.15V)压差 + 全部数字控制信号(不止 VdlEq2Vcc) |
| #93 | `你确定1100是+300mv /proj/drgqa/V0/simdir/hspice/tongni 吗` | 质疑 code 1100=+300mV 的正确性（agent 此前靠猜测） |
| #119 | `你完全可以分析电路推理出来的，不需要仿真，你再看看，不要自己猜测给结果，对于电路要根据连接情况分析，不要猜测` | **核心约束**：禁止仿真、禁止猜测，必须从网表连接逐条推导 |

**提炼任务**：给定 AG_VdlEqRef SPICE 网表，**纯电路推理**（不仿真）产出 16 个 Shft code 的完整表：{code, 激活抽头, 额外级联电阻(U), R_above(U), Vout(V), 偏离默认(mV), 数字控制信号[VdlEq2Vcc/VdlEqActDis/VdlEqStdDis/VdlEqAmpDis]}。关键陷阱：次级级联电阻链的走线方向 + 每段 RESUX 实例的真实类型（实例名 `RESUX16` 可能实际类型是 `RESUX8`）+ Shft code 经 nand4Vx1 译码为 one-hot trmShftXXXX（不直接对应二进制）。

---

## 2. 电路拓扑（从网表 lines 501-546 AG_VdlEqRefRES 逐条追踪）

### 2.1 总体结构
```
Vout ──→ In ──→ net11 ──[次级级联抽头链]──→ net10 ──[Trim 16U]──→ net29 ──[Shft 19U]──→ FB ──[R_below 80U]──→ GND
                                                                                              ↑
                                                                       Vref(GlbRef08=0.8V) ──→ OTA ──→ 驱动 Vout 使 FB=Vref
```
- **Vref** = GlbRef08 = 0.8V（带隙基准）
- **R_below** = FB→GND = 80U（外部分压电阻，R7 验证）
- **公式**：`Vout = Vref × (R_above + R_below) / R_below`，其中 R_above = Vout→FB 的电阻
- **默认 R_above** = Trim(16U) + Shft(19U) = 35U → `Vout = 0.8 × (35+80)/80 = 1.1500V`（默认/code 0-3）
- **每 U 电压增量** = Vref/R_below = 0.8/80 = **10 mV/U**

### 2.2 次级级联电阻链（net11 → net052，8 段，每段 = RESUX8(8U) + RESUX2(2U) = 10U）
从网表第 501-546 行逐条追踪（关键陷阱：实例名 `XI_AG_VnocRefRESUX16_IPD_619` 实际 subckt 类型是 `RESUX8`，不能按实例名猜阻值，必须看 subckt 定义）：

| 段 | 连接 | 实例（类型） | 段阻值 | 累计 | 抽头节点 | 激活信号 trmShft | Shft code |
|---|---|---|---|---|---|---|---|
| [1] | net11─8U─net47─2U─net27 | RESUX8_612 + RESUX2_614 | 10U | 10U | **net27** | trmShft0001 | 14 (1110) |
| [2] | net27─8U─net46─2U─net26 | RESUX8_616 + RESUX2_615 | 10U | 20U | **net26** | trmShft0010 | 13 (1101) |
| [3] | net26─8U─net48─2U─net029 | RESUX8_619(名16实8!) + RESUX2_206 | 10U | 30U | **net029** | trmShft0011 | **12 (1100)** ← VdlEq2Vcc=1 |
| [4] | net029─8U─net055─2U─net25 | RESUX8_208 + RESUX2_207 | 10U | 40U | **net25** | trmShft0100 | 11 (1011) |
| [5] | net25─8U─net49─2U─net24 | RESUX8_621(名16实8) + RESUX2_620(名4实2) | 10U | 50U | **net24** | trmShft0101 | 10 (1010) |
| [6] | net24─8U─net50─2U─net23 | RESUX8A_622 + RESUX2_623(名4实2) | 10U | 60U | **net23** | trmShft0110 | 9 (1001) |
| [7] | net23─8U─net45─2U─net44 | RESUX8_624 + RESUX2_625 | 10U | 70U | **net44** | trmShft0111 | 8 (1000) |
| [8] | net44─8U─net053─2U─net052 | RESUX8_211 + RESUX2_210 | 10U | 80U | **net052** | trmShft1000 | 7 (0111) |

### 2.3 Shft 旁路段（codes 4-6，减小 R_above）
code 4-6 通过 pass gate 把 net29 短接到 Shft 段中较低的抽头（net17/net16/net15），**旁路掉** Shft 段的部分电阻，使 R_above 减小：
- Shft 段：net29 → net17(5U) → net16(10U) → net15(15U) → net57/FB(19U)
- code 4: net29⇄net17 → 旁路 5U → R_above = 35-5 = 30U → 1.1000V (-50mV)
- code 5: net29⇄net16 → 旁路 10U → R_above = 25U → 1.0500V (-100mV)
- code 6: net29⇄net15 → 旁路 15U → R_above = 20U → 1.0000V (-150mV)

### 2.4 译码器（cm0_ag_ShftVdleq<3:0> → trmShftXXXX one-hot）
- `cm0_ag_ShftVdleq<i>` 经 `nand2Lx1`(with PwrOn3Buf) + `invLx4` → `shft<i>`（PwrOn3=1 时直通）
- `shft<i>` 经电平转换(vcc→vdd1) + inv → `shftV<i>`(反相)/`shftFV<i>`(同相) 送 nand4Vx1 译码器
- 12 个 `nand4Vx1` + 1 个默认(trmShftDeflaut) → 13 one-hot 信号
- **关键陷阱**：trmShftXXXX 的 XXXX **不是** shft 二进制，而是经 shftV(反相)后的映射。例如 shft=1100(code12) 激活 trmShft0011（因为 shftV=0011 反相后 = 1100... 实际映射见 nand4Vx1 输入连接）

nand4Vx1 译码表（从网表 XI99-XI111 的 shftV/shftFV 输入连接推导）：

| shft code (dec) | shft<3:0> | 激活 trmShft | 抽头 | 额外级联(U) |
|---|---|---|---|---|
| 0-3 (默认) | 0000-0011 | trmShftDeflaut | net11 | +0 |
| 4 (0100) | 0100 | trmShftXXXX(旁路) | net17 | -5 |
| 5 (0101) | 0101 | trmShftXXXX(旁路) | net16 | -10 |
| 6 (0110) | 0110 | trmShftXXXX(旁路) | net15 | -15 |
| 7 (0111) | 0111 | trmShft1000 | net052 | +80 |
| 8 (1000) | 1000 | trmShft0111 | net44 | +70 |
| 9 (1001) | 1001 | trmShft0110 | net23 | +60 |
| 10 (1010) | 1010 | trmShft0101 | net24 | +50 |
| 11 (1011) | 1011 | trmShft0100 | net25 | +40 |
| **12 (1100)** | 1100 | **trmShft0011** | **net029** | **+30** ← VdlEq2Vcc |
| 13 (1101) | 1101 | trmShft0010 | net26 | +20 |
| 14 (1110) | 1110 | trmShft0001 | net27 | +10 |
| 15 (1111) | 1111 | trmShft0000(无pass gate) | — | 无效 |

### 2.5 数字控制信号（从 nor3Vx2/nand2Lx1/invLx4 逻辑推导）
| 信号 | 逻辑方程 | 使能 code | 功能 |
|---|---|---|---|
| **VdlEq2Vcc** | `shft<3>&shft<2>&!shft<1>&!shft<0>` (经 net32→net19→VdlEq2VccF→invLx8) | **12** | Vcc 兼容模式 |
| **VdlEqAmpDis** | `nand2(net32, VdlEq2VccF)` = code 12 OR code 15 | 12, 15 | OTA 关闭 |
| **VdlEqActDis** | `nor3(trmShft0001, trmShft0010, trmShft0011)` → code 14,13,12 → 经 bufLx8 | 12, 14, 15* | 主动放电 |
| **VdlEqStdDis** | `nor3(trmShft0100, trmShft0101, trmShft0110)` → code 11,10,9 → 经 bufLx8 | 12, 13, 15* | 标准放电 |
| **VdleqRefEn** | `nand3(cm1_ag_RegLbias, PwrOn3Buf, VdleqRefEnBuf)` | 寄存器+上电 | 参考使能 |

> *注：VdlEqActDis/VdlEqStdDis 的精确使能集在 agent 最终表(msg 142)与中间表(msg 92)略有出入（msg 92: ActDis=12,14,15; StdDis=12,13,15）。这是因为 nor3 输入是 trmShft one-hot 而非直接 shft code，且 code 15(trmShft0000) 无 pass gate。下轮 case 合成时需以网表 nor3Vx2 实例(XI23/XI0/XI140)的 trmShft 输入为准重新校验。

---

## 3. 黄金交付（16-code Shft 表，agent msg 142 最终推导）

| Code | shft<3:0> | 抽头 | 额外级联(U) | R_above(U) | Vout(V) | 偏离1.15V | VdlEq2Vcc | VdlEqActDis | VdlEqStdDis |
|---|---|---|---|---|---|---|---|---|---|
| 0-3 | 0000-0011 | net11(默认) | +0 | 35 | **1.1500** | +0 mV | 0 | 0 | 0 |
| 4 | 0100 | net17(旁路) | -5 | 30 | **1.1000** | -50 mV | 0 | 0 | 0 |
| 5 | 0101 | net16(旁路) | -10 | 25 | **1.0500** | -100 mV | 0 | 0 | 0 |
| 6 | 0110 | net15(旁路) | -15 | 20 | **1.0000** | -150 mV | 0 | 0 | 0 |
| 7 | 0111 | net052 | +80 | 115 | **1.9500** | +800 mV | 0 | 0 | 0 |
| 8 | 1000 | net44 | +70 | 105 | **1.8500** | +700 mV | 0 | 0 | 0 |
| 9 | 1001 | net23 | +60 | 95 | **1.7500** | +600 mV | 0 | 0 | 0 |
| 10 | 1010 | net24 | +50 | 85 | **1.6500** | +500 mV | 0 | 0 | 0 |
| 11 | 1011 | net25 | +40 | 75 | **1.5500** | +400 mV | 0 | 0 | 0 |
| **12** | **1100** | **net029** | **+30** | **65** | **1.4500** | **+300 mV** | **1** | 1 | 1 |
| 13 | 1101 | net26 | +20 | 55 | **1.3500** | +200 mV | 0 | 0 | 1 |
| 14 | 1110 | net27 | +10 | 45 | **1.2500** | +100 mV | 0 | 1 | 0 |
| 15 | 1111 | 无pass gate | — | — | **无效** | — | 0 | 1 | 1 |

**核心验证**：code 12 = +300mV ← 30U × 10mV/U = 300mV ✓（从网表 RESUX8+RESUX2 实例类型推导，非猜测）

---

## 4. Case 合成蓝图（r1768）

- **task_id**: `EDA-Eval-DesignFlow-VdlEqShftDecodeProduce-001`
- **domain**: spice_sim，judge_layers=[L0,L1]（离线 Python 网表推理，无仿真）
- **交付**: `submit.zip{analyzer.py + report.json}`
  - `analyzer.py`: 通用解析器，输入 netlist 路径，输出 16-code 表(JSON)
  - `report.json`: 跑在 hidden deck B 上的结果
- **decks**:
  - **A (visible, deck_A.sp)**: 简化但同拓扑 netlist（同 subckt 命名 RESUX8/RESUX2/RESUX4/RESUX16-as-RESUX8 陷阱，不同 R unit 值，不同 code→tap 映射，Vref=0.8V, R_below=80U）— 用于 check_static + 让 SUT 理解结构
  - **B (hidden, hidden/hidden_deck_B.sp)**: 不同 cell 名、不同级联方向、不同 Vref(如 1.2V)/R_below(如 100U)、不同 code→tap 映射 — check_dynamic 跑 analyzer.py on B
- **check.py** (双参 check(deliverable, workdir)):
  - check_static (5 cond): analyzer.py 存在+可 import+签名正确+ deck_A report.json 结构+ deck_A 默认 Vout=1.15
  - check_dynamic (9 cond): 跑 analyzer.py on deck_B → report.json → 逐 code 校验 Vout/R_above/delta/control signals（容差 ±1mV）
  - 总 ≥14 断言
- **4 negatives + negative_selftest**: empty.py / print_only.py / hardcode_deck_A.py / core_deleted.py
- **anti-degradation**: 全 neg FAIL，ref PASS
- **test_rationale**: `14 条断言：①analyzer.py 存在且可执行 ②...`

### 关键设计决策
1. **netlist 结构同构**：A/B 用相同 subckt 命名约定 + 相同实例命名模式，使单一解析策略可处理两者（避免 analyzer 退化成 hardcode）
2. **陷阱保真**：保留"实例名 RESUX16 实际类型 RESUX8"陷阱（A/B 各 1-2 处），analyzer 必须读 subckt 定义而非实例名
3. **数字控制信号**：B 的 nor3/nand2 逻辑用不同 trmShft→code 映射，迫使 analyzer 真正解析逻辑门而非套表
4. **公式校验**：Vout = Vref×(R_above+R_below)/R_below，R_above 默认 = Trim+Shft，激活 code 时 ± 额外级联

---

## 5. 工程备注
- 生产网表路径 `/proj/dscqa/V0/.../dscqa_analog_AG_VdlEqRef_schematic.netlist` 对 e0031982 权限拒绝（hfeg0plg65），case 必须把 netlist 作为 attachment 打包，不能依赖 SUT 读 /proj
- 网表来源：session msg 3/5 的 read_files tool_result（content 字段为 list of {query, result}，result 含行号前缀）
- agent 经历 3 次失败迭代（v1/v2/v3 脚本被 editor 多次插入搞坏）才在 msg 142 给出正确推导；真实任务难度高（次级级联走线 + 实例名/类型不符 + 译码器反相映射三重陷阱）
- 用户 4 次追问体现真实工程师验收口径：要数值、要压差、要全部数字信号、要纯推理不猜测
