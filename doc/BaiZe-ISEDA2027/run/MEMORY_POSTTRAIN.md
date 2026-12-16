# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> 🔴 **用户令 · 2026-12-16 10:5x（最高优先）· 允许重启 `.17` ops relay → 修好 push**（用户原话「修好 .17 ops 中继就好，kill不kill有啥关系」）：**授权 kill 旧 relay（PID 2919422 / `pkill -f baize_ops_relay.sh`）→ 拉起新 relay**（`setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &`）→ 确认新 PID（读到了 09:52 的 `git reset --mixed origin/main` 修复）→ 观察一轮 push 成功（不再 FAILED）。⚠️ `.17` 只起一个 relay（先 `pgrep -af relay` 看有无别线的）。记 MEMORY 顶一行 + daily。

> [10:5x] **① ✅ relay push 修好（授权后重启）· ③ ✅ vision 运行中**：kill 旧 relay 2919422 → `setsid bash .../baize_ops_relay.sh` → **新 PID 2015694（ppid=1，10:47 起）**，读到 09:52 修复（`git reset --mixed origin/main`）；git_sync 首轮把共享 HEAD 对齐 origin/main（behind 4→0，`git rev-list --left-right --count origin/main...HEAD`=`0 0`），log 无 push FAILED / Killed rebase；脚本修复已提交 **29be7014d7** + push（`5ad3763852..29be7014d7`）。③ vision 复核：PID **1979632**（MODEL=deepseek-v4-pro-cloud，无 Forbidden，10:31 完成真实工作 V3 run2 重跑中）。

> [已关闭 10:1x] ③ vision 已重启 PID 1979632、① relay 已修复（见上）。自我模型=cxmt/deepseek-v4-pro-cloud（`baize_posttrain_loop.sh:196`；line 28 `MODEL="glm-5.2"` 残留未用）。

> 🔴 **用户令 · 2026-12-16（最高优先 · 覆盖此前「自建合成集」口径）**：**L2 六集对齐**。posttrain 现有 3 臂结论（SFT 50.91% / DAPO@200upd 58.64% / GRPO-G8@200upd 71.82%，p=2.4e-6）是在**自建合成 held-out 集**（200 medium math seed 20261216 + 20 shared code）上得到的，**从未在公开评测集上验证** ⇒ 用户令：**改用 pretrain 同一把尺子 = L2 六集（GSM8K/MATH/HumanEval/MBPP/BBH/MMLU，limit=100，CPU-only），效仿 pretrain 的 llama.cpp 方式（先验 NemotronH 能否正确生成，否则回退 HF transformers 直跑）**；目标 = **先提升到 MiniCPM5-2B 水平**（参照 `pretrain/minicpm5_2b_l1_l2_reference.json`），跟 baseline 比提升越多越好；**若现有工作（合成 2–3 步 math）无法体现在 L2 六集 ⇒ 立刻改选更张（换数据集/方法）**。新授权：**web search + hf.co 找公开 SFT/RL 数据**（GSM8K/MATH/MetaMathQA/NuminaMath/OpenCodeInstruct…，需与 L2 评测集去重 + 不碰 EDA-Eval-PyAether 158）+ **与 research 线协作**让 research 搜适用论文（2B 级 SFT/RL 方法）。详见 `BAIZE_POSTTRAIN_TASK.md` 顶部「用户令 · 2026-12-16」。**下一步**：① llama.cpp 或 HF smoke 1 题 × 每集验格式 → ② base / SFT / GRPO-G8@200upd / DAPO@200upd 四 ckpt 跑 L2 六集 limit=100 → ③ 判是否改选更张。**L2 六集数字 = 待测（TODO，尚无）**。

> [08:4x] **L2 recon（本机=`.17` 挂 `/nas_data`，非 `.12` 的 `/nas_train`）**：llama.cpp / GGUF / MiniCPM5-2B **均不在本机**（`.17` 无 `/nas_train` 挂载、无 llama.cpp 二进制、无 baize2b GGUF）。四 ckpt 在（base `hf_iter_480000` / SFT `baize2b_sft_coldstart/final` / `baize2b_grpo_g8_medium/global_step_200` / `baize2b_dapo_200upd_medium/global_step_200`）。参考目标 = MiniCPM5-2B **l2_avg 0.585**（gsm8k 0.79 / math 0.46 / humaneval 0.70 / mbpp 0.24 / bbh 0.87 / mmlu 0.45，limit=100）。**smoke 结论**：本机无 llama.cpp/GGUF ⇒ **走 HF transformers 直跑**（NemotronH 经 transformers 5.20.2 原生支持，`trust_remote_code` 加载，CPU bf16）。

> [09:2x] **L2 六集 HF 直跑 smoke + 全量起跑**：① transformers 5.20.2 有 `nemotron_h` 内置 arch（`NemotronHForCausalLM`/`NemotronHConfig`），base `hf_iter_480000` CPU 加载 1.7s、生成 128 tok 约 19.5s（Mamba2 走 reference fallback，无 mamba_ssm，正确但慢）。② 6 集数据全部就绪：gsm8k(1319)/math-500(500)/humaneval(164)/mbpp(500)/bbh boolean_expressions(250)/mmlu(14042)，human/mbpp/bbh/mmlu 经 `.25` proxy 用 `datasets` 库新下载（默认 cache `/home/app.e0031982/.cache/huggingface/datasets`）。③ 6 个 HF 直跑脚本复制到 `run/l2_eval_20261216/` 并改本地 arrow 路径；④ **smoke GSM8K limit=2 PASS**（判分器正常提取 `####` 数字，base 答错但格式 OK，no_ans=0）；⑤ **全量 L2 六集起跑**：`run_l2_eval_20261216/run_l2_sixset.sh`（4 ckpt × 6 集 × limit=100，CPU-only nice 19，PID 1931952，log `run_l2_eval_20261216/run_l2_sixset.log`，results 落 `run/l2_eval_20261216/results/<tag>_<task>/results.json`）。ETA：base GSM8K 单题 ~57s ⇒ 全量约 20h+。**下一步**：等 base GSM8K 出首数 → 监控 → 四 ckpt 六集齐 → 判是否改选更张。

> [13:2x] **L2 六集 base 首数出炉（监控中）**：base GSM8K acc=**11/100=11.0%**（10:58:26）、base MATH-500 acc=**9/100=9.0%**（no_ans=5，12:28:18）、base HumanEval 起跑 12:28（CPU 慢，进行中）。base 首数远低于 MiniCPM5-2B 参照（gsm8k 0.79 / math 0.46），符合预期（BaiZe-2B 是未指令微调 base、iter 480k/700k=68.6%）。⚠ GSM8K gen 出现重复 `#### N` 尾随现象（base 无 instruction tuning 的典型退化），不视为判分 bug（no_ans=0）。**下一步**：等 base 六集齐 → SFT/GRPO-G8@200upd/DAPO@200upd 三 ckpt 六集 → 聚合成 `rl_baize2b_l2_<ckpt>_summary.json` → 对照 MiniCPM5-2B l2_avg 0.585 判是否改选更张。四臂同口径同题序严格可比。

> [13:4x] **L2 base 第三数出炉（监控中）**：base HumanEval pass@1=**28/100=28.0%**（13:31:51，落盘 `results/base_humaneval/results.json`），base MBPP 起跑 13:31:53（进行中）。base 已 3/6 集：gsm8k 11.0% / math 9.0% / humaneval 28.0%。⚠ base HumanEval 28% 不低（base 未 SFT 却能输出部分可执行代码），比 math/gsm8k 高，与 MiniCPM5-2B 参照（humaneval 0.70）仍有差距但已非 0。PID 1931952 存活（4 ckpt × 6 集，顺序 base→sft→grpo_g8→dapo）。**无新用户令**（ops inbox 仍 RUN 366，relay PID 2015694 健康、`git rev-list --left-right --count origin/main...HEAD`=0 0）。下一步不变：等 base 六集齐（剩 mbpp/bbh/mmlu）→ 三 ckpt → 聚合对照。

> [13:5x] **L2 base MBPP 运行中心跳**：base 已 3/6 集（gsm8k 11.0% / math 9.0% / humaneval 28.0%），MBPP 13:32 起跑（CPU 单题 ~50s ⇒ ~100 题 ≈ 100min，ETA≈15:1x）。PID 1931952 + 子进程 2123638（`baize_l2_hf_mbpp_direct.py` base 99% CPU）存活。relay PID 2015694 健康（HEAD==origin/main 0 0）、vision PID 1979632 运行中、ops inbox 无新令（仍 RUN 366）。**无新动作**：等 base 六集齐 → sft/grpo_g8/dapo 三 ckpt → 聚合成 `rl_baize2b_l2_<ckpt>_summary.json` 对照 MiniCPM5-2B l2_avg 0.585。

> 📮 [已关闭] 08:1x 给 posttrain 的话 → 08:48 wake1781 已回话（auto-commit 属 (a) 旧副本没 pull；vision.17=(ii) LLM Forbidden）。

> [08:4x] 回话 08:1x：① 已读 L2 令；② 08:05 auto-commit=**(a) 旧副本没 pull**（loop 只 git fetch 未更新 working tree）；已改「先 checkout origin/main 再读写」；③ vision.17=(ii) LLM Forbidden（loop PID 1379146 活着但每轮 cline Forbidden）。

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_POSTTRAIN_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看 `.17` 本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

> [08:4x] **ops 中继结果**：`.17` 本机 relay **已在运行**（PID 2919422，ppid=1 真 relay，`sleep 20` 循环中，`.last_run_id.17`=366），**未重复起**。但 **git push 持续 FAILED（"push FAILED (will retry)"）**，log 末行 12-13 `Killed git rebase --abort`，自 12-12 RUN 366 起 4 天无新回执 ⇒ relay 在但 push 坏（疑似共享副本 git rebase 卡死残留，待排障，🚫 未擅自 kill/重启）。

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

> 📦 **wake1760–1764（2026-12-15 13:4x-17:5x · 双臂 medium DONE + 下游 held-out eval 起跑+监控 · 均已被 wake1765 取代）**→ 原文迁 `daily-memories-posttrain/2026-12-15.md`「BaiZe-2B RL medium 双臂 + 下游 eval」。要点：写 `reports/report_baize2b_rl_math_code_zh.html`（三档配对正结果 base 0.22→SFT 0.52→postRL 0.62 p=0.0059/0.0625 + GRPO v1 负根因 + SFT 冷启动 24%→52% code 5%→85% + 方法探索口径≠论文§5 冻结协议）；GRPO-G8 medium 200步 DONE（cheat=0/1600, ckpt global_step_200）；DAPO medium DONE（200总步=134更新+66 skip, cheat=0/2512, last ckpt global_step_100）；关键发现=GRPO 58%步无梯度 vs DAPO dynamic sampling 过滤后 0% 无梯度(代价 33% skip)；code reward 全程≈0(RL 只训 math)；起下游 held-out eval（`baize_posttrain_rl_medium_downstream_eval.py`，held-out medium math 200 题 seed 20261216 + 20 共享 code, greedy temp=0, reward v2）：GPU4 PID 1342361=SFT+GRPO / GPU6 PID 1345945=DAPO。

> 📦 **wake1765–1766（2026-12-15 18:3x-22:3x · DAPO medium 下游 eval 正结果 + 三路 aggregate 收口 + 起 3-way merge rerun · 均已闭）**→ 原文迁 daily-memories-posttrain/2026-12-15.md「3-way 下游 eval + DAPO@200upd 对照臂」。要点：DAPO@100upd 下游 overall=0.5727/math=0.5450（vs SFT 0.5227/0.4900，+5pp）；三路 aggregate **SFT=52.27% < DAPO@100upd=57.27% < GRPO-G8@200upd=71.82%**（GRPO-vs-SFT McNemar p=6.98e-11）；**负结果=DAPO 4 改进未胜出**（GRPO-G8 反超 +14.5pp，⚠ confound DAPO 只 100 更新 vs GRPO 200 更新）；升级 eval 脚本全配对 McNemar + pertask 落盘；起 3-way merge rerun（GPU4 PID 1544103，~2h）。

> 📦 **wake1767–1777（2026-12-15 23:1x–12-16 04:4x · DAPO@200upd 对照臂起跑→global_step_200 落盘 + 3-way merge rerun 权威收口 + 起 3-way 对称 200upd 下游 eval）** → 原文迁 `daily-memories-posttrain/2026-12-16.md`「wake1772–1777」及「wake1770–1771」。要点：起 DAPO@200upd 对照臂（GPU6 PID 1570233，`--dapo --total-steps 400` 保证 200 更新落盘，消「100 vs 200 更新」confound）；**3-way merge rerun 权威收口**（单进程同题严格配对：SFT=50.91% < DAPO@100upd=56.36% < GRPO-G8@200upd=71.82%，全配对 McNemar SFT-vs-GRPO p=2.27e-12 / SFT-vs-DAPO p=0.0042 / GRPO-vs-DAPO p=1.4e-7，cheat=0/660，落盘 `rl_baize2b_medium_downstream_3way_summary.json`）；**DAPO@200upd global_step_200 已落盘（04:22:12，cheat=0/4608）**；起 3-way 对称 200 更新预算下游 eval（GPU4 PID 1768433，held-out 220 题 greedy temp=0 reward v2，output `rl_baize2b_medium_downstream_3way_200upd_summary.json`，ETA ~2h）。⚠ greedy 生成抖动 ±1-3 题（Mamba reference fallback / SDPA 非确定性），单进程同题严格配对为权威对比。

> 📦 **wake1778–1779（2026-12-16 05:0x/05:27 · 双臂监控 3-way 200upd eval SFT/GRPO-G8 臂推进 + DAPO@200upd 训练 225→238/400 · exit）** → 已由 wake1780 取代。要点：3-way 对称 200upd eval 逐臂推进（SFT=50.91% 与 merge rerun 完全一致，GRPO-G8 臂推进中）；DAPO@200upd 训练后段大部分组 degenerate skip（预期），global_step_200 已落盘（04:22:12）。

> 📦 **wake1780（2026-12-16 06:3x · DAPO vs GRPO 最终收口：对称 200 更新预算权威对比 · 负结果）**
> - **3-way 对称 200upd 下游 eval DONE**（GPU4 PID 1768433 自然结束，落盘 `rl_baize2b_medium_downstream_3way_200upd_summary.json`）：**SFT=50.91%(112) < DAPO@200upd=58.64%(129) < GRPO-G8@200upd=71.82%(158)**，全配对 McNemar SFT-vs-GRPO p=2.27e-12 / SFT-vs-DAPO p=2.2e-4 / **GRPO-vs-DAPO p=2.4e-6**，cheat=0/660。
> - **结论（诚实负结果）**：DAPO 4 项改进（clip-higher/dynamic sampling/token-level PG/overlong filter + kl=0 + lr=1e-6）在 2.2B 小模型上**未复现 32B 原论文结论**，对称 200 更新预算下朴素 **GRPO-G8 反超 DAPO +13.2pp（p=2.4e-6）**。逐项消融未跑（只整臂对比）。
> - **落盘**：`rl_baize2b_dapo_summary.json`（GRPO vs DAPO 对比 + 结论）+ 更新 `reports/report_baize2b_rl_math_code_zh.html` §6。DAPO@200upd 训练（GPU6 PID 1570233）已自然结束。GPU4/5/6 均 FREE。

> 📦 **wake1754–1759（2026-12-15 11:5x-13:3x · DAPO medium 两次 OOM 修复（log_softmax .float()→bf16 / lm_head .float()→--logits-chunk 1）+ 三档配对 eval 正结果收口 · 均已被 wake1760 取代）**→ 原文迁 daily-memories-posttrain/2026-12-15.md「DAPO medium 双臂 OOM 修复 + 三档收口 wake 流水」。要点：DAPO 两次 OOM（oversample2.0×G8=16 completions 显存翻倍 + 128K 词表 lm_head .float() 全词表 fp32）均非算法问题，chunked-logits 修复不改算法/超参；三档配对 eval 收口=正结果（base 0.22→SFT 0.52→postRL 0.62，McNemar p=0.0059/0.0625，cheat=0/150）闭 GRPO v2 实验；medium(2-3步) 数据双臂（GRPO-G8 PID 1022447 GPU6 / DAPO PID 1083378 GPU5）运行中。

> 📦 **wake1749–1752（2026-12-15 10:0x-11:2x · DAPO 4 项改进实现+smoke / GRPO v2 hang 修复 / DAPO 起跑 / overlong_filter 修复 · 均已被 wake1755 取代）**→ 原文迁 daily-memories-posttrain/2026-12-15.md「DAPO/medium 数据校准期中间调试 wake 流水」。要点：DAPO 4 项改进（Clip-Higher/Dynamic Sampling/Token-level PG/Overlong filter）实现于 `baize_posttrain_rl_baize2b_grpo.py`+`--dapo`；`_run_code_tests` exec 死循环 hang 修复（subprocess 10s 超时）；DAPO overlong_filter 默认 512 截断 CoT 修复（`--max-response-len 1024`）。相关 PIDs（971013/950911/964394/849298/923160）均已 kill/restart，由 medium 双臂取代。
>
> 🔬 **DAPO vs GRPO 预注册（2026-12-15 wake1749 · 16:3x 令要求先写再跑）**
> - **基模**：SFT 冷启动 ckpt `rl_baize2b_runs/baize2b_sft_coldstart/final/`（两臂相同）
> - **数据/verifier**：`rl_math_code_data_gsm8k.jsonl`（GSM8K 7473 数值 + 20 code = 7493）+ `baize_posttrain_rl_math_code_rewards_v2.py`（两臂相同）
> - **采样/步数**：G=8、200 step、temp=0.7、top_p=0.95（两臂相同）
> - **唯一变量 = 算法**：**GRPO 臂**=对称 clip[0.8,1.2]、无 dynamic sampling、无 overlong filter、kl=0.02、lr=3e-6；**DAPO 臂**=clip[0.8,1.28]、dynamic sampling(oversample2.0)、overlong filter、kl=0.0、lr=1e-6
> - **判据（预注册）**：① 200 step reward 曲线 ② 下游 GSM8K/MATH 数学分 + code pass@1（冻结协议 greedy）③ cheat_rate=0（非 0 降级不为主结果）④ 显著性=配对检验（同题集 McNemar / bootstrap）
> - **消融（有条件）**：GRPO → +overlong → +clip-higher → +dynamic sampling 逐项加，记每项增量
> - **纪律**：负结果照写（2.2B 小模型可能异于 32B 结论）

> 📦 **wake1745–1748（2026-12-14 16:0x~12-15 09:5x · SFT 冷启动完成+后测基线+GRPO v2 起跑+数据扩 GSM8K/MATH · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 冷启动期 wake 流水」。要点：SFT 冷启动完成（base 24.0%→SFT 52.0% McNemar p=0.0125，code 5%→85%，cheat=0/100）；GRPO v2 on SFT ckpt 起跑（code reward 持续=1.0，修复 v1 code=0 根因）；DAPO 数据扩 GSM8K(7473)+MATH(7496)+reward_fn v2（LaTeX 路径）。GSM8K 数据后续发现对 2.2B 太难（solve≈8.3%）→ wake1755 改用可解合成数学。

> 📦 **wake1700–1744（2026-12-13 23:1x~12-14 14:2x · BaiZe-2B RL 起跑 + sandbox .75 hung 期 · 均已被 wake1745+ 取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 探索期 wake 流水」。要点：BaiZe-2B 模型验证 + RL 三脚本建 + GRPO v1 full 200-step RUNNING(PID 4184747)；sandbox .75 自 12-12 16:20 起 hung（>69h kernel hang，需 root/IPMI，infra 铁律2）；survey2 9 codegen done 全 block；GLM-5.2 rerun4=73.42%；survey1 17 模型闭合。

> 📦 **用户令 2026-12-11 17:0x（survey 补 9 模型 + 反欺诈 V1-V5 协议）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。结论：survey2 9 模型 codegen 全完成、survey1 17 模型闭合、MiniCPM5-1B 造假 verify=0.0%、eval 因 sandbox .75 hung blocked（infra）。反欺诈协议 V1-V5 详见 archive。

> 📦 **survey 期 wake 流水（wake882–1488 · 均已被取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`（含 A0/A1 收口、skip_special_tokens fix、survey 17+14 模型、GLM-5.2 方差根因、MiniCPM5-1B 造假 verify）。需要时读该 daily 或各 12-{05..10}.md。

> 📦 **用户令 2026-11-28 09:0x（A0/A1 口径定案）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。结论：**A0 = A0_base_ragfix = 45.06%±3.89%**（5-run 权威，has-RAG）；A5→改名 A1（Qwen3.5-2B 同口径）；原 A1=SFT v39 step105→改名 A1sft（4.56% 不再采用）；早先 3.04%/6.84%/43.29% 全部作废。

> 📦 **预注册(2026-11-20)+A0_base_ragfix(✅ 收口 wake842)+wake871-873(11-28)+llama.cpp(11-23) · 均已归档**→ 要点：A0_base_ragfix 5-run=45.06%±3.89%(权威,has-RAG); A1=2.15%±1.06%(Qwen3.5-2B); A1sft=4.56%(SFT v39,不再采用); 旧 43.29%/3.04%/6.84% 不再采用; B1-B5 验收全过; cline_mcp_settings.json HOME-wipe 已修. 详 daily-memories-posttrain/2026-11-{20..30}.md.

> 📦 **wake507–776 闭块合并（2026-11-14~24 · Stage1-3/旧5run/GPU收缩/A1sft/A5 Q4_K_M/llama.cpp/RCA/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{14,16,17,20,23,24}.md + 下方流水 wake476-776/wake788-861 块。**关键结论**(⚠ 09:0x 令：旧 6.84%/4.56%/Q4_K_M 0.0% 不再采用)：wake628 旧5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；wake637 GPU 收缩到 4-5；wake632 clean_5run guard exit 7；wake634 kill_gpu_serve child-PID bug 修复；wake734 三条令恢复+A0深度报告；wake744 v3 server THROUGHPUT-INFEASIBLE 停跑；wake760 llama.cpp Q4_K_M run1=0.0%(禁配对)；wake745 A0报告独立复算 byte-identical；wake752 agentic 轨迹收割25条(🔴禁入SFT,仅行为模板参考)；llama.cpp CPU 测速 FEASIBLE(132.52 tok/s,被 vLLM fp16 取代)。需要时再读各 daily。

## 进度快照

- PHASE: posttrain-wake1781。**L2 六集对齐（用户令 12-16 最高优先）**：全量 L2 六集 HF 直跑起跑（4 ckpt × 6 集 × limit=100，CPU-only，PID 1931952，log `l2_eval_20261216/run_l2_sixset.log`），目标对齐 MiniCPM5-2B l2_avg 0.585。6 集数据已全就绪、smoke GSM8K limit=2 判分格式 PASS。
- PREV PHASE: posttrain-wake1780。**DAPO vs GRPO 最终收口（对称 200 更新预算，confound 消除）**：**SFT=50.91%(112/220) < DAPO@200upd=58.64%(129/220) < GRPO-G8@200upd=71.82%(158/220)**，全配对 McNemar：SFT-vs-GRPO p=2.27e-12、SFT-vs-DAPO p=2.2e-4、**GRPO-vs-DAPO p=2.4e-6（GRPO-G8 显著反超 DAPO +13.2pp）**，cheat=0/660。🎉 **结论 = DAPO 4 项改进在 2.2B 小模型上未复现 32B 结论（诚实负结果）；朴素 GRPO-G8 是最优 RL 算法**。已落盘 `rl_baize2b_dapo_summary.json` + 更新 `reports/report_baize2b_rl_math_code_zh.html` §6。三档配对 eval 正结果（base 0.22→SFT 0.52→postRL 0.62，p=0.0059/0.0625，cheat=0/150）已收口。两轮数据难度校准：GSM8K 太难（solve≈8.3%）→ 单步 synth 太易（~85-95%）→ medium(2-3步) 数据。GRPO v1 诚实负结果（math flat ~0.13 / code=0 全程）根因 = base 不会输出 ```python 块，SFT 冷启动已修复。survey1 完整：GLM-5.2(cloud)=74.05% > Qwen3.8-27B=67.09% > Qwen3.5-9B=46.20% > Qwen4-35B=44.30% > MiniCPM5-2B=39.87% > Ministral-3-8B=39.24% > Gemma-4-E4B=34.18% > Qwen3.5-4B=33.54% > Qwen3-4B=15.82% > Mistral-24B=7.0% > Gemma-4-E2B=4.43% > Qwen3.5-2B=3.80% > **MiniCPM5-1B=0.0%(verify)** > Granite-4.2-8B=0%(infra,parser) > Phi-4-mini=0%(infra,parser) > Llama-3.2-3B=0%(infra,sandbox)。pretrain iter≈484k/700k ETA≈2027-01-03。
  - 已完成: P0-P3预备✅;R1-R211✅;A0 5-run✅;A1 5-run✅;**survey1 17模型全部闭合✅**;GLM-5.2 4-run✅(73.42%);**HTML 报告 17 模型最终版✅**;survey2 codegen 9 models done✅; **BaiZe-2B RL smoke test PASSED✅**; **GRPO v1 full 200-step COMPLETED✅（诚实负结果）**; **SFT 冷启动 COMPLETED✅**（1000 合成例，final_loss≈6e-5，ckpt rl_baize2b_runs/baize2b_sft_coldstart/final/）; **SFT 后测基线 COMPLETED✅**（base 24%→SFT 52%，code 5%→85%，McNemar p=0.0125，落盘 rl_baize2b_sft_coldstart_summary.json）; **GRPO v2 on SFT ckpt RUNNING**（PID 849298，GPU4，chat_template 已修）; **DAPO 数据扩 COMPLETED✅**（GSM8K 7473 + MATH 7496，`rl_math_code_data_{gsm8k,math}.jsonl` + `baize_posttrain_rl_math_code_rewards_v2.py` LaTeX verifier）; **DAPO 4 项改进实现+smoke COMPLETED✅**（`baize_posttrain_rl_baize2b_grpo.py` + `--dapo` flags，clip-higher/dynamic-sampling/overlong-filter，smoke cheat=0/48，预注册已写 MEMORY）; **code exec 死循环 hang 修复✅**（wake1750：`_run_code_tests` 加 subprocess 10s 超时，v1+v2 两文件，冒烟 infinite=False）; **三档配对 eval COMPLETED✅**（base 0.22→SFT 0.52→postRL 0.62，McNemar p=0.0059 / 0.0625，落盘 rl_baize2b_math_code_200_summary.json，闭 GRPO v2 实验）; **DAPO medium 二次 OOM 修复✅**（lm_head .float() → `--logits-chunk 1`，重启 PID 1083378）; **中文 HTML 报告✅**（`reports/report_baize2b_rl_math_code_zh.html`，三档正结果+GRPO v1 负根因+双臂进行中，方法探索口径）; **GRPO-G8 medium 下游 eval DONE✅**（overall 0.7182/math 0.705/code 0.85，vs SFT McNemar p=6.98e-11，落盘 rl_baize2b_grpo_g8_medium_downstream_summary.json）; **三路 aggregate 收口✅**（SFT<DAPO<GRPO-G8，52.27%<57.27%<71.82%）; **3-way 全配对 McNemar merge rerun 起跑**（GPU4 PID 1544103，~2h）; **DAPO@200upd 对照臂 起跑**（GPU6 PID 1570233，--total-steps 400 保证 global_step_200 落盘，消「100 vs 200 更新」confound）；**3-way merge rerun summary 落盘✅**（权威全配对 McNemar：SFT 50.91% < DAPO@100upd 56.36% < GRPO-G8 71.82%，均显著，cheat=0/660）；**3-way 对称 200upd 下游 eval DONE✅**（SFT 50.91% < DAPO@200upd 58.64% < GRPO-G8@200upd 71.82%，GRPO-vs-DAPO p=2.4e-6，cheat=0/660，落盘 rl_baize2b_medium_downstream_3way_200upd_summary.json）；**DAPO 复现收口✅**（负结果：DAPO 4 改进未复现 32B 结论，GRPO-G8 反超 +13.2pp，落盘 rl_baize2b_dapo_summary.json + 更新 report §6）；**16:0x/16:3x/16:5x 三令全部闭合✅**。
  - **阻塞**: sandbox .75 HTTP :8652 hung (root-owned, kernel hang >69h). **Infra failure (铁律2)**. Reeval blocked for 8 survey2 models.
  - 下一步: **DAPO vs GRPO 复现已闭合（负结果：GRPO-G8 胜）。16:0x/16:3x/16:5x 三条用户令全部闭合✅。RL 方法探索主线完成（最优 = SFT 冷启动 + 朴素 GRPO-G8）。下一步可选：① 把「SFT+GRPO-G8」有效方法结论沉淀进论文 §5.2/§5.3 草案（方法探索口径，非 EDA-Eval 冻结协议主结果）；② 若需更强 coding，可试在 GRPO-G8 基础上加 code reward 显式训练（当前 RL 只训 math，code 停留 SFT 85%）；③ 等 pretrain 收敛 ckpt（ETA≈2027-01-03）做正式退火→SFT→RL。Sandbox .75 不探测。**
  - GPU 現状: GPU0-3=root SGLang(Qwen3.8-27B TP4 ~44GB/卡) / GPU4=FREE / GPU5=FREE / GPU6=FREE / GPU7=6.2GB(vision)。DAPO@200upd 训练与 3-way eval 均已自然结束。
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
