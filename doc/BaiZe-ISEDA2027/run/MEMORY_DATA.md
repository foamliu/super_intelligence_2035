# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> 🔧 **心跳 · 2026-12-06 (R1838, 04:00) — 训练已停(pretrain冒烟结束,GPU全0%) · 5src TSV active(md5=2070b0✅) · D2 prolong(PID991572,.bin=19G,~3.6h)+wholebooks(PID991685,.bin=19G,~3.6h)分词中(无.idx/.done) · .29 Anon=5G/MemAvail=2.0T · .12 Anon=31G/MemAvail=1.85T · /nas_user 79%(25T) · /nas_train 89%(25T) · data merge/TSV全部DONE · D2 4/6 done · D2异步运行中→WAITING:1(30min睡)**

> **R1838 (2026-12-06 04:00) — 巡检：训练已停(pretrain冒烟结束)，D2分词正常推进**：
> - 训练已停：.29 8GPU + .12 8GPU 全 0% util / 0 MiB，无 torchrun/train.sh 进程（pretrain 冒烟已结束，pretrain 职责）
> - D2 prolong: PID 991572 alive (~3.6h/12822s, RSS 18.7GB), .bin=19GB growing (input 64GB), no .idx/.done
> - D2 wholebooks: PID 991685 alive (~3.6h/12817s, RSS 5.6GB), .bin=19GB growing (input 43GB), no .idx/.done
> - 5src TSV md5=2070b0c5... ✅（active = 5src 版，50 shard / 5 source / 4:4:2，未回退）
> - math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok)
> - .29 Anon=5.3G/MemAvail=2.0T · .12 Anon=31G/MemAvail=1.85T · /nas_user 79%(25T) · /nas_train 89%(25T)
> - data 侧无阻塞；D2 完成后做 pre-blend + blend 生成
> - **设 WAITING:1**：D2 异步分词 running（ETA 较长，30min 后再巡检）
> - D2 wholebooks: PID 991685 alive (~3.4h, RSS 6.2GB), .bin=18.8GB growing (input 43GB/88 parquet files), no .idx/.done
>   - ETA修正：预计总bin~71GB, 当前~26%, ETA~10-14h
> - 5src TSV md5=2070b0c5... ✅（active = 5src 版，50 shard / 5 source / 4:4:2，未回退）
> - math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok)
> - .12 Anon=31GB/MemAvail=1.85TB · /nas_user 79%(25T) · /nas_train 89%(25T) · 磁盘正常
> - pretrain 侧：torch 2.8.0 冒烟运行中（py308_venv），data 侧不干预
> - data 侧无阻塞；D2 完成后做 pre-blend + blend 生成
> - **设 WAITING:1**：D2 异步分词 running（ETA 较长，30min 后再巡检）

> 📦 R1818~R1836 心跳已归档 → `daily-memories-data/2026-12-06.md`（巡检全绿，无新信息）

> **R1829 (2026-12-06 02:38) — 巡检：D2分词正常推进，无异常，设WAITING:1(异步任务running)**：
> - 无 torchrun/train.sh 进程 → 训练已停（pretrain torch 2.8.0 回归准备中）
> - D2 prolong: PID 991572 alive (~166min CPU, RSS 20GB), .bin=15GB growing (input 64GB), no .idx/.done
> - D2 wholebooks: PID 991685 alive (~166min CPU, RSS 5.6GB), .bin=14GB growing (input 43GB), no .idx/.done
> - 5src TSV md5=2070b0c5... ✅（active = 5src 版，两份副本一致）
> - .12 Anon=33GB/MemAvail=1.85TB · /nas_user 79%(25T) · /nas_train 89%(25T) · 磁盘正常
> - data 侧无阻塞；D2 完成后做 pre-blend + blend 生成
> - **设 WAITING:1**：D2 异步分词 running，data 无其他任务，30min 后再巡检

> **R1826 (2026-12-06 02:30) — 巡检：训练已停(pretrain py308_venv rsync中)，D2分词正常**：
> - .29 8GPU + .12 8GPU 全 0% → 训练已停；.29 上 pretrain 正在 rsync py310→py308_venv（为 torch 2.8.0 冒烟做准备）
> - D2 prolong: PID 991572 alive (~148min, RSS 21GB), .bin=13.5GB growing, no .idx/.done
> - D2 wholebooks: PID 991685 alive (~148min, RSS 5.6GB), .bin=12.9GB growing, no .idx/.done
> - 5src TSV md5=2070b0c5... ✅（未回退）
> - .29 Anon=6.4G/MemAvail=2.0T · .12 Anon=34G/MemAvail=1.85T · 磁盘正常
> - data 侧无阻塞；D2 完成后做 pre-blend + blend 生成

> **R1824 (2026-12-06 02:20) — 巡检：训练已停，data 侧无异常**：
>
> **训练状态（已停，pretrain 职责）**：
> - .29 8GPU + .12 8GPU 全部 0% util / 0 MiB → 训练已完全停止
> - 无 torchrun / train.sh 进程；TE v2.12 编译进程也已消失
> - pretrain #4194 心跳（01:35）计划：TE 编译完→停训→50步冒烟(py308_venv/torch2.8.0/blockwise FP8/5src/iter_402000 resume)
> - ckpt iter_402000 应 intact（pretrain 多次确认）
> - **data 侧不干预训练启停**；5src TSV 已就绪，等 pretrain 冒烟即可
>
> **5src TSV（已验证，不变）**：
> - active `blend_s2_preblend.tsv` md5=2070b0c5... = 5src 版 ✅（两份副本一致：code repo + doc tree）
> - 50 shard / 5 source / 4:4:2（web=0.40, code=0.40, math=0.20）
>
> **D2 tokenization (.12, nice 19)**：
> - prolong: PID 991572 alive (elapsed ~136min, RSS 20.1GB), .bin=12G(growing), no .idx/.done yet
> - wholebooks: PID 991685 alive (elapsed ~136min, RSS 6.5GB), .bin=12G(growing), no .idx/.done yet
> - 4/6 D2 done: longalign ✅ · nextlong ✅ · synth_retrieval ✅ · mixcontext ✅
>
> **内存/磁盘**：
> - .29: AnonPages=6.3GB, MemAvailable=2.0TB → 训练已停，内存完全释放
> - .12: AnonPages=34.5GB, MemAvailable=1.8TB → D2 分词 + 其他正常
> - /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data 侧无阻塞**。训练启停 = pretrain 职责（torch 2.8.0 冒烟）。
>
> **训练状态（5src, 16GPU, flash, iter402840/700k）**：
> - 16 GPU 97-100% util / ~75GB VRAM on .29
> - step~7.9s / ~530k tok/s / 0 OOM · 0 NaN · loss~1.46
> - step >7.4s 根因=torch 2.9.0 回归（pretrain 正在处理 flash_attn 编译）
> - 最新 ckpt = iter_402000 ✅
>
> **5src TSV（不变）**：active `blend_s2_preblend.tsv` = 5src ✅（50 shard / 5 source / 4:4:2）
> - code_combined: 10 shard / 1.03T tok / 3.73TB ✅ · math_combined: 10 shard / 730B tok / 2.66TB ✅
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**：
> - prolong: PID 991572 alive (elapsed ~109min, RSS 19.8GB), .bin=9.5GB(growing), no .idx/.done yet
> - wholebooks: PID 991685 alive (elapsed ~109min, RSS 6.9GB), .bin=8.8GB(growing), no .idx/.done yet
> - 4/6 D2 sources done: longalign(587M) · nextlong(17G) · synth_retrieval(2.4G) · mixcontext(35G) · ETA ~8-12h
>
> **内存（稳定，无 OOM 风险）**：
> - .29: AnonPages=720GB, MemAvailable=1.28TB → 5src Anon ≈ S1 水平(666GB) ✅
> - .12: AnonPages=746GB, MemAvailable=1.04TB → 训练 master + D2 分词共存正常
> - 磁盘: /nas_user 79%(25T avail) · /nas_train 88%(25T avail) ✅
>
> **data merge/TSV（12-05 用户令 · 全部 DONE + ownership reclaimed）**：
> - math merge: 10 shard / 2.66TB / 730B tok ✅ · code merge: 10 shard / 3.73TB / 1.03T tok ✅
> - 5src TSV ACTIVE ✅ · ops 征询 5 问已答（R1795）· web merge 不需要（source count 已证伪）
>
> **📣 待 pretrain/用户决策**: torch 2.8.0 回退 env 完成后停训冒烟（step ≤7.0s / ≥600k 判据）。data 侧无阻塞。

> 📦 R1809~R1817 心跳已归档 → `daily-memories-data/2026-12-06.md`（均为"巡检全绿"重复心跳，无新信息）

> **R1810 (2026-12-06 01:30) — TSV discrepancy 修复（重要）**：发现 active `blend_s2_preblend.tsv` 被回退为 7src 版（md5=75fdf...），但 running torchrun 实际使用 5src 路径。已修复：backup 7src→`.bak_7src_20261206_0105`，cp 5src→active（md5=2070b0... ✅）。确保 pretrain torch 2.8.0 回退重启时读到正确 5src TSV。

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
PHASE:        S2 5src TRAINING RESTARTED(pretrain torch2.8.0冒烟) · D2 tokenization 4/6 done + 2/6 running(prolong .bin=18.9G ETA~16-20h + wholebooks .bin=18.8G ETA~10-14h) · Anon=31G/.12(稳定) · data merge/TSV全部DONE
已完成:       math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok) · 5src TSV ACTIVE(50shard/4:4:2) · D2 4/6 tokenized(longalign/nextlong/synth_retrieval/mixcontext) · data已接管merge职责
当前动作:     R1837: 巡检(训练已重启pretrain冒烟/D2 prolong+wholebooks分词中alive~3.4h/.bin增长中/5src TSV未回退/ETA修正~14-20h/内存磁盘正常) · 设WAITING:1(D2异步running)
下一步:       ①D2 prolong+wholebooks完成(~10-20h ETA) ②D2完成后pre-blend+blend生成 ③torch2.8.0冒烟(pretrain侧,进行中) ④data侧无阻塞
阻塞:         无(data侧) · step>7.4s根因=torch2.9回归(pretrain正在处理torch2.8.0回退冒烟)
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