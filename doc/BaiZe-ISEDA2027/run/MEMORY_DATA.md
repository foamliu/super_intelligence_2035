# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-06 (R1803, 00:16) — 5src训练运行中(iter_402190, 190步mean=7.89s, **全部>7.4s阈值**) · Anon=720GB/.29稳定 · D2 prolong+wholebooks分词运行中 · data职责(merge+TSV)已完成 · WAITING:0**

> **R1803 (2026-12-06 00:16) — 5src训练190步step time巡检 + D2分词进度 + 内存稳定确认**：
>
> **训练step time（5src, 16GPU, flash, resume iter_402000）**：
> - 18 sampled step times (iter 402010~402190, 每10步记一次), warmup step excluded
> - **190 steps, 18采样点: mean=7.89s, min=7.72s, max=8.27s — 全部 > 7.4s 阈值**
> - step times(s): 7.83/8.04/7.83/7.76/8.01/7.77/7.74/7.75/7.81/7.87/7.96/7.78/7.81/8.14/7.93/7.99/8.27/7.72
> - GPU util~930 TFLOP/s/GPU, 0 NaN, 0 skipped, lr ramping
> - **判定**: step time由GPU计算主导(非数据加载)。5src vs 7src不改变step time。持续>7.4s → 决策树终点=「S2不做」(11-28用户令)。**此为pretrain决策范畴，data职责(merge+TSV部署)已完成。**
>
> **内存(稳定, 无OOM风险)**:
> - .29: AnonPages=720GB(=R1802, 未增长), MemAvailable=1.26TB
> - .12: AnonPages=740GB, MemAvailable=1.05TB
> - 5src Anon=720GB远低于2TB上限
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**:
> - prolong: PID 991572 alive(elapsed~1398s/~23min), .bin=2.24GB, source=64GB/2parquet
> - wholebooks: PID 991685 alive(elapsed~1393s/~23min), .bin=1.96GB, source=43GB/44parquet
> - 4/6 D2 sources already done: longalign/nextlong/synth_retrieval/mixcontext
>
> **用户令(12-05 20:1x)执行状态**: ✅ data已正式接管merge/pre-blend/TSV部署职责。math merge DONE, code merge DONE, 5src TSV已部署并active。pretrain已自行重启训练(190步运行中)。data不再需要pretrain代跑merge。
>
> **📣 待 pretrain/ops 决策**: step time 190步 mean=7.89s > 7.4s阈值。按11-28用户令硬指标，若持续不达标 → 写「S2不做」。**此为pretrain判断范畴**，data侧无阻塞。

> 📦 R1801/R1802 心跳已归档 → `daily-memories-data/2026-12-06.md`
> 📦 R1800 心跳已归档 → `daily-memories-data/2026-12-05.md`

> 📦 R1795~R1799 心跳已归档 → `daily-memories-data/2026-12-05.md`（code merge完成+5src TSV部署+auto_deploy_v2+运维征询5问回答+全量验证）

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
PHASE:        S2 5src TRAINING RUNNING(iter_402190, 190步mean=7.89s >7.4s阈值) · D2 tokenization 4/6 done + 2/6 running · Anon=720GB/.29(稳定)
已完成:       code merge DONE(10shard/3.73TB/1.03T tok) · math merge DONE(10shard/2.66TB/730B tok) · 5src TSV ACTIVE · 7src backed up · D2 4/6 tokenized · data已接管merge职责
当前动作:     R1803: 5src训练190步step time巡检(mean=7.89s全>7.4s,已超50步阈值) · D2 prolong+wholebooks分词运行中
下一步:       ①step>7.4s已190步,待pretrain决策S2做不做 ②D2 prolong+wholebooks完成 ③S2稳定后D2 pre-blend+blend生成 ④Anon=720GB稳定无OOM
阻塞:         无(data侧) · step>7.4s需pretrain判断(非data职责)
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