# Deepread: 1795571846463_kajth (jingjiew @ hfeg0plg97, mc=178, analog_context)

**trace_source**: user=jingjiew, host=hfeg0plg97, session_file=1795571846463_kajth.messages.json, match_count=178
**domain**: analog_context (D-pure; analog:1374 主导, verilog:540, systemverilog:58, netlist:49, waveview:15)
**size**: 1.9MB / 224 msgs (user ~30 / asst ~194)
**project**: `/proj/dscqa/V0/...` — DDR6 DSCQA FSM autocheck (tCLK2DQO internal check) on FineSim mixed-sim FSDB

## 对话流（多子任务）
- **M1-43**: tCLK2DQO 测量逻辑修复 — 原代码只监控 dq0_0/dq0_1，需监控全 DQ lane（dq{0..5}_{0,1}）；RL = mr_da.MR8_rl_num×4+68
- **M45-90**: fsm_autocheck.log 逐行分析 — reset $fdisplay bug、RL 值歧义、$fdisplay 跨行字符串拼接 / %0t 格式 xrun 不识别
- **M96-130**: **DQ 信号永不跳变根因诊断**（本案取材内核）
  - signals_def.sv 中 `reg dq0_0..dq5_1` 只是声明，无 stimulus 驱动
  - signal 文件第 2035-2046 行有 DUT 路径 `xi_ddr6top_r.dq5_0`，但第 2050-2063 行有裸名重复（无路径）→ getcsv.pl 导出失败
  - **根因**：vec2verilog.pl A2D 阈值默认 0.5V，DQ 模拟摆幅仅 0.45V → 0.45 < 0.5 → 永远转 '0' → 永不跳变
  - %sig_vl 哈希仅有 stg1_p=0.3 / dqstin=0.15，无 DQ 条目
  - 修：加 dq{0..5}_{0,1} => 0.3 进 %sig_vl，或把默认阈值降到 0.3
- **M130-170**: .vec 导出不全 — DQ .vec 数据只到 391.9ns，READ 在 428.7ns → getcsv.pl 未设 sx_set_probe_window，WaveView sx_export_data 有 max_points 截断 → 修：加 `sx_set_probe_window 4.0e-7 5.0e-7`
- **M173-225**: tCLK2DQO 算法本身 — CK_ref 该取第 4 还是第 (4+RL) 个 CK 沿；DQ 捕获该用 posedge；cmd_string vs psd0_read_cac vs PDRIVER.CS 哪个才是真正命令发射时刻（read_cac 晚 5-6 CK，cmd_string 早太多）

## reframe（本案）
- **取材段**: M124-161「DQ 信号永不跳变 → A2D 阈值诊断」
- **用户意图原话**: 「为什么 DQ 信号在仿真里从不跳变？」「DQ 电压 0.45V，默认阈值 0.5V → 永远转 0」
- **任务形态**: 写诊断工具 `a2d_diag.py`，输入 FineSim FSDB 导出的模拟 .vec 时序 + 阈值配置（perl %sig_vl 风格 default + override），模拟 A2D 转换，识别「永不跳变」信号并归因（阈值过高 / 静态信号 / 无数据），给出阈值修复建议
- **判分对象**: 候选 a2d_diag.py 在隐藏 B 上跑出的 report.json（结构化诊断报告）
- **L1**（纯 stdlib Python，离线解析+断言）
- **A**（SUT 可见）: dumpfsdb_A.txt（6 信号，DQ 摆幅 0.45V < 默认 0.5V）+ threshold_A.conf
- **隐藏 B**: dumpfsdb_B.txt（8 信号，名字/电压/拓扑与 A 完全不相交）+ threshold_B.conf
- **k_check=15**

## 资产
- A/B fixture 由 gen.py 确定性生成（不同 seed，信号名/电压/阈值全不相交）
- gold = a2d_diag.py（独立 oracle 重算，不 import solve.py）
