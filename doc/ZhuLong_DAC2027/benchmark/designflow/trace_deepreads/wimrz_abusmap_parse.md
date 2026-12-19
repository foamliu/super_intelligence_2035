# deepread: wimrz — DQ→Abus 位映射手搓表解析 (AbusBitmapCsvParseProduce-001)

## trace 元信息
- session: `1795568271644_wimrz` (archive: `.messages.archive.json`, 18.8MB, 10 chunks ~821 msgs)
- user: my7li, host: hfeg0pkn005 (10.129.2.14), cwd `/home/my7li/agentdir/iejoal/V0`
- model: deepseek-v41-flash-eda, scene=普通对话 engine=virtuoso, interactive, exit=1 (failed_external_process_exit)
- match_count: 3925 (netlist 主导；schematic 63, virtuoso 35, skill 11, pyAether 9)
- 时间跨度: 2026-11-25 ~ 2026-12-01

## 用户真实意图演进
my7li 在 iejoal DRAM 项目上开发 dqtool（DRAM 网表分析工具，核心是 main_py37.py GUI）。会话极长，意图多次演化：
1. 确认 virtuoso 桥接工程 → 检查 dqtool 目录
2. 例程测试：找 CA 训练用的 LFSR、分析 DQ pad 电路（p2s/s2p）
3. **核心沉淀**：单步 trace datapath（DQ→DqPad→p2s→...→Abus→...→BL），用 main_py37 的查询功能（grep csv）逐跳推进，把 trace 计划/log 沉淀成 skill
4. cm 系列 testmode 知识库挖掘
5. **abusmap.csv 子任务**（本案聚焦点）：用户手搓 DQ→Abus 位映射表，让 agent 写 `abusmap_to_topo_rules.py` 把手搓表转成 topo_rules 的 abus 段供 main_py37 消费。核心校验=「位预算闭合」：24beat×12dq=288 格 - 32 mask = 256 数据格 == 16 Abus×16 位。用户先保存手搓表，agent 审计发现 DQ8/DQ9 beats4-7 重复写 Abus12<0..7>（beat0-3 已写），用户原话「这个是我的笔误，你改一下csv」。
6. main_py37 打分机制修正、规则解耦（csv→json→main）、mainpy37rules 分支

## 聚焦子任务（reframe 为本案）
- **输入**: 手搓 abusmap.csv（header `beats,0..N-1` + DQ rows，cell ∈ {`Abus<n><b>`, `FIXL/M<n>`, `FIXL/L<n>/I<n>`}）
- **真实产物**: `/home/my7li/Desktop/dqtool/tools/abusmap_to_topo_rules.py`（22KB，依赖 table_schema/table_shape/table_shape.DEFAULTS）
- **核心校验逻辑**（从参考脚本提取）:
  - 结构：1 block, 24 beats, 12 DQ rows, 每行 24 cells
  - 逐格 parse: RX_ABUS=`^Abus(\d+)<(\d+)>$`, RX_FIX=`^FIXL/([A-Z])(\d+)(?:/([A-Z])(\d+))?$`
  - 重复检测：每个 (abus,bit) 至多写一次，重复报位置
  - 容量：abus_count×abus_width（16×16=256）
  - 漏写（holes）：allslots - set(slots)
  - 越界：abus >= abus_count 或 bit >= abus_width
  - 掩码连续：FIXL/M, FIXL/L 编号 == 0..N-1
  - 位预算闭合：n_abus + n_mask == beats×lanes AND n_abus == abus_count×abus_width

## reframe 决策
- 参考脚本耦合 dqtool codebase（table_schema/shape/topo_rules.csv），不可作自包含题。reframe 为纯 stdlib 解析器：读 csv → 逐格解析 → 5 类校验 → 输出结构化 JSON。
- abus_count 由 max(Abus 下标)+1 推导（不外部传入），abus_width 固定 16（DRAM 约定）—— 这样隐藏表可用不同规模/拓扑测通用性。
- A = 真实 abusmap.csv（12DQ×24beat, 16Abus, M0..15+L0..15, closed）
- 隐藏 B1=8DQ×16beat 8Abus×16位 0mask (closed); B2=B1+重复格; B3=B1+位越界(Abus0<16>); B4=B1 改 7Abus+16mask (closed)
- 错误消息用词约定（判分按子串匹配）：dup/range/hole/budget/structure/grammar

## 验证
- gold `abusmap_parse_gold.py` 对 A/B1/B4 exit0 closed=true；对 B2 报 dup+hole exit1；对 B3 报 range+hole exit1。
- negative_selftest: gold PASS, print_only/core_deleted/hardcode_a 全 FAIL。
