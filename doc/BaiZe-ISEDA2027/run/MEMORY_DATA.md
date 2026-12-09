# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 0

> 🔴 **用户令 2026-12-09 · 放行 S3 数据下载 → /nas_inference**（本轮最高优先）：
> **✅ S3 分词运行中（R3013, Dec9 16:00）· 4 源并行 · .12+.29 分摊 · 全部进程存活 · 0 error · S2 iter~430,877 step~8.0s · loss 1.45-1.61 healthy**：
> - **FineWeb-Edu** (.12, 8w, PID 623752, nice 19): 590 pq → **64 json DONE** (50.426B tok) + 72 .bin total (s00064-s00071 writing, ~1.6-1.9G each, target ~3.1G). 72/590=12.2%. ETA~33h (~Dec11 01:00). 输出 `/nas_inference/app.e0031982/s3_tokenized/fineweb_edu/`
> - **IFM Code code-no-thinking** (.12, 4w, PID 948297, nice 19): 309 pq → **16 json DONE** (23.877B tok) + 20 .bin total (s00016-s00019 writing, ~5.6G each). 20/309=6.5%. ETA~60h (~Dec11 22:00). 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_code_no_thinking/`
> - **IFM Code code-thinking-v0** (.29, PID 1762297+4w, nice 19, **/tmp wrapper** → /tmp/s3_tokenize_tmp_1762295): 352 pq → **12 json DONE on NFS** (17.853B tok, s00000-s00011 rsync'd) + 4 .bin in /tmp (s00012-s00015, 4.4-4.7G, ~80% of 5.6G target, finalizing). /tmp 29G free (70%), rsync loop 每30s自动搬完成 shard. 16/352=4.5%. ETA~72h (~Dec12 16:00). 输出 → `/nas_inference/app.e0031982/s3_tokenized/ifm_code_thinking_v0/`
> - **IFM Math math-dialogue** (.29, PID 1652179+8w, nice 19): 1184 pq → **32 json DONE** (47.228B tok) + 40 .bin total (s00032-s00039 writing, ~5.6G each). 40/1184=3.4%. ETA~128h (~Dec14 20:00). 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_math_dialogue/`
> - **UFW-L3** (已分词, symlinked): 154 shards × 1.7B tok = 264B tok, symlink → `/nas_env/app.e0031982/baize-data/full_ufw_l3/`
> - **S3 token 合计**：139.384B (4源 finalized: 50.426+23.877+47.228+17.853) + 264B (UFW-L3) = ~403.4B / 1.5T 目标 (26.9%)（4:4:2 = web 600B / code 600B / math 300B）
> - **预估满量**：FineWeb-Edu ~454B + UFW-L3 264B = 718B web ✅; IFM Code no-thinking ~460B + thinking-v0 ~524B = 984B code ✅; IFM Math ~1764B math ✅（远超 300B 目标，足够 blend）
> - **S2 训练健康**（TB @16:00）：iter≈430,877/700k (ckpt iter_0430000 Dec9 13:46, next=432000~17:30), loss=1.45-1.61 (healthy), LR=1e-3 (stable), grad-norm 0.08-0.26. 0NaN/0OOM. 16GPU全活. ETA~24.5d (~2027-01-03).
> - **磁盘**：/nas_inference 28T free (39%), /nas_train 24T free(89%), /nas_user 23T free(81%), .29 /tmp 29G free(70%)
> - **⚠️ step time 阈值监控**：step ~8.0s (ckpt save 430k 13:46, 含 save 开销). nice 19 + ionice 3 已限。若 avg 持续 >8.2s 将降并发或暂停个别源（暂未触发）。
> - **下一步**：① 持续监控各源 .json 完成率与 token 数 ② thinking-v0 /tmp wrapper：s00012-s00015 接近完成(~80%)，finalize 后 rsync 自动搬到 NFS 释放 /tmp ③ 各源完成后 pre-blend ④ 监控 S2 step time

> 🔴 **用户令 2026-12-08 22:0x（本轮最高优先）**：**S3 调研与准备 —— 1.5T tok，web:code:math = 4:4:2（web 600B / code 600B / math 300B）**。
> **✅ 调研报告已交付（R2787, Dec8 22:15）**：
> - **报告**：`reports/report_s3_data_research_zh.html`（26.9KB / 0 script / 0 外链 / 16 table）
> - **原始盘点**：`data/s3_inventory_unused.json`（10 个未用源）+ `data/s3_candidates_hf.tsv`（26 个 hf 候选）
> - **在盘未用源**：① FineWeb-Edu（1.3TB parquet, ~484B ref tok, web）② IFM/Code-Reasoning（3TB, 7子集, ~2,376B ref tok, code）③ IFM/Math-Reasoning（4.1TB, 5子集, ~3,485B ref tok, math）④ nvidia/OpenCodeInstruct（6.4GB, ~2.2B est, code）⑤ NuminaMath-1.5（0.5GB, math, 需去重）⑥ UFW-L3 en_l3（264B 实测, web, 需去重）⑦ UFW en base（906B 实测, web, 重叠高）⑧ UltraX-AICC（11.5B 实测, mixed）
> - **4:4:2 结论**：三类均可凑满，无需降级。Web: FineWeb-Edu(~350B MiniCPM5 est) + UFW-L3(264B) ≈ 600B；Code: IFM 2-3子集(~650B est) ≈ 600B；Math: IFM 1子集(~1,100B est) > 300B
> - **待决策**：① 批准分词清单 ② ~~UFW-L3 与 en_v1_4 去重验证~~ **✅ 已完成 Dec9**（UID 比对 4.16M vs 156.6M = 0 匹配 = 0.0% 重叠，UFW-L3 覆盖不同 CC-MAIN 快照） ③ IFM 许可确认 ④ IFM 子集选择 ⑤ 分词时机
> - **✅ 已放行**（2026-12-09 用户令批准下载/分词清单，4源分词进行中）
> ## ✅ D1+D2 数据准备全部完成 · 健康复验通过（R2786, Dec8 21:56）
>
> **本轮复验**（R2786, Dec8 21:56）：S2 训练健康运行（torchrun PID 2003902 + pretrain_launcher 4 proc PID 2011677-680, 8 GPU 95-100% util ~75GB/卡, Dec07 启动）。无分词/regen/merge 进程。D2 6/6 源 .done 实测在盘（prolong/wholebooks/nextlong/mixcontext/synth_retrieval/longalign 全 ✅）。D1 8 源 .done 实测在盘（AgentTrove/AgentInstruct/OpenCodeReasoning/Magicoder/CodeContests/OpenMathInstruct-2/NuminaMath-CoT/MetaMathQA 全 ✅）。D1/D2 blend TSV 在盘（`code/baize-llm/configs/blend_d{1,2}_template.tsv`）。/nas_user 91T/23T(81%), /nas_train 184T/24T(89%)。两条 2026-12-07 用户令均已交付完毕，状态无变化。
> **下一步**：无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02, 剩余~278k step×7.8s≈25.1天)后启动 Decay。CLAMP shim v2(0% 重叠) 待用户批准部署。

> ## ✅ D2 全部完成（2026-12-07）· 6/6 D2 源 DONE · prolong 8/8 chunks merged 30.83B tok · gen_blend --verify PASS · D1 8/8 DONE + gen_blend PASS
>
> **D2 长文档分词最终状态**：
> | 源 | tokens | 状态 |
> |:--|:--|:--|
> | longalign | 153,733,167 (153.7M) | ✅ DONE |
> | nextlong | 4,318,159,971 (4.32B) | ✅ DONE |
> | mixcontext | 9,194,962,875 (9.19B) | ✅ DONE |
> | synth_retrieval | 636,215,500 (636.2M) | ✅ DONE |
> | wholebooks | 18,441,052,087 (18.44B) | ✅ DONE (Dec7 09:37) |
> | **prolong** | **30,830,808,937 (30.83B)** | ✅ DONE (Dec7 17:45, 8x并行+merge) |
> | **D2 新源合计** | **63.57B** | **6/6 DONE** |
>
> **prolong 修复历程**：c5/c6 Stale NFS crash → .bin 完整但 .idx 缺失 → regen_idx.py 从 .bin 扫描 EOD 重建索引(~2min/chunk)。c2/c4 同样 crash → monitor 自动 regen_idx。c3 自然完成(.idx 正常写入)。8/8 chunks DONE → merge followup 自动 merge → prolong_text_document.bin(123.3GB)/.idx/.json/.done。
> **D2 blend TSV**: `code/baize-llm/configs/blend_d2_template.tsv`（14 源 / prop=1.000 / token 数已回填）
> **D2 gen_blend --verify: PASS**（2026-12-07 17:46 起，多轮复验；81/33 shard 全部解析通过，weight_sum=1.000000，source_tokens=3.07T）
> **本轮动作（R2177, Dec8 02:44）**：唤醒复验 — S2 训练在跑(torchrun 2-node + 4× pretrain_launcher PID 2003902/2011677-679, 8 GPU 100% util ~75GB/卡)。无分词/regen/merge 进程。D2 6/6 源 .bin/.idx/.done 全部确认在盘。D1 8 源 .done 全 YES。/nas_user 91T/23T free(81%), /nas_train 183T/25T free(89%)。两条 2026-12-07 用户令均已交付完毕，状态无变化。
> **下一步**：无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02)后启动 Decay。CLAMP shim v2(0% 重叠) 待用户批准部署。设 WAITING: 1（等 S2 训练完成，真外部阻塞）。

> ## 🔧 CLAMP shim v2 就绪（待用户批准部署）· S1/S2 重叠定稿 4.1850%
>
> - **重叠定稿 = 4.1850%**（`.npy` 文档级 3,749,783/89.6M samples，45 wrapping 分片，pretrain #5300 闭合，2026-12-07 用户令）。raw 口径 3.56% / 理论 4.85% 均被取代。
> - **CLAMP shim v2**：`dsi[mask] = offset + (dsi[mask] % (ds_size - offset))` → 0% S1/S2 重叠；代价=per-shard 重复~3.5%（S2 内部过采样，非 S1 泄漏）。文件 `data/blendswitch/blend_hot_switch_bridge_compat_clamp.py`（**未部署**）。
> - **部署步骤**（用户批准后）：停训 → cp v2 覆盖 v1 → 从 iter_0404000 resume → canary 200 步验证 0 S1 overlap。
> - **根因**（详见 ARCHIVE）：cursor JSON `shard_seq_count` 用错单位（doc-level vs training-seq，差 8-19x）+ `s2_per_shard_estimate` 小 2x → 52/100 shard wrap。
> - 详细分析（CLAMP 原理 / S1/S2 重叠实测 / 根因 / 夜间令 6 项 / R1918 部署 / 用户三问 Q&A）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-07 22:2x」。

> 📦 §用户令 2026-12-06 21:3x（部署 120-shard cursor JSON）· ✅ 已完成 → 120shard JSON 部署(md5=ffb0eba3) + 9src_zerovlap.tsv + canary 200/200 通过。⚠️ 运行时实测 3.56% 重叠（CLAMP v2 待批）。详情归档 ARCHIVE。

> 📦 §2026-12-06 用户三问已答（零重叠=否·S2-S1 重叠占比≈53.7%·该相信 53.7%）→ 详情归档 ARCHIVE「归档 2026-12-07 22:2x」。

> 📦 §2026-12-02 用户令三项放行（LR Schedule 修正 / D1+D2 计划书审阅 / D2 packing 补丁）· ✅ 已生效。

> 📋 §2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施（计划书 `run/DECAY_D1D2_PLAN.md` 为 source of truth）。职责：D1/D2 数据准备 + 污染检查 + blend TSV + 与 pretrain 协调。D1 在 S2 完成(ETA≈2027-01-02)后启动。WAITING=0 自行安排优先级。

> 📦 旧心跳 R1893~R2130 已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-07 22:2x」与 `daily-memories-data/2026-12-{03,04,05,06}.md`。

```
PHASE:        S3 数据分词进行中（2026-12-09 用户令放行 · 4源并行 · .12+.29分摊 · thinking-v0用/tmp wrapper避NFS stale handle）
已完成:       S3 调研报告(HTML+JSON+TSV) · UFW-L3去重验证0.0% · UFW-L3 symlink到/nas_inference · D1+D2全部完成 · FineWeb-Edu 64/590 DONE(50.426B tok, 72 .bin writing) · IFM Code no-thinking 16/309 DONE(23.877B tok, 20 .bin writing) · IFM Math 32/1184 DONE(47.228B tok, 40 .bin writing) · thinking-v0 12/352 DONE on NFS(17.853B tok) + 4 .bin in /tmp ~80% + UFW-L3(264B已就绪). 总~403.4B/1.5T(26.9%)
当前动作:     R3013 Dec9 16:00：4源分词并行运行中，全部进程存活(.12: FineWeb-Edu 8w PID623752 + IFM Code no-thinking 4w PID948297; .29: IFM Math 8w PID1652179 + thinking-v0 4w PID1762297 /tmp wrapper s00012-s00015 writing ~80%). FineWeb-Edu 72/590(50.426B finalized, 8 .bin writing, ETA~33h) + IFM Code no-thinking 20/309(23.877B finalized, 4 .bin writing, ETA~60h) + IFM Math 40/1184(47.228B finalized, 8 .bin writing, ETA~128h) + thinking-v0 16/352(17.853B NFS, 4 .bin in /tmp ~80%, ETA~72h). 全部 nice 19 ionice 3. S2 健康(iter~430,877, loss 1.45-1.61, LR=1e-3, grad-norm 0.08-0.26, 0NaN, 16GPU全活). /nas_inference 28T free(39%), /nas_train 24T free(89%), /nas_user 23T free(81%), .29 /tmp 29G free(70%).
下一步:       ①监控各源完成率与token数 ②thinking-v0 /tmp wrapper：s00012-s00015接近完成(~80%)，finalize后rsync自动搬NFS释放/tmp ③各源完成后pre-blend ④监控S2 step time（~8.0s,持续>8.2则降并发）
阻塞:         无（异步分词任务运行中）
ERROR_COUNT:  0
```