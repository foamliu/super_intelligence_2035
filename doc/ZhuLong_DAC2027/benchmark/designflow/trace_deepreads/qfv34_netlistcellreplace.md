# 深读笔记: 1795142640082_qfv34 (sijialv@hfeg0pkn004, mc79, lvs:704;netlist:206)

## 源 trace
- session: 1795142640082_qfv34.messages.json (67 msgs, ~320KB)
- user: sijialv, host: hfeg0pkn004
- 真实路径: /proj/drvqa/V0/simdir/verilog/lvsijia/netlistai/ (autofs 映射 /rundata/...)
- domain: physical_verify (Verilog 网表 LVS 前置 — cell 替换)

## 用户意图（原话）
- U0: "/proj/drvqa/V0/simdir/verilog/lvsijia/netlistai  这个文件夹下有两个网表，一个是整个芯片的网表，一个是新修改的cell重新抽取的网表，帮我在整个芯片的网表中进行替换新修改的cell"
- U34: "确认C_WrApShiftsubNew这个模块新增的输入输出端口是否在fullchip中C_WrApShiftsubNew的父模块中存在"
- U35: "确认C_WrApShiftsubNew在fullchip中C的父模块Cell是谁"
- U46: (后续) 请复盘任务流程生成一个 Skill (skill-creator) — 非本题核心，本题聚焦 U0 的替换交付

## 关键产物
- netlistfullchip: 720839 行, 3864 module, 顶层 WOWTOP_1C2A
- netlistblock: 2032 行, 14 module, 顶层 C_WrApShiftsubNew (含子 cell C_WrApWRshift_edit / C_WrAp64TCounter_edit / C_WrAp128TCounter_edit + delay cell dlyg0of8LVs1_ut 等)
- 替换语义: 14 个 block module 中 13 个在 fullchip 已存在(替换定义), 1 个 (C_WrApWRshift_edit) 在 fullchip 不存在(作为新增 module 插入)
- 端口变化: 新版 C_WrApShiftsubNew 新增 output WRAP_O / input MR70OP1; C_WrAp64TCounter_edit 端口顺序变化; 父模块 C_WrApShift / C_APCtrl 无新端口信号源
- agent 流程: list_files → read 两个网表 → 写 analyze 脚本(python-runner 环境损坏 SIGABRT → 改 shell-runner .sh) → 定位 14 module 在 fullchip 位置 → 逐 module diff block vs fullchip → 找父模块/信号源 → ask_question(悬空 input 处理) → (U46 转 skill 创建)
- 实际合并交付发生在 msgs 20-44 (shell 脚本做替换+插入)

## reframe (analysis-Q&A/debug → script-deliverable)
交付 `netlist_cell_replace.py <fullchip_netlist> <block_netlist> <out_netlist>`:
1. 解析两个 Verilog 网表为 module 块 (module ... endmodule)
2. 对 block 中每个 module: fullchip 已存在→替换其定义; 不存在→追加插入
3. 输出合并后网表 (fullchip 其余 module 不变, 顶层不变, 无重复定义)
- LIVE-NA (纯离线 Python 解析 Verilog 文本), judge_layers=[L0,L1]
- 真实用户名/路径保留(trace-faithful), 附件为合成缩小版 Verilog 网表

## 资产设计
- A (SUT 可见): netlistfullchip.v (~10 module) + netlistblock.v (~5 module: 3 替换 + 1 新增 + 1 仅 block)
- B (hidden): 不同 module 名/端口/参数/版本 token 的新一对网表, 防硬编码 A 答案
- check 在 B 上跑候选脚本, 解析输出 module 字典, 断言: 替换模块含 NEW 版 token 不含 OLD; 未动模块(sentinel/top)逐字节不变; 新增模块存在; 无重复 module; module 计数; endmodule 配平; 实例化行保留; 3 seed 随机抽检不变模块一致
