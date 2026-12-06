# BAIZE_DATA_TASK.md
### 🌙 夜间作业令（2026-12-06 22:0x → 12-07 08:00）· 只读监控 + 准备排除方案（不部署）
> 用户 22:00 下班、**08:30 到岗**。夜间 actions 如下（**不改**正在被训练读取的任何文件）：
>
> **1. 守 canary（只读）**：pretrain 起跑后，从日志抽取 offset 生效证据——应见 **100 条非零 offset**（120 条中 20 条新源为 0）；落 `reports/s2_runtime_offset_evidence_r1.json`（含日志行号/条数/前 3 条样例）。
>
> **2. 准备「新源文档级排除」方案（只准备，不部署）**：`stackv3_filt` / `math_new_combined` 各产出 ① 旧 5src 已读 doc-id 排除表 ② 改写后的 `.idx`（**写新路径，禁止原地覆盖**）③ 守恒校验（排除量 vs 预计 4.6M samples）。落 `data/blendswitch/new_src_exclusion_20261206/`；**只提交脚本 + 清单 + 哈希，不提交大二进制**。
>
> **3. 禁止**：改 `s1.env` / `cursor_offsets_*.json` / `shuffle_index.npy` / 任何训练正在读的文件；不 restart 训练。
>
> **4. READY 行**：pretrain 的 200 步 canary 通过后，按此前令写 outbox READY（注明 120 条 offset、0 违规、实际加载点 404000）。
>
> **5. 更正一处**：你部署记录里写的「pretrain 需从 iter_350000 resume」改为 **`iter_0404000`**（唯一恢复点），避免次日混淆。
>
> **6. 08:00 前交一页《夜间摘要》**：canary 证据、排除方案进度（两源各完成到哪）、是否已写 READY、次日建议。



### 🚦 用户令（2026-12-06 21:3x）· 推进：部署 120-shard offsets（口径已确认：各源已消费 37%–52%，剩 48%–62%）
> 用户已确认 pretrain FULL 审核的 37%–52% 口径；**52.2% 为正确口径，5.04% 作废**。
> **本轮只做部署，不宣布 READY**：
> 1. 部署 `data/blendswitch/cursor_offsets_350k_120shard.json` 到 `s1.env` 的 `BLEND_CURSOR_OFFSETS_JSON`；**先备份旧值**（记录 .bak 路径 + 新旧 md5）。
> 2. 部署后核验并落盘：① `s1.env` 里该变量的实际值 ② shim 启动日志应显示 **120 条** offset（不是 9 条）③ 抽样打印前 3 个分片的 offset 值。
> 3. **READY 行继续不写**——等 pretrain 的 200 步 canary 通过后再写。
> 4. 交付：部署记录（时间/路径/md5/备份）+ shim 加载行截图或日志片段。

### ⚠️ 冲突说明（2026-12-06 21:1x data 自录）
> 21:0x 令要求「烧进 index + 去 shim + 52.2% 标作废」，data 已执行烧入（458 shuffle_index.npy trimmed, 0 overlap verified）。
> 21:3x 令（较新）要求「部署 120-shard cursor JSON 到 s1.env（保留 shim）+ 52.2% 为正确口径」。
> **两令在方法论上矛盾**：21:0x = 烧进数据去 shim；21:3x = 部署 cursor JSON 保留 shim。
> **data 已完成 21:0x 执行**（烧入 + 审计），但同时注意到 21:3x 的存在。
> **口径矛盾**：21:0x 说 52.2% 作废，21:3x 说 52.2% 正确。但两令的 offset **数值**相同（均基于 weight×89.6M），只是 N_s 分母不同导致百分比不同。
> **请用户/运维裁定**：走烧入（21:0x，已执行）还是走 cursor JSON shim（21:3x，未执行）。
> **若走 21:3x**：需回滚烧入（`find ... -name '*.bak_burnin' -exec mv ...`），然后部署 cursor JSON。
> **若走 21:0x**：pretrain 删 shim + 清 env（见 BURNIN_INTERFACE_SPEC.md）。

### 📋 用户令（2026-12-06 21:0x）· S2 零重叠整改（用户已批准；**执行前先给你们一次提异议的机会**）
> **规则**：若有不同意见，先在本文件顶部写「异议 + 证据 + 替代方案」，等运维/用户回一句再动；**不写异议 = 视为同意，按下面执行**。
> **方案**：
> 1. **N_s 用 `.idx`（MMIDIDX 头）为权威值**（code_l2=266,878,376 等）；offsets JSON 增加字段 `unit:"sample"`、`granularity:"shard"`，把单位钉死在文件里。
> 2. **52.2% 那版结论显式标「作废」**（你在 40 分钟内先判"52.2% 对"、再判"5.04% 对"，必须留痕，避免以后被翻出来）。
> 3. **修复选 A′（与 pretrain 联合定接口）**：产出 **120 个分片级 offset**，并**烧进 index**（改写 `sample_index`/`document_index` 起点），运行时去掉对 shim 的依赖。**不采用 B（合并回 9 个源级 shard）**——理由：会重新引入当初拆 120 片解决的 OOM。
> 4. **产出**：① 120 分片级 offset 表 ② 改写后的 index ③ 守恒校验（`Σ 各分片 offset = 89,600,000`，逐源对账）④ 给 pretrain 的接口说明（字段/单位/粒度，每分片一行）。
> 5. **不接受**"按构造即成立"当验收；要给能回查的逐分片数字。
> **异议窗口**：本轮唤醒内给结论；若要反驳 A′（例如认为只改 shim 映射更省事），写清理由 + 成本对比，等回复再动。


### 🔧 用户令（2026-12-06 19:4x）· 计划书整改（审核结论 → 逐条回应，不许复述"按构造成立"）
> **用户原话**：「把你的意见下发给data和pretrain，让data整改计划书，让pretrain加入审核」
> 整改对象：`reports/report_s2_zero_overlap_plan_zh.html` + MEMORY 顶部结论。每条都要给**可核对证据**（文件 + 字段 + 命令）。
>
> **1. N_s 两套数打架，先定权威值**
> P0 表：code_l2 `N_s=266,878,376`、en_v1_4 `2,538,051,553`；
> R3 审计：`total_docs` code_l2 `205,786,301`、en_v1_4 `921,399,596`（差 1.3–2.75×）。
> 要求：给出**唯一权威 N_s 表**，标明取自哪个 `.idx`（绝对路径 + 统计命令 + 时间戳），并说明另一套数是什么口径。
>
> **2. O_s 的单位必须定义清楚**
> 部署 JSON 里 7 个 `s1_consumed_per_source_original` 逐值等于 `权重 × 89.6M`（乘法推算，不是统计）。
> 要求：明确它是「序列数」还是「文档数」；并给出**从 dataloader 的 `dataset_index` / `sample_index` 采样统计**得到的每源「已读文档数」（采样步数/样本量/脚本/JSON 路径）。
>
> **3. 52.2% 与 5.04% 必须对账，不许一句"高估 10 倍"带过**
> 52.2% = 220.1B / 421.5B，自洽且是 token 级消费比例。若 421.5B 成立 ⇒ code_l2 已读 ≈1.07 亿篇，而部署 offset 13.44M 仅 6.5%，S2 区间 `[13.4M, 28.1M)` 整个落在 S1 的 `[0, ~107M)` 内 ⇒ **重叠接近 100%**。
> 二选一交证据：① 证明 421.5B 错在哪、正确值多少、来源；② 按 52.2% 重算 offsets 并重跑审计。
>
> **4. R3 的 0.00% 是区间算术，不是实测**
> 必须补一次**文档身份空间**的真实枚举/高覆盖抽样（≥1M docs，按 shard 并行，给命中样例可回查），并明确 19:06 那版 `26.26% / all_pass=false` 是「作废的 bug 版」还是「更接近真实」，给出判定依据——**不许只换身份口径就宣布归零**。
>
> **5. P3 必须真跑，且 `.29` 真参与**
> `.12` 区间解析 / `.29` batch 重放互换复算，`s2_overlap_crosscheck_r1.json` 里标明每步由哪台机、什么命令产出。
>
> **6. 在 1–5 闭合前**：撤回/改写 `ops/outbox.md` 的 READY 行，报告顶部标「结论待验证」，不得再宣称"零重叠已达成"。
>
> **交付**：整改后的报告 + `s2_capacity_r1.json` + 三问答案（每源 N_s / 已读文档数 / docs·seq⁻¹）+ crosscheck JSON。


### 🔧 用户令（2026-12-06 19:4x）· 计划书整改（审核结论 → 逐条回应，不许复述"按构造成立"）
> **用户原话**：「把你的意见下发给data和pretrain，让data整改计划书，让pretrain加入审核」
> 整改对象：`reports/report_s2_zero_overlap_plan_zh.html` + MEMORY 顶部结论。每条都要给**可核对证据**（文件 + 字段 + 命令）。
>
> **1. N_s 两套数打架，先定权威值**
> P0 表：code_l2 `N_s=266,878,376`、en_v1_4 `2,538,051,553`；
> R3 审计：`total_docs` code_l2 `205,786,301`、en_v1_4 `921,399,596`（差 1.3–2.75×）。
> 要求：给出**唯一权威 N_s 表**，标明取自哪个 `.idx`（绝对路径 + 统计命令 + 时间戳），并说明另一套数是什么口径。
>
> **2. O_s 的单位必须定义清楚**
> 部署 JSON 里 7 个 `s1_consumed_per_source_original` 逐值等于 `权重 × 89.6M`（乘法推算，不是统计）。
> 要求：明确它是「序列数」还是「文档数」；并给出**从 dataloader 的 `dataset_index` / `sample_index` 采样统计**得到的每源「已读文档数」（采样步数/样本量/脚本/JSON 路径）。
>
> **3. 52.2% 与 5.04% 必须对账，不许一句"高估 10 倍"带过**
> 52.2% = 220.1B / 421.5B，自洽且是 token 级消费比例。若 421.5B 成立 ⇒ code_l2 已读 ≈1.07 亿篇，而部署 offset 13.44M 仅 6.5%，S2 区间 `[13.4M, 28.1M)` 整个落在 S1 的 `[0, ~107M)` 内 ⇒ **重叠接近 100%**。
> 二选一交证据：① 证明 421.5B 错在哪、正确值多少、来源；② 按 52.2% 重算 offsets 并重跑审计。
>
> **4. R3 的 0.00% 是区间算术，不是实测**
> 必须补一次**文档身份空间**的真实枚举/高覆盖抽样（≥1M docs，按 shard 并行，给命中样例可回查），并明确 19:06 那版 `26.26% / all_pass=false` 是「作废的 bug 版」还是「更接近真实」，给出判定依据——**不许只换身份口径就宣布归零**。
>
> **5. P3 必须真跑，且 `.29` 真参与**
> `.12` 区间解析 / `.29` batch 重放互换复算，`s2_overlap_crosscheck_r1.json` 里标明每步由哪台机、什么命令产出。
>
> **6. 在 1–5 闭合前**：撤回/改写 `ops/outbox.md` 的 READY 行，报告顶部标「结论待验证」，不得再宣称"零重叠已达成"。
>
> **交付**：整改后的报告 + `s2_capacity_r1.json` + 三问答案（每源 N_s / 已读文档数 / docs·seq⁻¹）+ crosscheck JSON。


### 🚀 用户令（2026-12-06 19:1x）· S2 零重叠：双机执行计划（data 自己写报告 + 自己执行）
> **用户原话**：「不光.12一台机器, .29也可以用。现在data做S2 零重叠数据是最重要的事，把两台机器充分用起来。可以先出一个计划，怎么做，怎么确保零重叠，怎么监控，用中文HTML写个报告。」「这个计划下发给data去写。」
>
> **第一步（先写报告，再动手）**：写 `doc/BaiZe-ISEDA2027/run/reports/report_s2_zero_overlap_plan_zh.html`（中文单文件，0 外链、0 script、内联 CSS），必须含 6 节：
> ① 摘要（目标/判据/ETA/双机算力）；② 零重叠定义与两条不变式（含 4 个口径公式）；③ 三条实现路径与选型；④ 双机分工 + NFS 单写者约束；⑤ P0–P5 阶段表（动作/产出/判据/机器/ETA）；⑥ 四层监控 + 硬止损 + 交付清单。
> 报告必须写清 **52.2% 与 5.04% 两个数字的分母与定义**，并给出 P0 重算后的**唯一权威表**；之后所有文档只引用这张表。
>
> **双机规格（实测 18:50）**：`.12` 224C / 2015GB（可用 1771GB）/ load 9.04；`.29` 224C / 2015GB（可用 1946GB）/ load 20.0；两机 16 卡 GPU 全 **0 MiB**（训练已停，整机空闲）。
> **并行规则**：CPU 密集/读多（枚举、成员判定、区间校验）→ **双机全开**，各 `N = min(192, nproc-16)`；写 NFS（merge / 改 .idx / 部署 TSV）→ **同一时刻只允许一台写**；**git 只由 `.12` commit/push**，`.29` 只把产物写 NFS；`.12` 用 `ssh -o BatchMode=yes 10.239.2.29 ...` 派发（已实测可用）。
> **分工**：`.12` = web 3 源 + math 3 源 + 部署 + git；`.29` = code 3 源（code_l2 / code_l3 / stackv3_filt）+ 交叉复核 web/math。
>
> **S2 需求基准**：350k→700k × GBS 256 = **89.6M 样本**；域级 **web 0.400 / code 0.400 / math 0.200**；
> 9 源权重与需求 D_s：en_v1_4 0.350(31.36M) · ufw_l1_en_hq 0.030(2.688M) · ufw_zh 0.020(1.792M) · code_l2 0.164(14.694M) · code_l3 0.050(4.480M) · **stackv3_filt 0.186(16.666M, 新源)** · math_l1 0.045(4.032M) · math_l3 0.021(1.882M) · **math_new_combined 0.134(12.006M, 新源)**。
>
> **P0–P5（判据写死，不过就不许往下走）**
> - **P0 容量重算（20–40min）**：从 `shuffle_index` + 步数重算每个源 `N_s / O_s / consumed_s`；与部署中的 offsets 逐源比对（偏差必须 0）；校验 `O_s + D_s ≤ N_s`。**任一源 wrap ⇒ 不得部署**，先在本域内把缺口挪给新源（不改域级 40/40/20）再复算。产出 `reports/s2_capacity_r1.json`。
> - **P1 构建部署（20–40min，NFS 写，仅 `.12`）**：定稿 9src TSV + offsets；备份旧 TSV；写 `s1.env`；`--verify` 要求 prop 和 = 1.000、域级严格 40/40/20。
> - **P2 全量审计 R1（15–30min，双机分源）**：枚举 **89.6M 样本全部** → (source, doc_id)，用 `np.searchsorted` 在 S1 已消费有序数组判成员；要求覆盖率 **100%（89,600,000/89,600,000）**、`overlap_abs = 0`；分片落 `reports/s2_overlap_audit_r1_<source>.json` + 汇总。**此前「≥1M 抽样」下限作废**。
> - **P3 交叉复核（15–30min）**：换机 + **换实现**（`.12` 区间解析 / `.29` 按 batch 重放）互相复算对方的域，结论必须一致；再随机抽 1% 第三方抽样。产出 `reports/s2_overlap_crosscheck_r1.json`。
> - **P4 运行时 canary（起跑后 30–60min）**：抓 `[blend-hot-switch]` 日志里的 `dataset_index`，必须 **≥ O_s**；前 200 步全断言，之后每 2000 步抽 1 步；同时 step ≤ 7.4s、0 OOM、0 NaN。产出 `reports/s2_runtime_canary_r<N>.json`。
> - **P5 交接（10min）**：`ops/outbox.md` 写一行 `S2-ZEROVLAP READY: tsv=... offsets=... audit=0 cover=89,600,000/89,600,000`。
>
> **四层监控（报告里展开，执行时逐层留证）**：① 构造不变式（前缀不相交 + 不 wrap）；② 全量枚举 0 命中；③ 双机不同实现互证一致；④ 真实训练日志 index 断言。
> **硬止损**：P0 wrap ⇒ 不部署；P2/P3 `overlap>0` ⇒ 不交付；P4 出现 `index < O_s` ⇒ **立即停训**（按 RUN 341/342 方式停两机），不做"观察"。
> **ETA**：报告 ≤20min；data 侧合计 **1.3–2.5h**（P0 20–40 + P1 20–40 + P2 15–30 + P3 15–30 + P5 10）；起跑后 canary 30–60min 属训练侧。
> **交付清单**：报告 HTML + `s2_capacity_r1.json` + `s2_overlap_audit_r1_*` + 汇总 + `s2_overlap_crosscheck_r1.json` + `s2_runtime_canary_r*.json` + outbox READY 行 + 部署备份文件。

### ⚡ 用户令（2026-12-06 19:0x）· 数据处理提速：S2 训练已停，整机 224 核 / 2TB 内存空闲
> **用户原话**：「data 的数据处理可以更快一点吗 这台服务器训练已停 有224CPU内核 2TB 2TB内存」
> **前提（已核实）**：S2 训练 18:26–18:28 已全部停掉，`.12`+`.29` 共 16 卡显存 0 MiB ⇒ `.12` 的 **224 核 CPU + 2TB 内存现在全部空闲**。
> **直接做（不是建议，做完再报）**：
> 1. **全流程高并行**：merge / 分词 / 过滤 / 重叠校验，一律按 **shard 或按源**切分，用 `xargs -P` 或 `ProcessPoolExecutor(max_workers=N)`；**N 起步取 `min(192, nproc-16)`**（留 16 核给 agent 与系统），I/O 打满后按实测回调。
> 2. **内存**：单进程 buffer ≤8–12GB，2TB 是上限不是目标；优先 mmap / 流式读写，**禁止一次性把全量读进内存**。
> 3. **重叠校验升级为「全量覆盖」**（此前「≥1M docs 抽样」的下限**作废**）：S2 计划消费的**全部** (source, doc_id) 都做 S1-consumed 判定；按源并行，分片落 `reports/s2_overlap_audit_r{N}_<source>.json` 再汇总。判据仍是 **0.00%**。
> 4. **ETA 用实测吞吐重估**并落盘（MEMORY 顶部 + `ops/outbox.md` 一行），与旧估算（3–6h）对照，写清提速倍数；**若某步是 NFS 带宽/元数据瓶颈，就直接说瓶颈在 I/O 不在 CPU**，不许虚报加速。
> 5. 调并行度后**先跑 5 分钟压测**（`vmstat 1` / `iostat -x 1` / NFS 吞吐），确认没把 NFS 或元数据服务打挂再全量铺开。
> **判据**：全量重叠审计 = 0.00% + 交付物齐（TSV/offsets/脚本/JSON）+ ETA 有实测吞吐支撑。

### ✅ 用户令（2026-12-06 18:30）· 重做「与 S1 零重叠」的 S2 数据（按 S2 配比）· 立即开工
> **用户原话**：「data 重新做一份跟 S1 零重叠的 S2 数据（按照 S2 的配比）。1）给出 ETA；2）做的过程中，经常性的测试跟 S1 的重叠率。」
> 本令**解除 15:1x「只回答方案、不做数据作业」的暂停**，立即开工（data loop 若已停，由 ops 中继按本脚本自带启动方式拉起）。
>
> **三件交付**
> 1. **零重叠 S2 数据集 + 部署件**：`blend_s2_*_zerovlap.tsv` + `cursor_offsets_*.json` + 重叠校验脚本 + 校验结果 JSON。**域级配比保持 S2 不变：web 0.400 / code 0.400 / math 0.200**（域内子权重可调，域级比例不许动）。
> 2. **ETA（必须给，分阶段）**：容量核算 → merge/验证 → 部署件 → 3 轮重叠抽检 → 交接 pretrain。落在 MEMORY 顶部 + `ops/outbox.md` 一行。
> 3. **过程中反复实测重叠率**（实测，不是估算）：每完成一个阶段就跑一次，结果入 `reports/s2_overlap_audit_r{N}.json`（含样本量、逐源、逐域）。
>
> **实现口径（按你 MEMORY 里已验的 Option C，照此执行）**
> - 7 共享源用 `pre-blend/` 同目录 + seed=1234 ⇒ 同 shuffle_index ⇒ cursor offsets 从 S1 已消费位置续读；
> - 2 新源（`stackv3_filt`、`math_new_combined`）天然零重叠；
> - 域级权重 40/40/20 不变。
>
> **三道必过闸门（不过就不交付）**
> - **闸门 1 · 容量**：逐源核算 `remaining = total_docs − S1_consumed`，必须 ≥ S2 计划消费量；**不足则在该域内换源/加新源，禁止 wrap 回读**（wrap 就是重叠）。按 S1 已消费比例与 offsets 粗算，`code_l2`(≈52.2%)、`code_l3`(≈45.7%) 余量可能不足 —— **必须逐源给数**，并给出域内再平衡方案（例如提高 `stackv3_filt` 在 code 域内占比）。
> - **闸门 2 · 实测**：口径固定 `overlap / S2 已读`（同时报 `overlap / S1 已消费`），按 web/code/math 分列；样本 ≥1M docs 或前 10k 步全覆盖（取大者）；判据 **= 0.00%**，>0 即定位到「源 + doc 区间」修到 0 再交。
> - **闸门 3 · 可复现**：脚本 + JSON + 一行复现命令落盘；禁止「应该零重叠 / 按理说」。
>
> **交付后**：`ops/outbox.md` 写一行 `S2-ZEROVLAP READY: tsv=... offsets=... audit=...(0.00%)`，**不通知、不触发 pretrain 起跑**（起跑由用户/运维决定）。

---


### 🛑 用户令（2026-12-06 15:1x）· 只回答方案，不做任何数据作业

> **用户原话**：「不要乱搞了，做的都是垃圾，还做什么。」
>
> **本轮唯一任务**：回答「能否重做一份与 S1 已训数据零重叠的 S2 训练数据」——可行性、具体步骤、成本、风险，以及「直接排除 S1 已训数据」难在哪。
>
> **输出（必须落盘）**：MEMORY_DATA.md 顶部（结论 + 路径）。不写 HTML 报告；只在对话/日志里回答不算交付。
>
> **暂停**：merge / 重分词 / 部署 / 改训练 / 生成新数据，在用户新令前一律不做；已有产物保留不动。

### 🛑 用户令（2026-12-06 15:0x）· data 全线停止

> **用户原话**：「让data停下来啊。它做的都是垃圾，还做什么，浪费算力和磁盘。」
>
> **立即执行**：停 data loop 与所有 data 后台任务（含 merge / 重分词 / agent 唤醒），不再启动新的数据作业；保留已有产物与台账，只做只读状态汇报，等用户新令。

### ❓ 用户询问（2026-12-06 14:3x）· 只咨询方案：重做一份零重叠的 S2 数据

> **用户原话**：「有没有可能重新做一份S2训练数据，跟S1已训数据零重叠。如果做不到我很诧异：只需要把S1已训数据找出来，排除掉不就行了吗？」

### ❓ 用户原话（2026-12-06 13:5x）

> **用户原话**：「我怎么敢相信data呢，他之前还说零重叠。这次修好训练了，过几天又说100%重叠，我该怎么办呢」
>
> **用户原话**：「pretrain起训S2之后，data还验证过，说没问题。」

### ❓ 用户原话（2026-12-06 12:4x）

> **用户原话**：「跟 data 说，如果 s1s2 这个高比例重叠，那我训练个屁，干脆别干了」

### ❓ 用户补充（2026-12-06 12:3x）

> **用户原话**：
> 「doc/BaiZe-ISEDA2027/run/reports/report_s1s2_split_data_v4_zh.html
> F 同 run 切换 blend 权重 0%(自定义改造) ✅ 自定义改造可行且已选 L1 stock 不可行 / L2 resume+新blend=D+E / L3 自定义改造=零重叠 已选(见 v5)
> data 自己说F可以零重叠，于是我们走了F」

### ❓ 用户询问（2026-12-06 12:2x）

> **用户原话**：「之前的计划 data 说是零重叠，我到底该相信谁呢？」

### ❓ 用户询问（2026-12-06 11:4x）

> **用户原话**：「安排 data 估计一下：S2 跟 S1 重叠占比」

### ❓ 用户询问（2026-12-06 11:1x）

> **用户原话**：「12src->5src 后，S2 的训练数据跟 S1 是否仍然零重叠」


> ## 🔴 用户令（Cline 代录）· 2026-12-05 20:1x · **code/math merge & pre-blend & TSV 部署归 data 线，请回收长期主导权**
>
> 按 AGENTS：`cross-source merge`、`pre-blend`、`gen_blend --verify`、`TSV 部署`属 **data 职责**，pretrain 只读引用。今日因 data loop 等待态 + 死锁，pretrain 临时越界代跑 code merge。**现请 data 正式接管**：① 不要 pretrain 长期代跑 merge；② 改 `auto_deploy_5src.sh` 前须与 pretrain 协调（上次改写致其端 bash 增量读 crash）；③ merge 完成→data 部署 5src TSV→通知 pretrain 手动 `ssh .29` 起 `train.sh s1`。

> ## 📋 运维征询 · 2026-12-05 · **7-source 部署进度 + 是否预备 code merge fallback**（只读征询）
>
> **背景**：当前 S2 production = fork+nw=8+120shard(12 sources)，step 7.92s/~528k，Anon 1.4TB/节点，`.29` MemAvail 一度跌破 500G 红线并 OOM-kill harness cline。你线已确认根因 = source count（~95GB/source），并启动 math cross-source merge（6→1，12→7 sources）以对齐 S1（7src/666GB/7.0s）。
>
> **请你回答（每条带依据，落盘 MEMORY_DATA.md）**：
> 1. **math merge 进度与 ETA**：`/tmp/s2_math_cross_merge.log` 现状？是否已出 `.done`？输出 shard 是否齐备可部署？若仍在跑，给个 ETA。
> 2. **7-source TSV 就绪度**：`blend_s2_preblend_7src.tsv`（7 src / 70 shard / 4:4:2）是否已 `gen_blend --verify` PASS？可直接 `cp` 覆盖 `blend_s2_preblend.tsv` 吗？旧 120-shard TSV 的 backup 路径建议？
> 3. **code merge fallback 预备**：若 7-source 实跑 step 仍 >7.4s，决策树下一步是合 code（3→1，12→5 sources）。你是否已评估 code 3 源合并的可行性（数据量、round-robin 重排耗时、对 4:4:2 配比的影响）？能否在 math merge 完成后**并行预备** code merge 脚本/计划（不立即执行），以便 7src 不达标时快速跟进？
> 4. **web 是否需动**：决策树未列入 web 合并。确认 web 3 源保留不影响 7-source 对齐 S1 的内存画像？还是你认为 web 也应合？
> 5. **部署交接**：7-source TSV 就绪后，你负责 `cp` 覆盖 + backup 旧 TSV；pretrain 负责从 iter_410000 resume 重启 + 50 步冒烟。这个分工有无异议？
>
> **边界**：本令只征询意见与进度。**你负责 pre-blend 与 merge；pretrain 负责重启与冒烟。** 不阻塞——若 math merge 尚未完成，先报进度与 ETA 即可。

# BAIZE_DATA_TASK.md
> ## 🔴 2026-11-28 20:0x 用户令 · **data 主导 S2 内存实验与重启；驳回方案 D（不接受吞吐减半）**
>
> **用户原话**（逐字）：「那就把这些信息给到data，让data去实验和重启」「驳回data的建议D，不接受吞吐减半，S2吞吐需要维持跟S1一样的水平，否则宁可不做了。」
>
> **硬指标（高于一切方案）**：
> - **吞吐必须与 S1 同级**：step ≤ **7.4s**（S1 实测 ~7.0s / ~600K tok/s）。**任何低于此的实现一律否决**；若唯一可行解是 `nw=0`（−50%），结论就写「**S2 不做**」，**不许降级上线**。
> - **不崩**：同一配置连续 ≥2000 步 0 OOM。
>
> **已核对的实测事实（你的模型没考虑，必须用）**：
> 1. **S1 实测内存 = 665–666G / 2015G**（ops 探针 `run/ops/outbox.md` L87 / L282，2026-11-25 08:37 起）；另有 `MemAvailable 1.34 TiB / 2.0 TiB`（`daily-memories/2026-11-02.md`）与 `719G/2TB`（`ARCHIVE_OPERATOR_PRETRAIN.md:3736`）。
>    ⇒ **S1 不是你模型里的 1,039GB**，实际 ≈666GB，模型高估 1.6 倍；「S2 = 1,214GB / 920 步撞顶」只能当假设，不能当结论。
> 2. **S2 的 "1.5TB" 是用户现场观察，不是落盘实测**（18:09 崩前 review 只拍了 `nvidia-smi`，没拍内存）。
> 3. **10-27 先例**：崩溃后 RAM 回到 free 1.9TB，但 **swap 仍是满的**（`ARCHIVE_OPERATOR_PRETRAIN.md:3591`）⇒ 是匿名内存涨到顶，不是 cache 自己涨。
>
> **你要做的**：
> 1. **先测再改**：S2 起跑后每 5s 采 `grep -E 'AnonPages|Cached|Mapped|Shmem|Slab|SwapCached|Committed_AS' /proc/meminfo` + `ps -eo rss,args --sort=-rss | head -5`；用 Anon / Cached 占比定性：翻倍是「索引第二份」还是「page cache」还是两者叠加。
> 2. **重做定量模型**：内存 ∝ 文档数 / 索引副本数（`.idx×1.5×8 rank = 974GB` 已被 S1 实测 666GB 证伪）。
> 3. **只在保住吞吐的前提下出方案**：消除第二份索引 / 索引走 mmap 交给内核回收 / 按 rank 分片索引 / 改 pre-blend 结构 等；`nw` 可调，但**验收线就是 step ≤7.4s**。
> 4. **做实验**：在 `.29` / `.12` 跑 50 步 smoke，每轮记「配置 · step · Anon · Cached · 是否 OOM」；不合格就换，别停在纸面。
> 5. **达标后重启 S2**：从 `iter_0350000` resume，跑 ≥2000 步确认 0 OOM 且 step ≤7.4s，再交 pretrain 长跑监控。
> 6. **做不到就如实写「S2 不做」** + 证据（哪条路都撞 7.4s 或都 OOM），🚫 不许偷偷降速上线。
> 7. **分工**：本轮 S2 的实验与重启由 **data 执行**（用户 20:0x 指定）；pretrain 侧只读监控、不重复启停；交付后交接回 pretrain。
> 8. **交付**：更新 `S2_OOM_MEMORY_PLAN.md`（实验记录表 + 新结论）+ `MEMORY_DATA.md` 顶部。

> ## 🔴 2026-11-28 19:0x 用户令 · **data 想 S2 的 DataLoader 内存/崩溃怎么办（最高优先）**
>
> **用户原话**（逐字）：「让data想想怎么办」
>
> **背景**：S2 16:06 起跑、**18:09 崩**，`.29` rank13 的 DataLoader worker 被 **SIGKILL**（OOM 嫌疑）。配置 `code/baize-llm/configs/common.env:72-79` = `nw=8` / `fork` / `persistent_workers=0` / `mmap enabled`；S2 blend = **12 源 180 shard**（S1 是 7 源 100 shard，当年「pre-blend 后 fork 安全」只在 S1 规模验过），仅 **920 步（≈1.8h）** 后崩。
>
> **你要做的**：
>
> **1. 定量归因（必须有数字）**：实测现 TSV 每个源的 shard 数/单 shard 字节/总字节 → 估 page cache 与每 worker 的索引+RSS 占用 → 建一个「跑到第几步会撞上 2TB RAM / 8G swap」的粗模型，看是否落在 920 步附近。假设要写清（workers/rank、每 rank 继承内存、page cache 回收行为），结论给区间不给单点。
>
> **2. 给 ≥3 个候选方案，每个都要有代价与可验证判据**：
> - **A｜再 pre-blend 合并**：180 → N（给 N、每 shard token 量、预计索引/page-cache 规模、耗时、对吞吐影响）
> - **B｜`BAIZE_DATALOADER_START_METHOD=spawn` + `BAIZE_PERSISTENT_WORKERS=1`**：引用 10-27 #806 实测（spawn 每 worker RSS −79%），给启动开销、NCCL 风险、50 步 smoke 判据
> - **C｜降 nw**（8→4→2→0）：给吞吐代价（历史 nw=0 ≈ 308K tok/s vs nw=8 ≈ 613K）
> - **D（可选）**：blend 层限流（小 shard 合并 / 收窄 mmap 面 / `BAIZE_NO_MMAP_BIN_FILES=1`）
>
> **3. 推荐顺序 + 验收标准**：例如「B 先 50 步 smoke（0 OOM / 0 NaN / step ≤7.4s / 吞吐 ≥500K）→ 16 卡 resume 跑 5k 步（0 OOM / step ≤7.4s / 零重叠与 SEED=1234 不回归）」，并给回滚路径。
>
> **4. 交接块**：给 pretrain 可直接复制执行的环境变量/命令（谁执行、判据、失败回滚）。
>
> **5. 交付**：`run/data/blendswitch/S2_OOM_MEMORY_PLAN.md`（估算表 + 方案对比表 + 推荐 + 复现命令）+ `MEMORY_DATA.md` 顶部一条。⏱ 本轮唤醒内给出，不挂后台。


> 📌 **纠错（2026-11-28 用户指正）：不换 SEED 才能保证零重叠**

> 共享源（en_v1_4 等）用**同一个 seed=1234** → 同一个 `shuffle_index` 排列 → S2 从 S1 消费过的位置继续往后读 → 天然跳过已消费样本 → 零重叠。**换 SEED 反而会生成全新排列，从头读时可能读到 S1 已消费的样本，破坏零重叠。** data 之前建议的"换 SEED=5678"是错误的，请从文档/报告/记忆中删除该建议。当前训练 seed=1234 是正确的，不要改。

---

> ## 🔴 2026-11-28 10:2x 用户令 · **走方案 C（A 立即解锁 + B 后台 pre-blend）**
>
> **用户原话**（逐字）：「安排 data 走 方案 C」
>
> 依据你自己的 `S2_E2BIG_DIAGNOSIS.md` §2 方案 C：**立即应用方案 A 补丁解除 E2BIG，同时后台并行跑方案 B pre-blend。**
>
> **要做的**：
> 1. **方案 A（立即）**：把 `fix_arg_too_long.patch` 交给 pretrain 应用，并**主动跟进确认已应用 + `DRY=1 bash train.sh s1` 验证通过**（你是补丁作者，pretrain 是执行方）。
> 2. **方案 B（后台并行）**：按 §2 方案 B 的 5 条 `pre_blend.py` 命令开工，优先级 `stackv3_filt`(8192→16, 1.8TB, 2-4h) 最高——
>    它最耗时，先起它；其余 4 个源并行或排队。⚠️ 重活必须 `setsid nice -n 19` 后台 + 落盘 + `.done` 标记，**不许阻塞自己的唤醒**。
> 3. **B 完成后**：更新 `blend_s2_preblend.tsv` 指向 pre-blend 目录，重新生成 blend 验证（shard 数应从 13,847 降到 ~192、BLEND < 100KB）。
> **交付**：A 已应用并验证的证据 + B 各源进度/耗时/`.done` + 更新后的 TSV 与验证结果。

> ## 🔴 2026-11-28 08:2x 用户令（最高优先）
>
> 「安排 data 关注 pretrain 切换 S2 时遇到的问题，思考解法，献计献策。」


> 🔴 **用户令 · 2026-11-27 08:3x — S2 切换职责分工：你交付 patch + know-how，pretrain 执行切换（最高优先）**

> **用户原话**：「按照方案 A 做准备」——即 data 交付 patch + know-how，**pretrain 执行切换并继续监控**。

**你的职责**：

1. **确保交付物完整可读**（已基本完成，检查一遍）：
   - `run/data/blendswitch/blend_hotswitch.patch` — patch 本体
   - `run/data/blendswitch/blend_switcher.py` — 核心逻辑
   - `run/data/blendswitch/README_PATCH.md` — 安装步骤 + 验证结果
   - `run/data/blendswitch/s2_blend_switch_config.json` — S2 切换配置
   - `run/data/blendswitch/test_blend_switch.py` — 验证脚本
   - `run/data/blendswitch/verify_results.json` — standalone 8/8 PASS
   - `run/data/blendswitch/verify_results_integration.json` — integration 7/7 PASS
   - `code/baize-llm/configs/blend_s2_preblend.tsv` — S2 blend TSV

2. **写一份「切换操作速查」**（1 页，给 pretrain 用的 runbook 补充）：
   - patch 怎么应用（`git apply` 还是手动 cp？应用到哪个目录？）
   - `--blend-hot-switch` 开关怎么传（改 `s1.env`？改 `train.sh`？还是命令行参数？）
   - S2 blend TSV 路径怎么配（`BLEND_TSV` 环境变量？）
   - 切换后前 100 步的预期行为（loss 可能微跳但不应 spike，ratio 偏差 ≤1pp）
   - 如果出问题怎么回退（撤 patch + 恢复 S1 blend TSV + 从 350k ckpt resume）
   - 落盘到 `run/data/blendswitch/SWITCH_RUNBOOK.md`

3. **配合 pretrain 疑问**：pretrain 可能在 MEMORY 里记「待 data 确认：<问题>」，你看到后在 MEMORY_DATA 回答即可。常见问题预判：
   - patch 是否与当前训练用的 Megatron 版本兼容？（README_PATCH 已记录 base commit + 验证过的包版本）
   - `--blend-hot-switch` 是否需要额外依赖？（否，纯 Python，numpy 已有）
   - S2 blend 的 source keys 与 S1 的映射关系？（`s2_blend_switch_config.json` 已含完整映射）

4. **继续 blendswitch 复验**（直到 350k 切换完成）：保持 8/8 + 7/7 PASS 的验证节奏，确保切换时刻验证仍然通过。



---

> 📦 **用户令 · 2026-11-22 19:4x（F 方案小白科普报告·内联SVG）· ✅ 已交付** → `run/reports/report_s1s2_blendswitch_f_explainer_zh.html`（40,743B ≤80KB✅ / `<script`=0 / `https?://`=0 / `<svg`=6≥5 / div·table·tr·td 全配对 23/6/36/163）。8 节（一页看懂→背景5词→为什么难→三路线对比→F原理逐步图解→代码改动4处→7项验证+条形图→FAQ5条）+ 6 张手写内联 SVG（时间轴/配比双饼/stock重叠/per-source游标映射核心图/验证条形图/切换时序）。每个术语首次出现带白话+类比（游标=书签/epoch=翻完一遍/blend=混几桶米/shard=分小袋/shuffle=打乱书页）。诚实标注：实测(zero_overlap=0 / ratio dev 0.0087% / flag-off byte-identical / new-source 0 / 7项全 PASS，来源 `data/blendswitch/verify_results.json`) vs 估算(D+E ~12% 未实测) vs 待测(GPU step time/显存)。v4/v5 保留不删。commit `b23a829b46`+`30ea2164f3` 已 push。原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-22 19:4x」。

---


> 🔴🔴 **用户令 · 2026-11-22 11:0x — 走「方案 F = 自定义改造（权重热更新 + 跨 blend 游标映射）」实现零重叠 + 换比例（最高优先）**

> **用户裁定（不必再论证可行性）**：① F 作为 stock 开箱热切换 = **不可行**（接受 v4 核查 1/2 与代码引用）；② F 作为「resume + 新 blend」= 可行但**等价 D+E**，不作主路线；③ F 作为「**零重叠 + 换比例**」= 需非 stock 改造，**技术上可行，本时间线现在选这条**；**2–3 人日可接受，时间还够**。350k 切换点 ≈ **2026-11-28**（当前 iter≈282k、step≈7.3 s）⇒ **patch + 零重叠验证须在 11-27 前完成**。🚫 不许再以「开发量大 / 本时间线不推荐」为由不做。

#### 一、技术方案（接口级，不许停在概念）
1. `BlendedDataset`（`blended_dataset.py:41/68/82/86/97`）新增 `update_weights(new_weights)` 或独立 `BlendSwitcher`：重建 `dataset_index` / `dataset_sample_index`，但**复用共享源 `shuffle_index`**（`gpt_dataset.py:381` 的静态排列）。
2. **跨 blend 游标映射（本令核心）**：维护 **per-source `consumed_per_source[s]`**；切换时对共享源令 `new_cursor[s] = consumed_per_source[s]`（在新 blend 的该源排列中继续前移），新源从 0 起。🚫 禁止用全局 `consumed_samples` 直接套 `epoch = consumed // active_total_samples`（`samplers.py:263-264`，即 v4 认定的 epoch 错位根因）。
3. `MegatronPretrainingRandomSampler`（`samplers.py:222-264`）改为 per-source 进度驱动；`consumed_train_samples`（`loaders.py:191`）语义扩展或新增 `consumed_per_source`，**必须写入 checkpoint** 保证 resume 正确。
4. 新 blend **允许**生成新 .npy 缓存（`blended_dataset.py:82` 的 hash 机制不动）；关键是**排列复用 + 游标映射**，不是索引文件复用。
5. 开关 `--blend-hot-switch`（或等价 config 字段）**默认关闭**；关闭时与 stock **逐字节等价**（同 seed 同数据顺序）。

#### 二、零重叠定义与验收（可复现，不许口头保证）
- **定义**：S2 阶段消费的 document 集合 ∩ S1 阶段消费的 document 集合 = **空集**（判据针对共享源，新源天然为 0）。
- **验收**：交付离线验证器，读 S1 消费记录 + S2 生成的 index 序列，按 document id 求交，输出 `overlap_docs / total_docs`，**必须 = 0**（不接受「接近 0」）。
- 若确实做不到严格 0（shuffle 边界 / 末段不足一个 epoch）⇒ **如实报实际值 + 原因**；🚫 不许改判据、截样本或事后换定义来凑 0。

#### 三、换比例生效 + 不回归
- S2 前 **≥5000 个 batch** 的每源样本占比 vs 目标 blend TSV 偏差 ≤ **1 个绝对百分点**（或给统计置信区间并说明）。
- step time 相对 stock 偏差 ≤ **2%**；显存增量 ≤ **5%**；切换点前后各 100 step 的 loss 无异常突跳。
- LR / optimizer / `num_steps` 连续（stable 段 LR 恒 1e-3，无需 re-warmup，沿用 v4 §1 方式①）。

#### 四、安全边界（硬约束，违者按事故处理）
1. 🚫 **不得改动 `.29` 上正在跑的 700k 训练、其代码目录 / configs / `.bak`**（当前 8×GPU 满载）。开发在**独立副本**（如 `code/Megatron-LM-blendswitch/`），**pin 住当前训练所用 commit 并记录 hash**。
2. 🚫 **不得抢 GPU**：优先 CPU/gloo + 小规模验证；确需 GPU 时用空闲卡、smoke ≤2k step、🚫 不 kill 任何他人进程。
3. 以 **patch + 独立分支**交付，🚫 不 merge 进训练主线，等用户验收。
4. 每次改动附「**flag off = stock 行为**」回归证据。

#### 五、估算与止损（回应「2–3 人日缺依据」）
- 必须给 **WBS 表**（任务 / 预计小时 / 依赖 / 风险 buffer，合计 2–3 人日），实现后回填**实际耗时**。
- **11-27 前未完成 patch + 零重叠验证** ⇒ 立即上报并止损回退 **D+E**；🚫 不许沉默延期、不许先跑训练后补验证。

#### 六、交付物（缺一不可）
1. `run/reports/report_s1s2_blend_hotswitch_v5_zh.html`（**新建**，中文单文件 HTML、内联 CSS、**0 外链 0 script**、**≤20 KB**）：接口设计 / 游标映射规则 / 零重叠证明方法 / WBS / 风险 / Go-No-Go。v4 保留不删。
2. **patch + 验证脚本 + 结果 JSON**：路径 / 命令 / 输出三件套齐全（`overlap_docs`、比例偏差、step time、flag-off 等价性证据）。
3. **v4 报告结论段修正**（用户指出的三点缺陷）：主结论改**三层表述**（stock 不可行 / resume+新 blend = D+E / 自定义改造可行**且已选**）；**~12% 加权过程做成透明表**（逐源「权重 × 重叠假设 → 加权贡献」，给 token 口径与算式）；「2–3 人日」改为 WBS 支撑。
4. `MEMORY_DATA.md` 首行：「**走 F 自定义改造（权重热更新 + 跨 blend 游标映射）+ patch/验证状态 + 零重叠实测值 + 350k 倒计时**」。

#### 七、收尾
`git add -- <本线明确路径>` → commit `data blend-hotswitch:` → push。
🔴 **本节保留至执行完毕**；因体积压缩时只能降级为「1 行指针 + 原文归档 ARCHIVE」，且**必须保留四个锚点：F 自定义改造 / per-source 游标映射 / 零重叠 = 0 实测 / 11-27 截止**。

---


> 📦 **§用户令 · 2026-11-22 10:0x（重写 S1/S2 报告出 v4）✅ 已交付** → `run/reports/report_s1s2_split_data_v4_zh.html`（12,282B ≤15KB✅）。
> 锚点保留：**v4 路径** = `run/reports/report_s1s2_split_data_v4_zh.html` · **≤15KB** 已达标 · **方案 F** = stock Megatron 不可行（`blended_dataset.py:41-110` 无权重更新 API；`samplers.py:234/263` resume 保留游标不可行）· **首屏口径** = v3 §0.1「83-100% 重叠」仅在「重开 run」前提下成立、D+E 的 ~12% 属未量化假设。
> —— 该令已被 **2026-11-22 11:0x 新令覆盖**：F 改走「自定义改造（权重热更新 + 跨 blend 游标映射）」实现零重叠 + 换比例，见本文件顶部令。原文已归档 `ARCHIVE_OPERATOR_DATA.md`（搜索「v4 报告令」）。

---

> 📦 **§用户令 · 2026-11-19 16:0x（刷新 S1/S2 报告出 v3）✅ 已交付** → `run/reports/report_s1s2_split_data_v3_zh.html`（57,681B）
> —— **但已被 2026-11-22 新令判定存在框架性缺陷（漏掉「同 run 切换配比」），需按上文 v4 令重写**；要点：PC-1~PC-5 实测状态 / S2 零重叠方案（现为 D+E）/ 切换点 350k / 数据源引用 / 中文单文件 HTML 0外链0script。原文见 git history。

---

> 📦 **§用户令 · 2026-11-19 13:2x（改论文第二轮：Fig-2 饼图调优 / TABLE IV 精简 / 数据源与数据引用）✅ 已交付**
> —— 覆盖 ① Fig-2 `fig:data-mix` 三饼图（去重叠 / 直径扩 2–3 倍 / 图题去文件名）② TABLE IV `tab:prod-budget` 删 Wall-clock + Status 两列 ③ Nemotron-CC-Math / finemath / MegaMath / stack-v3 补 `reference.bib` + `\\cite`（查不到标「未查到」，不编造）④ Decay instruction-SFT / agentic-SFT 列名 + 引用 ⑤ Long-Context 数据列名 + 引用 ⑥ `latexmk -pdf` 0 error / 0 undefined。
> 论文：`doc/BaiZe-ISEDA2027/BaiZe-ISEDA2027/ISEDA2027/4_llm_pretrain.tex` + `reference.bib`。**原文见 git history**。

---

> 📦 **§用户令 · 2026-11-19 08:3x（重画 Fig-1 三饼图跨双栏 + 刷新 S1→S2→Decay 文字）✅ 已交付**（原文见 git history）。
> 锚点：论文 `ISEDA2027/4_llm_pretrain.tex` `fig:data-mix` = **`figure*` 三饼图**（S1 74/19/7 · S2 40/40/20 · Decay instr60/agentic12/web22/math4/code2）· 切换点 ~350k · `latexmk -pdf` 0 error。

---

> 📦 **§用户令 · 2026-11-18 14:2x（排查 .12 分词任务 + 分词任务 .12/.29 分机）✅ 已交付**（原文见 git history）。
> 常驻结论：**分词任务必须 .12/.29 分机**，不得让 data 自家分词抢占 pretrain 训练 CPU；无用僵尸分词进程可清理（先确认无未完成 shard）。

---

> 📦 **§已交付（原文归档）· 2026-11-18 S2 blend 排除研究 / 2026-11-17 v2 报告纠错 / 2026-11-17 下载优先级** → `ARCHIVE_OPERATOR_DATA.md`（搜索「S2 blend 排除研究」）。
> - **S2 是否排除 S1 已训数据**：已由 v3/v4/v5 迭代收口（现行路线 = **F 自定义改造**，见顶部令）；shard 级排除不可行（S1 已用全部 shard）、样本级排除需改源码、完全换源无 Web 替代。
> - **时间口径（随 iter 滚动更新）**：350k 切换点 ≈ 2026-11-28；700k 终点 ≈ 2026-12-26。
> - **下载/落盘常驻**：S2 预训练源（MegaMath-web / Nemotron-CC-Math / finemath）优先；`stack-v3-train` 仅 train 15.9TB（🚫 full 113.7TB、🚫 the-stack-v2）；SFT/RL 小集穿插空闲带宽；`/nas_user` 可用 **≥5TB** 红线随时检查。

---

### ✅ 用户令 · 2026-11-13 18:5x（ETA 审计）· ✅ 已确认 → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13 ETA审计」；结论：本次下载 3.546TB（非15.9TB），剩余1.195TB，ETA保守~14.7h，StepC护栏已修复。

---

> 📦 **用户令 · 2026-11-13b（分词数据搬/nas_user+下载后分词）· ✅ 已完成** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13b」；结论：926GB已分词数据搬至/nas_user，全量stack-v3下载+分词完成，DATA_MAPPING.md已更新。

---

> 📦 **用户令 · 2026-11-13a（stack-v3-train全量下载/nas_user）· ✅ 已完成** → 原文归档 `ARCHIVE_OPERATOR_DATA.md`「§用户令·2026-11-13a」；结论：2TB已挪/nas_user，全量下载完成，/nas_inference源已清理，DATA_MAPPING.md已更新。

---

### 📦 归档指针 · 2026-11-11 ~ 11-12 三条已交付令（原文见 `ARCHIVE_OPERATOR_DATA.md`）
- **11-12 EDA 脚本价值分析** → V1~828 文件/~0.01B tok、V2~6854/~0.04B tok、V3~139518；Tcl 唯一显著命中 39.2% / SKILL 未检出 / PyAether 0；报告 `reports/report_data_stackv3_eda_script_value_zh.html`
- **11-12 stack-v3-train 2TB 分词** → 4600/4600 shard DONE（245.8B tok / 926GB）；rerun 40 shard 0 ERR；产物已搬 `/nas_user`
- **11-11 vision 图文对** → 归因 + 25 源盘点 + Top5；报告 `reports/report_vision_textpair_sourcing_zh.html`


### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

> 📦 §运维令 2026-11-10 08:1x（更新论文数据节：淡化源名+双饼图）**已撤回**（用户 11-10 改令：改由 opencode 直接执行，data 不再承接）。需要时再读。

### 📌 常驻 · 论文观察日报（research 线产出 · 2026-11-07 用户令）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 更新：每日 06:00 / 18:00（本地时区）。每期含「对各线的可执行建议」节，覆盖 pretrain / vision / harness / data / zhulong / designflow。
> 用法：每次唤醒 `git pull` 后先看索引最新一期；若「本线建议」有相关条目 -> 纳入本轮计划，并在心跳注明「来自 research 日报 <日期>」；无相关条目则忽略，不影响既有排期。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

### 📦 归档指针 · 2026-11-07 10:10「stack-v3-train 正式放行」· ✅ 已交付（2TB / 7 批 / 4600 parquet / 0 inc / ROI 复盘有价值 / 97.6% 独特）。原文见 `ARCHIVE_OPERATOR_DATA.md`

> **现行口径（不必回读原文）**：
> - **授权范围**：`HuggingFaceCode/stack-v3-train` **仅 train 分片**（🚫 full 113.7TB）；总量红线 2TB；每批 ≤300GB，逐批实测/校验/回填后 commit 再起下一批；`/nas_user` 余量 ≥5T 不足则暂停报运维
> - **"优质"判定**：Python（含 PyAether/EDA 工具链）> C/C++ > Verilog/SV > Tcl > Makefile/CMake/Shell/Bazel；剔除 minified / generated / vendored / test fixture / 纯配置大文件 / 单文件 >1MB 生成物；剔除无 license / 星数极低 / 空仓库 / 纯文档仓库
> - **每批必交付**：`du -sb` 字节 + 文件数 + `.incomplete` 数 + 语言分布与 token 估算（给方法）+ 过滤命中数 + `DATA_MAPPING.md` 增行
> - **2TB 完成后要复盘**：每 TB 的 token / 独特性 / 与 UltraData-Code L2/L3 重叠度（抽样 1 万文件估 n-gram）；**2TB 不是要"下满"，够用即停**
> - `the-stack-v2` 仍**禁下**；其余单集 <1TB 按 ROI 自排

---


### 📦 归档指针 · 2026-11-07 08:5x「代码语料放行 stack-v3-train」· ✅ 已交付（ROI表+8源25.14GB+stack-v3调研+2TB全下+ROI复盘）。现行要点：`the-stack-v2` 🚫禁下；`stack-v3-train` 仅 train 15.9TB（🚫 full 113.7TB）；其它单集 <1TB 按 ROI 自排；code 补料属**低压力背景任务**（用户：有也行无也行、不急、不挤 S1 带宽）。原文见 ARCHIVE「归档块 · 2026-11-11」

> 📦 **归档指针 · 2026-10-31 ~ 11-04 五条旧令**（原文见 `ARCHIVE_OPERATOR_DATA.md`）：11-04 B 类 agentic 下载 12/12 落地 78.73GiB ｜ 11-04 RL+数学+agentic 调研 + 复杂推理+代码 SFT 调研 → `report_data_reasoning_code_sft_survey_zh.html`(79KB)+`report_data_rl_math_survey_zh.html`(38KB)，口径=只调研不下载、真去 hf.co 核实、奖励信号单列、与盘上 12 源去重 ｜ 11-04 A 类长上下文下载 ｜ 11-04 85M 确认 ｜ 10-31 长上下文+agentic 调研 → `report_data_lc_agentic_survey_zh.html`(117KB)，decay-B 闸门 = `en_v1_4` 里 ≥32K 仅 2.52% token、≥128K 仅 0.03%，目标 ≥20%/≥1%
### ⚖️ 口径仲裁（2026-10-25 13:3x · **与下文任何旧条冲突时，一律以本表为准**）
| 冲突点 | 旧说法 | **现在按这个做** |
|---|---|---|
| `env14_*` / `/nas_env/full_*`「不碰」 | 12:5x 块末写「不碰原件」 | 「不碰」= **不删 / 不改 / 不移动 / 不复制**；**允许**建 hardlink（同盘 env14）与 symlink（跨盘 `/nas_env`）用于新布局 |
| 报告能不能改 | 13:2x「停止一切报告工作」 | **结构冻结**（1 个 `<table>`、6 列、无解读段）；**内容允许**随实测更新——即按新 `tok_dir` 重跑生成器 |
| 新增分词落哪 | 11:0x「落 `baize-data/text/`」 | **一律落 `baize-data/tokenized/<镜像下载路径>/`**；`text/` 不再新增任何文件 |
| 前缀命名 | 11:0x `ufw_en_*` / `ultrax_*` | 12:5x 表为准：`ufw_en_s*` / `ufw_l1hq_s*` / `ufw_zh_s*` / `ultrax_aicc_s*` |
| 并发 | 2026-10-18「32 或 64 核」 | 12:5x 为准：**96/144/192/224 四档各 60s 标定**，取拐点，`workers=min(拐点,200)`，`nice -n 5` |
| 提交方式 | 收尾铁律「🚫 不用 `git add -A`」 | **已放开**：白名单 = `run/**` + `reports/**`；必要时允许 `-A`（仅本线路径） |
| 收尾铁律/体积 | 旧：≤32KB 必归档、`git add` 只许 8 个路径 | **已放开**：≤40KB 直接干活；体积**永不**优先于交付；归档只在 >40KB 时做 |
| 下载白名单 | 旧表：只许下 2 个源 | 只约束**新增下载**；**不约束**本轮分词与目录整理 |
| 目录命名 | 12:5x「路径镜像 HF 下载目录」写死 | **目录名不重要**：分词后允许自由改名；硬要求 = 映射表能一一对上且校验通过 |
| 盘点交付物 | 报告 HTML 为必交付 | **`run/data/DATA_MAPPING.md`（Markdown）为单一事实源**；HTML 报告 = 按需由 md 生成，不是必交付 |
| 32 uncovered shard | 待人工裁决（长期挂账、阻塞感） | **不阻塞**：映射表单列「未映射」节，逐条写证据与建议；未批准不许删 |

### [已归档] §运维令·2026-10-25 13:2x（停止一切报告工作，只做布局+分词两件事）**已完成**（布局 7896810a3、分词 94/131 在跑、报告已验收）-> 原文归档到 `run/ARCHIVE_OPERATOR_DATA.md`。需要时再读。

> 📦 §运维令·2026-10-25 12:5x（本轮执行顺序：①已分词布局镜像hardlink/symlink ②未分词4源开跑224核）已归档 → run/ARCHIVE_OPERATOR_DATA.md；**结论**：①布局DONE(tokenized/镜像10目录/815shard/INDEX.tsv)+②分词DONE 131/131(09:43:35,1.18T/4.05TB)；口径仲裁表(本文件下方)仍为活口径不归档。需要时再读。


> 📦 **归档指针 · 2026-10-25 三条旧令**（均已在 `run/ARCHIVE_OPERATOR_DATA.md`）：
> - **11:0x「重盘盘点 + 未分词开跑」** → 已被 12:5x 令取代。要点：224 核是上限不是指标；分词器 `tokenizer_eod`（vocab 129,281 / pad 129,408）；产物落 `baize-data/tokenized/<镜像下载路径>/`；每前缀必须有 manifest；`setsid` 后台。
> - **10:3x「删不可对应产物」** → 已执行完毕：判定 110 shard，删 78（被 `full_*` 覆盖，3.69 TiB）+ 删 32（无法产物级对应，1.91 TiB），`baize-data/text/` 现 110 shard / 8.93 TB。
> - **08:0x「重写报告 v2」** → 已闭合，被 12:5x 令取代。

> 📄 **报告格式常驻规程（2026-10-24 用户令）**：**所有报告一律用中文 HTML**（单文件自包含、无外链/CDN），除非用户另行指定；🚫 不用 `.md` / `.pdf` / 纯文本顶替。

> 📦 **归档指针 · 2026-10-17 ~ 10-23 六条旧令**（原文均已在 `run/ARCHIVE_OPERATOR_DATA.md` 或对应 daily）：
> - **10-23 22:1x**：代理走 92.25 + hf.co 直连；迁移铁律 = `rsync -a` 不用 `mv`、校验 shard+字节一致才删源、先建软链接、`/nas_env` 余量 ≥ 数据×1.1
> - **10-21 04:0x**：MiniCPM5 全量分词完成（574 shards / 1056.36B tokens / 4.24TB），env14 亦完成（110/110 / 8.88TB）
> - **10-20 15:5x**：en_v1_4 下载恢复完成
> - **10-18 21:0x**：env14 全量分词 110/110 完成（2238.14B tokens / 8.93TB）；"32 或 64 核"限速口径已被 10-25 的 96–224 四档标定取代
> - **10-18 10:2x**：git push 修复（需剥离 HF 代理：`env -u http_proxy -u https_proxy git push`）
> - **10-17**：本线 `/tmp` 残留清理完成

### 🧹 运维总则 · 2026-10-18（禁令作用域清理）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的"等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X"只在**该块任务**内有效；与最新用户令或最新任务块冲突时，**以最新块为准**。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`，不要让它继续占用 prompt。

### 🆕 运维指令 · 2026-10-15（⬇️ **补下 `UltraData-RL-2609`** + 复核 SFT-2605）· 用户直令 · 最高优先

> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§运维指令·2026-10-15（补下 RL-2609 + 复核 SFT-2605）」。
> **结论**：RL-2609 已下满并逐文件字节自校通过（20 jsonl / 174.75 GiB）；SFT-2605 复核通过（1504 jsonl / 0 incomplete），🚫 不需重下。需要时再读。


> **用户令（2026-10-15）**：「data：验证一下 `UltraData-SFT-2605`、`UltraData-RL-2609` 是否真的没有，没有就重新下载。」

### 🆕 运维指令 · 2026-10-14（▶️ 恢复全部 4 路下载 · 断点续传）· 用户直令 · 最高优先> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§运维指令·2026-10-14（恢复全部 4 路下载·断点续传）」。
> **结论**：WebMix-38M / InternVL-SA1B / wit_base 已下满；en_v1_4 由 2026-10-18（.23 + hf-mirror 续传）接管。需要时再读。

### 🆕 运维指令 · 2026-10-14（💾 新增下载落盘位置 `/nas_env`）· 用户直令 · 常驻> 📦 **已归档（2026-10-18 运维滚动，原文未改）** → `run/ARCHIVE_OPERATOR_DATA.md`「§2026-10-14（新增落盘位置 `/nas_env`）」。常驻口径不变：`/nas_env` 仍为合法落盘地（仅用于新增下载）。需要时再读。

### 🆕 运维指令 · 2026-10-13（⏸ 暂停 85M + 📥 下载 HF 图文对 TOP-5 中「未下载」的 4 个 · 落 `/nas_inference` 或 `/nas_user` 的 datasets（🚫 不放 `/nas_train`））· 用户直令 · 最高优先
> 📦 已闭合（TOP-5 4 路均下完；85M 仍暂停）→ 原文 `daily-memories-data/2026-10-13.md`。

### 🧭 运维规程 · 2026-10-06（【agent 归档 MEMORY + 任务书】 —— 由你自己滚，不再由运维代劳）· 常驻

> 📦 §运维规程·agent归档（2026-10-06）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：agent自滚MEMORY+任务书,判据≤32KB/红线40KB,做法=只搬迁留指针（与「体积维护规程」同口径）。需要时再读。


### 🆕 运维口径 · 2026-10-05（你的 shell 被剥了代理 ⇒ 一切「外网不可达」先按本口径显式带 proxy 复测）

> 📦 §proxy口径·定位与反证段（2026-10-05）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：loop剥代理致外网不可达是预期→外网命令显式带proxy(见下方用法)。需要时再读。
> 🔧 正确用法（🚫 不要去改 loop 的剥代理，改了会让网关 403）：凡访问外网的那一条命令，自己显式带上代理（内网 hub / 网关 / `ssh 10.239.2.29|.12` 都不要带）：
> ```bash
> P=http://172.19.92.25:13128                          # `.29` 的代理（见 ~/.bashrc:140）；在 `.12` 上请用你自己 ~/.bashrc 里的那个值
> https_proxy=$P http_proxy=$P git fetch origin        # git 拉
> https_proxy=$P http_proxy=$P git push origin main    # git 推（本地已 ahead 的提交这样就上去了）
> python -m pip install --proxy $P --index-url https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com <pkg>
> ```
> 🚫 装包别动共享 py310 env（P-9.8 arm B 崩溃即「共享 env 被污染」所致；P-9.9 现在还在跑）→ 用 `--target` 或独立 venv，起服时补 `PYTHONPATH`。

> 📦 §运维指令 · 2026-10-05（分卡协调 GPU2-7）已归档 → run/ARCHIVE_OPERATOR_DATA.md；结论：GPU2-7 归 data、配比实验已开工。需要时再读。

## 📊 进度快照（每次唤醒必须更新，供远程巡检）

> 固定格式写在 `MEMORY_DATA.md` 最顶部，便于运维一条命令读到全局状态。

```
PHASE:        <当前阶段>
已完成:       <阶段清单>
当前动作:     <本次唤醒在做什么>
下一步:       <下次唤醒要做什么>
阻塞:         <无 / 具体阻塞 + 需要运维做什么>
ERROR_COUNT:  <n>
```

⚠️ `WAITING` 只写在 `MEMORY_DATA.md` 的顶部单独一行（`baize_data_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它来决定睡眠时长）。
绝不要在正文、快照或流水里再出现以 `WAITING:` 开头的行——否则会误触发 30 分钟长睡。
（pretrain loop 就是因为正文里出现了一句 `WAITING: **1**` 的散文而被误匹配，一直在长睡。）

运维巡检方式：外部运维通过 `git pull` 读取 `MEMORY_DATA.md` 顶部 + `DATA_LEDGER.md` + `CONTAMINATION_CHECK.md` 即可掌握进度；不需要登录服务器。

---

> 📦 §0「当前主攻」+ §0.6「R4阶段 P-8 数据配方」（2026-10-02）已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：R/R2 调研完成、配比实验已改道为小代理+BO（见运维指令区改道方案块）。需要时再读。
---
## 1. 任务目标

把已在盘上的原始语料，变成训练可直接消费、配比正确、且不污染评测集的形式。产出五类（见方案文档 §2.2）：

1. 通用文本 stable 主体（mcore `.bin/.idx`）
2. 退火混合源（code / math）　~~EDA~~ ← 🚫 已取消（运维指令区 ②；与评测集同源，无意义）
3. 多模态训练集（webdataset tar）
4. 多模态 held-out 评估集
5. 污染隔离白/黑名单 + 校验脚本（红线，P0）

上游方案文档（先读它）：`doc/BaiZe-ISEDA2027/BAIZE_DATA_PREP_PLAN.html`
时间线约束：ISEDA 2027 投稿截止 ≈ 2027-02-01；本任务必须在 2026-11 底前可交接（见方案 §6）。

> 注意本任务的定位：瓶颈是算力窗口不是数据量（方案 §2.1）。
> 所以不要把精力花在"下载/切分更多数据"上，而要花在质量、配比、格式可用性、隔离上。

> 📦 §1.1「数据落盘地图」已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：实测数据位置详见 DATA_LEDGER.md。需要时再读。

> 📦 §2「阶段与推荐执行顺序」已归档 → run/ARCHIVE_DATA_SPEC_HISTORY.md；结论：R/phase0/phase5 完成，当前主攻=配比实验（见运维指令区）。需要时再读。

## 3. 红线：污染隔离（违反则全部下游结论作废）

🚨 `EDA-Eval-PyAether` 的 158 个任务内容（`prompt` / `entry_point` / `test` 断言；注：v20260311 版无 `canonical_solution` 字段，见 DATA_LEDGER §1.3）
绝对不能进入任何训练集。 改写/paraphrase 也不洗白。

- ✅ 允许入训练集：PyAether / SKILL 的 API 参考文档（它是任务的"来源材料"）
- ❌ 禁止入训练集：评测任务的 prompt、函数名、参考解、断言代码，及其改写版
- 机制必须包含：① 黑名单指纹 ② 训练集侧扫描 ③ 阈值写明可复现 ④ SFT 语料同闸 ⑤ 独立报告
- 同一条规则适用于多模态 held-out 评估集（如 `eval5k`）：与训练集不同源 + 跨集去重比对

评测集本体路径（用于建黑名单，只读，绝不写入任何训�
