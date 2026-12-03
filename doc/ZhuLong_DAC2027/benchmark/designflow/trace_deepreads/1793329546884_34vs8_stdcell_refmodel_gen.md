# Deepread: 1793329546884_34vs8 — StdCellAutoTB_V2 std-cell refmodel generation

- **Trace**: wellesc @ hfeg0pkn002, session 1793329546884_34vs8 (mc85)
- **Keywords**: drc:91;verilog:46;synthesis:35;lvs:22;systemverilog:20;analog:12;netlist:11
- **Tools**: 19 synthesis, 11 netlist, 1 pyAether
- **Domain**: digital (std-cell library / auto-testbench)
- **226 msgs, 5 user inputs**

## 用户意图（逐条）

1. `/home/wellesc/StdCellAutoTB_V2/test_dut/errocell.sv 作为待测试DUT，开展检查` — 用 errocell.sv (module ffrsqLx2, FF with RN/SN async) 做 DUT，跑检查
2. `时序 refmodel ⚠️ 可行但未生成 — 可通过 refgen.py FF 模板生成 先生成再检查` — 先用 refgen.py FF 模板生成 refmodel 再检查
3. 关键发现：RN/SN 命名与功能相反（nor-not SR 结构：RN=0→Q=1=Preset, SN=0→Q=0=Clear）。`我给的dut是错的，refmodel不要受到这个影响，这种情况是dut错了`
4. `02_errocell.sv 把这个作为DUT，测试其功能是否正常`
5. `现有管线能检查出类似的错误吗` — 管线能否检测这类错误

## Agent 工具链

read_files (errocell.sv/config.yaml/docs/src/refmodel.py/tbgen.py/inventory.py/refgen.py/templates/golden_dut) → list_allowed_files → search_codebase → run_commands (grep/模块计数) → run_approved_command (python 分析脚本) → editor (写 analyze_errocell.py / check_errocell_p1-p3.py / manifest/ffrsqLx2.yaml / refmodels/ref_ffrsqLx2.sv / docs/errocell_CHECK_REPORT.md) → 逻辑追踪发现极性反转 → 修正 manifest + refmodel

## 关键产物

- `manifest/ffrsqLx2.yaml`：pins + refmodel(type=ff, edge=rise, clocked_on=Ck, next_state=D, clear='!RN', preset='!SN', priority=clear)。注意：manifest 用**标准命名约定**(RN=reset, SN=set)，refmodel 代表正确行为，DUT(errocell) 是 buggy 的，对拍捕获。
- `refmodels/ref_ffrsqLx2.sv`：行为级 FF，always @(Ck or RN or SN)，按标准极性 RN=0→Q=0/SN=0→Q=1
- `templates/ref_ff.sv.tmpl`：FF refmodel 模板
- 多个分析脚本 (temp_script/)

## 智力核心

1. 解析 DUT 门级网表（inv_base/notif0/notify1/weak 驱动 + specify 块）
2. **追踪门级逻辑确定异步控制实际功能**（极性反转检测：RN=0 实际→Q=1 因 nor-not 结构）
3. 按 manifest schema + refmodel 模板生成产物

## Case 合成（B档 synthesized）

真实 DUT 是晶体管级 FF（notif0/notify1/weak 驱动器），用 stdlib 仿真不可行（notif0/weak 语义复杂）。**Reframe**：抽取异步 SR 锁存器核心（交叉耦合门 + 控制脚反相器），用基本原语(not/nor/nand/and/or/buf/assign)重构，**保留同样的智力核心**——追踪门逻辑确定实际控制极性 vs 误导性命名。

- DUT A (visible)：NOR 锁存器，active-low RN/SN，**反转极性**(RN=0→Q=1 preset, SN=0→Q=0 clear)
- DUT B (hidden)：NAND 锁存器，active-high SET/RST，**正常极性**(SET=1→Q=1 set, RST=1→Q=0 reset)
- B 与 A 不同：模块名/引脚名/门类型/有效电平/极性 → 反硬编码

判分：独立门级仿真器（X 传播含 forcing 主导 + 不动点迭代 + hold-combo flip 法）重新推导 B 的期望 clear/preset，核对 SUT 产物。11 断言 + 3 negative（empty/naive/stub）全 FAIL。

诚实披露 B档：real trace = 晶体管级 FF；reframe 到门级 SR 锁存器异步核心以使 stdlib 仿真可行，智力内容（极性判定）忠实保留。
