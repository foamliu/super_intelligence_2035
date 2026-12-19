# deepread: 1795691853777_hsxd6 (dsgao @ hfhds206)

- shard D, domain analog_context (netlist_wave), mc=264 (analog:585 / netlist:124 / verilog:74 / drc:60-falsepositive / cmos:42)
- 216 msgs, 1.13MB, 多轮迭代 verilog TB pattern 生成, 单轮闭环
- synthesized-reframe A 档 (LIVE-NA: 纯生成逻辑, 无 EDA tool 产物依赖), 交付 case `EDA-Eval-DesignFlow-TmPatternGenProduce-001`
- 来源 `.75` `/home/t0002965/log/ssh_eda_search_20261130_041358/summary.tsv`; D-pure top fresh (top130 D-pure 全 claimed 后, lower-mc 段 hsxd6 mc264 居首)

## trace 溯源 / fresh 判定

- r1998 收口后 top400 D-pure 仅剩 gd4ar/acjhf 两 fresh, 均被 r1998 用尽 (acjhf 作 CROSS_TRACE_DUP of gd4ar).
- 本轮重扫 .75 summary_20261130_041358 的 D-pure 候选, top130 全 claimed; 下探 lower-mc 段得 41 fresh, 居首 hsxd6 (mc264, dsgao@hfhds206).
- hsxd6 曾被 C-ledger 误 park (drc kw 假阳, 源自路径 `/proj/drcpa/`), C-note 自身标注「hand to A/D-domain」. 实为 D-pure analog_context (DRAM analogsim verilog TM pattern). --force mark 入 D, 1-trace-1-case D case 取代 C parked.

## 真实任务原貌

dsgao (DRAM analogsim 工程师) 要为 `TM_MA.csv` 里每个 testmode control bit (CM) 写一个 verilog testbench pattern 文件, 遵循既有 `Ras001_Perbank_TRCDvsTRP.v` 的 task 骨架, 让用户在波形里逐项核对每个 CM 的全部 op 码值.

关键用户消息 (216 msg 迭代):
- **msg0**: 「write verilog TB for testmodes, ref Ras001_Perbank_TRCDvsTRP.v」
- **msg26**: 命名 `Ras001*_TM`, 按 `TM_MA.csv` 行序
- **msg44**: 第一个必须是 `Ras001_cm0_ro_EBlstrsEnBGBB1.v` (确立 Ras%03d_<base>.v 命名)
- **msg84**: 多 bit CM 用 for 循环, **不是** 一个 bit 一个文件 (关键设计决策)
- **msg132**: refresh CM 需要 `RefreshSB`, HT 需要 TS TM trigger (确立 REFSB vs ACT 命令分支)

## agent 最终生成逻辑 (msg202 diff)

- `REFSB_TRIGGER` set: SaNPHT/NcAdjHT/NcAdjHtDisN/SenseLTHTSw/SdtTsHtFlag + refresh trims (RefWlOn2SaOn/RefNcDly/RefNcAdj/RefToggleAdr/Ref2StepSaDis/RefNegPwrDis/RefDisEqio)
- op_expr: 连续 field → `(i<<op0)` 或裸 `i` (op0==0)
- op_mark: 窄 bitmask (只置目标 bit, NOT 111111)
- MA hex → octal (`9'o<oct>`)
- 单 bit CM: 单条 Load_TestMode, 无 for 循环, op==op_mark==单 bit 掩码

真实 TM_MA.csv 有 ~119 base CM (66 单 bit + 53 多 bit).

## reframe (offline-python-reframe, LIVE-NA)

纯生成逻辑 (verilog 文本产出), 无 EDA tool 依赖 → judge_layers=["L0","L1"], 无 check_live.

- **A (visible)**: `tm_ma_A.csv` 9 个代表性 CM (覆盖 ACT/REFSB, 单/多 bit, 不同 group)
- **B (hidden)**: `tm_ma_B.csv` 10 个 CM (不同 CM/MA/bits, 与 A 无重叠)
  - 5B[2,3]→9'o133 / 108[0-5]→9'o410 / 11A[0-3]→9'o432 / 13D[0-2]→9'o475 / 21C[0-5]→9'o1034 / 155[0-5]→9'o525
  - op_mark 窄: 5B[2,3]→6'b001100 / 13D[0,1,2]→6'b000111 / 11C[5]→6'b100000 / 11A[4,5]→6'b110000
  - 多 bit for 循环 (width2→i<4, width6→i<64, width3→i<8); 单 bit (NcOff 11C[5]) 无循环
  - REFSB (NcAdjHT/RefNcAdj) 含 RefreshSB 不含 Active; ACT (AsyncPreTrim/TWRvsTRP/NcOff) 含 Active+Precharge
- 剥掉 split-register CM (`136[1]|EC[...]`) 简化 op-expression 逻辑 (预算内)
- 参考生成器 `tm_pattern_gen_ref.py` (= `gen_tm_patterns.py`): hex→oct, mask6, parse_ma_op_pairs, op_expr_for_reg, emit_file, generate, main CLI `gen_tm_patterns.py <csv> <outdir>`

## check.py — 13 条独立断言 (k_check==k_rationale==13)

1. gen_tm_patterns.py 可 compile
2. 在隐藏 tm_ma_B.csv 上运行 exit 0 且产出恰好 10 个 Ras*.v, 文件名/顺序 = Ras%03d_<base>.v 按 CSV 行序
3. 每个文件含 `task <base>(` 声明
4. MA hex→octal 正确 (5B→9'o133 / 108→9'o410 / 11A→9'o432 / 13D→9'o475 / 21C→9'o1034 / 155→9'o525)
5. 窄 CM 的 op_mark 是只置目标 bit 的窄掩码 (NOT 111111): 6'b001100 / 6'b000111 / 6'b100000 / 6'b110000
6. 多 bit CM 用 for(i=0;i<2**width) 循环 (i<4/i<64/i<8); 单 bit CM (Ras007 NcOff 11C[5]) enable 之后不得出现 for
7. op 表达式: op0!=0 连续 field → (i<<op0) (Ras001 i<<2 / Ras008 i<<4); op0==0 → 裸 i (Ras003 .op(i))
8. REFSB-trigger CM (Ras009 NcAdjHT / Ras010 RefNcAdj) 含 RefreshSB 且不含 Active
9. ACT-trigger CM (Ras001/Ras003/Ras007) 含 Active 与 Precharge
10. 每个文件含骨架: pattern_name= / tbcontrol.timingcal="auto" / Enable_TM() / cm0_ts_LoadCmEn enable
11. 每个文件含 X4 handling: dutconfig.dqmode==X4 与 wrptll=1'b1
12. 单 bit CM (Ras007 NcOff 11C[5]) enable 之后的 Load_TestMode 用 9'o434 与 op=6'b100000 (op==op_mark==单 bit 掩码)
13. REFSB 多 bit CM (Ras009 NcAdjHT width6) 仍带 for(i<64) 循环

## 自验

- REF check PASS 13/13 (python3 check.py → exit 0)
- negative_selftest ALL NEGATIVES FAIL = True (exit 0)
- §4.9 三假全 FAIL:
  - `naive_empty.py` (不产出任何 .v) → file count 断言 fail
  - `naive_print_expected.py` (只写 placeholder `task <base>();` 无生成逻辑) → MA-octal/op_mark/skeleton 断言 fail
  - `core_deleted.py` (op_mark 恒 6'b111111 而非窄掩码) → op_mark-narrow 断言 fail
- check 返回 True/False 严格契约 (try/except → False)
- check_sha256=3625dd5bbe3154c947ce49e7a1be54523f948f85eb55ba4887df63bbf4460bfa 一致
- 没碰任何 *.jsonl (build 产物, gitignored); build_jsonl D 686→687 含新 case
- harness SKIP_RUN=1 preflight green: workdir 建, attachments copied (tm_ma_A.csv + rules.md), leak 自检通过
- 台账 mark✓ (D, --force 跨 shard 覆盖 C 误 park)

## 交付清单

- `cases/D/EDA-Eval-DesignFlow-TmPatternGenProduce-001.json`
- `assets/EDA-Eval-DesignFlow-TmPatternGenProduce-001/{tm_ma_A.csv, rules.md, hidden/tm_ma_B.csv, hidden/hidden_manifest.json}`
- `reference/EDA-Eval-DesignFlow-TmPatternGenProduce-001/{check.py, gen_tm_patterns.py, tm_pattern_gen_ref.py, negative_selftest.py, reference_submit.zip, negative/{naive_empty.py, naive_print_expected.py, core_deleted.py}}`

## 双仓提交

- super_intelligence_2035 (main): deepread note + ledger D mark (+C parked 保留) + MEMORY_D + daily
- EDA-Flow-Bench (master): case json + assets + reference

## 教训 / 备注

- **fresh 池趋紧**: top130 D-pure 全 claimed, 本轮下探 lower-mc 段 (top fresh hsxd6 mc264). 下轮需扩 mc<5 池或等新 summary 扫描.
- **drc kw 假阳**: 路径含 `/proj/drcpa/` 触发 drc keyword, 实为 DRAM analogsim verilog TB. 后续预筛需 path-aware 排除已知假阳路径.
- **split-register CM 剥离**: 真实 CSV 有 `136[1]|EC[...]` 跨寄存器 CM, reframe 为预算内简洁起见从 A/B 都剥掉, op-expression 逻辑聚焦连续 field. 若后续要覆盖 split, 需扩 check 断言.
- **LIVE-NA 判定**: 纯文本生成 (verilog pattern) 无 EDA tool 依赖, judge_layers 仅 L0+L1, 无 check_live. 与 r1998 (truth-table lookup) 同属 offline-python-reframe 类.
