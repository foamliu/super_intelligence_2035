# Deepread — 1796042092955_ke7dw (jolinz@hfeg0plg99)

- session: 1796042092955_ke7dw.messages.json (250 msgs, 1.1MB), mc=272
- domain: verification (netlist port↔wire naming check)
- user: jolinz, host: hfeg0plg99, DDR6 testchip gate-level netlist maintenance

## Real task
jolinz 要做一个 netlist check 工具：检查仿真网表里 module 之间互连时「port 名」与「实际相连 wire 名」的匹配程度，筛出可疑接岔的 high-risk 连接供人工复核。最终交付 `/home/jolinz/netlist_check.py`（纯 Python stdlib），输出 `AI_check.csv`（列：父module,module_name,inst_name,port_name,wire_name,risk,原因），从真实大网表 151197 条收敛到 174 条 cm* high。

## 关键需求演进（trace-faithful）
- U0/U3: grill-me 确认需求 → netlist check 工具，port/wire 匹配
- U30: CLK→ClkN、OffP→OffN 算匹配；CLK→OffN 算不匹配；主干特征部分一致=正常，主干完全不同无共同核心词=问题
- U34: 省去 mid，只判 high risk
- U36: 只输出 CSV，关键列含父module/原因类型，命名 AI_check
- U38: 验收=真实大网表跑通+人工抽查 high 属实
- U40: 字母不区分大小写，极性/互补后缀不影响
- U42: 没连接的 port 报错；有赋值的不需要
- U162: PUAdd/电源相关、tim 相关都过滤
- U178/194: port 名 <10 字母过滤（内部小模块短引脚）
- U218: 主要检查 cm* 相关，其他砍砍
- U232: 就交付这 174 条

## 真实网表路径（生产，沙箱不可达）
`/rundata/dscqa/V0/simdir/verilog/yulin/verilog.ddr6.dscqa.1001/netlist/V0_DDR6TOP_2026Nov26.140118/netlist`

## agent 交付
- `/home/jolinz/netlist_check.py`（纯 Python stdlib），CLI `python netlist_check.py <netlist> [-o dir] [-f name] [-v]`
- 最终 174 条 high（cm* 聚焦），原因：主干不匹配 + 位宽不匹配(4条)
- 修复的真实 bug：非 ANSI 头部裸端口名覆盖 body 正确位宽 → 位宽误报 39111→77

## case 化决策
- A 档 trace-faithful：prompt 用 jolinz 原话逐字，规则按 trace 收敛口径固化（互补对互换=MATCH、主干完全不同=high、位宽/未连接另报；过滤：<10/电源/tim/非cm/叶模块）
- 离线化：纯 Python 网表解析，无 EDA license 依赖（与 PtSession 同模式）
- asset A：netlist_A.v 脱敏采样（cm0_ts_* 命名约定），4 条 ground-truth 报告行
- hidden B：cm2_io_* 前缀/32-16 位宽/不同 module 名，反硬编
- 20 断言（a1-a15 + b1-b5），5 negatives（noop/print-only/hardcode-a/naive-no-filter/core-deleted）+ empty_zip，distinct tags {a1,a2,a3,a4,b2}
- 独立 oracle：check.py 手写 ground-truth 行集合 + 端口级 absence 检查，与 ref 实现独立
