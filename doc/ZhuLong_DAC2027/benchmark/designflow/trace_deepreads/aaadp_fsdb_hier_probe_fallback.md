# Deepread — aaadp (wellesc@hfeg0plg17, mc194, waveform)

session: 1789362375249_aaadp.messages.json (472 msgs, 1.36MB)
keywords: netlist:469;waveview:268;synthesis:9;synopsys:6;hspice:5;pyaether:1;calibre:1;aether:1
FRESH: yes (4-shard ledger col1 交叉无命中)

## 用户真实意图脉络

会话主线是 AutoDebug V1 项目（DRAM 读路径 fail-case 自动调试 agent）的开发/调试。
- 前段(idx 0-340): V1 vs V0p1 重构漏洞审计、AutoDebug 全量测试启动、API key 替换为 zl 工具(cxmt-glm53-flash)。
- **核心 D-domain 任务 (idx 355 + 435)**:
  - MSG#12 (idx 355): 「对于 input 和 output net，fsdb 中只有当前 input net 的最浅层的 hierarchy 才会存在。对于 log 中的 nodata hierarchy 测试验证一下这个结论（probe 区间整个时间区间）」
  - MSG#14 (idx 435): 「结论是否可以改到 autodebug agent 工具中，当 probe net 为 input 或者 output pin 时，找浅层 net hierarchy probe fsdb」

## agent 做了什么

1. 写 `verify_fsdb_hierarchy.py`：对一个 NO_DATA 的 net（abus chain），在所有 hierarchy 层级（L0 root bare name → L6 最深 subckt 路径）用 WaveView probe 整个时间区间 (0n..2000n step 10p)，报告每层 HAS_DATA/NO_DATA + 点数。
2. 验证结论：L0/L1/L2（port 连接层路径）HAS_DATA(2pts)，L3-L6（subckt 内部连线）NO_DATA。修正了用户表述——不是"只有最浅层"，而是"只有最浅若干层 port 连接点有数据"。
3. 实现到工具链：`tools.py:_enhance_fanin_result` 给每个 net 加 `fsdb_probe_path` 字段（调 `resolve_net_aliases` 取 alias 链，选最浅有数据 alias）+ `fsdb_aliases` 列表；同步改 `prompts.py` 告知 LLM 用 fsdb_probe_path 探针。功能测试确认深层 net (7 层) 的 fsdb_probe_path 正确回退到 root bare name。

## reframe 为 self-contained offline case

真实交付 = fsdb_probe_path 回退路径解析逻辑。reframe 为纯 stdlib 离线脚本（L1-offline）：
- 输入 `alias_map.json`：每 net 的显式 alias 链（deep→shallow，叶名在各 hierarchy 边界被 subckt port 改名，**不能靠按 `.` 拆分推导层级**）。
- 输入 `fsdb_log.txt`：每 alias 路径的 probe 结果（HAS_DATA+点数 / NO_DATA）。
- 输出：每 net 的 levels[]、shallowest_data_level、fsdb_probe_path、original_has_data、needs_fallback、fallback_available + summary。
- A(可见) = 4 net（abus 链深→浅 L0-L2 有数据需回退；dataloc 链仅 L1 有数据；单层 bare net 已在 root；wenb 链全 NO_DATA）。
- B(hidden) = B_primary(4 net 不同 hierarchy) / B_edge(单层/仅最深有数据/两层) / B_anti(3 net 完全不同路径)。
- B 与 A：net 路径/层级数/点数/数据可用性全不相交 → 防硬编码。

## 与既有 D case 区别

- WvFsdbBatchOpenCmd-001(ayinb 同用户不同 session): fsdb 批量打开命令构造。
- WvSupHoldMeasGen-001 / WvDumpSignalAnalyzeProduce-001: 波形测量/信号分析。
- 本案: FSDB net hierarchy 深度解析 + probe 回退路径选择（netlist alias 链 × fsdb 数据可用性 → 最浅有数据路径）。判定对象/算法/输出 schema 全不同，不构成重复。
