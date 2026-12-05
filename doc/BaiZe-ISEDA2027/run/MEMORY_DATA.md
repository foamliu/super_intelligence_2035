# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔧 **心跳 · 2026-12-06 (R1805, 00:33) — 5src训练iter_402310 loss=1.474 step~7.9s · pretrain定根因=torch2.9回归(非data) · D2 prolong(.bin=3.8G/~6%)+wholebooks(.bin=3.3G/~5.5%)分词中ETA~15-16h · 128GB stale .incomplete已清理 · data merge/TSV全部DONE · WAITING:0**

> **R1805 (2026-12-06 00:33) — 训练/D2巡检 + 旧.incomplete清理**：
>
> **训练状态（5src, 16GPU, flash, iter_402310）**：
> - iter 402310, loss=1.474, LR warmup中(~90/2000), 0 NaN/0 skip/0 OOM
> - step ~7.9s（>7.4s阈值, 持续~310步）
> - **pretrain已定根因**: torch 2.8.0→2.9.0升级回归(613k→531k tok/s, -13%). 12/7/5 source全~7.9s → source count非瓶颈. **step time是pretrain决策范畴**(torch回退实验待用户批准), data侧无阻塞.
>
> **内存(稳定, 无OOM风险)**:
> - Anon=740GB(=R1804, 稳定), MemAvailable=1.05TB
> - 5src Anon远低于2TB上限, 0 OOM风险
>
> **D2 tokenization (.12, nice 19, 不干扰训练)**:
> - prolong: PID 991572 alive(elapsed~2351s/~39min), .bin=3.8GB(growing), source=64GB/2parquet → 预估ETA ~15h
> - wholebooks: PID 991685 alive(elapsed~2346s/~39min), .bin=3.3GB(growing), source=43GB/44parquet → 预估ETA ~16h
> - 4/6 D2 sources done: longalign(587MB)/nextlong(17GB)/synth_retrieval(2.4GB)/mixcontext(35GB)
> - ✅ 清理128GB stale .incomplete文件(prolong 68GB + wholebooks 60GB, Dec 4崩溃遗留)
>
> **data merge/TSV职责**: 全部DONE. math merge(10shard/2.66TB) + code merge(10shard/3.73TB) + 5src TSV ACTIVE(50shard/4:4:2). data已正式接管merge职责(12-05用户令).
>
> **📣 待 pretrain/用户决策**: torch 2.8.0回退实验(pretrain #4191, 需用户批准, 停训~1-2h). data侧无阻塞.

> 📦 R1804 心跳已归档 → `daily-memories-data/2026-12-06.md`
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
PHASE:        S2 5src TRAINING RUNNING(iter_402310, step~7.9s, pretrain定根因=torch2.9回归) · D2 tokenization 4/6 done + 2/6 running(prolong+wholebooks ETA~15-16h) · Anon=740GB(稳定) · data merge/TSV全部DONE
已完成:       math merge DONE(10shard/2.66TB) · code merge DONE(10shard/3.73TB) · 5src TSV ACTIVE(50shard/4:4:2) · 128GB stale .incomplete清理 · D2 4/6 tokenized · data已接管merge职责
当前动作:     R1805: 训练/D2巡检(iter_402310 loss=1.474) · 旧.incomplete清理 · pretrain根因确认(torch2.9回归, 非data)
下一步:       ①D2 prolong+wholebooks完成(~15-16h ETA) ②D2完成后pre-blend+blend生成 ③torch回退实验待pretrain/用户决策 ④data侧无阻塞
阻塞:         无(data侧) · step>7.4s根因=torch2.9回归(待pretrain/用户决策torch回退)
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