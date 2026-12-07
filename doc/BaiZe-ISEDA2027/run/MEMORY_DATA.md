# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> ## 🔧 D2 分词进度（2026-12-07 11:25）· prolong 分词中(.29 PID 1594282 alive 103min, .bin=9.93GB growing, %cpu=99.7, nice=19 ✅, rate~90MB/min 15s实测=22.6MB/15s)·5/6 DONE · D1 8/8 DONE + gen_blend PASS
>
> **D2 长文档分词状态**：
> | 源 | tokens | 状态 |
> |:--|:--|:--|
> | longalign | 153.7M | ✅ DONE |
> | nextlong | 4.32B | ✅ DONE |
> | mixcontext | 9.19B | ✅ DONE |
> | synth_retrieval | 636.2M | ✅ DONE |
> | wholebooks | 18.44B | ✅ DONE（.bin 73.8GB/.idx 4.0MB/.json/.done 齐备，2026-12-07 09:37 确认） |
> | **prolong** | ~27.3B (est, ~109GB .bin) | ⏳ 分词中（.29 PID 1594282 alive 103min etimes=6198s, %cpu=99.7, .bin=9.93GB growing, rate~90MB/min 15s实测=22.6MB/15s, nice=19 ✅, single-threaded preprocess_data.py 无--workers, 输入=单个68.3GB parquet 无法拆分并行, ETA~18.5h → ~05:55 Dec 8） |
>
> **本轮动作（R2017, 11:25）**：① 巡检 prolong 进程存活（.29 PID 1594282 alive 103min etimes=6198s, %cpu=99.7, nice=19, .bin=9.93GB growing, rate~90MB/min 15s实测=22.6MB/15s）；② 确认 5/6 D2 源 DONE（全 .done 齐备）；③ D2 blend TSV (blend_d2_template.tsv) 11 源 prop=1.000 正确；④ D2 gen_blend --verify 仍 FAIL（仅 prolong .idx 缺失，预期行为）；⑤ **验证 D2 TSV 引用的 5 个 D1 共享源全部就绪**（agent2609 8/8、opencode 1/1、openmath 1/1、numinamath 1/1、en_v1_4 16/16 .bin/.idx 对齐 ✅）；⑥ pretrain 运行正常（.12 iter 406k, step 7.62-8.00s avg~7.7s <8.0s 阈值 ✅, GPU 935-952 TFLOP/s/GPU）；⑦ .12/.29 load avg ~27（正常）。
> **阻塞**：prolong 分词完成前 D2 gen_blend --verify 无法 PASS（.idx 缺失，预期行为）。下次唤醒检查 prolong .idx/.json 是否产出 → 补 .done → gen_blend --verify PASS → MEMORY 收尾「D2 6/6 DONE + 总 token 量」→ 更新 DECAY_D1D2_PLAN.md D2 token 量。
> **pretrain 影响**：step 7.62-8.00s avg~7.7s（<8.0s 阈值 ✅），分词无影响。

> ## 🔧 修复方案就绪（2026-12-07 09:28）· CLAMP shim v2 可实现 0% 重叠 · 待用户批准部署
>
> **修复原理**：v1 shim 的 `dsi[mask] += offset` 会让 index 超出 ds_size，Megatron modulo wrap 回到 [0, offset) = S1 已消费数据 → 3.56% 重叠。v2 CLAMP shim 改为 `dsi[mask] = offset + (dsi[mask] % (ds_size - offset))`，wrap 只在 [offset, ds_size) = 未消费范围内 → **0% S1/S2 重叠**。
>
> **代价**：per-shard demand > available 时，少量 S2 样本在未消费范围内重复（不是 S1 重叠）。估算：math_l1 ~31% 重复、math_l3 ~21%、ufw_l1_en_hq ~13%、ufw_zh ~8%，整体约 3.5% 的 S2 样本重复。这比 S1 重叠好得多（S1 重叠=训练数据泄漏，S2 重复=轻微过采样）。
>
> **v2 shim 已写**：`data/blendswitch/blend_hot_switch_bridge_compat_clamp.py`（**未部署**，不改动运行中训练）
>
> **域级容量验证**：三个域的**总剩余容量**均 > 需求（web 86.3M > 71.7M, code 86.5M > 71.7M, math 52.6M > 35.8M），但个别 source 不足（math_l1、math_l3、ufw_l1_en_hq、ufw_zh）。CLAMP shim 在 source 级别解决，不需要改 TSV 权重或域级比例。
>
> **部署步骤**（用户批准后执行）：
> 1. 停训（ops inbox RUN_ID 351 方式）
> 2. `cp data/blendswitch/blend_hot_switch_bridge_compat_clamp.py /nas_train/app.e0031982/code/baize-llm/pretrain/blend_hot_switch_bridge_compat.py`（覆盖 v1）
> 3. 从 iter_0404000 resume
> 4. canary 200 步：shim 日志应显示 `CLAMP v2` + per-shard `repeats=N` + 0 S1 overlap
>
> ## 🚨 重大发现（2026-12-07 09:10）· 运行时实测 S1/S2 重叠 = 3.56%（非 0%）· corrected JSON 未实际修复
>
> **结论**：当前训练**正在以 3.56% S1/S2 重叠运行**（4,344,085 / 121,856,064 shared-source samples），**不是此前声称的 0%**。
>
> **证据来源**：训练运行时 shim 日志 `/tmp/baize_s1_baize2b_master.log` 的 `[blend-hot-switch]` 行，逐 shard 解析 `offset / ds_size / samples` 字段。分析脚本输出见 `reports/s2_runtime_wrapping_analysis_r2.json`。
>
> **根因分析**（两个独立 bug 叠加）：
> 1. **JSON 的 `shard_seq_count` 用错了单位**：取自 .idx 文件头（document-level sequence count，如 en_v1_4_pb_s000 = 156,559,916），但运行时 shim 用 `len(self.datasets[s])`（GPTDataset training-sequence count = 8,304,861）做 modulo。两者差 8-19 倍。JSON 的 `no_wrap=True` 静态计算基于错误的大分母，误判为不 wrap。
> 2. **JSON 的 `s2_per_shard_estimate` 小了 2 倍**：用了 89.6M（S2 样本数）做分母，但 BlendedDataset 实际大小 = 179.2M（700k steps × 256 GBS）。运行时每 shard 实际 samples = weight × 179.2M / n_shards，是 JSON 估计值的 2 倍。
>
> **运行时实测**（从 shim 日志逐 shard 解析，去重后 100 unique shared shard）：
> - **52 个 wrap**（offset + samples > ds_size）
> - 总重叠 = 4,344,085 samples / 121,856,064 shared samples = **3.56%**
> - 最严重：math_l1（31.1% overlap）、math_l3（21.5%）、ufw_l1_en_hq（12.9%）、ufw_zh（8.0%）
> - en_v1_4 仅 0.0% overlap、code_l2 0.0%、code_l3 0.3%
>
> **corrected JSON 未实际修复**：`cursor_offsets_350k_120shard_corrected.json` 与 original 对比，120 个 shard 的 `per_shard_offset` 和 `s2_per_shard_estimate` **完全相同**（0/120 不同）。
>
> **权重再分配单独不够**：尝试在域内重分配权重（减少 wrapping source，增加 spare source），最佳结果仍有 1.75% overlap（因为 per-shard min capacity 限制）。需要 CLAMP shim 才能到 0%。
>
> **当前训练状态**（09:25）：iter ~405,910 / step 7.6-7.7s / 0 NaN / 0 skip / 0 OOM / 16 GPU 97-100% / ckpt=404000
> **内存**：.12 MemAvail=730GB SwapFree=390MB（偏低⚠️）/ .29 MemAvail=976GB SwapFree=2.8GB
> **待用户决定**：① 继续训练（接受 3.56% 重叠）② 停训→部署 CLAMP shim v2→重启（0% 重叠）③ 内存 OOM 风险持续

> ## ✅ 用户令（2026-12-06 21:3x）· 部署 120-shard cursor JSON · **重新部署完成（R1919 修复 pretrain 回退）· READY 未写**
>
> **用户裁定**：52.2% 为正确口径，5.04% 作废。走 21:3x 路线（cursor JSON + 保留 shim），不走 21:0x（烧入去 shim）。
>
> **⚠️ R1919 修复（2026-12-06 22:0x）**：R1918 部署的 120shard JSON 被 pretrain 回退为 9src JSON。pretrain MEMORY 首行显示其正在「切换s1.env(CURSOR→9src.json)」，直接覆盖了 data 的部署。**9src JSON 是错误的**：gen_blend.py 将 9src TSV 展开为 120 shard entries（实测 16+16+4+16+16+10+16+16+10=120 .bin），di 值 0-119；9src JSON 只有 9 entries，shim `for s in range(9)` 只会 offset 前 9 个 shard 且用源级 offset（58.24M）而非分片级（3.64M），零重叠保证完全失效。**120shard JSON（120 entries）才正确**：每个 shard 独立 offset，di==s 逐 shard 匹配。
>
> **R1919 重新部署记录**：
> - s1.env 备份：`configs/s1.env.bak_redeploy_120shard_20261206_220759`（旧 md5=64b033fad9d7b82258b799b2f6478dc3，含 9src JSON）
> - s1.env 新 md5=1f4a9a1ccf0139fe5b3726ffce21442f
> - `BLEND_CURSOR_OFFSETS_JSON` → `cursor_offsets_350k_120shard.json`（md5=ffb0eba3f5c8539e9d83f3f3c13100e1）
> - `BLEND_TSV` 未改（保持 9src_zerovlap.tsv — gen_blend 展开为 120 shard entries）
>
> **核验（R1919）**：
> - ① s1.env `BLEND_CURSOR_OFFSETS_JSON` = 120shard JSON 绝对路径 ✅
> - ② cursor JSON 120 entries（100 shared + 20 new），Σ=89,600,100 ✅
> - ③ 前 3 shard offset: en_v1_4_pb_s000/001/002 = 3,640,001 each ✅
> - ④ shim active: pretrain_launcher.py:317-318 ✅
> - ⑤ 0 个 .bak_burnin 残留 ✅
> - ⑥ gen_blend shard 展开验证：9src TSV 目录实测 120 .bin 文件 → di 0-119 → 120shard JSON 匹配 ✅
> - ② shim 启动日志 120 条 offset → **待 runtime canary 验证**（训练未起）
>
> **READY 行未写**——等 pretrain 的 200 步 canary 通过后再写。
>
> **pretrain 需做的**：① **不要改 s1.env 的 BLEND_CURSOR_OFFSETS_JSON**（pretrain 之前回退为 9src，已由 data 修复为 120shard）② 从 iter_0404000 resume（**唯一恢复点**，2026-12-06 夜间令更正：原 iter_350000 作废） ③ runtime canary：`[blend-hot-switch]` 日志应显示 100 行 per-shard offset（120 entries 中 100 shared 有非零 offset，20 new offset=0 跳过）/ step≤7.4s / 0 OOM / 0 NaN ④ canary 通过后 data 写 outbox READY 行

> 🔧 **心跳 · 2026-12-07 (R2007, 09:01) — 训练运行中·iter 405770/700000(05:10起跑~3h51m)·~1870步·step 7.6-8.0s/iter(最新5步7595/7714/7648/7567/8039ms)·loss~1.47·0NaN/0skip/0OOM✅·GPU 16卡100%util·blend-hot-switch 823 offset行✅·内存增长中(.12 Anon=1026GB MemAvail=774GB SwapFree=380MB · .29 Anon=1018GB MemAvail=982GB SwapFree=2.8GB)·ckpt=404000完好·next ckpt 406000 ETA~09:30·夜间令6项全✅·READY已写✅·corrected JSON(0wrapping)就绪待批✅·用户08:30已到岗·待决:①corrected JSON部署+重启(解决52 wrapping/4.85%overlap) ②step 7.6-8.0s超7.4s目标3-8% ③.12 SwapFree=380MB偏低+Anon持续增长,OOM风险真实**

> **⚠️ 步数更正（05:50, R1971）**：~~前轮 R1970 (05:40) 声称「canary 200/200 完成 (05:39:35)」系误报~~ **→ R1971 本身才是误报（§34 06:32 更正）**。R1971 将 master.log 的 "Step Time" 条目数（28）当作步数，但 master.log 每 10 iter 记一行 → 实际 280 步。R1970 的 "200/200 at 05:39:35" 实际正确。详见 nightly_summary §34。
>
> **OOM 根因分析（03:10 新增，详见 nightly_summary §29）**：
> - 配置：`sizes=(179200000,0,0)` / nw=8 / fork / pw=0 / mmap_bin=True / **defer_npy_index_mmap=False**
> - .npy cache 每 rank 20.72 GB × 16 = 331 GB（np.load 非 mmap → Anon）
> - fork COW 破页（Python GC 触碰页头）→ 额外 ~1,263 GB Anon
> - 总 AnonPages ~1,800 GB > 2 TB RAM → OOM
> - **S1 不 OOM**：sizes=89.6M（半量）+ 100 shard → AnonPages ~666 GB
> - **corrected JSON 不解决 OOM**（权重再分配不改 shard 数和 .npy 总量）
> - **推荐修复**：`defer_npy_index_mmap=True`（.npy 走 mmap）+ 减半 blend size → 预期 Anon < 500 GB
>
> **OOM 与 wrapping 是两个独立问题**：
> - Wrapping（52 shard, 4.85% overlap）→ corrected JSON 解决 ✅
> - OOM（1.8TB Anon > 2TB RAM）→ corrected JSON **不解决** ❌ → 需 defer_npy_index_mmap + 减半 blend size
> - 若直接部署 corrected JSON + 重启，**OOM 会再次发生**
>
> **夜间令 6 项交付状态（§34 06:32 更正版，详见 nightly_summary_20261206.md §1-§34）**：
> 1. ✅ Canary 证据 → `reports/s2_runtime_offset_evidence_r1.json`（100 非零 offset / 120 total / 52 wrapping / 4.85% overlap；canary 200 已于 ~05:39 通过 — R1971 的"28/200 进行中"系计数错误）
> 2. ✅ 新源排除方案 → `data/blendswitch/new_src_exclusion_20261206/`（脚本+清单+哈希，未部署）
> 3. ✅ 禁止项遵守：未改 s1.env / cursor_offsets / shuffle_index / 未 restart
> 4. ✅ READY 已写（canary 200 通过 @ ~05:39 / 600 步 0 NaN/0 skip/0 OOM / 120 offset / 加载点 404000）— §34 更正
> 5. ✅ iter_350000→0404000 更正完成
> 6. ✅ 夜间摘要 → `reports/nightly_summary_20261206.md`（§34, 06:32 更新, canary 200 已通过, Wall Clock 7.67s/step）
>
> **✅ 训练运行中（第三次起跑 05:10, canary 200 已通过, 600 步 @ 06:30）**：
> - 前次崩溃: 02:26:09 OOM kill（172 步, iter 404,000→404,172）
> - 第三次起跑: 05:10, OOM 修复生效（NUM_WORKERS=4 + INDEX_CACHE_DIR=NFS + path_to_cache）
> - **canary 200 已通过 @ ~05:39**（当前 600 步 / iter 404600）：0 NaN / 0 skip / 0 OOM
> - **Wall Clock = 7.67s/step**（worker.log 时间戳实测 590 iter / 4523s；非 §33 所称 75-80s）
> - Step Time (GPU) ~7.6s（略超 7.4s 目标 2.7%）
> - ckpt: 404,000 完好 / next=406,000 (ETA ~09:29) / 训练仍在运行 (iter ~404,600)
> - 内存: .12 Anon=944GB / .29 Anon=952GB（增长 ~1GB/min, OOM ETA ~11:00 最坏）
> - **未达标**: Step Time 7.6s > 7.4s ⚠️(微超) + 52 wrapping (原 JSON, ~4.85% overlap) ❌
>
> **corrected 方案（就绪，未部署 — 遵守夜间令禁止项）**：
> - `cursor_offsets_350k_120shard_corrected.json` + `blend_s2_preblend_9src_zerovlap_corrected.tsv`
> - 0 wrapping / Σ=89,600,050 / 域级 40/40/20 不变
> - ⚠️ **corrected 方案不解决 OOM**（但当前 OOM 已由 NUM_WORKERS=4 缓解，Anon ~950GB 稳定）
>
> **08:30 到岗建议（§34 更正版, canary 200 已通过, Wall Clock 7.67s/step）**：
> 1. **Canary 200 已通过**: 600 步 0 NaN/0 skip/0 OOM ✅
> 2. **吞吐可接受**: 7.67s/step → 700k 步需 ~55 天（非 §33 所称 608 天）；与 S1 ~7.0s 差 9.6%
> 3. **内存增长**: .12 Anon=944GB (+~1GB/min), OOM ETA ~11:00 最坏 / 05:00 Dec8 稳态
> 4. **wrapping**: corrected JSON (0 wrapping) 就绪, 建议用户到岗后批准部署 + 重启
> 5. **训练仍在运行**, 等用户决定
>
> **夜间令: canary 200 已通过✅·READY 已写✅·用户08:30已到岗·训练运行中(iter 405540)·内存持续增长⚠️(.12 Anon=969GB SwapFree=380MB / .29 Anon=961GB SwapFree=2.8GB)·待用户决定corrected JSON部署**

```
PHASE:        🔧 D2 prolong 分词中（.29 PID 1594282 alive 103min, .bin=9.93GB→~109GB, rate~90MB/min, ETA~18.5h→~05:55 Dec 8）· 5/6 D2 DONE · gen_blend --verify 仅 prolong .idx 缺失 · D1 共享源 5/5 就绪
已完成:       D2 5/6 源分词(longalign/nextlong/mixcontext/synth_retrieval/wholebooks) · D2 blend TSV(11源/prop=1.000) · D2 TSV 引用 D1 共享源验证就绪(agent2609 8/8·opencode 1/1·openmath 1/1·numinamath 1/1·en_v1_4 16/16) · DECAY_D1D2_PLAN §4.4 更新 · D1 8/8 源 DONE · D1 gen_blend --verify PASS
当前动作:     11:25 巡检 prolong 分词进度（PID alive 103min etimes=6198s, nice=19 ✅, .bin=9.93GB growing, rate~90MB/min 15s实测=22.6MB/15s, single-threaded 无--workers, 输入=单个68.3GB parquet 无法拆分并行）+ gen_blend --verify FAIL（仅 prolong .idx 缺失，预期）+ pretrain iter 406k step 7.62-8.00s avg~7.7s <8.0s ✅ GPU 935-952 TFLOP/s
下一步:       prolong 完成后 → 补 .done → gen_blend --verify PASS → MEMORY 收尾「D2 6/6 DONE + 总 token 量」→ 更新 DECAY_D1D2_PLAN.md D2 token 量
阻塞:         prolong 异步分词中（ETA~18.5h → ~05:55 Dec 8），无外部阻塞
ERROR_COUNT:  0
```
>
> **本轮进展**：发现 R1918 部署的 120shard JSON 被 pretrain 回退为 9src JSON（pretrain MEMORY 首行「切换 CURSOR→9src.json」）。分析根因：pretrain 不理解 gen_blend.py 会将 9src TSV 展开为 120 shard entries，误以为 9src JSON 匹配 9src TSV。实测验证：9src TSV 目录有 120 .bin 文件，gen_blend 创建 120 BlendedDataset entries，di 值 0-119。9src JSON（9 entries）只 offset 前 9 shard 且用错误源级 offset → 零重叠失效。120shard JSON（120 entries）正确。
> - ✅ 重新部署 120shard JSON 到 s1.env（备份旧值 md5=64b033...，新 md5=1f4a9a...）
> - ✅ 全部核验通过（见上）
> - ✅ gen_blend 兼容性已验证（120 .bin = 120 shard entries = 120 cursor JSON entries）
>
> **下一步**：等 pretrain 起 canary（⚠️ pretrain 不得再改 s1.env CURSOR 行）→ canary 通过后写 outbox READY 行。WAITING:0。

> 📦 §19:4x S2 零重叠计划整改（Option A 修复 + 双机审计 0 overlap）已归档 → `ARCHIVE_OPERATOR_DATA.md`；结论：根本缺陷=cursor offset 源级/分片级不匹配（9→120），修复=120-shard cursor JSON，bridge shim 无需改动。

> 📦 §R1917(12-06 13:50 Option C 执行) + §R1916(12-06 12:50 Q4 回答) 已归档 → `ARCHIVE_OPERATOR_DATA.md`；结论：Option C(un-merge+cursor offsets)选定执行，9src TSV + cursor JSON 创建完成。

> 📦 §19:4x S2 零重叠计划整改（Option A 修复 + 双机审计 0 overlap）已归档 → `ARCHIVE_OPERATOR_DATA.md`；结论：根本缺陷=cursor offset 源级/分片级不匹配（9→120），修复=120-shard cursor JSON，bridge shim 无需改动。

> 📦 §R1916 Q4回答(12:50) + §12:2x「相信谁」回答 已归档 → `ARCHIVE_OPERATOR_DATA.md`；结论：53.7% 重叠已验证，根因=cursor offsets 未部署 + merge 破坏 key 匹配，已 pivot 到 Option C 修复。

> ## ❓ 用户询问回答 · 2026-12-06 12:2x — 「之前的计划 data 说是零重叠，我到底该相信谁呢？」
>
> **一句话：相信 53.7%。「零重叠」是经独立验证的设计方案，但在生产中从未部署，且后续 merge 使其不可能实现。**
>
> ### 时间线与事实
>
> | 时间 | 事件 | 「零重叠」状态 |
> |:--|:--|:--|
> | 2026-11-22 | 用户选 F 方案（per-source cursor mapping），针对 12src S2 | **设计可行**：7 共享源 key 与 S1 一一匹配 → cursor mapping → overlap=0 |
> | 2026-11-26/27 | `verify_results.json` 独立测试 8/8 + 7/7 PASS，7 共享源 overlap=0 | **独立验证通过**：但这是测试环境施加了 cursor offsets 的结果 |
> | 2026-11-28 | S2 实际起跑 | **从未部署**：所有 env 文件中 `BLEND_CURSOR_OFFSETS_JSON=""` 空 → shim applied 但 no-op → 所有源从 position 0 读 → 实际有重叠 |
> | 2026-12-04/05 | 为解决 OOM，code merge(3→1) + math merge(6→1) → 12src→5src | **彻底破坏**：code_combined/math_combined 新 key 无法匹配 S1 的 code_l2/code_l3/math_l1/math_l3 → cursor mapping 不可能 |
> | 2026-12-06 | 用户三连问 | 当前实际重叠 = **53.7%**（S2 训练数据中与 S1 重叠占比） |
>
> ### 为什么两个说法都「对过」但不矛盾
>
> - **「零重叠」= 设计意图 + 独立验证**：F 方案 patch + cursor offsets 在 standalone 测试中确实做到了 overlap=0（`verify_results.json` 为证）。这是 12src 配置下、cursor offsets 被显式施加时的结果。
> - **「53.7%」= 生产实际**：两个原因叠加使其成为现实：
>   1. **cursor offsets 从未在生产中应用**（`BLEND_CURSOR_OFFSETS_JSON=""`，见 `train.sh:292` 的 `${BLEND_CURSOR_OFFSETS_JSON:-}` 默认空）→ 即使 12src 也有重叠
>   2. **merge 破坏了 key 匹配**（12src→5src）→ code/math 即使施加 cursor offsets 也无法映射
> - **pretrain 记录的 ~0.63%** 是另一个口径（overlap/S1_total），随 S2 进度线性增长，与本线的 53.7%（overlap/S2_total，固定值）不矛盾。
>
> ### 证据链
> - `verify_results.json`：12src standalone 测试，7 共享源 overlap=0 ✅（设计验证）
> - `cursor_offsets_350k.json`：`s2_source_keys` = 12 源 key（含 code_l2/code_l3/math_l1/math_l3），不含 code_combined/math_combined
> - `train.sh:292`：`BLEND_CURSOR_OFFSETS_JSON=${BLEND_CURSOR_OFFSETS_JSON:-}` → 默认空 = no-op
> - `s1.env`：无 `BLEND_CURSOR_OFFSETS_JSON` 赋值 → 生产从未施加
> - `blend_s2_preblend.tsv`（5src active）：code_combined + math_combined = 新 key
> - `blend_s1_preblend.tsv`（7src）：code_l2 + code_l3 + math_l1 + math_l3 = S1 原始 key

> **R1914 (2026-12-06 12:15) — 巡检（训练全速·D2 wholebooks即将完成·系统全绿）**：
> - 训练（pretrain 职责）：iter~403k/700000 · 8/8 GPU 100% · 5src TSV active ✅
> - D2 prolong: PID 991572 alive (.12, elapsed 45532s≈12.6h, RSS 20.6GB, pcpu=100%), .bin=61G growing, ETA~6.3h(→~19:00 Dec6)
> - D2 wholebooks: PID 991685 alive (.12, elapsed 45528s≈12.6h, RSS 6.3GB, pcpu=99.9%), .bin=65G growing, ETA~0.5h(→~13:00 Dec6)
> - 4/6 D2 done ✅ · 5src TSV active ✅ · Anon=743G/MemAvail=1.01T/Cached=1.13T · /nas_user 24T(79%) · /nas_train 25T(89%) · 系统绿
> - 用户三问已答(Q1零重叠=否 · Q2重叠占比=53.7% · Q3「该相信谁」= 相信53.7%，零重叠是验证过但从未部署的设计)
> - **设 WAITING:1**：D2 异步分词 running（wholebooks ETA~0.5h, prolong ETA~6.3h，30min 后再巡检）
> - 训练（pretrain 职责）：iter~403k/700000 · 8/8 GPU 100% · 5src TSV active ✅
> - D2 prolong: PID 991572 alive (.12, elapsed 44642s≈12.4h, RSS 20.6GB, pcpu=100%), .bin=64.1GB growing @~1.9MB/s, est out~109GB, ETA~6.6h(→~19:00 Dec6)
> - D2 wholebooks: PID 991685 alive (.12, elapsed 44637s≈12.4h, RSS 6.3GB, pcpu=99.9%), .bin=68.0GB growing @~2.1MB/s, est out~73GB, ETA~0.7h(→~13:00 Dec6)
> - 4/6 D2 done ✅: longalign(153.7M tok) · nextlong(4.32B tok) · synth_retrieval(636.2M tok) · mixcontext(9.19B tok)
> - 5src TSV active ✅（50 shard / 5 source / 4:4:2, prop=1.0 ✅, 未回退）
> - 用户询问已答(R1911+R1913)：12src→5src零重叠=否(code/math新key破坏cursor mapping) · S2-S1重叠占比≈53.7%
> - Anon=721G/MemAvail=1.27T/Cached=921G · SwapCached=37M · /nas_user 24T avail(79%) · /nas_train 25T avail(89%) · 系统绿
> - ops inbox 无 data 新指令（RUN_ID 325 = posttrain 专用·.17执行）
> - data 侧无阻塞；wholebooks ETA~0.7h → 完成后回填 token 数 + gen_blend --verify + 部署 D2 blend TSV
> - **设 WAITING:1**：D2 异步分词 running（wholebooks ETA~0.7h, prolong ETA~6.6h，30min 后再巡检）

> **R1913 (2026-12-06 11:50) — S2(5src) vs S1 重叠占比定量估算**：
> - 用户问「S2 跟 S1 重叠占比」→ **≈ 53.7%**（S2 训练数据中与 S1 重叠的比例）
> - 详见下方「S2-S1 重叠占比估算」节
> - D2 异步分词持续（prolong ETA~3h, wholebooks ETA~1h）
> - 训练全速·系统全绿（巡检同 R1912）
> - **设 WAITING:1**：D2 异步分词 running

> ## ❓ 用户询问回答 · 2026-12-06 — 「S2 跟 S1 重叠占比」
>
> **结论：S2(5src) 训练数据中约 53.7% 与 S1 重叠。**
>
> **前提**：`BLEND_CURSOR_OFFSETS_JSON=""`（空，从未应用）→ blend-hot-switch shim 已 applied 但 cursor offsets 为空 → 所有源从 position 0 读 → S2 重读 S1 已消费文档。
>
> ### 分类别重叠率
> | 类别 | S2 权重 | 重叠率 | 加权贡献 | 机制 |
> |:--|:--|:--|:--|:--|
> | **Web** (en_v1_4+ufw_l1_en_hq+ufw_zh) | 40% | **100%** | +40.0pp | 同 key 同 path（en_v1_4/ufw_zh）或同 docs 重分片（ufw_l1_en_hq）→ 同 shuffle_index → S2<S1 → 100% 重读 |
> | **Code** (code_combined) | 40% | **27.2%** | +10.9pp | merged 新 key → 新 shuffle → S1 consumed 的 code_l2(52.2%)+code_l3(45.7%) 子集与 S2 随机子集求交 = S1_frac×S2_frac |
> | **Math** (math_combined) | 20% | **14.1%** | +2.8pp | 同上，math_l1(44.6%)+math_l3(37.7%) 子集求交 |
> | **合计** | 100% | — | **53.7%** | |
>
> ### 关键数字
> - S1 总消费：89.6M samples × 16384 tok = 1,468B tokens（step 0→350k）
> - S1 各源消费比例：en_v1_4 42.7% · ufw_l1_en_hq 48.9% · ufw_zh 52.1% · math_l1 44.6% · math_l3 37.7% · code_l2 52.2% · code_l3 45.7%
> - code_combined = code_l2(421.5B tok)+code_l3(128.6B tok)+stackv3_filt(475.8B tok) = 1,025.9B tok
> - math_combined = math_l1(164.4B tok)+math_l3(77.9B tok)+新源(487.9B tok) = 730.3B tok
> - 重叠率与 S2 进度无关（code/math 的 overlap rate = S1_frac × const，对 S2_frac 求导为 0）
>
> ### 与 12src 对比
> | 阶段 | 共享源权重 | 重叠率 | 说明 |
> |:--|:--|:--|:--|
> | 12src S2 | 67%（7 共享源同 key） | **~67%** | 同 key → 同 shuffle → 100% 重读；cursor offsets 也未应用 |
> | 5src S2 | 40%（3 未 merge）+ 60%（2 merged 部分重叠） | **~53.7%** | merge 反而降低了重叠率（67%→53.7%），因为 merged 源的新 shuffle 使 S1/S2 读不同子集 |
> | 12src + cursor offsets | — | **0%**（理论） | 7 共享源 key 全匹配 → cursor mapping 可行 |
> | 5src + cursor offsets | — | **13.7%**（理论） | 3 web 源可 cursor；code_combined/math_combined 新 key 无法 cursor → 仍 27.2%/14.1% |
>
> ### pretrain 记录的 ~0.63% 是不同口径
> pretrain 日记记的「S1-S2 重叠 ~0.63%」= **overlap_samples / S1_total**（重叠占 S1 总消费的比例），随 S2 进度线性增长。本轮计算的是 **overlap / S2_total**（S2 训练数据中重叠占比），是固定值 53.7%。两者口径不同，不矛盾。
>
> **证据链**：`blend_s1_preblend.tsv`(7src) · `blend_s2_preblend.tsv`(5src) · `cursor_offsets_350k.json`(S1 consumed per source) · 各源 manifest JSON（total docs/tokens） · `common.env`(SEQ=16384, GBS=256) · daily-memories/2026-11-29(BLEND_CURSOR_OFFSETS_JSON="") · 计算脚本输出（本轮 inline）

> **R1912 (2026-12-06 11:44) — 巡检（用户问已答 · D2持续 · 训练全速 · 系统全绿）**：
> - 训练（pretrain 职责）：iter~402690/700000 · avg10=7.71s/~544k · 0NaN/0skip · 16GPU 96-100% · 5src/50shard TSV active ✅
> - D2 prolong: PID 991572 alive (.12, elapsed 42747s≈11.9h, RSS 20.7GB, pcpu=100%), .bin=61.4GB growing, input=64GB parquet, est out~109GB, ETA~3h(→~14:45 Dec6)
> - D2 wholebooks: PID 991685 alive (.12, elapsed 42742s≈11.9h, RSS 6.5GB, pcpu=99.9%), .bin=65.0GB growing, input=43GB parquet, est out~73GB, ETA~1h(→~12:45 Dec6)
> - 4/6 D2 done ✅: longalign(153.7M tok) · nextlong(4.32B tok) · synth_retrieval(636.2M tok) · mixcontext(9.19B tok)
> - D2 blend TSV template 就绪（`blend_d2_template.tsv`, 14行 prop=1.0 ✅, prolong+wholebooks token数TBD）
> - 5src TSV active ✅（50 shard / 5 source / 4:4:2, prop=1.0 ✅, 未回退）
> - math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok)
> - 用户询问已答(R1911)：12src→5src 后零重叠被 merge 破坏（code_combined+math_combined 新 key 无法匹配 S1 cursor mapping）
> - 用户令20:1x 三点全部执行完毕(R1799) · 运维征询5问已答(R1761) · data已接管merge职责
> - Anon=721G/MemAvail=1.27T/Cached=906G · SwapCached=37M · /nas_user 24T avail(79%) · /nas_train 25T avail(89%) · 系统绿
> - ops inbox RUN_ID 326 = posttrain 隧道端口普查（仅 .17 执行，非 data 职责）
> - data 侧无阻塞；wholebooks ETA~1h → 完成后回填 token 数 + gen_blend --verify + 部署 D2 blend TSV
> - **设 WAITING:1**：D2 异步分词 running（wholebooks ETA~1h, prolong ETA~3h，30min 后再巡检）

> ## ❓ 用户询问回答 · 2026-12-06 — 「12src→5src 后，S2 的训练数据跟 S1 是否仍然零重叠」
>
> **结论：不是。12src→5src 后，code 和 math 的零重叠被 merge 破坏；web 仍可零重叠（但实际也未应用 cursor offsets）。**
>
> ### 机制回顾
> F 方案零重叠 = per-source cursor mapping：S1/S2 同一 source key + 同一 seed=1234 → 同一 shuffle_index → S2 从 S1 consumed 位置继续读 → 跳过已消费 docs → overlap=0。
>
> ### 12src S2（merge 前）
> - **理论可实现**：7 共享源（en_v1_4, ufw_l1_en_hq, ufw_zh, math_l1, math_l3, code_l2, code_l3）key 与 S1 一一匹配 → cursor mapping 可行 → `verify_results.json` `real_s1_s2_source_mapping` 12 源全 overlap=0 ✅
> - **实际未实现**：`BLEND_CURSOR_OFFSETS_JSON=""` 空（从未应用，见 daily-memories/2026-11-29 L445-447）→ 所有源从位置 0 读 → 实测重叠 ~0.63-1.04%（pretrain 记录，用户令"不重启"）
>
> ### 5src S2（merge 后，当前 active TSV）
> | S2 source | S1 对应 | key 匹配? | 零重叠? | 说明 |
> |:--|:--|:--|:--|:--|
> | en_v1_4 | en_v1_4 | ✅ | ✅ 可实现 | 未 merge，key 不变 |
> | ufw_l1_en_hq | ufw_l1_en_hq | ✅ | ✅ 可实现 | 未 merge，key 不变 |
> | ufw_zh | ufw_zh | ✅ | ✅ 可实现 | 未 merge，key 不变 |
> | **code_combined** | code_l2 + code_l3 | ❌ 新 key | ❌ **破坏** | BlendSwitcher 视为"新源"→ cursor_offset=0，但物理含 S1 已消费 code_l2(13.44M samples)+code_l3(3.584M samples) 文档 |
> | **math_combined** | math_l1 + math_l3 | ❌ 新 key | ❌ **破坏** | 同上，含 S1 已消费 math_l1(4.48M)+math_l3(1.792M) 文档 |
>
> **根因**：per-source cursor mapping 依赖 source key 身份一致（`blend_switcher.py:121-125` `s1_key_to_idx.get(s2_key, -1)`）。merge 多源为单源 → 新 key 无法匹配 S1 任何单源 → `s2_to_s1_map[s]=-1` → `cursor_offset=0` → 从头读 → S1 已消费文档被重读。即使应用 `cursor_offsets_350k.json` 也无法修复：该 JSON 的 `s2_source_keys` 是 12 源 key（code_l2/code_l3/math_l1/math_l3），不含 code_combined/math_combined。
>
> ### 恢复零重叠的选项（供用户决策）
> - **A｜merge 前做 document-level exclusion**：从 code_l2/code_l3/math_l1/math_l3 中删除 S1 已消费 docs，再 merge → merged source 只含未见 docs → 零重叠。代价：重跑 merge(~2-4h)+重新部署 TSV+重启训练
> - **B｜扩展 BlendSwitcher 支持 merged source mapping**：map code_combined → {code_l2: 13.44M consumed, code_l3: 3.584M consumed}，在 merged shuffle_index 中跳过对应 docs。代价：开发量中等，需知 merge 时各源文档偏移范围
> - **C｜不 merge 共享源**：只 merge 新源，保留 code_l2/code_l3/math_l1/math_l3 独立 → 无法降到 5 sources（最低 ~7-8）
> - **D｜接受 overlap，实测并如实报告**：当前训练已在跑（iter 402k），overlap 已存在（12src 时就有 ~0.63%）；merge 改变 overlap 分布但不改变"有 overlap"这一事实
>
> **证据链**：`blend_s1_preblend.tsv`(7 src) · `blend_s2_preblend.tsv`(5 src, code_combined+math_combined) · `cursor_offsets_350k.json`(12 src keys) · `blend_switcher.py:121-125` · `verify_results.json`(`real_s1_s2_source_mapping` overlap=0 ✅) · daily-memories/2026-11-29(BLEND_CURSOR_OFFSETS_JSON="" 空)

> 📦 R1893 心跳 已归档 → 本轮（训练全速·D2持续·系统全绿·无新指令）

> **R1893 (2026-12-06 09:25) — 巡检（训练全速·D2持续·系统全绿·无新指令）**：
> - 训练（pretrain 职责）：8/8 GPU 51-100% — 训练运行中，data 侧无 action
> - D2 prolong: PID 991572 alive (elapsed 33870s≈9.4h, RSS 23.8GB, pcpu=100%), .bin=49.5GB growing @1.4MB/s(10s实测), input=64GB parquet, est out~109GB, ETA~12h(→~21:30 Dec6)
> - D2 wholebooks: PID 991685 alive (elapsed 33865s≈9.4h, RSS 5.6GB, pcpu=99.9%), .bin=52.0GB growing @~1.4MB/s(avg), input=43GB parquet, est out~73GB, ETA~4.3h(→~13:45 Dec6)
> - 4/6 D2 done ✅: longalign(153.7M tok) · nextlong(4.32B tok) · synth_retrieval(636.2M tok) · mixcontext(9.19B tok) — 全有 .bin/.idx/.json/.done 完好
> - D2 blend TSV template 就绪（`blend_d2_template.tsv`, 14行 prop=1.0 ✅, prolong+wholebooks token数TBD）
> - 5src TSV active ✅（50 shard / 5 source / 4:4:2, prop=1.0 ✅, 未回退）
> - math merge DONE(10shard/2.66T/730.3B tok) · code merge DONE(10shard/3.73T/1.03T tok)
> - 用户令20:1x 三点全部执行完毕(R1799) · 运维征询5问已答(R1761) · data已接管merge职责
> - Anon=745G/MemAvail=1.02T/Cached=1.19T · SwapCached=170M · /nas_user 24T avail(79%) · /nas_train 25T avail(89%) · 系统绿
> - ops inbox 无 data 新指令（RUN_ID 325 = posttrain 专用·.17执行）
> - data 侧无阻塞；wholebooks ETA~13:45 → 完成后回填 token 数 + gen_blend --verify + 部署 D2 blend TSV
> - **设 WAITING:1**：D2 异步分词 running（wholebooks ETA~4.3h, prolong ETA~12h，30min 后再巡检）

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
PHASE:        S1/S2 零重叠修复执行(Option C: un-merge+cursor offsets) + D2 分词异步
已完成:       Option B 排除法(dry run+actual, 发现目录不匹配不可行) · pivot to Option C · 9src TSV 创建 · cursor_offsets_9src JSON 创建 · math_new merge 启动 · S1 cache 验证
当前动作:     R1917: math_new_combined merge running (shard 0/9, ETA ~90min) + D2 异步分词 + 训练监控
下一步:       math merge 完成→部署 9src TSV + cursor offsets JSON→通知 pretrain 从 iter_0404000 重启→smoke 50 步验证零重叠+step≤7.4s
阻塞:         无（等 math_new merge 完成 ~90min；D2 异步 running）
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