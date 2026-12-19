# deepread: nxhc0 (e0014036@hfhds207) — RCD DQ/DQS/ODT phase-alignment checker

**trace**: `/home/e0014036/.cline/data/sessions/1795596750501_nxhc0/1795596750501_nxhc0.messages.json` (598KB, 124 msgs, mc76)
**host scan**: hfhds207 (10.129.32.81) + hfeg0pkn002 (10.129.2.11) — 同 user e0014036 双机。文件实际在 .75 (hfhds201) 上 /home/e0014036/.cline/data/sessions/1795596750501_nxhc0/ 子目录内（非直接 sessions/ 下）。
**domain**: digital (verilog:433 dominant, dig=441/tot=450=98%, cd_score=0)
**claim**: r1704, ledger A, status=claimed

## 真实任务（trace-faithful）

用户 e0014036 在做 DDR6 RCD01 缓冲器接入平台的门级 POST 仿真（CPU→RCD→DRAM 链路）。会话是续作（msg0 是 context summary）。

**核心交付请求**（msg5, U5）：
> 「可以把这个看 DQ/DQS 的相位对其情况做一个自动比对机制吗」

agent (msg6) 创建 `rcd_dq_phase_check.py` —— 解析 Xcelium `A_Compare.rpt`（TB 在精确 ps 采样点比对 DQ 实际值 vs 期望值的报告），自动量化 DQ/DQS/ODT 相位对齐：
- per-section 错误分桶（PowerUp/MrConfig/MCMEMRUPD_idle/active/sref，带时间戳）
- 系统性 vs 单 pin：多个 DQ/DQS/ODT bit 是否在同一 t 失败
- 读数据「无返回/high-Z」率（DUT_DQ/DUT_DQS == z 而 Exp 有值）
- ODT 误断言率（DQ/DQS ODT act=0 而 Exp != 0）
- verdict 文本结论

agent msg6-25 迭代修 bug（section 头是单独一行无 `====` 包裹 / print 格式参数数 / DATA 行无 idx 字段），msg21 加 DQ vs DQS_t vs DQS_c per-pin-class 拆分。msg18/msg24 真实数据跑通。

后续 msg31+ 转向 sideband 补丁、--drill 模式（msg69: gap 直方图判周期性 vs 散点）、global-scan verdict（msg77: 全运行是否驱动过 DQ/DQS / ODT 是否开过 → 区分「纯相位偏移」vs「功能失效」）。这些是同脚本的增量增强，可作为 case 的可选增强断言。

## 判分「牙」锚点

- **真跑 B**：check() 把候选脚本 subprocess 跑在隐藏 B 的 `A_Compare.rpt` 上，解析 stdout 断言**结构 + 数值**（不是文本相似）。
- B 与 A 在 section 名/时间戳/事件数/act/exp 值上不同 → 硬编码 A 数值的桩在 B 上必 FAIL。
- **关键独立条件**（≥8）：
  1. 候选 zip 内单 .py + exit 0 + `py_compile` 通过
  2. stdout 含 `=== DQ/DQS phase-alignment auto-check ===` 头
  3. 正确解析 section 数（B 的 section 数 ≠ A）
  4. 正确解析 ODT 事件总数（B 的 ODT 数）
  5. 正确解析 DATA 事件总数（B 的 DATA 数）
  6. ODT-off % 计算正确（B 的 exp≠0 且 act∈{0,z,x} / exp≠0）
  7. 读数据 high-Z % 计算正确（B 的 act∈{z,Z,x} / len(dat)）
  8. per-section breakdown 存在（section 名出现在 ODT/DATA 报告段）
  9. DQ vs DQS_t 拆分（per-pin-class no-return %，msg21 增强）
  10. verdict 行存在且含 READ DATA / ODT 百分比
  11. `--top N` 限行生效（跑 --top 小于总行数，事件数减少）
  12. 确定性：同 B 重跑 2 次输出逐行一致

## A_Compare.rpt 格式（从脚本 regex + run 输出反推）

```
=== PowerUp at 10 ps ===                      # section header (或无 === 包裹: "PowerUp at 10 ps")
... at 32170828680 ps, DQ[5] ODT: 0, Exp_ODT: 11       # ODT 行 (DQ|DQS_[tc])[idx] ODT: act, Exp_ODT: exp
... at 32170828680 ps, DQ[4] ODT: 0, Exp_ODT: 11
... at 32172997260 ps, DUT_DQS_t: z, Exp_DQS_t: 0      # DATA 行 DUT_DQ|DUT_DQS_[tc]: act, Exp_DQ|DQS_[tc]: exp
... at 32173011020 ps, DUT_DQ: z, Exp_DQ: 10010
PSD0 PUMP Error                                        # PUMP 错误行
REF All/SRE Error                                      # REF 错误行
```
section: PowerUp @10, MrConfiguration @32164685970, 0-MCMEMRUPD_idle_state @32170828110, 0-MCMEMRUPD_active_state @32202090830, 0-MCMEMRUPD_sref_state @32233068030

## 真实数据基准（A，gate_pat1，run msg24 输出）

- sections: 5 ; ODT events: 9384 ; DATA events: 1703 ; PUMP errs: 27 ; REF errs: 20 ; lines: 54049
- ODT per-section: idle 3066@1022ts / active 3483@1161ts / sref 2835@945ts
- DATA per-section: idle 601@597ts / active 590@590ts / sref 512@512ts
- DQ no-return 83% (723/866) / DQS_t no-return 90% (750/837)
- verdict: READ DATA 86% high-Z / ODT 98% OFF

## 造题方案（下轮合成）

- **case_id**: EDA-Eval-DesignFlow-DqDqsPhaseAlignCheck-001
- **domain**: digital / verification, **L1** judge_layers=[L0,L1]（报告是文本文件，subprocess 跑候选 py，无需真 EDA）
- **附件 A**: `A_Compare_A.rpt`（按上述格式合成，5 sections，ODT/DATA/PUMP/REF 各类事件，act=z/exp 有值，ODT act=0/exp≠0）+ `task.md`
- **隐藏 B**: `A_Compare_B.rpt`（不同 section 名/时间戳/事件数/act-exp 值：例如 DQ no-return 70% / ODT-off 60% / 不同 section 数 4 → 防硬编码 A 数值）
- **reference**: `rcd_dq_phase_check_ref.py`（基于 trace msg6 脚本 + msg21 DQ/DQS_t 拆分 + msg24 输出格式精炼，去 A 硬编码）
- **check.py**: 12 条独立断言（见上「关键独立条件」），subprocess 真跑候选 on B
- **3 negative**:
  - neg_stub: 空壳只 print 期望串 → ②③④⑤⑥⑦⑧⑨⑩⑪ FAIL
  - neg_hardcode: 硬编码 A 的数值（9384/1703/86%/98%）→ ③④⑤⑥⑦ FAIL（B 数值不同）
  - neg_noqsplit: 不做 DQ vs DQS_t 拆分 → ⑨ FAIL
- **DEBT**: 本轮（r1704）深读未合成 → 下轮（r1705）交付

## 抓到的真实参考脚本

`designflow/.scratch/r1704/script_initial.py`（msg6 editor new_text，4985 字符，完整可跑）。下轮合成时基于此 + msg21 拆分逻辑 + msg24 输出格式精炼。

## trace 工具调用统计

editor=多（rcd_dq_phase_check.py 10 次 edit + RESUME 快照 + run_sideband_gate_resume.sh 等）/ run_approved_command=多（脚本跑 A_Compare.rpt 7 次）/ read_files=多（top.sv/compare_tasks.sv/testbench.v）。印证「解析报告 + 量化对齐」是真实难点（多次 bug 修：section 头格式 / print 参数 / DATA 无 idx）。
