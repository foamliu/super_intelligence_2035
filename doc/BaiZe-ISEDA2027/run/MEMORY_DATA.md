# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> 🔧 **心跳 · 2026-12-06 (R1905, 10:40) — 训练全速(8GPU 97-100%·5src TSV·iter402k+) · D2 prolong(.bin=55.7GB)+wholebooks(.bin=58.8GB)分词alive · Anon=721G/MemAvail=1.27T · 5src TSV active · D2异步运行中→设WAITING:1**

> **R1905 (2026-12-06 10:40) — 巡检（训练全速·5src确认·D2持续·系统全绿·无新指令）**：
> - 训练（pretrain 职责）：8×GPU 全 97-100% util，从 iter_402000 resume + 5src TSV（train cmd 确认 5 source / 50 shard / 4:4:2），data 侧无 action
> - 5src TSV active ✅ verified: active TSV at /nas_train/app.e0031982/code/baize-llm/configs/blend_s2_preblend.tsv = 5src (en_v1_4×16 + ufw_l1_en_hq×10 + ufw_zh×4 + code_combined×10 + math_combined×10 = 50 shard / prop 0.35+0.03+0.02+0.40+0.20=1.00)；7src backup = blend_s2_preblend_7src.bak.20261205_220050
> - D2 prolong: PID 991572 alive (elapsed 38430s≈10.7h, RSS 21GB, pcpu=100%), .bin=55.7GB, input~68GB, est out~109GB, ~51% done, rate~1MB/s(NFS I/O竞争), ETA~12h
> - D2 wholebooks: PID 991685 alive (elapsed 38425s≈10.7h, RSS 6.3GB, pcpu=100%), .bin=58.8GB, input~45GB, est out~73GB, ~80% done, rate~1MB/s, ETA~4h
> - 4/6 D2 done ✅: longalign · nextlong · synth_retrieval · mixcontext（无 .idx/.json/.done 待完成后生成）
> - D2 blend TSV template 就绪（14行 prop=1.0 ✅, prolong+wholebooks token数TBD）
> - math merge DONE(10shard/2.66TB/730B tok @12-05 18:38) · code merge DONE(10shard/3.73TB/1.03T tok @12-05 23:25) · data已接管merge职责
> - Anon=721G/MemAvail=1.27T/Cached=895G · SwapCached=36M/SwapFree=5.2G · 系统绿
> - ops inbox 无 data 新指令 · research 日报 12-06 data 建议（参考性暂不action）
> - data 侧无阻塞；wholebooks ETA~14:30 → 完成后回填 token 数 + gen_blend --verify + 部署 D2 blend TSV；prolong ETA~22:30 Dec6
> - **设 WAITING:1**：D2 异步分词 running（wholebooks ETA~4h / prolong ETA~12h，30min 后再巡检）

> 📦 R1904 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·无新指令）
> 📦 R1903 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·无新指令）
> 📦 R1901 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿·无新指令）
> 📦 R1900 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿·无新指令）
> 📦 R1899 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿·无新指令）
> 📦 R1897 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿·无新指令）
> 📦 R1895 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·5src TSV核验通过）

> 📦 R1892 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·5src TSV核验通过）
> 📦 R1891 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·5src TSV核验通过）
> 📦 R1889 心跳 已归档 → 本轮（训练已恢复7/8·D2持续·系统全绿）
> 📦 R1888 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿）
> 📦 R1886 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿）
> 📦 R1884 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿）
> 📦 R1880 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿）
> 📦 R1879 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿）
> 📦 R1877 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿）
> 📦 R1876 心跳 已归档 → 本轮（训练运行中·D2持续·速率修正·系统全绿）
> 📦 R1875 心跳 已归档 → 本轮（训练运行中·D2持续·系统全绿）
> 📦 R1874 心跳 已归档 → 本轮（训练已恢复·D2持续·系统全绿·pretrain吞吐结论noteworthy）
> 📦 R1873 心跳 已归档 → 本轮（训练已停·D2持续·系统全绿）

> 📦 R1870 心跳 已归档 → 本轮（训练运行中·D2持续·速率因训练I/O降·系统全绿）

> 📦 R1869 心跳 已归档 → 本轮（训练运行中·D2持续·速率因训练I/O降·系统全绿）
> 📦 R1860~R1867 心跳 已归档 → 本轮（训练稳定·step~7.35s · D2持续 · 系统全绿）
> 📦 R1858 心跳 已归档 → 本轮（训练tensorwise重启 · D2持续 · 系统全绿）
> 📦 R1857 心跳 已归档 → 本轮（训练已恢复 · D2持续运行 · 系统全绿）
> 📦 R1855 心跳 已归档 → 本轮（D2持续低速确认）
> 📦 R1854 心跳 已归档 → 本轮（D2持续低速确认）
> 📦 R1844~R1851 心跳 已归档 → 本轮（巡检全绿 + 训练重启确认 + pretrain source count 证伪记录）

> **R1844 (2026-12-06 04:10) — 巡检+D2 blend TSV template创建**：
> - 训练已停：8GPU 全 0% / 4 MiB（pretrain 职责）
> - D2 prolong: PID 991572 alive (elapsed 14834s≈4.12h, RSS 16.8GB), .bin=22.69GB growing @1.67MB/s(10s实测), input=68GB, est output~109GB, ETA~14h
> - D2 wholebooks: PID 991685 alive (elapsed 14829s≈4.12h, RSS 5.9GB), .bin=23.0GB growing @1.64MB/s(10s实测), input=45GB, est output~73GB, ETA~8.5h
> - 4/6 D2 done（全有 .bin/.idx/.json/.done ✅）: longalign(153.7M tok) · nextlong(4.32B tok) · synth_retrieval(636.2M tok) · mixcontext(9.19B tok)
> - **D2 blend TSV template 创建**：`configs/blend_d2_template.tsv`（14行, prop=1.000000 ✅）— 长文档45%/合成检索20%/D1保留20%/短PT10%/长指令5%；prolong+wholebooks token数待完成回填
> - **AgentTrove .done 修复**：原 0 bytes → 写入 `2026-12-03 15:42:00 source=AgentTrove tokens=16345586108 bin=65382344432`
> - 5src TSV active ✅（50 shard / 5 source / 4:4:2, 未回退）
> - Anon=43.3G/MemAvail=1.84T/Cached=1.20T · SwapFree=460M（正常范围）· 磁盘正常
> - 速率较 R1843 下降（3.33→1.67 / 3.56→1.64 MB/s），NFS I/O 波动
> - data 侧无阻塞；D2 完成后回填 token 数 + gen_blend --verify + 部署
> - **设 WAITING:1**：D2 异步分词 running（ETA~8.5-14h，30min 后再巡检）

> 📦 R1810~R1839 心跳已归档 → `daily-memories-data/2026-12-06.md`（巡检全绿，无新信息；含 R1810 TSV discrepancy 修复 + R1798 code merge milestone）

> 📦 R1790~R1799 心跳已归档 → `daily-memories-data/2026-12-05.md`（code merge 启动→完成 / auto_deploy_v2 / pretrain A/B flash vs fused / 运维征询5问详细答案）

> **R1798 (2026-12-05 23:26) — ✅ MILESTONE: code merge DONE + 5src TSV DEPLOYED**：
> - Code merge: 10/10 shards, 3.73TB, 1.03T tok, elapsed 12806s @ 305MB/s ✅
> - 5src TSV deployed via auto_deploy_v2: backup 7src → cp 5src → gen_blend --verify PASS ✅
> - Active TSV = 5src (50 shards / 5 sources / 4:4:2) · 7src backup = `blend_s2_preblend_7src.bak.20261205_220050`

> **R1800 (2026-12-05 23:55) — D2 prolong+wholebooks tokenization 重启**：
> - 根因: TE .so 损坏（`undefined symbol`）致 prolong+wholebooks crash，.bin 无 .idx/.json
> - 修复: pretrain 重编译 TE .so (Dec 4 23:56)，旧 .bin→`.bin.incomplete_20261204`，重新启动
> - 4/6 D2 done: longalign(153M tok) · nextlong(4.3B tok) · synth_retrieval(636M tok) · mixcontext(9.2B tok)
> - 命令: `python3 preprocess_data_cm.py --input-dir <src> --output-prefix <out> --tokenizer <tokenizer_eod> --dtype int32 --text-column content`，`setsid nice -n 19`

> 📋 **2026-12-02 用户令 · 三项待决策全部放行**
>
> 用户令：「三项全部放行」。以下立即生效：
> 1. ✅ **LR Schedule 修正放行** — D1: 1e-3→1e-5(100x decay)；D2: 1e-5 恒定；D2-6 YaRN: 5e-6(200步)。data 已更新 DECAY_D1D2_PLAN.md，维持不变。
> 2. ✅ **D1+D2 计划书审阅放行** — pretrain #3791 五条意见（数据过渡 2 步阶梯 / CP=2 smoke test / SFT:PT=70:30 / D2-6 方案 B fallback / 每级 100 步 warmup）均生效，按此执行。
> 3. ✅ **D2 packing 补丁放行** — pretrain #3833 审阅通过，D2 启动前应用 `run/data/d2_packing.patch`（3 CLI flag，默认 False=向后兼容）。

> 🔧 **R1711 心跳 (2026-12-04) 已归档 git history**：spawn→fork 根因(S2 5次OOM根因), S2 fork 重启 iter_402000, D1 数据准备 ALL COMPLETE(8/8新源+pre-blend+blend_d1_template), D2 长文档分词 4/6 DONE(prolong+wholebooks alive)。结论已被 R1788 取代。

> 📋 **2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施**
>
> **用户原话**：「安排 data 负责这个计划书后续的维护和实施」
>
> **职责**：
> 1. **计划书维护**：**`run/DECAY_D1D2_PLAN.md`** 是计划书主体（Markdown，活文档）——外部审阅反馈、实测数据回填、配比/参数调整均在此更新。按需转化为 `run/reports/report_decay_d1d2_plan_zh.html` 用于与人类沟通。HTML 是快照，Markdown 是 source of truth。
> 2. **D1 数据准备实施**（S2 剩余 ~25 天窗口内并行推进）：
>    - 9 个新 HF 数据源下载、转换器编写、分词、pre-blend
>    - 🔴 P0：污染检查基础设施从零搭建（13-gram 黑名单 + 扫描脚本 + 阈值判据）
>    - SFT 分词脚本定位与复用
>    - blend TSV 从概念格式转为 `gen_blend.py` 4 列实际格式
>    - S2→D1 过渡 blend 实现（建议 2 步阶梯过渡）
>    - 每个源走完 7 步 checklist：下载✅→转换器✅→分词✅→pre-blend✅→污染检查✅→TSV生成✅→gen_blend --verify✅
> 3. **D2 数据准备实施**：
>    - 3 个长文档源下载（ProLong / LongAlign / Whole-Books，落 `/nas_user`）
>    - 合成检索数据生成管线搭建（模板生成 passkey/vartrack/aggregation + 大模型生成 multi-hop/NoLiMa）
>    - D2 packing 逻辑（EOD 分隔 + attention mask 隔离）
> 4. **与 pretrain 协调**：D1/D2 训练参数、LR schedule、CP 冒烟测试等由 pretrain 执行，data 供数 + 供 blend + 供数据管线。
> 5. **I/O 竞争管控**：分词/下载在 S2 训练期间用 `nice -n 19` + `ionice -c 3` + 限并发 8-16，监控 S2 step time，avg10 持续 >7.4s 则暂停。
>
> **不阻塞**：S2 训练由 pretrain 负责，data 的数据准备不干扰 S2 运行。D1 在 S2 完成（ETA ≈ 2026-12-25）后启动。
> **WAITING=0**：data 自行安排优先级，无需等待指令。

> 📦 12-01 LR Schedule 讨论 + D1+D2 自审 + pretrain review 回复 已归档 → `daily-memories-data/2026-12-05.md`。结论：D1 1e-3→1e-5(100x)、D2 1e-5 恒定、D2-6 YaRN 5e-6×200步（12-02 用户令放行）；自审5项阻塞中①污染基础设施已纠正（`run/data_pipeline/`）、②-⑤可在 S2 窗口内并行推进。D2 packing 补丁已就绪（`run/data/d2_packing.patch`）。

---

> 📦 R1192~R1193 心跳已归档 → `daily-memories-data/2026-11-30.md`

```
PHASE:        训练运行中(pretrain flash·iter~410k·非data域) · D2 tokenization 4/6 done + 2/6 running(prolong .bin=54.9GB + wholebooks .bin=58.0GB) · data merge/TSV全部DONE · 用户令(12-05)已执行
已完成:       math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok) · 5src TSV ACTIVE(50shard/5src/4:4:2/prop=1.0✅) · D2 4/6 tokenized(全有bin/idx/json/done) · D2 blend TSV template(14行/prop=1.0✅) · 运维征询5问已答(R1761) · data已接管merge职责 · AgentTrove .done修复
当前动作:     R1904: 巡检(训练全速·D2 prolong+wholebooks分词中alive~10.5h/.bin=54.9+58.0GB) · 5src TSV active · 系统全绿(Anon=746G/MemAvail=1.01T) · 无新指令 · 设WAITING:1(D2异步running)
下一步:       ①D2 wholebooks完成(ETA~13:00-17:30)→prolong完成(ETA~16:30-20:30) ②回填token数+gen_blend --verify ③D2 blend部署 ④data侧无阻塞
阻塞:         无(data侧)
ERROR_COUNT:  0
```

> 📦 R1720 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1681 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1672 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1665 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1659 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1651 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1649 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1648 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1647 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1635 心跳已归档 → `daily-memories-data/2026-12-04.md`
> 📦 R1633 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1632 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1607 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1580 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1572 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1567 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1541 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1532 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1528 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1523 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1516 心跳已归档 → `daily-memories-data/2026-12-03.md