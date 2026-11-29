# z90q7 deepread — single-point schematic net query (shunlinp@hfeg0pkn002)

- **session**: `1794821814363_z90q7.messages.json`, user=shunlinp, host=hfeg0pkn002 (10.129.2.11), mc=57
- **keywords**: calibre:323 / schematic:212 / lvs:7 / pyaether:1
- **domain**: physical_verify (Calibre SVDB net 查询；layout→schematic 交叉引用)

## 真实意图
shunlinp 手上有批量缺陷查询工具 `main.py`（= `defect_batch_query.py` v6.1），它读缺陷
CSV、生成查询网格、调 `calibre -query <svdb>` 查 net 名、画色图。太重了——他只想查
**一个点** (x,y)+layer 对应哪根 schematic net，不要 CSV/网格/色图。要求基于 main.py 已有
的 Calibre SVDB 三步协议开发单点查询脚本 `single_point_query.py`（纯 stdlib）。

## assistant 工具链 / 产物
- 读懂 main.py 三步协议：
  1. **Step1 net location**: `filter layers <L>` + `net location <x> <y>` → 物理 net ID（子进程
     `calibre -query <svdb>`，TCL 经 stdin 文件管道，cwd=svdb 父目录）
  2. **Step2 NET SOURCE**: `NET SOURCE <net>` → schematic 源名；全失败回退
     `dfm::get_source_name`；过滤 `DiscardRef<N>` 伪源；自引用(源==net)→未解析
  3. **Step3 NET TRACE**: BFS 逐层追溯父 net，每层 `NET SOURCE` 父 net；过滤垃圾 token
     （纯数字/含`:=()`/`//`开头），环检测；`--max-trace-depth 0` 关闭
- 交付 `single_point_query.py`（419 行，纯 stdlib：argparse/os/re/subprocess/sys/tempfile）
  + `test_single_point_query.py`（fake calibre 服务器 + 33 项自测试全 PASS）
  + `demo_run.py`（端到端复现 defect_12 NET TRACE 成功场景）
- 协议解析复用 main.py 的 `parse_responses` / `parse_responses_multiline`（处理
  `OK:`/`NOK`/`ERROR`/boilerplate `Ready to serve.`/`Terminating.` 后 footer 污染）

## 查重
已存在 case: DrcDeckCodeDescAudit / DrcDeckRuleProvenanceExtract / DrcDeckRuleCompare /
SvrfDeckStructureAnalyze / DrcSummaryCountCompare / DrcDeckSuffixXform —— 角度全不同
（本 case = 移植 Calibre SVDB 三步查询协议到单点脚本 + fake-calibre 协议级判分，
非 rule deck 解析/比较/suffix/summary/structure）。

## 合成的 case
`EDA-Eval-DesignFlow-SvdbSinglePointNetQuery-001` (physical_verify, L1 produce,
judge_layers=[L0,L1])。
- **A**（可见）: `main.py`（真实 1191 行批量工具全文）+ `task_brief.md`
- **B**（隐藏）: `scenario_B.json` — fake `calibre -query` 服务器场景（4 测试点：基础命中 /
  trace+多net primary / 无net / 自引用源；+depth-0 关闭变体），net ID 全新（L2A/L3B/L4 族），
  与 A 无任何 token 重叠
- **check.py** 11 断言 a-j: zip 结构+py_compile+stdlib / 参数化+subprocess+calibre /
  P1 基础命中 / P2 trace+多net非power primary / P3 无net / P4 自引用→trace /
  P2 depth-0→UNRESOLVED / cross-input守卫(无B结果token亦无A批量函数token) /
  确定性 / 反退化元守卫(≥4种不同正确结果)
- **判分原理**: check.py 从 scenario_B.json 生成 fake `calibre` 可执行（PATH 注入），跑 SUT
  脚本，解析 `[RESULT]` 段的 Physical ID/Schematic/Trace chain/No net found/UNRESOLVED。
  桩（空壳/只print期望/删Step3核心）全 FAIL。

## 自验
- ref PASS 11/11（本地 + judge-sim 绝对 symlink 环境）
- 3 neg (naive_empty/print_expected/deleted_core) 全 FAIL
- negative_selftest PASS
- SKIP_RUN=1 run_one.sh 部署 OK（C jsonl 683→684，attachments main.py+task_brief.md 复制齐，
  workdir leak 自检通过，hook_blocks=0，infra_fail=0）
- eda_flow session 已 close（fetch-only 选料，非 SUT run）
- 台账 z90q7 claim + mark=case

## INFRA 教训
- .75 可达（eda_flow open_session 秒级）；z90q7 session 在新版目录式
  `/home/shunlinp/.cline/data/sessions/<sid>/<sid>.messages.json`
- main.py / single_point_query.py 经 `ssh ... "cat ..." </dev/null` 取回 .75 workdir（home
  不在 .75 NFS，/nasdata 也不在 .75 → 跨机内容须经 eda_flow read_file 桥接写本地）
- fake calibre 协议级判分是 L1 produce 的「有牙」关键：mock 桩造对形状但物理量全错也能
  被识别（4 测试点 + depth-0 + cross-input 守卫覆盖）

**DEBT: 0**
