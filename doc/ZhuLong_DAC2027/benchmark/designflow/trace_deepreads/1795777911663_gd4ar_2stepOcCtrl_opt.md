# 深读笔记 — 1795777911663_gd4ar (zqzhan@hfeg0plg93, mc=277, D-pure)

- **user/host**: zqzhan @ hfeg0plg93
- **session**: 189 msgs, 1.21MB messages.json
- **domain**: schematic_netlist / analog_context（电路网表读取 + 门级布尔逻辑优化）
- **关键词**: drc:911; schematic:868; netlist:562; pyaether:358; aether:170; verilog:163; cellview:84
- **来源**: `.75` `/home/t0002965/log/ssh_eda_search_20261130_041358/summary.tsv`
- **FRESH 判定**: 全 shard 台账 short-id 归一去重后 FRESH（仅 gd4ar / acjhf 两条 D-pure top400 fresh，acjhf 为同 user 同期近似 session）

## 任务原貌

用户 zqzhan 在 Aether/pyAether 沙盒里对真实 DRAM 单元 `zqzhan / R_2stepOcCtrl00 / schematic`（2-Step 过流延时选择/控制逻辑，36 实例/52 net/12 端口）做"保持真值表、仅改一处输出"的逻辑优化。

### 步骤
1. **读电路** (msg 25-59)：`aeOpenDesign("zqzhan","R_2stepOcCtrl00","schematic","readOnly")` → 遍历 `cv.instHeaders / cv.nets / cv.terminals`，str() 转 net 名，建 inst→[(term,net)] 连通图。识别 11 输入（cm1_ro_2StepOcDly<3:0> / Dly2<3:0> / OC / OCNTDis / PNSw / TempEn / En2AryNPre / HT/NT/LT）+ 2 输出 TwoStepOcNEn2AryI<1:0>。
2. **优化需求** (msg 60, 前提 OC=1 & TempEn=1)：
   - 规则1 D全1 & D2不全1: LT→11, HT→**01**
   - 规则2 D2全1 & D不全1: LT→**10**, HT→11
   - 其余（含 D&D2 都全1→11）不变
3. **穷举布尔验证** (msg 65-69)：建 36 门 Python 布尔模型 `orig`，65536 组合对比"旧 vs 新"，确认改动仅在 3660 处且全部符合 override，0 处误动。
4. **真值表 spec** (msg 172/177)：用户给 `2StepOc.md`（10 行控制表，OC/TempEn/OCNTD/HT-NT-LT/PNSw → I<1:0> + Dly Trim Mux）。
5. **最小门方案迭代** (msg 159-188)：10 门 → 8 门 → **6 门**（最终）。关键洞察：原电路内部 `net6 = D全1(TempEn门控)`, `net5 = D2全1(TempEn门控)` 已存在，直接复用，省掉 2 nor3 + 2 inv。
6. **6 门方案** (msg 184, 最终验证 MISMATCH=0/65536)：
   - `U_i1` invCSx1: A=net6 → nF1=!net6
   - `U_i2` invCSx1: A=net5 → nF2=!net5
   - `U_P1` nand3CSx1: A=net5,B=nF1,C=HT → P1=!(F2 & !F1 & HT)
   - `U_P0` nand3CSx1: A=net6,B=nF2,C=LT → P0=!(F1 & !F2 & LT)
   - `U_M1` mxi2CSx2: S=P1, A0=net14(原I1), A1=vcc! → I1 = P1?net14:1
   - `U_M0` mxi2CSx2: S=P0, A0=net11(原I0), A1=vcc! → I0 = P0?net11:1
   - 改 2 处连线：I18/A→U_M1/Y, I19/A→U_M0/Y
   - 即：**仅在 (F2&!F1&HT) 把 I1 抬到 1**（01→11），**仅在 (F1&!F2&LT) 把 I0 抬到 1**（10→11）；其余态用原 net14/net11。

### 修改后真值表（权威，msg 184 对齐核验）
前提 OC=1, TempEn=1, EnPre=1：
| 输入 | 原行为 | 修改后 |
|---|---|---|
| D全1,D2不全1,HT | 未定义 | **01** |
| D全1,D2不全1,LT | 10 | **11** |
| D2全1,D不全1,HT | 01 | **11** |
| D2全1,D不全1,LT | 10 | **10** |
| OC=0 任意 | 11 | 11 |
| 其余 | 原逻辑 | 原逻辑 |

## reframe 为 design_flow case

- **task_id**: OcCtrlOptLogicProduce-001
- **deliverable**: `submit.zip` 含 `oc_ctrl_opt.py`，导出 `two_step_oc_output(D, D2, OC, OCNTD, PNSw, TempEn, EnPre, HT, NT, LT) -> (I1, I0)` 实现**修改后**输出（truth-table 语义）
- **参考实现**：truth-table lookup（不依赖 36 门 netlist 模型，因 trace 的 `orig` Python 模型为迭代近似含 bug；权威 spec = 2StepOc.md + 2 新规则 + msg184 对齐表）
- **判分**：visible A（4 override 态 + OC=0 + 真值表行）+ hidden B（65536 穷举 vs ref + EnPre=0 + both/neither all-1 + NT/OCNTD）+ §4.9 三假 + 5 negative
- **k_check = k_rationale = 12**

## 注意

- 同 user zqzhan 同期有近似 session `acjhf`（mc266, 关键词几乎同），若 gd4ar 不适合可 fallback；本条 gd4ar 已确认适合。
- trace 的 `orig` 36 门 Python 模型（msg 180/182）为 assistant 迭代近似，逐门比对发现 net14/net11 在某些态与真值表不一致（如 LT 态），故 case 参考实现**不**复刻 `orig`，而直接用 truth-table 语义（2StepOc.md + 2 新规则），更权威且自洽。
