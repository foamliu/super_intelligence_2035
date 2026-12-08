# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

WAITING: 1

> ## ✅ D1+D2 数据准备全部完成 · 健康复验通过（R2643, Dec8 18:52）
>
> **本轮复验**（R2643, Dec8 18:52）：S2 训练在跑（iter=420000/700k, torchrun PID 2003902 + pretrain_launcher PID 2011677-679 since Dec07, 8 GPU 79-100% util ~75GB/卡, latest ckpt iter_0420000）。**gen_blend --verify 双 PASS**：D2 81 shards / weight_sum=1.000000 / 3.07T tok；D1 212 shards / weight_sum=1.000000 / 4.31T tok。D2 6/6 `.done` 全部确认在盘（`/nas_user/.../d2_sources/{prolong,wholebooks,mixcontext,nextlong,longalign,synth_retrieval}/*.done`）。D1 8/8 `.done` 全 YES。D1+D2 blend TSV 在盘（`code/baize-llm/configs/blend_d{1,2}_template.tsv`）。无分词/regen/merge 进程。磁盘健康（/nas_user 113T/91T used 81%, /nas_train 207T/184T used 89%）。两条 2026-12-07 用户令均已交付完毕，状态无变化。
> **下一步**：无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02, 剩余~280k step×7.8s≈25.3天)后启动 Decay。CLAMP shim v2(0% 重叠) 待用户批准部署。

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
PHASE:        ✅ D1+D2 数据准备全部完成 · 6/6 D2 源 DONE · 8/8 D1 源 DONE · D1+D2 gen_blend --verify PASS · DECAY_D1D2_PLAN.md 已回填 · 等 S2 完成(ETA~2027-01-02)后启动 Decay
已完成:       D2 6/6 源分词 · prolong 8/8 chunks merged(30.83B tok) · c5/c6 .idx 从 .bin 重建 · D2 blend TSV(14源/prop=1.000) · D2 gen_blend --verify PASS · D1 8/8 DONE · D1 gen_blend --verify PASS(22源/212 shard) · DECAY_D1D2_PLAN.md D2 token 数已回填(63.57B) · OpenCodeReasoning .done 修复(0B→正确token数)
当前动作:     R2643 Dec8 18:52：唤醒复验 — gen_blend --verify 双 PASS(D2 81shard/1.000000/3.07T + D1 212shard/1.000000/4.31T)。S2 训练在跑(iter=420000/700k, torchrun+pretrain_launcher PID 2003902/2011677-679 since Dec07, 8 GPU 79-100% util ~75GB/卡, latest ckpt iter_0420000)。D2 6/6 源 `.done` 全部确认在盘(baize-data/tokenized/d2_sources/ 6 目录各 *.done)。D1 8 源 .done 全 YES。D1+D2 blend TSV 在盘。无分词/regen/merge 进程。磁盘健康(nas_user 113T/91T used 81%, nas_train 207T/184T used 89%)。两条 2026-12-07 用户令已交付完毕，状态无变化。
下一步:       无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02, 剩余~280k step×7.8s≈25.3天)后启动 Decay 训练。CLAMP shim v2(0% 重叠) 待用户批准部署；S1/S2 重叠已定稿 4.1850%。
阻塞:         真外部阻塞：等 S2 训练完成(ETA~2027-01-02)
ERROR_COUNT:  0