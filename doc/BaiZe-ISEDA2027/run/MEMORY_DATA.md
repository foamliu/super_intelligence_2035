# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> 🔴 **用户令 2026-12-09 · 放行 S3 数据下载 → /nas_inference**（本轮最高优先）：
> **🔴 S3 分词已暂停（R3340, Dec9 17:55）· avg10=8.0s ≥8.0s 阈值 → 按用户令暂停 → 等待 S2 训练完成后恢复**：
> - **Dec14 09:50~11:31 复验**（R3423~R3472，7 轮）：S2 训练持续健康（iter 482k→483k/700k·step~7.9-8.0s·0NaN·0OOM·16GPU全活·482k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·pretrain_launcher PID 2183981-85 on .12 alive·torchrun on .29 alive）. S3 4源完整性通过(185 idx/bin/json✅ + ufw_l3 154idx✅). S3 parquet源2435全在盘. S3_RESUME_PLAN.md✅. 0 S3分词进程(pgrep .12+.29确认). ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). ETA~2027-01-03(剩余~216600步×8.0s≈20.1天). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **Dec14 14:00 复验**（本轮 R3505）：状态无变化。pretrain MEMORY 心跳 iter=484000/700k@12:52·step~8s·loss avg20=1.4921·grad-norm avg5=0.0876·0NaN·0OOM·16GPU全活(.12 torchrun PID2003902 + 4×pretrain_launcher PID2011677-680 + .29 workers·484k ckpt✅·next ckpt=486k·next eval=490k·ETA~2027-01-03(剩余~216000步×8s≈20.0天). 0 S3分词进程(pgrep确认·仅pretrain训练进程). S3 4源完整性通过(fineweb_edu 93/93/93 + ifm_code_no_thinking 24/24/24 + ifm_code_thinking_v0 20/20/20 + ifm_math_dialogue 48/48/48 = 185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源2435全在盘. S3_RESUME_PLAN.md✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **Dec14 13:10 复验**（本轮 R3510）：状态无变化。
> - **Dec14 15:0x 复验**（本轮 R3620）：状态无变化。pretrain MEMORY 心跳 iter≈484k/700k@12:52·step~8.0s·0NaN·0OOM·16GPU全活(.12 torchrun PID2003902 + 4×pretrain_launcher PID2011677-680·484k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·next eval=490k·ETA~2027-01-03(剩余~216k步×8s≈20.0天)). 0 S3分词进程(pgrep .12+.29确认·仅pretrain训练进程). S3 4源完整性通过(185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源2435全在盘. S3_RESUME_PLAN.md✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **Dec14 16:4x 复验**（本轮 R3700）：状态无变化。pretrain MEMORY 心跳 iter=484126/700k@13:08·step~7.94s·loss_avg20=1.4962·grad_norm_avg20=0.0973·lr=1e-3·0NaN·0OOM·16GPU全活(.12 torchrun PID2003902 + pretrain_launcher PID2011677-680·484k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·next eval=490k·ETA~2027-01-03(剩余~215874步×7.94s≈19.8天)). 0 S3分词进程(pgrep .12+.29确认·仅pretrain训练进程PID3355911/14/18/20). S3 4源完整性通过(fineweb_edu 93/93/93 + ifm_code_no_thinking 24/24/24 + ifm_code_thinking_v0 20/20/20 + ifm_math_dialogue 48/48/48 = 185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源7223全在盘(/nas_inference/datasets/). S3_RESUME_PLAN.md✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **Dec14 17:0x 复验**（本轮 R3780）：状态无变化。pretrain MEMORY 心跳 iter=484126/700k@13:08·step~7.94s·loss_avg20=1.4962·grad_norm_avg20=0.0973·lr=1e-3·0NaN·0OOM·16GPU全活(.12 pretrain_launcher PID3355903/07/08/09 alive·484k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·next eval=490k·ETA~2027-01-03(剩余~215874步×7.94s≈19.8天)). 0 S3分词进程(pgrep .12+.29确认·仅pretrain训练进程). S3 4源完整性通过(fineweb_edu 93/93/93 + ifm_code_no_thinking 24/24/24 + ifm_code_thinking_v0 20/20/20 + ifm_math_dialogue 48/48/48 = 185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源7223全在盘✅. S3_RESUME_PLAN.md✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **Dec14 21:2x 复验**：状态无变化。pretrain MEMORY 心跳 iter=484165/700k@13:20·step~8s·loss=1.5049·grad-norm=0.1011·0NaN·0OOM·16GPU全活·484k ckpt✅·ETA~2027-01-03. 0 S3分词进程. S3 4源完整性通过(185 bin/idx/json✅+UFW-L3 154idx✅). S3 parquet源7223全在盘✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%)/nas_user 22T(81%)/nas_train 23T(90%). **继续暂停，WAITING:1**。
> - **Dec14 13:26 复验**（本轮）：状态无变化。pretrain MEMORY 心跳 iter=484225/700k@13:25·step~8s·loss avg20=1.5023·grad-norm avg20=0.0970·0NaN·0OOM·16GPU全活(.12 torchrun PID2003902+pretrain_launcher PID2011677-684+.29 workers·484k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·next ckpt=486k·next eval=490k·ETA~2027-01-03(剩余~215775步×8s≈20.0天)). 0 S3分词进程(pgrep .12确认·仅pretrain训练进程+sglang detokenizer). S3 4源完整性通过(fineweb_edu 93/93/93 + ifm_code_no_thinking 24/24/24 + ifm_code_thinking_v0 20/20/20 + ifm_math_dialogue 48/48/48 = 185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源7223全在盘✅. S3_RESUME_PLAN.md✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%)/nas_user 22T(81%)/nas_train 23T(90%). **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **暂停原因**：两轮限流（8w→4w, 4w→2w）后 avg10 仍 ≥8.0s（8.001s→8.029s）。用户令明确：「如限流后 step 仍 ≥8.0s：暂停 S3 分词（kill 进程，保留已有产物），等 S2 训练完成后再恢复」。S3 不急（ETA ~2027-01-02 + S3 需求在 1 月中旬后）。**当前无 S3 负载时 step 在 7.7-8.3s 间波动，用户令明确"等 S2 训练完成后再恢复"**。
> - **已 kill 全部 4 源分词进程**（.12 + .29），已分词产物保留不动。0 实际分词进程。
> - **FineWeb-Edu**: 93/590 json DONE (72.89B tok) + 93 .bin + 93 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/fineweb_edu/`
> - **IFM Code code-no-thinking**: 24/309 json DONE (35.81B tok) + 24 .bin + 24 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_code_no_thinking/`
> - **IFM Code code-thinking-v0**: 20/352 json DONE (29.75B tok) + 20 .bin + 20 .idx. 输出 → `/nas_inference/app.e0031982/s3_tokenized/ifm_code_thinking_v0/`
> - **IFM Math math-dialogue**: 48/1184 json DONE (70.81B tok) + 48 .bin + 48 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_math_dialogue/`
> - **UFW-L3** (已分词, symlinked): 154 shards × 1.7B tok = 264B tok, symlink → `/nas_env/app.e0031982/baize-data/full_ufw_l3/` (154 idx confirmed)
> - **S3 token 合计**：209.27B (4源) + 264B (UFW-L3) = ~473.3B / 1.5T 目标 (31.5%)（4:4:2 = web 600B / code 600B / math 300B）
> - **✅ resume 前清理已完成**：24 个 partial .bin 已全部删除。4 源目录 bin==idx==json 全 CLEAN。S3_RESUME_PLAN.md 完整就绪。S3 parquet 源全部验证在盘（2435 parquets）。
> - **下一步**：等 S2 训练完成(~2027-01-03)后恢复 S3 分词，从低并发(2w total)开始，逐步加并发并监控 step time。
> 📦 旧心跳 R23000~R58000 已归档 daily-memories-data/2026-12-10.md。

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
PHASE:        S3 分词已暂停（按用户令，等 S2 训练完成后恢复）
已完成:       S3 调研报告 · D1+D2全部完成 · S3部分分词(4源~473.3B/1.5T=31.5%) · UFW-L3(264B) · partial清理 · S3_RESUME_PLAN.md · S3 parquet源7223全在盘 · S3 4源数据完整性验证通过
当前动作:     Dec14 13:26 复验：状态无变化。S2训练健康(pretrain MEMORY iter=484225/700k@13:25·step~8s·loss avg20=1.5023·0NaN·16GPU全活·484k ckpt✅·L1 480k Avg=60.75%·L2 480k Avg=22.67%·ETA~2027-01-03). 0 S3分词进程(pgrep确认). S3 4源完整性通过(185 bin/idx/json✅ + UFW-L3 154idx✅). S3 parquet源7223全在盘✅. ops inbox RUN_ID366=posttrain(无data新令). disk /nas_inference 28T(40%) /nas_user 22T(81%) /nas_train 23T(90%). 继续暂停，WAITING:1。
下一步:       等S2训练完成(~2027-01-03)后恢复S3分词，从低并发(2w/source)开始，逐步加并发并监控 step time。
阻塞:         用户令"等S2训练完成后再恢复S3分词"=真外部阻塞，ETA~2027-01-03。无其它阻塞。
ERROR_COUNT:  0
```
