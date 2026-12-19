# deepread — 1796087379580_cw3hf (zhililu / hfeg0pkn005, mc97)

**真实任务**：zhililu 上传两份从同一 analog_core 设计导出的 spectre 网表（top_error 仿真错 / top_right 仿真对，各 ~900KB / 61 subckt），要求逐项对比列出不同以定位错误根因。

**用户意图演进**（5 条 user msg）：
1. msg0：「帮我对比这俩网表，将其中不同的地方都列举出来，我好看看什么原因导致的结果出错」(附 top_right / top_error)
2. msg18：analog_core 是同一器件只是更新过、比较器大改但指标 OK、电容 model 更新尺寸变但容值基本不变、20 级反相器链 I_INV_1X_SVT_39<19:0> 两版都有（agent 之前看错了）、其他变化要仔细列
3. msg30：CHVSEN_Delay 不用管、只对比 analog_core、op1/op2 是新增 dummy 管、重新分析
4. msg48：把网表上传到 workspace
5. msg49：「两份网表里 NM2 和 PM19 的栅级连接能一样吗？你为什么不说」——根因被漏掉的现场

**真实 diff（analog_core 实例级，spectre `subckt`/`ends` 块解析）**：
- 顶层 analog_core 子电路改名：`VS_Analog_core_1`（error）→ `CHVSEN_Analog_core`（right）
- 实例增删：error 独有 `IPRB0` / `I_C_TRIM_VMCV_78`；right 独有 `I_CHVSEN_C_TRIM_54`
- 子电路改名例化（同名实例、同端口、model 变）：`I_TS_OPAMP2_0` CHVSEN_OPAMP2→CHVSEN_OPAMP2_schematic；`I_VS_IREF_47` CHVSEN_IREF→CHVSEN_IREF_schematic
- 电容参数变化：C12 mr 8→10 + nf 46→60；C14 nf 42→70；C0 nf 25→40；C13 mr 39→40 + nf 25→40（即 msg18「电容 model 更新尺寸变」）
- **栅极错连电源 bug（根因，msg49）**：
  - NM2：error `(net11 VDDA net36)` gate=VDDA（电源）→ right `(net2 chg_en VMCV)` gate=chg_en（信号）
  - PM19：error `(net36 VSSA net11)` gate=VSSA（地）→ right `(VMCV chg_enb net2)` gate=chg_enb（信号）
  - error 版 NM2/PM19 栅极被错连到电源 rail（常开/常关），right 版才正确接 chg_en/chg_enb 信号构成正常 inverter 对
- 大量 net 自动改名（net15→net9 / net14→net4 / net33→net23 … 共 38 对一致 1:1 rename）——纯文本 diff 会被淹没，功能性 bug 被漏掉（正是 msg49 agent 漏报的现场）

**抽离的可离线判分子任务**：spectre 网表 analog_core 子电路结构化 diff 工具 netlist_diff.py——解析指定 subckt 的实例（名/端口列表/model/关键参数 w·l·nfin·mr·nf），分类报告：实例增删 / 子电路改名 / 参数变化 / net 自动改名映射 / **栅极错连电源 bug（MOS gate 端口在两版间 supply↔signal 翻转）** / 其他无法解释的端口变化。A=真实 top_error/top_right 摘录（剥离冗余参数，71KB/65KB）；B=合成（MyAnalog_core，M2/M4 栅极 bug、C1 nf 20→40、I_SUB1 SUB_FOO→SUB_FOO_v2、I_OLD_ONLY/I_NEW_ONLY 增删，与 A 完全不同实例名反硬编）。

**case**：EDA-Eval-DesignFlow-SpectreNetlistGateDiff-001（physical_verify L1，k15）。
