# Deepread: 1796536649338_0e4rq — shanmei HSPICE PVT corner sim orchestration

## trace_source
- user: shanmei
- host: hfeg0pkn005 (scan canonical; session dir 真实可达)
- session: 1796536649338_0e4rq (23 msgs, 275KB)
- match_count: 30 (hspice:313; cmos:283; netlist:34; pyaether:1)
- domain: spice_sim (PVT corner sim orchestration / flow-driving)
- ledger: claimed r2233 (B shard), status=claimed, awaiting synthesis

## 真实用户意图（U#0 逐字，仅 2 条 user msg，U#0 含完整意图；U#22="请继续执行操作"）
U#0 原话（中文）：
> /proj/degnt/V0_CMOS_M2701_S2/workdir/shanmei/simulation/vap2simulation/hspice/template/ 我在这个路径下有几个.sp文件作为仿真参考文档，有config.yaml和scatter构成的针对corner的网表生成脚本，newsactter和newconfig是为了保证每个文件夹中sp数量别太大，将特定corner拆分为文件夹，降低单个文件夹下仿真数量的生成脚本，我在/home/shanmei/Documents/script/V0/simrun_python/路径下有runsim_array.sh文件，以及用来调用runsim_array.sh的文件run2h，我当前可以提交的队列有fqueue2h（最多100个任务），fqueue3_mpw(最多100个任务），有什么合理的方式，可以实现在config中配置pvt条件和对应的文件夹拆分形式，在template所在文件夹生成所有的仿真文件，同时按顺序将每个仿真文件夹的sp文件提交仿真后，待该文件夹仿真完成后，自动切换到下一个文件夹再次提交任务，在template文件夹下及时刷新仿真进度的log文件，避免占用terminal交互资源。同时需要保留撤销仿真指令，暂停所有仿真。

= 用户要做 HSPICE PVT corner 仿真编排自动化：
1. **config 驱动**：在 config.yaml 配置 PVT 条件 + 文件夹拆分形式
2. **deck 生成**：在 template 文件夹生成所有仿真 .sp 文件（用 scatter/newscatter/newconfig 脚本按 corner 拆分到子文件夹，控制每文件夹 .sp 数量）
3. **顺序提交**：按顺序将每个子文件夹的 .sp 提交仿真队列（fqueue2h / fqueue3_mpw，各最多 100 任务）
4. **自动切换**：待该文件夹仿真完成后，自动切换到下一个文件夹再提交
5. **进度 log**：在 template 文件夹下及时刷新仿真进度 log，避免占用 terminal 交互
6. **撤销/暂停**：保留撤销仿真指令 + 暂停所有仿真

## 仿真上下文
- design = V0_CMOS_M2701_S2 (CMOS 工艺节点 M2701 S2 版本)
- 仿真路径 = /proj/degnt/.../hspice/template/
- 脚本路径 = /home/shanmei/Documents/script/V0/simrun_python/
- 队列 = fqueue2h (max 100) / fqueue3_mpw (max 100) — CXMT 内部 LSF-like 队列
- 关键脚本：runsim_array.sh（数组提交）、run2h（调用 runsim_array.sh）、scatter/newscatter/newconfig（corner 拆分）、config.yaml（PVT + 拆分配置）
- assistant 23 msgs 实现：读 config/template/runsim 脚本 → 写编排脚本（后台 daemon 化 + 进度 log + cancel/pause）

## 可移植 reframe 设计（下轮合成路径）
**核心可复刻推理**（SUT 须做的真正智力工作）：
1. **config 解析**：解析 config.yaml（PVT corners 列表 + 文件夹拆分规则：每文件夹最多 N 个 .sp）
2. **deck 生成 + 拆分**：按 PVT corner 笛卡尔积生成 .sp deck，按拆分规则装入子文件夹（corner→文件夹映射，每文件夹 ≤ max_per_folder）
3. **顺序编排**：按文件夹顺序提交，每批 ≤ queue_max（100），等待当前批完成再提交下一批
4. **进度 log**：实时刷新进度 log（已完成/进行中/待提交/失败 计数 + 当前文件夹 + 时间戳）
5. **撤销/暂停**：cancel 命令（杀掉在跑任务 + 清队列）+ pause 命令（停止提交新批，等当前批完）

**离线化披露**：trace 用 fqueue2h/fqueue3_mpw（CXMT 内部 LSF-like 队列，沙箱不可达）+ /proj/degnt 生产路径（CXMT 内部专有）。reframe 为：**纯 Python stdlib + 模拟队列 CLI**——提供一个 mock `qsub`/`qstat`/`qdel` 命令行工具（check.py 注入到 PATH），SUT 的编排脚本调用该 CLI 提交/查询/删除任务；core 编排逻辑（config 解析 + deck 生成 + 顺序提交 + 等待 + 进度 log + cancel/pause）忠实保留。真跑 fqueue 不增 produce-tool 覆盖（编排逻辑是核心，非 SPICE 物理量），故判 L1。

**自包含**：
- synthetic template.sp（HSPICE corner deck 模板，含 PVT 参数占位）
- synthetic config.yaml（A 集：PVT corners + 拆分规则；B 集：完全不同 corners + 拆分）
- mock queue CLI（qsub/qstat/qdel，模拟任务状态机：submitted→running→done，可注入延迟/失败）
- hidden B：不同 PVT corners + 不同 max_per_folder + 不同 queue_max + 不同 template

**不可便携披露**：真实 /proj/degnt/V0_CMOS_M2701_S2 template + scatter/newscatter/newconfig 脚本 + fqueue2h/fqueue3_mpw 队列 + runsim_array.sh 均 CXMT 内部专有。

**check.py 设计**（k≥12 断言，每条独立可 FAIL）：
- a 提交合法 zip 含 sim_orchestrator.py
- b py_compile 通过
- c 编排脚本在 A config + mock queue 上跑通产 progress.log rc=0
- d deck 生成正确：corner 数 = config 笛卡尔积（如 3 proc × 2 volt × 2 temp = 12 corner）
- e 文件夹拆分正确：每子文件夹 .sp 数 ≤ max_per_folder，总文件数 = corner 数
- f .sp 内容含 PVT 参数代入（proc/volt/temp 占位被替换）
- g 顺序提交：mock queue 日志显示按文件夹顺序提交，每批 ≤ queue_max
- h 自动切换：前一批 done 后才提交下一批（无并发越界）
- i progress.log schema 正确（done/running/pending/failed 计数 + 当前文件夹 + 时间戳）
- j progress.log 最终 done = 总 corner 数（全部完成）
- k cancel 命令：触发后 mock queue 中 running/pending 任务被清空
- l pause 命令：触发后停止提交新批，当前批可完成
- m anti-hardcode-A 跨输入守卫：B config 的 corner 数/拆分/参数与 A 不同，B 的 deck 数 ≠ A
- n 随机化/确定性：重跑 progress.log 一致
（n=14 conds，k_check=14）

**deliverable**: sim_orchestrator.py（CLI: `python sim_orchestrator.py <config.yaml> <template_dir> <out_dir> [--cancel|--pause]`）

**判分类**: spice_sim L1 (纯 Python 编排 + mock queue，同 PvtCornerSimCaseManifestProduce / NetlistCmp 包络；真跑 fqueue/HSPICE 不增编排覆盖故非离线化退化)

## DEBT
- r2233 选料+deepread 耗尽 40min 硬预算（本轮先纠正 r2228/r2231「B mc5-30 池干涸」误判：实测 27+ FREE 候选，r2228/r2231 的 _norm_sid bug 或仅看 mc30-200/higher band）。0e4rq deepread 完成，ETA r2234 合成（mock queue fixture + 14 conds check.py + 4 neg + hidden B）。
- 0e4rq 已 claim 台账防并发 r2238 会话碰撞。

## 选料池订正（重要，纠正 r2228/r2231 误判）
r2228/r2231 报「B mc30-200 / mc≥461 便携池干涸」。本轮系统性扫 20261207 scan mc 5-30 B-domain (hspice/finesim/spectre-dominant, 排除 verilog/rtl/calibre/innovus/floorplan-dominant) → 303 dedup-by-session 候选 → 抽查 27 条高 hspice fresh-user 候选 vs 4-shard union ledger (6574 sessions) → **27/27 FREE**。结论：**B mc5-30 池未干涸**，r2228/r2231 误判源于 _norm_sid 规范化 bug 或仅扫 higher-mc band。FREE 候选清单（高 hspice fresh-user，未饱和簇）：
- 0e4rq shanmei@pkn005 mc30 hspice:313;cmos:283 ← 本轮 claim (sim orchestration)
- ok6tg zanezang@plg57 mc15 hspice:194 ← **已 cased BinCountBusStimGen-001 (U#0)，U#2/U#11 可做 sibling (staircase+measure deck)**
- ip7rw haifengf@plg05 mc14 hspice:109
- hxfhy jasminej@pfn133 mc14 hspice:144 (pfn133 host key 未验，需 ssh-keyscan)
- k36er e0041392@plg77 mc12 hspice:60
- p5t75 paipeng@plg36 mc8 hspice:52
- ncbiq yh1yang@hfeahpc502 mc7 hspice:58
- ebhpb e0030760@pkn004 mc17 hspice:93;.def:40
- 34b72 chapinc@pkn002 mc14 hspice:23
- 262wq allenzh@pjn191 mc28 hspice:84
- gug8y/agsno alan17z@hfhds201 mc28/26 (alan17z ibis-extract 族 r2238 已 parked 部分，但 gug8y netlist:265+hspice:66 可能不同)
- ... 等（完整 303 候选存 0e4rq 同轮 .75 cand.txt，已随 session 清理；下轮可重跑 awk 一行重建）
