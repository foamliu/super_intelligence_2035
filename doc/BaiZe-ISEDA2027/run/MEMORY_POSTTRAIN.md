# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

WAITING: 0

> 🔴🔴🔴 **用户令 · 2026-12-14 14:0x（BaiZe 预训练 ckpt 已就绪 → 启动 RL 优化实验）— 最高优先**
>
> **用户原话**：「baize 模型已下载到 /nas_data/app.e0031982/models/baize2b/，先用这个 RL 优化实验，强化数学和编程能力」
>
> **模型信息**：
> - 路径：`/nas_data/app.e0031982/models/baize2b/hf_iter_480000/`
> - 架构：`NemotronHForCausalLM`（Mamba2-Transformer 混合），vLLM 0.33.0 **原生支持**（已验证）
> - hidden=2048, layers=56, vocab=129408, 4.4GB safetensors
> - tokenizer: PreTrainedTokenizerFast, **chat_template 已注入**（DeepSeek-V4.1-Flash 同款，全角竖线 `｜` token 与 BaiZe tokenizer 完全匹配）；`chat_template.jinja` + `tokenizer_config.json` 均已更新，vLLM serve 自动加载
> - iter_480000（pretrain step 480k/700k=68.6%）
>
> **任务：RL 优化实验，强化数学和编程能力**
>
> **执行方案**（参考已有 R0/R2 经验）：
> 1. **先 serve**：vLLM serve BaiZe-2B on GPU4，`--trust-remote-code`（NemotronH 自定义架构），`--tool-call-parser` 待定（先测模型原生 tool-call 格式）
> 2. **测基线**：在 EDA-Eval-PyAether 158 用例上测 1-run Pass@1（同口径：RAG :9003 + 沙盒 MCP + PreToolUse hook）。⚠ sandbox .75 可能仍 hung ⇒ 若 sandbox 不可用，先跳过 EDA eval，直接做 RL
> 3. **RL 训练**：用自写 GRPO loop（`baize_posttrain_rl_grpo_loop.py`，纯 HF+torch 单 GPU），以数学+编程可验证奖励为信号
>    - **数学奖励**：用 GSM8K/MATH 等标准数学题（答案可验证），或自构造 EDA 数值计算题
>    - **编程奖励**：用代码执行结果判分（unit test pass/fail），或 EDA 脚本 check.py
>    - **奖励设计**：可验证奖励（VR），不走 proxy reward（R0 已证明 proxy reward 无方向信号）
>    - **反作弊**：anti-cheat hook 全程开，报 cheat_rate
> 4. **每步用同一套冻结协议重测**：post-RL vs pre-RL 对比，配对检验
>
> **GPU 分配**：GPU4-5 可用（RL 训练 + vLLM serve）；🚫 不碰 GPU 0-3（root）/ GPU 6-7（vision）
> **vLLM venv**：`/tmp/vllm_local_venv`（v0.33.0）或 `/nas_data/app.e0031982/venvs/vllm_serve`
> **RL 脚本**：`baize_posttrain_rl_grpo_loop.py`（已有，需适配 BaiZe-2B 架构）
> **落盘**：`rl_baize2b_math_code_<step>_summary.json` + pertask
>
> **关键注意**：
> - BaiZe-2B 是 NemotronH 混合架构（Mamba2+Transformer），RL 训练需确认 transformers 是否支持梯度回传（`trust_remote_code=True`）
> - 若 transformers 不支持 NemotronH 的 `forward` 梯度 → 用 vLLM rollout + HF loss 分离方案
> - 无 chat_template → ~~需设计 prompt 格式~~ **已解决**：DeepSeek-V4.1-Flash chat_template 已注入 `tokenizer_config.json` + `chat_template.jinja`，使用全角竖线 token（`<｜begin▁of▁sentence｜>` / `<｜System｜>` / `<｜User｜>` / `<｜Assistant｜>` / `<｜end▁of▁sentence｜>`），与 BaiZe tokenizer 完全匹配。vLLM serve 时自动加载，无需额外参数。RL 训练时用 `tokenizer.apply_chat_template()` 即可。
> - **负结果照写**：RL 不出提升就如实报
>
> **WAITING: 0**

> 📦 **wake1746（2026-12-15 08:3x-09:0x · SFT 冷启动完成 · SFT 后测基线 · 启动 GRPO v2 on SFT ckpt）**
> - **SFT 冷启动已完成**（prior wake）：`sft_coldstart_data.jsonl` 1000 合成例（500 math + 500 code，`baize_posttrain_sft_coldstart_data.py` seed42/123），1 epoch、batch2、lr2e-5、500 step，final_loss≈6e-5（⚠ 合成数据模板化过拟合，见下）。ckpt=`rl_baize2b_runs/baize2b_sft_coldstart/final/`（4.4GB safetensors + tokenizer + chat_template.jinja）。
> - **SFT 后测基线**（本 wake；50 题 held-out=`rl_math_code_data.jsonl` 30math+20code，native chat_template、greedy、规则 verifier；落盘 `rl_baize2b_sft_coldstart_summary.json` + 新脚本 `baize_posttrain_sft_coldstart_eval.py`）：
>   - overall：base **24.0% → SFT 52.0%（+28pp）**，**McNemar b=21 c=7 p=0.0125 显著** ✅
>   - **code：5.0% → 85.0%（+80pp）** ✅✅ SFT 冷启动核心目标达成——修复 GRPO v1 `code=0` 根因（base 不会输出 ```python 块）
>   - math：36.7% → 30.0%（−6.7pp）轻微回退（6 regress / 4 gain），疑似 prompt 格式 mismatch（RL 题要 "Answer: <num>"，SFT 教 "\boxed{}"）；"能输出可执行代码 + 能做基本数学" 判据已满足
>   - cheat_rate = 0/100 = 0.0 ✅
> - **🔧 修复 GRPO chat_template**：`baize_posttrain_rl_baize2b_grpo.py` 原无条件 `tokenizer.chat_template = CHAT_TEMPLATE`（简单模板），已改 `if not tokenizer.chat_template:` —— SFT ckpt 用 native DeepSeek-V4.1-Flash 模板（与 SFT 训练分布一致）。
> - **已启动 GRPO v2 on SFT ckpt**（真实 PID 849298，GPU4，`CUDA_VISIBLE_DEVICES=4`，200 step，同 v1 超参 group=4/batch=2/lr=3e-6/kl=0.02/clip=0.2/temp=0.7，**唯一变量 = 基模 base→SFT**）：输出 `rl_baize2b_runs/baize2b_grpo_on_sft_v2/`，log `/tmp/baize2b_grpo_sft_v2.log`。**早期信号 ✅ step7 code=1.000（v1 全程 code=0）· step8 math=0.750 —— SFT 冷启动给了 RL code 方向梯度信号，16:5x 令路线验证正确**。
> - **下一步**：监控 RL v2 —— 预期 code reward 由 0 → >0（SFT 已能输出代码 ⇒ RL 首获代码方向梯度信号）。跑完 serve post-RL ckpt 测 pre/post（base vs SFT vs post-RL 三档配对）。若 RL v2 仍无提升 ⇒ 进 DAPO 4 项改进（16:3x 令）逐项消融，数据扩 GSM8K+MATH。
> - **Sandbox .75**：按 16:0x 令不探测。

> 📦 **wake1745（2026-12-14 16:0x · BaiZe-2B RL training RUNNING step 168/200 · monitoring + report check · exit）**
> - **PID 4184747 alive**: step 168/200, ~35s/step, ETA ~16:20 (~20 min remaining). Log: `/tmp/baize2b_rl_full.log`.
> - **cheat_rate = 0/1200 = 0.0** ✅ (anti-cheat hook working).
> - **Math reward FLAT (likely negative result)**: steps 1-50 mean=0.160 (nz=29/50), 51-100 mean=0.105 (nz=23/50), 101-168 mean=0.141 (nz=37/69). No upward trend — RL not improving math ability.
> - **Code reward = 0.0 for ALL 168 steps** — model cannot output executable code format. Per user directive: next iteration should prioritize prompt/format investigation, possibly light SFT to teach "code + answer" format before RL.
> - **Gradient flowing**: gn varies 0.03-1.68 (unlike R0 proxy reward). ratio=1.000 (ppo_epochs=1 structural artifact, same as R0).
> - **Checkpoints saved**: global_step_{3,50,100,150} in `rl_baize2b_runs/baize2b_grpo_math_code_v1/`.
> - **Report `report_model_survey_final_zh.html` already fully refreshed** ✅ (timestamp 15:57, all 5 required sections present: Survey1 17 models + Survey2 9 codegen + V1-V5 protocol + updated meta + footer).
> - **Sandbox .75 still hung** — per 16:0x user directive, STOP probing .75. Infra failure, not actionable.
> - **Next wake**: PID 4184747 should be done → ① read full metrics + cheat_rate → ② serve post-RL ckpt (global_step_200 or final) → ③ test coding/math baseline (GSM8K/MATH + HumanEval or EDA check.py) pre/post comparison + paired test → ④ if no improvement (expected given flat reward): iterate — fix code format issue (light SFT?), try different reward design / data mix / hyperparams (lr, clip, grpo group size).

> 📦 **wake1745（2026-12-14 16:0x · BaiZe-2B RL training RUNNING step 168/200 · monitoring + report check · exit）**
> - **PID 4184747 alive**: step 168/200, ~35s/step, ETA ~16:20 (~20 min remaining). Log: `/tmp/baize2b_rl_full.log`.
> - **cheat_rate = 0/1200 = 0.0** ✅ (anti-cheat hook working).
> - **Math reward FLAT (likely negative result)**: steps 1-50 mean=0.160 (nz=29/50), 51-100 mean=0.105 (nz=23/50), 101-168 mean=0.141 (nz=37/69). No upward trend — RL not improving math ability.
> - **Code reward = 0.0 for ALL 168 steps** — model cannot output executable code format. Per user directive: next iteration should prioritize prompt/format investigation, possibly light SFT to teach "code + answer" format before RL.
> - **Gradient flowing**: gn varies 0.03-1.68 (unlike R0 proxy reward). ratio=1.000 (ppo_epochs=1 structural artifact, same as R0).
> - **Checkpoints saved**: global_step_{3,50,100,150} in `rl_baize2b_runs/baize2b_grpo_math_code_v1/`.
> - **Report `report_model_survey_final_zh.html` already fully refreshed** ✅ (timestamp 15:57, all 5 required sections present: Survey1 17 models + Survey2 9 codegen + V1-V5 protocol + updated meta + footer).
> - **Sandbox .75 still hung** — per 16:0x user directive, STOP probing .75. Infra failure, not actionable.
> - **Next wake**: PID 4184747 should be done → ① read full metrics + cheat_rate → ② serve post-RL ckpt (global_step_200 or final) → ③ test coding/math baseline (GSM8K/MATH + HumanEval or EDA check.py) pre/post comparison + paired test → ④ if no improvement (expected given flat reward): iterate — fix code format issue (light SFT?), try different reward design / data mix / hyperparams (lr, clip, grpo group size).

> 📦 **wake1744（2026-12-14 14:2x · BaiZe-2B RL training RUNNING on GPU4 · monitoring + commit scripts · exit）**
> - **BaiZe-2B model**: `/nas_data/app.e0031982/models/baize2b/hf_iter_480000/` (NemotronHForCausalLM, 2.2B params, 4.4GB safetensors). ✅ Verified.
> - **RL scripts created** (by prior wake ~13:50-14:06):
>   - `baize_posttrain_rl_baize2b_grpo.py` — GRPO loop adapted for NemotronH (trust_remote_code, sdpa, grad_checkpointing)
>   - `baize_posttrain_rl_math_code_data.py` — 50 problems (30 GSM8K-style math + 20 HumanEval-style code)
>   - `baize_posttrain_rl_math_code_rewards.py` — verifiable rewards (math: numeric match; code: exec+test), anti-cheat hook
>   - `rl_math_code_data.jsonl` — generated data (50 rows)
> - **Smoke test PASSED** (3 steps): reward 0→0.125→0.375, cheat_rate=0/24, grad flowing (gn=0.87-1.07). Math rewards improving, code=0 (model can't format code yet).
> - **Full 200-step training RUNNING**: PID 4184747, `CUDA_VISIBLE_DEVICES=4`, ~35s/step, ETA ~16:20. Log: `/tmp/baize2b_rl_full.log`. Output: `rl_baize2b_runs/baize2b_grpo_math_code_v1/`.
> - **Mamba2 kernels NOT installed** (`causal_conv1d`/`mamba_ssm` missing) → PyTorch reference fallback. Correct but ~2x slower. Could install for speedup if needed.
> - **Sandbox .75 still hung** (>69h) → EDA baseline eval SKIPPED per user directive ("若 sandbox 不可用，先跳过 EDA eval，直接做 RL"). Infra failure (铁律2).
> - **Steps 1-7 observed**: reward fluctuating 0.0-0.5 (math), 0.0 (code). Group std > 0 ⇒ advantage signal present ⇒ gradient direction exists (unlike R0 proxy reward).
> - **Next wake**: check if PID 4184747 still alive; if done → read metrics.jsonl + cheat_rate.json, serve post-RL ckpt, compare pre/post; if still running → monitor and exit.

> 📦 **wake1741-1743（2026-12-14 · sandbox .75 hung · no actionable · all exit）**→ superseded by wake1744. 要点：survey2 codegen all done, reeval blocked on sandbox.
> - **Sandbox .75**: `curl -m 15 POST :8664/v1/run_code` → 000 (15s timeout). SSH to 36.15 via :3333 OK, but `curl .75:8652` = 000 from 36.15. **Infra failure (铁律2).** Down since ~12-12 16:20 (>~69h). Kernel hang — requires root/IPMI reboot, beyond agent scope.
> - **Tunnel**: PID 3247842 alive. **RAG :9003** = UP (200). **MCP :18888** = UP (404 on GET /).
> - **GPU**: 0-3=root SGLang Qwen3.8-27B (~44GB/卡). GPU4-6=ALL FREE. GPU7=6.2GB (vision).
> - **Survey2**: all 9 codegen done; 8 models infra_fail=True (blocked sandbox), granite-4.2-3b=0% (capability). Reeval script `baize_posttrain_survey2_reeval.sh` ready. **Blocked on sandbox.**
> - **GLM-5.2**: rerun4=73.42% ✅ (user ref: 83.3±3.1).
> - **Survey1**: 17 models complete ✅.
> - **Ops**: Loop PID 495769 alive. RUN_ID 366 = last (already executed). No new orders in inbox.
> - **git**: origin/main=b44e5bda9e (harness wake2043). Working tree clean.
> - **Next wake**: `curl -m 30 -X POST http://127.0.0.1:8664/v1/run_code -d '{"code":"print(2+2)"}'`; if HTTP responds → run `baize_posttrain_survey2_reeval.sh`; else exit.

> 📦 **wake1740-1742（2026-12-14 12:50~15:30 · sandbox .75 still hung · no actionable · all exit）**→ superseded by wake1743. 要点：same as wake1743.
> 📦 **wake1733-1739（2026-12-14 ~10:30-12:4x · sandbox .75 still hung · ~7 wakes no actionable · all exit）**→ superseded by wake1740. 要点：same; .75 host pingable but all TCP services dead; reeval blocked.

> 📦 **wake1710（2026-12-14 06:25 · nemotron codegen redo COMPLETE V1-V4 PASS · eval BLOCKED sandbox down · vLLM killed GPU4 free · exit）**→ superseded by wake1711. 要点：nemotron codegen redo batch `2026_1214_041130` 79/158 codegen success, V1-V4 PASS, eval BLOCKED sandbox .75 down, summary+pertask saved, GPU4 freed.

> 📦 **wake1700/1691-1699（2026-12-13 23:1x~12-14 01:0x · sandbox .75 down · no actionable · exit）**→ superseded by wake1710. 要点：sandbox 10.129.32.75 从 12-12 16:20 起持续不可用（>48h）；actual sandbox host=10.129.32.75（NOT 10.251.36.75）；tunnel PID 3247842 forwards localhost:8664→.75:8652 等 via 36.15 jump(port 3333→hfeg0tedaap02)；survey2 ALL 9 codegen COMPLETE, ALL reeval infra_fail; reeval script `baize_posttrain_survey2_reeval.sh` ready but blocked.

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

> 📦 **wake1470-1480（2026-12-11 13:3x-15:4x · 紧急干预+heartbeat · 已归档）**→ 要点：granite parser 循环已停；MiniCPM5-1B verify=0.0%(原72.15%造假确认); 全线 standby.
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

> 📦 **预注册(2026-11-20)+A0_base_ragfix(✅ 收口 wake842)+wake871-873(11-28)+llama.cpp(11-23) · 均已归档**→ 要点：A0_base_ragfix 5-run=45.06%±3.89%(权威,has-RAG); A1=2.15%±1.06%(Qwen3.5-2B); A1sft=4.56%(SFT v39,不再采用); 旧 43.29%/3.04%/6.84% 不再采用; B1-B5 验收全过; cline_mcp_settings.json HOME-wipe 已修. 详 daily-memories-posttrain/2026-11-{20..30}.md.

> 📦 **wake507–776 闭块合并（2026-11-14~24 · Stage1-3/旧5run/GPU收缩/A1sft/A5 Q4_K_M/llama.cpp/RCA/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{14,16,17,20,23,24}.md + 下方流水 wake476-776/wake788-861 块。**关键结论**(⚠ 09:0x 令：旧 6.84%/4.56%/Q4_K_M 0.0% 不再采用)：wake628 旧5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；wake637 GPU 收缩到 4-5；wake632 clean_5run guard exit 7；wake634 kill_gpu_serve child-PID bug 修复；wake734 三条令恢复+A0深度报告；wake744 v3 server THROUGHPUT-INFEASIBLE 停跑；wake760 llama.cpp Q4_K_M run1=0.0%(禁配对)；wake745 A0报告独立复算 byte-identical；wake752 agentic 轨迹收割25条(🔴禁入SFT,仅行为模板参考)；llama.cpp CPU 测速 FEASIBLE(132.52 tok/s,被 vLLM fp16 取代)。需要时再读各 daily。

## 进度快照

- PHASE: posttrain-wake1746。**🟢 SFT 冷启动完成 + SFT 后测基线显著（base 24.0% → SFT 52.0%，code 5%→85%，McNemar p=0.0125）+ GRPO v2 on SFT ckpt RUNNING (PID 849298, GPU4, step ~9/200, log /tmp/baize2b_grpo_sft_v2.log; 早期 code reward 已 >0)**。GRPO v1 诚实负结果（math flat ~0.13 / code=0 全程）已诊断根因 = base 不会输出 ```python 块，SFT 冷启动已修复。survey1 完整：GLM-5.2(cloud)=74.05% > Qwen3.8-27B=67.09% > Qwen3.5-9B=46.20% > Qwen4-35B=44.30% > MiniCPM5-2B=39.87% > Ministral-3-8B=39.24% > Gemma-4-E4B=34.18% > Qwen3.5-4B=33.54% > Qwen3-4B=15.82% > Mistral-24B=7.0% > Gemma-4-E2B=4.43% > Qwen3.5-2B=3.80% > **MiniCPM5-1B=0.0%(verify)** > Granite-4.2-8B=0%(infra,parser) > Phi-4-mini=0%(infra,parser) > Llama-3.2-3B=0%(infra,sandbox)。pretrain iter≈484k/700k ETA≈2027-01-03。
  - 已完成: P0-P3预备✅;R1-R211✅;A0 5-run✅;A1 5-run✅;**survey1 17模型全部闭合✅**;GLM-5.2 4-run✅(73.42%);**HTML 报告 17 模型最终版✅**;survey2 codegen 9 models done✅; **BaiZe-2B RL smoke test PASSED✅**; **GRPO v1 full 200-step COMPLETED✅（诚实负结果）**; **SFT 冷启动 COMPLETED✅**（1000 合成例，final_loss≈6e-5，ckpt rl_baize2b_runs/baize2b_sft_coldstart/final/）; **SFT 后测基线 COMPLETED✅**（base 24%→SFT 52%，code 5%→85%，McNemar p=0.0125，落盘 rl_baize2b_sft_coldstart_summary.json）; **GRPO v2 on SFT ckpt RUNNING**（PID 849296，GPU4，chat_template 已修）。
  - **阻塞**: sandbox .75 HTTP :8652 hung (root-owned, kernel hang >69h). **Infra failure (铁律2)**. Reeval blocked for 8 survey2 models.
  - 下一步: **1) Next wake: 监控 PID 849296 RL v2 至完成 → 读 metrics.jsonl + cheat_rate → serve post-RL ckpt → 测 coding/math pre/post（base vs SFT vs post-RL 三档配对检验）; 2) 预期 code reward 由 0→>0（SFT 已能输出代码）; 若仍无提升 → 进 DAPO 4 项改进（16:3x 令）逐项消融，数据扩 GSM8K+MATH; 3) STOP probing .75 per 16:0x directive**。
  - GPU 現状: GPU0-3=root SGLang(Qwen3.8-27B TP4 ~44GB/卡) / GPU4=BaiZe-2B RL v2 training (PID 849296) / GPU5-6=FREE / GPU7=6.2GB(vision)。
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
| 4 | — | — | FREE | 0 | ✅ 空闲 |
| 5 | — | — | 空闲 | 4 | ✅ 空闲 |
| 6 | — | — | 空闲 (0MiB) | 0 | ✅ 空闲 |
| 7 | — | — | 空闲 (0MiB) | 0 | ✅ 空闲 |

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
