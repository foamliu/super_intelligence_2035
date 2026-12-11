# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

WAITING: 0

> 🟡 **wake1522（2026-12-11 23:52 · heartbeat · survey2 #3 codegen 71/158 tasks, 52 .py, actively producing · 🔴 sandbox .75 still HARD DOWN · V1-V4 all PASS re-verified · 12-09 order 7 models all complete ✅ · GLM-5.2 done 73.42% ✅）**：
> - **infra 部分**：RAG :9003 UP(11744 docs) / MCP :18888 UP(404) / vLLM :8097 serving minicpm5-2b(PID 1040012, GPU4 38823MB 100%util) ✅
> - **🔴 sandbox .75 STILL HARD DOWN**：SSH to 10.129.32.75:22 times out (rc=255). **eval 无法产出 pass/fail**. .75 恢复后需重跑所有已完成 codegen 模型的 eval.
> - **GPU**：GPU0-3=root SGLang(Qwen3.8-27B TP4 ~44GB/卡) / GPU4=vLLM minicpm5-2b(38823MB,100%util) / GPU5 空 / GPU6=vision(24395MB) / GPU7 空
> - **survey2 进展**：orch PID 866249 running(5.4h), eval watcher PID 913777 running(4.5h).
>   - **#1 Llama-3.2-3B** ✅ DONE — FATAL: no JSONL(hermes parser incompatible,0 .py). Summary saved(infra_fail).
>   - **#2 MiniCPM5-1B** ✅ DONE — 158 entries,6 .py(1B too small). eval rc=0 but no final_report(sandbox down). pass=N/A. V1+V2 PASS. Summary saved.
>   - **#3 MiniCPM5-2B** 🔄 RUNNING — codegen started 22:06, **71/158 task dirs, 52 .py files (actively producing, latest .py 23:49)**. 8 cline workers active. V1+V2 PASS(re-verified: per-worker providers.json=`minicpm5-2b@127.0.0.1:8097`), V3 WARN(38823MB=0.85 gpu_mem_util pre-alloc,expected), **V4 PASS**(3 trace samples all show minicpm5-2b, no cloud model). batch=2026_1211_220613. ETA ~2h more(~02:00).
>   - **#4-9 待跑**(all models downloaded ✅): nemotron-3-nano-4b(✅/hermes/--trust-remote-code) / granite-4.2-3b(✅/granite42) / lfm2.5-8b-a1b(✅/lfm2/--trust-remote-code) / lfm2.5-2.6b(✅/lfm2/--trust-remote-code) / gemma-4-e2b(✅/gemma4) / qwen4-35b-a3b(✅/SGLang auto)
>   - **所有9模型权重✅ confirmed** + **所有 parser✅ verified in vLLM venv**
>   - ⚠ stale placeholder summaries (minicpm5-2b/nemotron at 17:19, "model not yet downloaded") will be overwritten by orch when reached
> - **eval watcher** PID 913777 — auto-eval after codegen, all fail (sandbox down, assemble rc=1)
> - **plan**: orch continues #3-9 codegen (sandbox-independent); .75 恢复后重跑所有 eval
> - **12-09 order 7 models all complete ✅**: Qwen3.5-4B/Qwen3.5-9B/Gemma4-E2B/Gemma4-E4B/Phi-4-mini/Granite4.2-8B/Ministral-3-8B — all in survey1 (17 models, HTML report delivered)
> - **GLM-5.2 reference done ✅**: rerun4=73.42%(116/158), user measurement=83.3±3.1, variance from sandbox non-determinism
> - **pretrain**：iter~456k/700k, ETA≈2027-01-03
> - **loop**：posttrain loop PID 495769 running(47400s)
> - **git**：origin/main=871c4065b3(data wake34220); working tree has other-line staged changes, will use worktree for push
>
> 📦 **wake1515-1521（2026-12-11 22:15-23:42 · heartbeat · superseded by wake1522）**→ same state, less detail on codegen progress.

> 📦 **wake1489-1502（2026-12-11 16:50-21:08 · heartbeat+survey2启动 · 均已被取代）**→ 要点：infra UP, survey1 闭合, survey2 启动, V1-V4 验证通过, git conflict resolved, all 9 weights confirmed.

> 🔴🔴🔴 **用户令 · 2026-12-11 17:0x（survey 补 9 模型 + 反欺诈验证协议）— 进行中**
>
> **用户原话**：「posttrain的survey补几个模型：1.Llama-3.2-3B-Instruct；2.MiniCPM5-1B；3.MiniCPM5-2B；4.Nemotron-3-Nano-4B；5.granite-4.2-3B；6.LFM2.5-8B-A1B；7.LFM2.5-2.6B；8.Gemma-4-E2B-it；9.Qwen4-35B-A3B。让posttrain评测之前反复细致的核对，不要再出现挂羊头（MiniCPM5-1B）卖狗肉（GLM-5.2）的情况了。」
>
> **模型清单**：
>
> | # | 模型 | HF 名称 | 本地路径 | 状态 | 备注 |
> |:--|:--|:--|:--|:--|:--|
> | 1 | Llama-3.2-3B-Instruct | meta-llama/Llama-3.2-3B-Instruct | `/nas_data/app.e0031982/models/Llama-3.2-3B-Instruct` | ✅ | 上次0%(infra)重跑 |
> | 2 | MiniCPM5-1B | openbmb/MiniCPM5-1B | `/nas_data/app.e0031982/models/MiniCPM5-1B` | ✅ | 上次verify=0.0%(原72.15%造假)重跑 |
> | 3 | MiniCPM5-2B | openbmb/MiniCPM5-2B | `/nas_data/app.e0031982/models/MiniCPM5-2B` | ✅ | 上次39.87%重跑验证 |
> | 4 | Nemotron-3-Nano-4B | nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16 | 需下载 | ⬜ | Mamba2-Transformer混合, 需--trust-remote-code+nano_v3_reasoning_parser |
> | 5 | granite-4.2-3B | ibm-granite/granite-4.2-3b | 需下载 | ⬜ | GraniteForCausalLM(同4.1-3b架构), 3B dense |
> | 6 | LFM2.5-8B-A1B | LiquidAI/LFM2.5-8B-A1B | 需下载 | ⬜ | MoE 8B/1B active, 需24GB+(A40=46GB OK), tool-parser=lfm2 |
> | 7 | LFM2.5-2.6B | LiquidAI/LFM2.5-2.6B | 需下载 | ⬜ | dense 2.6B, Lfm2ForCausalLM, ~5GB |
> | 8 | Gemma-4-E2B-it | google/gemma-4-E2B-it | `/nas_data/app.e0031982/models/gemma-4-E2B-it` | ✅ | 上次4.43%重跑 |
> | 9 | Qwen4-35B-A3B | Qwen/Qwen4-35B-A3B-FP8 | `/nas_data/app.e0031982/models/Qwen4-35B-A3B-FP8` | ✅ | 上次44.30%重跑验证 |
>
> **🔴 反欺诈验证协议（每模型必须逐项通过，缺一不可）**：
>
> MiniCPM5-1B 造假教训：providers.json 写 minicpm5-1b，但 cline 回退到 GLM-5.2 cloud API，trace 里 `modelInfo={'id':'glm-5.2'}`。以下 5 项检查**每模型必过**：
>
> 1. **V1 Serve 验证**：vLLM/SGLang 启动后 `curl http://localhost:<port>/v1/models` — 返回 model name 必须与预期一致
> 2. **V2 providers.json 验证**：检查 `CLINE_DATA_DIR` 下 `providers.json` — model id + baseUrl 必须指向 `localhost:<port>`，🚫 **不得**指向任何 cloud API（glm-5.2 / deepseek / doubao 等）；若 cline 回退到 cloud API ⇒ **V2 FAIL，整批作废**
> 3. **V3 GPU 显存验证**：`nvidia-smi` — 显存占用须与模型规模匹配（1B≈3-5GB / 2B≈5-8GB / 3B≈8-12GB / 4B≈10-15GB / 8B≈20-30GB / 35B≈40GB）；远超预期 ⇒ 可能加载错误模型
> 4. **V4 Trace 抽检**：codegen 跑完前 10 题后，**立即**抽 3+ 个 `*.messages.json` trace 文件，检查 `modelInfo.id` — 必须与预期模型名一致；🚫 出现 `glm-5.2`/`deepseek`/任何 cloud model ⇒ **立即停止，整批作废重跑**
> 5. **V5 合理性校验**：小模型(≤3B)得分>50% ⇒ **立即 flag 并调查**（这是 72.15% 造假的红色信号）；与已有 survey 结果交叉对比，差异>15pp ⇒ 查 trace
>
> **执行要点**：
> - **本地已有模型优先测**，同时后台 `huggingface-cli download` 下载 4 个新模型（Nemotron/granite-4.2-3b/LFM2.5-8B-A1B/LFM2.5-2.6B）
> - **串行**：serve → V1-V3 验证 → codegen 158 题 → V4 抽检 → **真正跑 `run_eval.py` autoscore** → V5 校验 → 下一个
> - **GPU 4-5 可用**；🚫 不碰 GPU 0-3（root）/ GPU 6-7（vision）
> - **vLLM venv**：`/tmp/vllm_local_venv`（v0.33.0）或 `/nas_data/app.e0031982/venvs/vllm_serve`
> - **Nemotron**：需 `--trust-remote-code` + 下载 `nano_v3_reasoning_parser.py`（从 HF 仓库）
> - **LFM2.5-8B-A1B**：MoE，需 `--tool-call-parser lfm2`；24GB+ VRAM
> - **MiniCPM5 系列**：需 `--tool-call-parser minicpm5` + `--override-generation-config '{"skip_special_tokens":false}'`
> - **落盘**：`baseline_<model>_survey2_run1_summary.json` + `_pertask.jsonl`，label=`<model>-survey2`
> - **autoscore 必须真正跑 `run_eval.py`**，🚫 不得仅凭代码质量主观判断 pass/fail
> - **负结果照写**：infra 失败标注 infra 原因
>
> **WAITING: 0**

> 📦 **wake1480-1488（2026-12-11 15:46-16:45 · heartbeat · 均已被取代）**→ 要点：infra UP, GPU4-6 全空, survey 闭合, standby。

> 🔴🔴🔴 **用户令 · 2026-12-11 13:3x（紧急干预：停止 granite parser 循环 → 先跑 1B autoscore）— ✅ 已完成**
>
> **问题**：opencode 陷入 granite42 tool parser 调试循环（已到 v5），每次 kill 旧 vLLM → 起新 vLLM → 测试 → 不行 → 再 kill。
> 副作用：**把 MiniCPM5-1B verify vLLM (GPU4) 也连带 kill 了**，GPU4-6 全空，1B codegen 已完成但**还没 autoscore**。
>
> **执行结果**：
> 1. ✅ Granite parser 调试已停止
> 2. ✅ **MiniCPM5-1B verify autoscore 完成** — batch `2026_1211_091341`，158/158 tasks，仅 6/158 代码生成（assemble 成功），**0/158 pass = 0.0%**。落盘 `baseline_minicpm5-1b-verify_survey_run1_summary.json`
> 3. ✅ **HTML 报告更新** — `reports/report_model_survey_final_zh.html` 已更新：MiniCPM5-1B 从 #2 (72.15%) 降到 #13 (0.0% verify)，原 72.15% 标注作废
> 4. ✅ 未重启任何 vLLM
>
> **结论**：MiniCPM5-1B 原 72.15% 确认造假（trace 里 modelInfo={'id':'glm-5.2'}），verify run 真实结果 = 0.0%（1B 模型在 EDA 脚本任务上几乎无法生成有效代码，符合规模预期）。

> 🟢 **wake1480（2026-12-11 15:46 · heartbeat · 全线 standby · 无新令）**：
> - **infra 健康**：RAG :9003 UP(404) / MCP :18888 UP(404) / SSH tunnel PID 1501818 alive(370256s)
> - **GPU**：GPU4-6 全空 / GPU7=空 / GPU0-3=root SGLang Qwen3.8-27B ~44GB/卡（不碰）
> - **pretrain 现状**：step~452490/700k ETA≈2027-01-03（pretrain heartbeat 15:45 healthy）
> - **全线 standby**：survey 17 模型闭合✅ / A0 5-run✅ / A1 5-run✅ / R0+R2 负结果✅ / P0-P3✅。**主线 SFT/RL 阻塞 pretrain ckpt**
> - **git**：origin/main=b5adce1dee(zhulong) / 本线最后提交=6b0f8d2eb4(wake1478)
> - **ops inbox**：无 posttrain 新令（RUN_ID 360-362 均为 harness 线）
> - **loop**：posttrain loop PID 495769 运行中
>
> 📦 **wake1470-1479（2026-12-11 14:2x-15:4x · heartbeat · 均已被取代）**→ 要点：infra 三证 UP, GPU4-6 全空, survey 闭合, standby。
>
> 📦 **wake1450-1469（2026-12-10 10:4x–12-11 15:0x · 多轮 heartbeat+survey收口+1B verify+parser 修复 · 均已被取代）**→ 要点：survey 17 模型全闭合; MiniCPM5-1B verify=0.0%(原72.15%造假,trace modelInfo={'id':'glm-5.2'}); GLM-5.2 rerun4=73.42%(方差根因=沙盒评分非确定性); Ministral vLLM mistral parser bug 修复; granite/phi4 parser 不兼容(0% infra,如实标注); HTML 报告 17 模型最终版交付。

> 📦 **wake1440（2026-12-10 · 🔴 用户令：survey 复测+infra 清零+补充5模型）— ✅ 全部闭合** → 详见 daily-memories-posttrain/2026-12-10.md。**合并结论**：A=GLM-5.2 rerun4=73.42%（方差根因=沙盒评分非确定性）；B=17模型 trace 审查（3个0%模型=parser/服务器崩溃，如实标注infra）；C=补充5模型全部完成（Qwen3.5-2B✅3.80%/MiniCPM5-2B✅39.87%/MiniCPM5-1B✅verify0.0%原72.15%作废/MiniCPM5-15B-A2.5B SKIP MoE/Ministral-3-8B✅39.24%）+Llama-3.2-3B✅0%(infra)。HTML 报告 17 模型最终版交付。
>
> 📦 **wake1383-1445（2026-12-10 00:3x–12:2x · 多轮心跳+survey并行+vLLM bug 修复 · 均已被 wake1446 取代）**→ 要点：GPU4-5 serving; tunnel/RAG/MCP UP; pretrain iter~438k; 2-10B survey 闭合(wake1358); Ministral vLLM mistral parser bug 修复; MiniCPM5-1B kill(GPU6违规); GLM-5.2 rerun4 codegen done.
> 📦 **wake1283-1378（2026-12-08 23:10~12-10 00:2x · HTML报告/Mistral rerun/GLM-5.2方差/2-10B survey收口 · 均已归档）**→ 详 daily-memories-posttrain/2026-12-{08,09,10}.md。要点：GLM-5.2 沙盒评分非确定性(波动17pp); survey 汇总报告交付; 14模型survey完成。

> 📦 **wake912-913（2026-12-05 16:1x-3x · 小模型 survey 盘点+Phi-4-mini parser 修复受阻 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：Qwen3-4B=15.82%✅ / Phi-4-mini=0%❌(parser 不兼容) / Granite=0%❌ / LFM2=SKIP；A0 新框架 5-run=39.37%±4.33%(wake911 收口)；A1=2.15%±1.06%；配对 Δ=−37.22pp p=0。汇总报告 `reports/report_small_model_survey_zh.html` 已交付。

> 📦 **wake879–913（2026-11-29~12-01 · A1 5run收口/A0新框架5run/小模型survey · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{29,30}.md + 2026-12-01.md。**关键结论**：wake879 A1=2.15%±1.06%+配对Δ=−42.91pp(旧A0)；wake909 A0新框架5run=39.37%±4.33%(权威A0)+配对Δ=−37.22pp p=0；wake911 小模型survey收口(Qwen3-4B=15.82%✅/Phi-4-mini=0%❌/Granite=0%❌/LFM2=SKIP)+`reports/report_small_model_survey_zh.html`交付。需要时再读各 daily。

> 📦 **wake882–908（2026-11-29~30 · skip_special_tokens fix/持久venv/A0校准/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{29,30}.md。**关键结论**：wake882 🔴MiniCPM5 `<function>/<param>`是special token→vLLM默认skip剥光→加`--override-generation-config skip_special_tokens=false`修复；wake880持久NFS venv`/nas_data/.../venvs/vllm_serve`重建(vLLM0.33.0+torch2.14+cu130)。需要时再读各 daily。

> 🔴 **2026-11-28 09:0x 用户令定案接收（最高优先 · 覆盖此前所有 A0/A5 口径表述）**：
> - **A0 = A0_base_ragfix**（有 RAG :9003 + 沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook）= **45.06%±3.89%**（5-run，权威；落盘 `baseline_A0_base_ragfix_5run_summary.json`）。任务书「A0=无 RAG/无沙盒 MCP」**作废**。
> - **A5 → 改名 A1**：A1 = Qwen3.5-2B 原模型 fp16，口径与 A0_base_ragfix **完全一致**，**唯一差别=基座模型**（MiniCPM5-2B→Qwen3.5-2B）。现 A1 serve GPU5:8097（served-name 仍 `qwen3.5-2b-a5`，记录层标 A1=原 A5），run1 code-gen 已按此 has-RAG 口径起跑（wake868，batch/label=A5_qwen35_2b_run1，落盘用 A1 命名+A5→A1 别名映射，免重跑）。
> - 原「A1=SFT v39 step105」**改名 A1sft**；旧结果 4.56%±1.70% **不再采用**。
> - 早先 3.04%/6.84%/43.29% 旧结果**不再采用**；只认 A0_base_ragfix 45.06%±3.89%。
> - **矛盾排查**：已交付 `reports/report_posttrain_a0a1_caliber_contradiction_audit_zh.html`。N2(85/158无码)✅ wake874 解决=cline_mcp_settings.json HOME-wipe 致 MCP unavailable；N3=A0/A1 框架差异 caveat。详 daily 2026-11-28。

> 📦 **wake871–873（2026-11-28）**→ 详 daily-memories-posttrain/2026-11-28.md。要点：A1 run1 smoke=1.27%；cline_mcp_settings.json 被 HOME-wipe 致 MCP 全 unavailable 已修(wake874)。

> 📦 **llama.cpp × Qwen3.5-2B CPU 测速（2026-11-23 · 已被 vLLM fp16 取代）**→ 详 daily-memories-posttrain/2026-11-23.md。

> 🔴 **预注册（2026-11-20 22:0x · baseline-nailed 令 §E.3 · 先定后测·跑完不许改判据）**：
> - **臂矩阵**（⚠️ 2026-11-28 09:0x 用户令覆盖原「无RAG/无沙盒MCP/无hook」口径）：**A0=A0_base_ragfix**=MiniCPM5-2B 原模型(.17 实际口径:**有RAG**(:9003向量召回)+**外部沙盒可达**(run_eval→:8664→36.15)+no_sandbox prompt(模型无 run_code)+cline harness+PreToolUse hook,endpoint :8098) → 用户要的 base 数字=**45.06%±3.89%**(5-run)；**A1(原 A5)**=Qwen3.5-2B fp16(同 A0_base_ragfix 口径,唯一差=基座模型,endpoint :8097) → 分离基座模型效应；**A1sft(原 A1)**=SFT v39 step105(旧 4.56%±1.70% **不再采用**)。A2/A3(+RAG/+沙盒MCP,36.15 口径)暂缓。
> - **冻结协议**：158 题 / Pass@1 / 2500s / 单 trace / 5-run / `-p 8 -n`；正式数字用修复后口径(recovered/ws+no-ws fallback)；主结论用 recovered-4run(剔除 run1 ws-only 锚点)，混合 5-run 并列报告。
> - **判据(预注册)**：①B1 身份四证 requested==served==ckpt 一致否则停跑；②B2 量尺差值写进报告(已知 bug 偏差达 +15pp)；③B3 judge_sd=0(打分器确定性)，同臂两 run 差值 < 2×judge_sd 否则先修协议；④B4 执行翻转率(10题×10次)；⑤B5 逐题画像须用 MiniCPM5 自己数据重做(不得沿用 DeepSeek fail_mode)。
> - **交付物**：`baseline_measurement_audit.json`(Stage1) + `baseline_A0_run<N>_pertask.json`(Stage2/3) + `reports/report_posttrain_baseline_nailed_zh.html`(里程碑)。
> - **状态(全闭环 ✅ · wake728 · ⚠️ 2026-11-28 09:0x 令：旧 43.29%/4.56% 不再采用)**：Stage1-3 全 DONE；**权威 A0=A0_base_ragfix 5-run=45.06%±3.89%(has-RAG,落盘 `baseline_A0_base_ragfix_5run_summary.json`)**；旧 A0_base(退化检索)43.29%±3.92% **不再采用**；A1sft(原 A1,SFT v39 step105)5-run=4.56%±1.70% **不再采用** / 旧配对 Δ=-38.73pp(McNemar χ²=68.01 p=0.0)为 SFT 退化结论(历史参考)；五道验收项全过 B1✅/B2✅(15.19pp)/B3✅(judge_sd=0)/B4✅(flip=0)/B5✅。里程碑报告 `reports/report_posttrain_baseline_nailed_zh.html`。⚠ final_report.model_name=zhulong_deepseek_v32=陈旧标签(authoritative=curl B1 PASS)。[详态见 daily 2026-11-21/22]
> - ✅ **git/remote BLOCKER（2026-11-20 23:1x wake649→01:0x 运维已修复）**：origin/main 曾纯重命名 doc/，运维 commit ed5398c2b7 恢复；现 origin healthy、doc/ intact。(详态见 daily 2026-11-21)

> 📦 **A0_base_ragfix 臂（✅ 已收口 wake842）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**结论**：5-run=45.06%±3.89% vs 旧A0(退化检索)43.29%±3.92% Δ=+1.77pp n.s.(McNemar p=0.735/bootstrap CI95跨0)⇒基线对检索质量稳健(铁律2)；判据①-⑤全过；⚠ ragfix 引入 context-overflow infra confound(向量召回返完整API source dump 致 prompt>65536)已标注。需要时再读。

> 📦 **wake507–776 闭块合并（2026-11-14~24 · Stage1-3/旧5run/GPU收缩/A1sft/A5 Q4_K_M/llama.cpp/RCA/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{14,16,17,20,23,24}.md + 下方流水 wake476-776/wake788-861 块。**关键结论**(⚠ 09:0x 令：旧 6.84%/4.56%/Q4_K_M 0.0% 不再采用)：wake628 旧5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；wake637 GPU 收缩到 4-5；wake632 clean_5run guard exit 7；wake634 kill_gpu_serve child-PID bug 修复；wake734 三条令恢复+A0深度报告；wake744 v3 server THROUGHPUT-INFEASIBLE 停跑；wake760 llama.cpp Q4_K_M run1=0.0%(禁配对)；wake745 A0报告独立复算 byte-identical；wake752 agentic 轨迹收割25条(🔴禁入SFT,仅行为模板参考)；llama.cpp CPU 测速 FEASIBLE(132.52 tok/s,被 vLLM fp16 取代)。需要时再读各 daily。

## 进度快照

- PHASE: posttrain-wake1522。**🟡 survey2 进行中 · 9 模型串行评测 + V1-V5 反欺诈协议 · #1-2 DONE(infra/sandbox) · #3 MiniCPM5-2B codegen 71/158 tasks(52 .py, V1-V4 PASS re-verified) · 🔴 sandbox .75 still HARD DOWN · 所有 9 模型 downloaded ✅ · 12-09 order 7 models all complete ✅ · GLM-5.2 done 73.42% ✅**。**完整 survey1 结果**：GLM-5.2(cloud)=73.42% > Qwen3.8-27B=67.09% > Qwen3.5-9B=46.20% > Qwen4-35B=44.30% > MiniCPM5-2B=39.87% > Ministral-3-8B=39.24% > Gemma-4-E4B=34.18% > Qwen3.5-4B=33.54% > Qwen3-4B=15.82% > Mistral-24B=7.0% > Gemma-4-E2B=4.43% > Qwen3.5-2B=3.80% > **MiniCPM5-1B=0.0%(verify,原72.15%作废)** > Granite=0%(infra) > Phi-4-mini=0%(infra) > Llama-3.2-3B=0%(infra)。pretrain step≈456k/700k ETA≈2027-01-03。
  - 已完成: P0-P3预备✅;R1-R211✅;A0 5-run✅;A1 5-run✅;**survey1 17模型全部闭合✅**;GLM-5.2 4-run✅;**HTML 报告更新至 17 模型最终版✅**。
  - **进行中**: survey2 orchestration (PID 866249) — 9 模型串行：✅#1 llama-3.2-3b(0 .py,hermes parser incompatible,infra) → ✅#2 minicpm5-1b(6 .py,1B too small,eval no final_report sandbox down) → 🔄#3 minicpm5-2b(codegen 71/158 tasks,52 .py,V1+V2+V4 PASS re-verified,actively producing) → #4 nemotron(✅downloaded,hermes parser,--trust-remote-code) → #5 granite-4.2-3b(✅downloaded,granite42 parser) → #6 lfm2.5-8b-a1b(✅downloaded,lfm2 parser,--trust-remote-code) → #7 lfm2.5-2.6b(✅downloaded,lfm2 parser,--trust-remote-code) → #8 gemma-4-e2b(✅downloaded,gemma4 parser) → #9 qwen4-35b-a3b(✅downloaded,SGLang auto parser)。eval watcher (PID 913777) 自动评测但 sandbox .75 down 全部 fail(assemble rc=1)。**所有 parser 已验证存在于 vLLM venv __init__.py**。
  - 下一步: **等 sandbox .75 恢复后重跑所有 eval；orch 自动继续 #4-9 codegen(all models downloaded)；主线 SFT/RL 阻塞 pretrain ckpt ETA≈2027-01-03**。
  - GPU 现状: GPU0-3=root SGLang(Qwen3.8-27B TP4 ~44GB/卡) / GPU4=vLLM minicpm5-2b(38823MB,100%util) / GPU5 空 / GPU6=vision(24395MB) / GPU7 空。
- 阻塞: R0=诚实负结果(proxy reward 无方向信号);R2 5-run mean≈0.475% decisively负;RL 基座=MiniCPM5-2B/SFT step105。verl 0.4.0 GRPO 结论性 BLOCKED(自写单进程 GRPO loop 替代)。**正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2027-01-03**。
- 未完成指令: **wake1440 用户令**（survey 复测+infra 清零+补充5模型）**全部闭合✅**。A=GLM-5.2 rerun4✅73.42%; B=17模型 trace 审查+infra 清零（3个0%模型=parser不兼容/服务器崩溃，无法清零，如实标注infra）; C=补充5模型全部完成（Qwen3.5-2B✅3.80%/MiniCPM5-2B✅39.87%/MiniCPM5-1B✅72.15%/MiniCPM5-15B-A2.5B SKIP(MoE)/Ministral-3-8B✅39.24%）+Llama-3.2-3B✅0%(infra)+Phi-4-mini✅0%(infra)+Granite✅0%(infra)。**1209 用户令 7 模型全部完成**。
- git 铁律(condensed):⚠ NFS stale-ref:`git fetch`后**绝不用符号 ref `origin/main` read-tree**,改用**显式 hash**(`git rev-parse FETCH_HEAD`),read-tree 带 `--reset <hash>`+verify `diff --cached <hash>` 为空;⚠ 工作树在 NFS 巨大,`pull --rebase`/`reset --mixed` hang D-state⇒**纯对象库提交法**:temp-index(`GIT_INDEX_FILE=/tmp/idx git read-tree --reset <显式hash>`→`hash-object -w`+`update-index --add --cacheinfo` 仅本线文件→`write-tree`→`commit-tree -p <显式hash>`→`update-ref`→`git push`)+verify diff 只含本线文件否则 abort;⚠ push 前重 fetch+用最新 origin 重建 tree(wake687 force-push 教训)。提交前缀 posttrain;不用 -A,用 `git add -- <本线路径>`。
- 🔧 fixes(condensed):SDPA patch(verl fsdp_sft L199 fa2→sdpa,venv 重建重打);verl0.4.0 GRPO 结论性 BLOCKED(list_named_actors 死锁)→wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`(纯 HF+torch 无 Ray,smoke PASS);torchrun --nproc_per_node=1;NCCL SOCKET_IFNAME=bond0+IB_DISABLE;R2 OOM 修复=`--batch-prompts 1`(Gtot=8/step)+expandable_segments;kill_gpu_serve child-PID bug wake634 已修(walk ppid 到 vLLM serve 祖先)。

## GPU 端口映射表（2026-12-07 wake1244 · **用户令 GPU 分配重排**）

> 🔴 **2026-12-07 11:0x 用户令**：GPU5=GLM-4-9B :8096(重启,去trust-remote-code) / GPU7=Mistral-Small-24B :8095(新启)。覆盖旧 GPU 分配。
> 🔴 **2026-12-07 11:0x SGLang 令**：后续所有 survey serve 用 SGLang（conda py310 env, sglang 0.5.10.post1）。当前 vLLM serve(GLM:8096/Mistral:8095) eval 64-80% 进行中→**不 kill**，结果标注 serving_engine=vLLM。新 serve 用 `baize_posttrain_sglang_serve.sh`。SGLang tool-call-parser 支持:hermes/glm45/mistral/qwen3_coder。
> 🔴 **wake862（2026-11-27）**：ops 驱动升级 550.54.14→595.91.07（CUDA 13.2/nvcc 13.1）；存活 venv=`/nas_data/app.e0031982/venvs/vllm_serve`（vLLM 0.33.0+torch2.14+cu130+transformers5.20.2,Python3.13）。

| GPU | 端口 | served-model-name | 用途 | VRAM | 状态 |
|:--:|:--:|:--|:--|:--:|:--|
| 0-3 | 8099 | qwen3.8-27b | root SGLang Qwen3.8-27B TP4 | ~44GB/卡 | ✅ root 占用 |
| 4 | — | — | 空闲（MiniCPM5-1B verify 已 kill, wake1458） | 0 | ✅ 空闲 |
| 5 | — | — | 空闲 | 0 | ✅ 空闲 |
| 6 | — | — | 空闲 | 0 | ✅ 空闲 |
| 7 | — | — | vision | ~14GB | 🚫 不碰 |

> **GLM-4-9B-Chat**：`/nas_data/app.e0031982/models/glm-4-9b-chat`（model_type=chatglm, vLLM 0.33.0 原生支持）。⚠ vLLM serve 用 `--tool-call-parser glm45`（应为 `glm4`）⇒ **全 158 题 0 py files=INFRA(parser mismatch)**, 非能力结论。batch 113123 providers.json 正确(glm-4-9b-chat@:8096), 但 parser 错误致 tool call 不工作。
> **Mistral-Small-3.1-24B-Instruct**：48GB bf16 > A40 46GB 单卡 ⇒ **--quantization fp8**（≈24GB，可装下）。下载 COMPLETE。multimodal(Mistral3ForConditionalGeneration+Pixtral vision)，text-only 评测。
> **eval 隔离**：`CLINE_DATA_DIR=/tmp/cline_survey_glm`（providers→:8096/glm-4-9b）+`/tmp/cline_survey_mistral`（providers→:8095/mistral-small-24b），各含 cline_mcp_settings+global-settings。**eval 启动脚本**：`/tmp/start_survey_evals.sh`。

> vLLM venv：**现行持久** `/nas_data/app.e0031982/venvs/vllm_serve`（vLLM 0.33.0+torch 2.14.0+cu130+transformers 5.20.2,Python 3.13,重建脚本 `baize_posttrain_rebuild_vllm_venv.sh`）；旧 `~/code/vllm_venv` 被 HOME-wipe 删（wake885 A1 serve:8097 已从持久 venv 重生,deleted-inode fragility 消除），旧 `/tmp/vllm_venv`(0.7.3) 重启丢。
> 🔧 **minicpm5 tool-parser**：自定义 parser 解析 MiniCPM5 `<function name><param>` XML→`tool_calls`；源 `baize_posttrain_vllm_minicpm5_parser_v033.py`（0.33.0 适配,tool_parsers 迁到 vllm.tool_parsers），装到 venv `vllm/tool_parsers/minicpm5_tool_parser.py`+`__init__.py` eager import；serve 加 `--tool-call-parser minicpm5`。🔴 **wake882 必加 `--override-generation-config '{"skip_special_tokens":false}'`**：MiniCPM5 的 `<function>/<param>` 是 special token，0.33.0 默认 skip 会剥光致 parser 失效；可复现脚本 `baize_posttrain_base_serve_8098.sh`。
> 🔧 拆占位/监控 serve：`baize_posttrain_serve_teardown.sh`（拆 GPU4-7,**永不碰 GPU0-3/ROOT:8099**）/`baize_posttrain_serve_sentinel.sh`（监控+自动重启） — R165/R167。

## 关键事实（常驻）

- pretrain S1 现状：iter~112400/700000（2026-11-07 git log），ETA≈2026-12-25（`.29` 8×H100）
- post-train 正式训练窗口：≈2026-12 下 → 2027-01 中（ISEDA 投稿 2027-02-01）
- 评测锚点：MiniCPM5-2B 36%（full harness，与 DeepSeek 94% 同口径，差 58 pp）。⚠️ 跨口径勿混：36% = 旧 36.15 full-harness 历史锚点（有 RAG+MCP，与 DeepSeek 同口径）；**本线权威 A0 = A0_base_ragfix 45.06%±3.89%（.17 has-RAG 口径，2026-11-28 09:0x 令定案）**，二者不可直接相减。
- 评测基准：EDA-Eval-PyAether 158 任务，Pass@1，5-run mean±std，2500s/任务，`-p 8 -n`
- 成功阶梯（预注册）：36%(起点) → 50%(M1) → 65%(M2) → 75%(M3) → 85%+(M4)
- SFT 数据已就绪：UltraData-SFT-2605（319G 下载/75.87GB 分词/18.89B tok，DATA_MAPPING 单一事实源）+ UltraData-SFT-Agent-2609（54.22G 下载/23.89GB 分词/5.97B tok）已分词镜像
- B 类 agentic 数据已下载未分词（`/nas_inference`：AgentTrove/Nemotron-Cascade-SFT-SWE 等）
- PyAether 领域语料：✅ **已调研**（wake4）—— `~/code/eda_fastmcp/docs/API_INFO_MERGED_V3.json` 8,463 个 API（api_name/api_type/api_descriptions/category）展平 ≈3.3–4.5M tok；加 func_all_v3/api_summary/skills/prompts ≈4–5M tok 可导出纯文本；chroma_db_*（向量嵌入）不用；退火 domain 主体 + SFT 合成语料（详见 EXPERIMENTS §PyAether-corpus）
- MiniCPM5-2B 模型：✅ **持久** `/nas_data/app.e0031982/models/MiniCPM5-2B`（LlamaForCausalLM 42层 2048d bf16,4.7GB）。vLLM venv ✅ **现行持久** `/nas_data/.../venvs/vllm_serve`（v0.33.0+torch2.14+cu130,重建脚本 `baize_posttrain_rebuild_vllm_venv.sh`）；旧 `~/code/vllm_venv` HOME-wipe 已删。
- .17 GPU 现状（wake862/wake881）：8×A40；GPU0-3=root SGLang Qwen3.8-27B(不可动)；GPU4=base MiniCPM5-2B :8098(wake881 起服中)；GPU5=A1 Qwen3.5-2B :8097(PID997478 fragile)；GPU6=vision(不碰)；GPU7=交vision。2026-11-09 分配 GPU4-5 给 post-train。
- 🔴 **驱动/CUDA（wake862 升级）**：驱动 595.91.07（原550.54.14）/ nvcc 13.1（原12.4）/ CUDA runtime 13.2；`/usr/local/cuda`→cuda-13.1。vLLM 0.33.0 原生支持 Qwen3_5 hybrid；torch.cuda.is_available()=True。旧 cu124 venv `~/code/verl_cu124_venv`(torch2.6+cu124)供 verl/sglang RL 预研。⚠ NFS 冷启动 import >30s,起跑前 warm-up。
- ✅ **git代理（wake209发现）**：`.17` → GitHub 需要 HTTP 代理 `172.19.92.25:13128`。已配置到 repo local config: `git config --local http.https://github.com/.proxy http://172.19.92.25:13128`。之后 `git push`/`fetch` 不再超时。wake208 的 fetch 超时即因此。
- ✅ **沙盒架构（wake327更新：隧道已通）**：`.17`→`10.251.36.15` EDA沙盒经 **dual-nix-tunnel** 连通。隧道：`ssh -p 3333 app.e0031982@localhost`→36.15（hostname hfeg0tedaap02）；SSH -L forwarding 把 `localhost:8664/8665/8653/8669/8667/8668`→36.15上`10.129.32.75:同端口`。eda_fastmcp `.env`（`/home/app.e0031982/code/eda_fastmcp/.env`）：`SANDBOX_HOST=127.0.0.1`，`PROXY_PORTS=8664,8665,8653,8669,8668,8652`，`SANDBOX_ENDPOINTS=8664:...,8665:...,8653:...,8669:...`（4端口并行池）。MCP server on :18888。`search_apis`/`get_api_details` 本地✅，`run_code` ✅已通（wake327/328/330 e2e PASS `2+2=4`）。沙盒=远程 EDA 执行环境（pyAether Python+SWIG + Virtuoso SKILL），不可本地复制。隧道README：`/nas_data/app.e0031982/code/dual-nix-tunnel/README.md`。
- 🔴 **R9 verl+SGLang 集成（wake57 发现）**：verl 原生支持 SGLang（`pip install verl[sglang]`），多轮工具调用**仅 SGLang** 支持。配置已从 vLLM 切到 SGLang（`rollout.name: sglang` + `multi_turn: True` + `mode: async`）。EDA 沙盒工具骨架 `baize_posttrain_eda_tool.py` 已创建（BaseTool 子类，dry-run✅）。**R69 修正**：v1 有 3 个 CRITICAL API 不匹配（F01-F03），v2 `baize_posttrain_eda_tool_v2.py` 已修复并 dry-run✅。`baize_posttrain_tool_config.yaml` 已创建（修 F09）。**F14 BLOCKER ✅ 已解决(R70)**：MiniCPM5-2B 用 XML 格式(`<function name=...><param name=...>`), 4 个 SGLang parser 均不匹配 → 设计 MiniCPM5FunctionDetector + monkey-patch `baize_posttrain_minicpm5_parser_patch.py`。单轮 RL 不受影响。
- SFT 语料：✅ v1 `sft_pyaether_corpus.jsonl`(19610对,0污染) + ✅ v2 `sft_pyaether_corpus_v2.jsonl`(19524对,64% has-args,0污染,R24) — **v2 替代 v1 用于训练**
- 🔴 **R60 上下文窗口（wake108）**：DeepSeek harness 轨迹均 28,339 tok（4096 的 6.9x）；推荐 ctx=32768（32% 截断），SFT≥16384，RL 补 CONTEXT_LEN；8192 下 ~29.4% rollout 假阴性。详 EXPERIMENTS_POSTTRAIN §R60。
- 🔴 **R61 吞吐量约束（wake109）**：ctx=32768 non-hybrid 不可行（KV 10.5GB/seq）；**ctx=16384+hybrid** 是 72h 唯一方案（~248 步/72h），主 RL 目标 500→200 步。详 EXPERIMENTS_POSTTRAIN §R61。
- RL/SFT Parquet：✅ **已转换**（R10）`run/rl_pyaether_synth_v2.parquet`（3347 records, 931KB, verl RLHF 格式: prompt+reward_model+agent_name）+ `run/sft_pyaether_corpus.parquet`（19610 records, 2.7MB, verl SFT 格式: conversation+metadata）
- 🔴 **R11 GRPO 内存校准（wake59）**：多轮 3-turn KV 需 13.8GB>分配 11.9GB ⇒ 校准 gpu_mem_util=0.50+max_num_seqs=12；4×A40 对 2B 全参 GRPO 充裕；5 级 OOM 降级阶梯。详 EXPERIMENTS_POSTTRAIN §R11。
- 论文章节：`BaiZe-ISEDA2027/ISEDA2027/5_llm_posttrain.tex`（已写设计，结果=[TBD]）
- ✅ **cline/zhulong 版本（wake534 补齐，36.15 实测）**：zhulong fork `3.0.29`（`/nasdata/app.e0031982/.local/zhulong/bin/zhulong`）/ cline official `3.0.51`（`/nasdata/app.e0031982/.local/bin/cline`）。PreToolUse hook 源码 `/nasdata/app.e0031982/code/eda_fastmcp/scripts/cline_hooks/PreToolUse`（白名单：MCP 工具 + submit + spawn；run_commands/bash/exec_command 被 overrideInput 改写为 echo 通知；read/list/write 限制在 workspace 内）。
- 🔴 **L4 领域评测命令链（wake339/381，详态见 ARCHIVE_OPERATOR_POSTTRAIN）**：① **zhulong 158 题**=EDA-Eval-PyAether 158 任务（cline harness，`--model` 可配）；② **designflow**=EDA-Flow-Bench（36.15，1173 tasks 4 shards，`run_design_flow_batch.py --session-backend ...:8666/v1/run_code`，PreToolUse hook）；③ **反向隧道**：.17 `ssh -p3333 -fN -R 18096:localhost:8096 ...` → 36.15 `curl localhost:18096/v1/models`；④ **designflow BLOCKER**：`run_design_flow_batch.py` 未将 task `test` 字段写入 workdir/check.py⇒verdict=ERROR，需 debug；⑤ **BaiZe ckpt BLOCKED**：`/nas_train` 未挂载 .17，ckpt 在 .29，36.15 无 GPU ⇒ 需 pretrain 线导出 HF 到共享 `/nas_data` NFS。**L4 现状**：zhulong 侧已并入 baseline-nailed（A0/A1 用同 cline harness 158 题）；designflow 侧仍 BLOCKED。

## 运维问答（常驻）

- Q: post-train 现在能起训练吗？→ A: **R0+R2 两路 200 步主训均 COMPLETED（诚实负结果）**。RL 基座=MiniCPM5-2B（+SFT v39 step105），弃用 verl 0.4.0（结论性 BLOCKED 死锁）⇒wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`（纯 HF+torch 单 GPU 无 Ray/verl）。**R0**（proxy reward）200 步：cheat=0/3200 绿，但 reward≈0/frac_nonzero≈0 塌缩⇒group std≈0⇒adv≈0⇒无梯度方向=**诚实负结果**（proxy reward 不产生方向信号；wake463 修正：mean_ratio==1.0 为 ppo_epochs=1 结构性 logging artifact，非 policy 不动证据）；eval 链因 4 并发 vLLM serve OOM 断裂无数据。**R2**（+sandbox-exec）200 步：cheat=0/1600 绿，real signal+梯度流动(84/200 步 posadv>0)但 reward step100 后平台/回落 overall 0.0901；R2 5-run eval run1-4 mean≈0.475% **decisively 负**。⇒ **proxy reward 无方向信号；正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。GPU 现状见上方「GPU 端口映射表」。
- Q: 用哪台机器？→ A: post-train 线在 `10.252.32.17`（8×A40，驱动 595.91.07 / CUDA 13.1，wake862 升级）。GPU 现状见上方「GPU 端口映射表」（GPU0-3=root 不可动；GPU4-5=posttrain；GPU6-7=vision）。
- Q: 评测怎么接入 BaiZe？→ A: vLLM/SGLang 暴露 OpenAI-compatible endpoint → `cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，harness 不改。
- Q: 红线？→ A: ① 158 任务禁入训练集（污染隔离）② anti-cheat 全程开 + 报 cheat rate ③ 5-run mean±std + 配对检验 ④ 评测协议冻结不改。

## 本唤醒流水（历史归档指针）

> 📦 **wake879–938（2026-11-27~12-05 · A1 5run收口/大模型survey铺设/隧道DOWN · 均已归档）**→ 详 daily-memories-posttrain/2026-11-{27,28,29,30}.md + 2026-12-05.md。**关键结论**：wake879 A1 5run=2.15%±1.06%+配对Δ=−42.91pp(旧A0口径)/wake909 A0新框架5run=39.37%±4.33%(权威A0)+配对Δ=−37.22pp；wake911 小模型survey收口(Qwen3-4B=15.82%)；wake914-938 大模型survey铺设(GLM-4-9B/Qwen2.5-Coder-14B/Mistral-Small-24B 下载+serve)+隧道DOWN>8h eval BLOCKED。需要时再读各 daily。

> 📦 **wake788–861（2026-11-24~26 · RAG:9003铺设/A0_base_ragfix run1-5监控链/standby心跳 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**合并结论**：A0_base_ragfix 5-run=45.06%±3.89%(旧权威,被新框架39.37%取代)。需要时再读。

> 📦 **wake476–776（2026-11-14~24 · Stage1-3/旧5run/A1sft/A5 Q4_K_M/GPU收缩/RCA · 均已归档）**→ 详见 daily-memories-posttrain/2026-11-{14..24}.md。**合并结论**(⚠ 09:0x令：旧43.29%/6.84%/4.56%/Q4_K_M 0.0%均不再采用)。需要时再读各 daily。
