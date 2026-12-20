# 深读笔记 · yua7b · ADEL→ADEXL netlist trigger SKILL 翻译

- trace: `1793956708971_yua7b.messages.json`（shaoyou@hfeg0pkn001, mc9, netlist:54/virtuoso:23/adexl:9）
- 大小 26KB / 8 msgs / agent=lead
- 真实用户意图：用户有一段 Virtuoso ADE L 导网表 trigger 的 SKILL 代码（`CXMTseDefineNetlistTrigger(simulator)`，用 `asiGetFlowchart`/`asiGetFlowchartStep`/`asiChangeFlowchartStep` + `preFunc`/`postFunc`，把旧 func 存到 `concat('CXMTsePostNetlistTrigger_ simulator)` 名下再装 CXMTse 自己的 trigger），问 ADE XL 怎么写等价代码。
- agent 调 AskEDA 知识库得到 axl* API 映射（`axlGetSession`/`axlGetFlow(session "netlist")`/`axlGetStep(flow "stepName")`/`axlChangeFlowchartStep`），session-based，symbol→string。
- 关键洞察：ADEL→ADEXL 是机械式结构变换（asi→axl API 替换 + session 获取重构 + step symbol→string），与真实 ADEXL 二进制无关 → 自包含可考。
- reframe：`adexl_trigger_gen.py` 读 ADEL trigger SKILL 文件 → stdout 输出 ADEXL 等价 SKILL。A 可见（用户原版 CXMTse/asiNetlist），B hidden（MyCo/asiSimulate，prefix+step+procedure+arg 全不同）防硬编码-A。
- check.py 13 断言在 B 上跑 candidate：zip 含脚本/py_compile/exit0/procedure(/axlGetSession/axlGetFlow(/axlGetStep(/无 asiGetFlowchart/无 asiGetTool/无 asiChangeFlowchartStep/B step 名 asiSimulate/B prefix MyCo/putd+concat+?preFunc+?postFunc 核心模式保留）。k_check==k_rationale==13。
- domain: schematic_netlist（netlist trigger）/ analog_context（Virtuoso ADE）。D shard 合规。
