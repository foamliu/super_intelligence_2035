# trace_deepread — 1794292979905_rlbv2 (wellesc @ hfeg0plg17, mc264)

## 选料
- D-pure 池 d>=1&d>c 阈值在 summary_20261130_041358 上 top-80 全已 touched（r1991 用掉 1rz8r 后高 mc 池耗尽）。
- 改走全量 D-pure 扫描（.75 awk → 2648 unique mc>=15 候选），本地用 4-shard 台账 normalized（strip .messages.json/.messages.archive 后缀）做 FRESH 过滤 → **538 条 FRESH** D-pure。
- 取 keyword profile：rlbv2 (netlist:786;verilog:662;drc:457;schematic:313;lvs:230) netlist 居首，强 D schematic_netlist；wellesc@hfeg0plg17 home guest-readable（r1990/r1991 验证），scp 成功 904KB/172msgs。

## 深读（172 msgs / 904KB）
- USER(msg0) 原话：「如果下面 dut，要把 verilog 仿真器编译能通过，还有哪些 cell 需要补充定义」
  - DUT: /home/wellesc/VerilogLibVerifiy/00_drcoa_stdcell_org
  - 现有 lib: /home/wellesc/VerilogLibVerifiy/a_test_orgnetlist/simlib/
  - 生成文档: /home/wellesc/VerilogLibVerifiy/a_test_orgnetlist
  - 仿真器环境: /home/wellesc/StdCellTB_Skill/StdCellTBSkill_V0
- agent 流程：list_allowed_files → read DUT 网表(final_merged_netlist_stdcell.v) + simlib 多个 .sv → 读 StdCellTBSkill SKILL.md → 写 analyze_cells.py（剥注释/指令 + module 正则声明 + 实例化语句识别 + 内建原语 built_in set 排除 + 集合差 missing = instantiated - defined - builtins）→ 多轮修 indentation bug → 后续 msg104 用户补 ntn_lvio_pc60 cell 定义 → msg110/111 用户要求按 tb_and2.sv 模板挑 cell 跑 xrun 仿真（nor2LV，37 chk 全 PASS）。
- 核心可判分子任务 = msg0：找缺定义 cell 名单（netlist 解析 + 集合差）。自包含可离线判分 → 选定。

## 合成（L1-offline produce reframe）
- 原 DUT 是 57 万行项目特定大网表不可移植 → reframe 为自包含小 Verilog 网表（DRAM stdcell testbench 风格），SUT 写 analyze_missing.py 解析 Verilog 找缺定义 cell。
- A (visible, attachment): dut_netlist_A.v — 顶层 CHIP_A，DUT 内定义 and2_A/inv_A/buf_A + CHIP_A；实例化 DUT-defined(3) + simlib cells(nand2_A/nor2_A/xor2_A, 在 simlib_A/simlib_base.v) + 缺定义(pcell_lvio_A/pcell_dio_A/antenna_A, 3 个) + 内建原语(nmos/pmos/and)。
- B (hidden, judge-only): dut_netlist_B.v — 顶层 CORE_B，DUT 内定义 mux2_B/dec_B/ff_B + CORE_B；实例化 DUT-defined(3) + simlib(and3_B/or3_B/xnor2_B) + 缺定义(pcell_pcmp_B/pcell_esd_B/levelshift_B/antenna_diode_B, 4 个) + 内建(nmos/not/or)。
- 反硬编码：A/B cell 名/实例名全不相交；A 缺定义 3 个 vs B 4 个（集合与数量都不同）；check.py 内嵌 A+B 常量 + neutral temp 路径（design.v / libdir/cells.v）防文件名嗅探；SUT 在 A 和 B 上都跑（硬编码 B 答→A 露馅，硬编码 A 答→B instantiated=9≠10 露馅）。

## check.py (16 独立条件, k_check==k_rationale==16)
①submit.zip 含 analyze 脚本 ②py_compile 通过 ③B 上 exit 0 + stdout 合法 JSON ④B dut_defined==4 ⑤B simlib_defined==3 ⑥B instantiated==10 ⑦B missing==4 ⑧pcell_pcmp_B∈missing ⑨pcell_esd_B∈missing ⑩levelshift_B∈missing ⑪antenna_diode_B∈missing ⑫and3_B∉missing(simlib-defined) ⑬mux2_B∉missing(DUT-defined) ⑭nmos∉missing(内建排除) ⑮or∉missing(内建排除)+B missing 集合精确等于预期 ⑯反硬编码:A missing 集合精确等于{antenna_A,pcell_dio_A,pcell_lvio_A}(3≠4)

## 自验
- REF PASS: analyze_ref.py → check.py PASS (16/16) ✓
- EMBEDDED-TEST REF PASS: case JSON test 字段提取 check 跑 REF → PASS ✓
- §4.9 三假 + naive_stub 全 FAIL (negative_selftest ALL_NEG_FAIL=True):
  - fake_core_deleted.py → FAIL（④B dut_defined=0≠4 空壳）✓
  - naive_stub.py → FAIL（⑤B simlib_defined=0≠3，把 module 声明当 missing）✓
  - fake_print_only.py → FAIL（⑯反硬编码 A 上输出 B 答 missing 集合不符）✓
  - fake_hardcode_a.py → FAIL（⑥B instantiated=9≠10 硬编码 A 答）✓
- SKIP_RUN=1 green: infra_fail=0, hook_blocks=0, leak 自检过（workdir clean no check.py/reference/hidden）, attachments 2 copied (dut_netlist_A.v + simlib_A dir via copytree), verdict=FAIL 仅因 SKIP_RUN 无 submit.zip（预期）✓
- build_jsonl D 679→680 case ✓

## 台账 / 变更登记
- 台账 claim + mark: 1794292979905_rlbv2.messages.json → case (EDA-Eval-DesignFlow-MissingCellDefFindProduce-001), covered 736→737
- 非 L2.live 改动（L1-offline case），不往 live_eval_changes.tsv 登记
- .75 eda_flow REACH_OK (open_session 秒级, run_commands 秒级, ssh e0031982@hfeg0plg17 scp trace 7s, 172 msgs 解析秒级, summary awk scan 秒级)

## 环境注意事项
- D-pure 高 mc 池（top-80）已耗尽；改全量扫描（2648 unique mc>=15）+ normalized FRESH 过滤得 538 条 FRESH，下轮仍有大量料。
- wellesc@hfeg0plg17 sessions 走 nested dir `/home/wellesc/.cline/data/sessions/<sid>/<sid>.messages.json`，e0031982 可读（home guest-readable）。
- 框架 attachments 不支持子目录内单文件（basename 丢失 subdir）；支持整目录附件（copytree）。simlib 必须以目录形式 attach。

## DEBT/WAITING
- DEBT=0 · WAITING=0
