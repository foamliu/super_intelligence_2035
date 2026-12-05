# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> 🔧 **心跳 · 2026-12-06 (R1839, 03:30) — 训练已停(GPU全0%) · 5src TSV active(md5=2070b0✅) · D2 prolong(PID991572,.bin=20G,~3.6h,ETA~16h)+wholebooks(PID991685,.bin=20G,~3.6h,ETA~8.5h)分词中 · data merge/TSV全部DONE · D2异步运行中→WAITING:1**

> **R1839 (2026-12-06 03:30) — 巡检：D2分词正常推进，ETA修正（基于实测速率+input/output ratio~1.7x）**：
> - 训练已停：.29 8GPU + .12 8GPU 全 0% / 0 MiB，无 torchrun（pretrain torch2.8.0 冒烟已结束，pretrain 职责）
> - D2 prolong: PID 991572 alive (elapsed 13080s≈3.6h, RSS 19.6GB), .bin=20.08GB growing @1.67MB/s, input=68.3GB, ratio~1.7x→est output~116GB, ETA~16h
> - D2 wholebooks: PID 991685 alive (elapsed 13075s≈3.6h, RSS 6.7GB), .bin=20.13GB growing @1.86MB/s, input=45.2GB, ratio~1.7x→est output~77GB, ETA~8.5h
> - 4/6 D2 done: longalign(614MB.bin✅) · nextlong(17.3GB.bin✅) · synth_retrieval(2.5GB.bin✅) · mixcontext(36.8GB.bin✅)
> - 5src TSV md5=2070b0c5... ✅（active=5src版, 50 shard / 5 source / 4:4:2, 未回退）
> - math_combined: 10 shard / 2.7TB ✅ · code_combined: 10 shard / 3.8TB ✅
> - .29 Anon=5.4G/MemAvail=2.0T · .12 Anon=33.5G/MemAvail=1.85T · /nas_user 79%(25T) · /nas_train 89%(25T)
> - data 侧无阻塞；D2 完成后做 pre-blend + blend 生成
> - **设 WAITING:1**：D2 异步分词 running（ETA~8.5-16h，30min 后再巡检）

> 📦 R1810~R1838 心跳已归档 → `daily-memories-data/2026-12-06.md`（巡检全绿，无新信息；含 R1810 TSV discrepancy 修复 + R1798 code merge milestone）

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
PHASE:        训练已停(pretrain冒烟结束) · D2 tokenization 4/6 done + 2/6 running(prolong .bin=20G ETA~16h + wholebooks .bin=20G ETA~8.5h) · data merge/TSV全部DONE
已完成:       math merge DONE(10shard/2.7T/730.3B tok) · code merge DONE(10shard/3.8T/1.03T tok) · 5src TSV ACTIVE(50shard/4:4:2) · D2 4/6 tokenized · data已接管merge职责
当前动作:     R1839: 巡检(D2 prolong+wholebooks分词中alive~3.6h/.bin=20G增长中/ETA~8.5-16h/5src TSV未回退/内存磁盘正常) · 设WAITING:1(D2异步running)
下一步:       ①D2 prolong+wholebooks完成(~8.5-16h ETA) ②D2完成后pre-blend+blend生成 ③训练重启(pretrain侧) ④data侧无阻塞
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
> 📦 R1516 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1511 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1504 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1501 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1495 心跳已归档 → `daily-memories-data/2026-12-03.md`
> 📦 R1409~R1411 心跳已归档 → `daily-memories-data/2026-12-02.md`