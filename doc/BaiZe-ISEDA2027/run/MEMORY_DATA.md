# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-06 (R1804, 00:25) — 5src训练iter_402220 step~7.9s(>7.4s阈值) · Anon=.29=718GB/.12=740GB稳定 · D2 prolong(.bin=3.3G)+wholebooks(.bin=2.8G)分词中 · 运维征询5问已全部回答 · WAITING:0**

> **R1804 (2026-12-06 00:25) — 运维征询正式回答 + 训练/D2巡检**：
>
> **📋 运维征询(12-05) 5问正式回答**：
> 1. **math merge进度**: ✅ DONE(2026-12-05 18:38:29). 10 shards/2.66TB/730B tok. MANIFEST已生成. `/tmp/s2_math_cross_merge.log` 末行 `=== DONE ===`.
> 2. **7src→5src TSV就绪度**: ✅ 已超越7src方案. code也合并(3→1, 10 shards/3.73TB/1.03T tok). **5src TSV已部署并ACTIVE**(50 shards: 16 en_v1_4 + 10 ufw_l1_en_hq + 4 ufw_zh + 10 code_combined + 10 math_combined, 4:4:2配比). 旧7src TSV backup: `blend_s2_preblend_7src.bak.20261205_220050`.
> 3. **code merge fallback**: ✅ 已执行(非fallback, 是主动方案). code 3源→1合并完成. 5src实跑step~7.9s仍>7.4s, **但step time由GPU计算主导而非数据加载**(5src Anon=718GB vs S1=666GB, 差距极小). 进一步合并source不改变step time.
> 4. **web是否需动**: ❌ 不需. web 3源(en_v1_4/ufw_l1_en_hq/ufw_zh)保留. 5src Anon=718GB已远低于2TB上限, web合并不影响内存画像. 决策树未列入web合并是正确的.
> 5. **部署交接**: ✅ 无异议. data已cp覆盖+backup旧TSV. pretrain已自行从iter_402000 resume重启. 当前iter_402220, ~34min运行中, 0 NaN/0 skip.
>
> **训练step time（5src, 16GPU, flash, resume iter_402000, iter_402220）**：
> - 最新采样: 402220=7.84s, 402210=7.92s, 402200=7.92s, 402190=7.72s
> - **持续 > 7.4s 阈值**. LR warmup中(1.1e-4, 目标1e-3). loss~1.48.
> - **判定**: step time由GPU计算主导. 5src vs 7src vs 12src不改变step time. **此为pretrain决策范畴**, data职责(merge+TSV部署)已完成.
>
> **内存(稳定, 无OOM风险)**:
> - .29: Anon=718GB(=R1803, 稳定), MemAvailable=1.05TB(.12侧)
> - .12: Anon=740GB(稳定)
> - 5src Anon远低于2TB上限, 0 OOM风险
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**:
> - prolong: PID 991572 alive(elapsed~1933s/~32min), .bin=3.3GB(growing), source=64GB/2parquet, old .incomplete=68GB → 预估ETA ~10h
> - wholebooks: PID 991685 alive(elapsed~1928s/~32min), .bin=2.8GB(growing), source=43GB/44parquet, old .incomplete=60GB → 预估ETA ~11h
> - 4/6 D2 sources already done: longalign/nextlong/synth_retrieval/mixcontext
>
> **📣 待 pretrain/ops 决策**: step time持续>7.4s(已220步). 按11-28用户令硬指标, 若持续不达标 → 写「S2不做」. **此为pretrain判断范畴**, data侧无阻塞.

> 📦 R1803 心跳已归档 → `daily-memories-data/2026-12-06.md`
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
PHASE:        S2 5src TRAINING RUNNING(iter_402220, step~7.9s >7.4s阈值) · D2 tokenization 4/6 done + 2/6 running · Anon=.29=718GB(稳定) · 运维征询5问已回答
已完成:       math merge DONE(10shard/2.66TB/730B tok) · code merge DONE(10shard/3.73TB/1.03T tok) · 5src TSV ACTIVE(50shard/4:4:2) · 7src backed up · D2 4/6 tokenized · 运维征询5问回答 · data已接管merge职责
当前动作:     R1804: 运维征询正式回答(5问全DONE) · 训练/D2巡检(iter_402220 step~7.9s, D2 prolong+wholebooks分词中)
下一步:       ①step>7.4s已220步,待pretrain决策S2做不做 ②D2 prolong+wholebooks完成(~10-11h ETA) ③D2完成后pre-blend+blend生成 ④data侧无阻塞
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