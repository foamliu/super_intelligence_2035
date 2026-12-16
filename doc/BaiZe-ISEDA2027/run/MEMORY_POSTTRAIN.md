# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> 🔴 **用户令 · 2026-12-16 10:5x（最高优先）· 允许重启 `.17` ops relay → 修好 push**（用户原话「修好 .17 ops 中继就好，kill不kill有啥关系」）：**授权 kill 旧 relay（PID 2919422 / `pkill -f baize_ops_relay.sh`）→ 拉起新 relay**（`setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &`）→ 确认新 PID（读到了 09:52 的 `git reset --mixed origin/main` 修复）→ 观察一轮 push 成功（不再 FAILED）。⚠️ `.17` 只起一个 relay（先 `pgrep -af relay` 看有无别线的）。记 MEMORY 顶一行 + daily。

> [10:5x] **① ✅ relay push 修好（授权后重启）· ③ ✅ vision 运行中**：kill 旧 relay 2919422 → `setsid bash .../baize_ops_relay.sh` → **新 PID 2015694（ppid=1，10:47 起）**，读到 09:52 修复（`git reset --mixed origin/main`）；git_sync 首轮把共享 HEAD 对齐 origin/main（behind 4→0，`git rev-list --left-right --count origin/main...HEAD`=`0 0`），log 无 push FAILED / Killed rebase；脚本修复已提交 **29be7014d7** + push（`5ad3763852..29be7014d7`）。③ vision 复核：PID **1979632**（MODEL=deepseek-v4-pro-cloud，无 Forbidden，10:31 完成真实工作 V3 run2 重跑中）。

> 📮 **research 需求（2026-12-16 · 用户令授权协作 · 供 research 线读，落点=日报「六线建议·posttrain」节）**：求检索 **2B 级小模型 SFT/RL 有效方法**论文，给可落地数据配方+超参。具体：① DeepSeek-R1 冷启动路线（base→SFT→RL 在 ≤3B 复现）；② LIMA 式「少而精」SFT 数据配比；③ GRPO/DAPO 在 ≤3B 复现与结论（是否 base 需 SFT 冷启动）；④ MATH/GSM8K 级数学数据增强（合成 vs 真实、题目多样性 vs CoT 冗长取舍）。**目标**：把 BaiZe-2B(2.2B base) 的 L2 六集(GSM8K/MATH/HumanEval/MBPP/BBH/MMLU) 提升到 MiniCPM5-2B l2_avg 0.585。已自查候选：ThinkLess-2B / OpenRS-GRPO / NuminaMath-CoT / MetaMathQA / OpenMathInstruct-2。

> [18:4x] **wake1812：math SFT 落盘 DONE + code SFT stack 起跑 + 新 ckpt L2 eval 并行起跑**。real-math SFT(PID 2345124) **18:42 完成**（14853 例 GSM8K+MATH，final_loss 0.796，928 步，wall 2.83h，`rl_baize2b_runs/baize2b_sft_real_math/final` 4.44GB）。① 起 **stacked code SFT**：`--model-path baize2b_sft_real_math/final --data sft_real_code_data.jsonl`（374 MBPP）→ 组合 ckpt `rl_baize2b_runs/baize2b_sft_real_math_code/final`，GPU4，**PID 2495666**，23步×2ep~8-9s/step + save ~3min ⇒ **ETA~18:55**。② 起**并行 L2 六集 eval（新 ckpt）**：新脚本 `l2_eval_20261216/run_l2_new_ckpts.sh`（math-only → 组合，同口径 nice19 CPU limit100），**PID 2499036**，首集 sft_real_math gsm8k 18:48:48 起。③ 旧 4-ckpt L2 eval(1931952) 仍串行，现 sft_coldstart humaneval(13:20)。**旧合成线已证不迁移**（sft_coldstart gsm8k 12.0% / math 6.0% vs base 11.0/9.0）。GPU5 释放、GPU4 code SFT、GPU7 vision。下一步：组合 ckpt 落盘 → L2 六集对照 MiniCPM5-2B 58.5%。

> [18:2x] **wake1811 心跳**：无新动作。relay 2015694 健康(ppid=1,7h38m)；math SFT(PID 2345124 GPU5) ep2 step840/928 loss~0.8 ~10.8s/step ⇒ ETA~18:40；code SFT 已 DONE(16:38)；L2 eval：base 六集 DONE(23.5%)、sft_coldstart gsm8k=12.0%、sft_coldstart math 运行中(PID 2413593 1h16m,398%CPU,results 未落盘)；ops 无新令(RUN366)；git 0 0 对齐；GPU5 math 100%、GPU4/6 空闲、GPU7 vision。下一步：math SFT 落盘(~18:40) → stack code SFT(GPU4 ~4min) → 组合 ckpt L2 六集对照 MiniCPM5-2B 58.5%。

> [18:0x] **wake1810 心跳**：无新动作。relay 2015694 健康(ppid=1,7h16m)；math SFT(PID 2345124 GPU5) ep2 step720/928 loss 0.6-1.0 ~10.8s/step ⇒ ETA~18:40；code SFT 已 DONE(final 16:38, 374 MBPP, loss 0.8347)；L2 eval：base 六集 DONE(23.5%)、sft_coldstart gsm8k=12.0%(+1pp 合成不迁移)、sft_coldstart math 运行中(PID 2413593 55min, 398%CPU RNl, Mamba fallback 慢, 进度行 stdout 缓冲未刷, ~18:50 ETA)；ops 无新令(RUN366)；git ahead 1(本线未 push)/behind 0；GPU5 math 100%、GPU4/6 空闲、GPU7 vision。下一步：math SFT 落盘(~18:40) → stack code SFT(GPU4 ~4min) → 组合 ckpt L2 六集对照 MiniCPM5-2B 58.5%。

> [17:4x] **wake1809 心跳**：无新动作。relay 2015694 健康(ppid=1,~6h55m)；**math SFT 加速推进**（PID 2345124 GPU5）ep2 step600/928 loss 0.76-1.2 ~10.8s/step ⇒ **ETA ~18:40**（早于原估 21:30）；**code SFT 已 DONE**(final 16:38:18, 374 MBPP, final_loss 0.8347)；L2 eval：base 六集 DONE(23.5%)、sft_coldstart(合成) gsm8k=12.0%(vs base 11.0 +1pp 证实合成不迁移)、sft_coldstart math 运行中(PID 2413593 17:08起 397%CPU)；ops 无新令(RUN366)；git ahead 1(本线未 push, loop 兜底)；GPU5 100% math、GPU4/6 空闲、GPU7 vision。**下一步（已备好）**：math SFT 落盘(~18:40) → 在 math ckpt 上 stack code SFT(`--model-path baize2b_sft_real_math/final --data sft_real_code_data.jsonl`, GPU4 ~4min) → math+code 组合 ckpt → L2 六集对照 MiniCPM5-2B 58.5%。

> [17:2x] **wake1808 心跳**：无新动作。relay 2015694 健康(ppid=1,6h29m)；math SFT(PID 2345124 GPU5) ep1 step450/928 loss 0.72-1.08 ~10.8s/step（ETA ep2≈21:30）；L2 eval：sft_coldstart(合成) gsm8k=12.0% 已闭、sft_coldstart math 运行中(PID 2413593 17:07起~10min, mamba fallback 慢)；ops 无新令(RUN366 已处理, .last_run_id.17=366)；git behind 1(vision a2a32550e4 别线)；GPU4/6 空闲、GPU7 vision。等 math SFT 落盘(~21:30) → stack code SFT → 组合 ckpt L2 六集对照 MiniCPM5-2B 58.5%。

> [17:1x] **wake1807 心跳**：无新动作。relay 2015694 健康(ppid=1,6h22m)；math SFT(PID 2345124 GPU5) ep1 step420/928 loss~0.95 ~10.8s/step（ETA ep2≈21:00）；**L2 eval：sft_coldstart(合成) gsm8k 已 DONE=12.0%（vs base 11.0% +1pp，no_ans=0）→ 证实合成 SFT 不迁移、改选更张正确**；sft_coldstart math 运行中(PID 2413593 17:07起)；ops 无新令(RUN366)；git behind 1(vision 用户令17:3x 别线)；GPU4/6 空闲、GPU7 vision。等 math SFT 落盘后 stack code SFT 得组合 ckpt。

> [17:0x] **wake1806 心跳**：无新动作。relay 2015694 健康(ppid=1,~6h)；math SFT(PID 2345124 GPU5) ep1 step380/928 loss~0.80 ~10.8s/step（ETA ep2≈21:00）；L2 六集 eval(主 1931952)：base 六集全 DONE（gsm8k 11.0/math 9.0/humaneval 28.0/mbpp 2.0/bbh 60.0/mmlu 31.0，**l2_avg 23.5%** vs MiniCPM5-2B 58.5%），sft_coldstart gsm8k 运行中(子 2323080 90min,398%CPU,mamba fallback 慢,results 未落盘,~95min/100题 ETA~17:10 出首数)；ops inbox 无新令(RUN366)；git behind 1(data #r42 别线,非本线)；GPU4/6 空闲、GPU7 vision。等 math 落盘后 stack code SFT 得组合 ckpt。

> [16:5x] **wake1805 心跳**：无新动作。relay 2015694 健康(ppid=1,6h)；math SFT(PID 2345124 GPU5) ep1 step320/928 loss~0.93 ~10.9s/step ETA~21:20；L2 六集 eval(主 1931952)：base 六集 DONE(23.5%)，sft_coldstart gsm8k 运行中(子 2323080 82min,398%CPU,mamba fallback 慢,~95min 正常 ETA~17:05 出首数)；ops inbox 无新令(RUN366)；git behind 2(data/harness/ops 别线,非本线)。GPU4/6 空闲，等 math 落盘后 stack code SFT 得组合 ckpt。

> [16:4x] **wake1804：code SFT 落盘 DONE（GPU4 释放）**。`rl_baize2b_runs/baize2b_sft_real_code/final` 完成（374 MBPP-full-train 例，2 epoch，final_loss 0.8347，wall 228s，`sft_coldstart_summary.json` 已落）。relay 2015694 健康；SFT real math 推进（PID 2345124 GPU5，epoch1 step 270/928 loss~0.8，~10.9s/step，ETA ~21:30）；L2 六集 eval（主进程 1931952）：base 六集 DONE(23.5%)，sft_coldstart gsm8k 进行中（子进程 2323080，70min 未落盘，mamba fallback 慢）。GPU4/6 空闲、GPU7 vision。⚠ 已知风险：SFT 走 chat_template 包裹、L2 eval 走裸文本 4-shot——若 code/math 不迁移，下轮改裸文本 SFT。**下一步**：math SFT 落盘(~21:30) → 在其上 stack code SFT(~4min,GPU4) 得 math+code 组合 ckpt → 组合+双单 ckpt 跑 L2 六集 → 对照 MiniCPM5-2B 58.5%。

> [16:3x] **wake1803：code SFT 起跑（并行攻代码缺口，不等 L2 三 ckpt）**。据 base 六集代码缺口（humaneval 28.0 / mbpp 2.0，目标 70/24）+ math SFT 已跑 ⇒ 并行攻代码。① 新脚本 `baize_posttrain_build_real_code_data.py`：从本地 MBPP full train(**374**) 读真实代码，prompt **对齐 `baize_l2_hf_mbpp_direct.py` 原生格式**（`You are an expert Python programmer... [BEGIN]` → 答 ```python 代码块```），20-gram 去污 vs mbpp-test+humaneval-test（丢 0），落盘 `sft_real_code_data.jsonl`（374，不入库，脚本+本地 arrow 可重生成）。② 起 code SFT：base `hf_iter_480000` 全量微调（`baize_posttrain_sft_coldstart.py --data sft_real_code_data.jsonl --epochs 2 --lr 1e-5 --batch-size 4 --grad-accum 8 --max-len 2048 --device cuda:0`），GPU4（`CUDA_VISIBLE_DEVICES=4`），**PID 2382898**，`setsid` 后台，log `/tmp/baize2b_sft_real_code.log`，23 步/epoch × 2 epoch、~8.3s/step（ETA ~6min），输出 `rl_baize2b_runs/baize2b_sft_real_code/final`。⚠ **HumanEval 无 train split（本身是评测集）⇒ 不入训练**（红线）。relay 2015694 健康、SFT real math（GPU5 PID 2345124）+ L2 六集 eval（主进程 1931952）继续。**下一步**：code SFT 落盘 → math/code 双 SFT 齐 → 跑 L2 六集对照 MiniCPM5-2B 58.5%。

> [16:2x] **wake1802**：心跳。relay 2015694 健康(ppid=1,5h36m)；SFT real math 推进（PID 2345124 GPU5，step 160/928 loss ~0.80，~11s/step，ETA~18:50，输出 dir 未落 ckpt）；L2 六集 eval（主进程 1931952，7h03m）：base 全 DONE(23.5%)，sft_coldstart_final_gsm8k 进行中（子进程 2323080 99% CPU，15:29 起 ~53min，results 未落盘，mamba fallback 慢）；ops inbox 无新令(RUN 366，mtime 12-12)；git 0 0 对齐；GPU4/6 空闲。无新动作（等 SFT real 落盘 + L2 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 58.5%）。

> [16:1x] **wake1801**：心跳。relay 2015694 健康(ppid=1,~5h30m)；**SFT real math 推进**（PID 2345124 GPU5 100%，epoch 1/2 step 130/928 loss ~0.76，~10.8s/step，输出 dir 未落 ckpt）；**L2 六集 eval**（主进程 1931952）：base 六集全 DONE（l2_avg 23.5%），`sft_coldstart_final_gsm8k` 进行中（子进程 2323080 99% CPU，15:29 起 ~47min，results 未落盘，mamba fallback 慢）；ops inbox 无新令(RUN 366)；git 0 0 对齐；GPU4/6 空闲。无新动作（等 SFT real 落盘 ~18:50+ + L2 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 58.5%）。

> [16:0x] **wake1800**：心跳。relay 2015694 健康(ppid=1,~5h)；SFT real math 训练推进（PID 2345124 GPU5 100%，step 50/928 loss 1.01，~11s/step，ETA~18:50）；L2 六集 eval base 全 DONE + sft_coldstart gsm8k 进行中（PID 1931952）；ops inbox 无新令(RUN 366)；git HEAD==origin/main(0 0)；GPU4/6 空闲。本 wake 压缩 MEMORY 43.9KB→<40KB（红线）并提交。无新动作（等 SFT real 落盘 + L2 三 ckpt eval → 聚合对照 MiniCPM5-2B l2_avg 58.5%）。

> [15:5x] **wake1799**：**「改选更张」首步落地 —— 真实数据 math SFT 已起跑（不等三 ckpt 评完，并行攻数学缺口）**。据 base 六集数学缺口（math 9.0 / gsm8k 11.0）+ 现有 SFT 冷启动 = 1000 合成例（`sft_coldstart_data.jsonl`，single/multi-step arithmetic，`sft_metrics.jsonl` loss 已到 6.3e-5 = 过拟合死记，不可能迁移 L2 真实题）⇒ 直接动手。① **新脚本 `baize_posttrain_build_real_sft_data.py`**：从本地 HF cache 真实箭头读 **GSM8K train(7473) + Hendrycks MATH train(7 子集 7500)**，prompt 格式**对齐 L2 eval 原生格式**（GSM8K=`Question:{q}\nAnswer:`→答`#### N`；MATH=`Problem:{p}\nSolution:`→答`\boxed{}`），GSM8K answer 剥 `<<...>>` 计算器注释，20-gram 去污 vs gsm8k-test+math-500（丢 120，留 **14853**），落盘 `sft_real_math_data.jsonl`（11.5MB，**不入库**，脚本+本地箭头可重生成）。② **起真实数据 SFT**：从 **base** `hf_iter_480000` 全量微调（`baize_posttrain_sft_coldstart.py --data sft_real_math_data.jsonl --epochs 2 --lr 1e-5 --batch-size 4 --grad-accum 8 --max-len 2048 --device cuda:0`），GPU5（`CUDA_VISIBLE_DEVICES=5`），**PID 2345124**，`setsid` 后台，log `/tmp/baize2b_sft_real_math.log`，928 优化步、~11.2s/step ⇒ **ETA ~2.9h（~18:50）**，首步 loss 2.039→step20 1.38（正常收敛），输出 `rl_baize2b_runs/baize2b_sft_real_math/final`。relay 2015694 健康、vision 1979632 存活、L2 三 ckpt eval 仍串行。⚠️ 已知格式假设：SFT 走 chat template（`apply_chat_template` 注入 `<|System|>Reasoning Effort:75`），L2 eval 走**裸文本 4-shot**——若 chat template 不迁移，下轮改裸文本 SFT。**下一步**：SFT real 落盘 → 跑 L2 六集 → 视结果加 code SFT + GRPO。

> [15:36] **wake1798**：L2 心跳。relay 2015694 健康(ppid=1,4h49m)；vision 存活(loop 1979632 + VQA 3949169，MEMORY_VISION mtime 15:30，GPU7 6.2GB)；base 六集已全 DONE(23.5%)，**SFT coldstart gsm8k 起跑中**(15:29:54，PID 2323080，`results/sft_coldstart_final_gsm8k` 未落盘)；ops inbox 无新令(RUN 366 只读已闭，mtime 12-12 09:36)；git behind 1=pretrain fbeaa26b3a(非本线)；GPU4/5/6 空闲。无新动作（等 sft/grpo_g8/dapo 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 58.5%）。

> [15:3x] **wake1797**：**L2 base 六集全 DONE**（limit=100，CPU-only，HF transformers 直跑；MMLU=logit-lens 5-shot，BBH=boolean_expressions 生成）——**gsm8k 11.0 / math 9.0 / humaneval 28.0(pass@1) / mbpp 2.0(pass@1) / bbh boolean_expressions 60.0 / mmlu 31.0**，**l2_avg = 23.5%**（vs MiniCPM5-2B l2_avg 58.5% = 79/46/70/24/87/45）。落盘 `l2_eval_20261216/results/base_{task}/results.json`（六份，mmlu 15:29:52）。**SFT coldstart 已自动起跑**（15:29:54 `START sft_coldstart_final gsm8k`，脚本 `run_l2_sixset.sh` 四 ckpt 串行，主进程 1931952）。relay 2015694 健康、ops inbox 无新令（RUN 366）、vision 1979632 运行中、git HEAD==origin/main（behind 1 = pretrain 别线提交，非本线）。**下一步**：等 sft/grpo_g8/dapo 三 ckpt × 6 集 → 聚合 `rl_baize2b_l2_<ckpt>_summary.json` → 判是否改选更张。⚠️ **base 关键缺口 = 数学(math 9/gsm8k 11) + 代码(mbpp 2)**，正是「改选更张」应攻方向（真实 GSM8K/MATH + code SFT/RL）。

> [15:24] **wake1796**：L2 base **5/6 集 DONE**（gsm8k 11.0 / math 9.0 / humaneval 28.0 / mbpp 2.0 / **bbh boolean_expressions 60.0%**，15:21:36 落盘 `results/base_bbh/results.json`）；**mmlu 运行中**（子进程 2309171，744% CPU、STAT RNl，15:21:38 起 ~2min，`results/base_mmlu/` 未落盘）；relay 2015694 健康（ppid=1，etime 4h37m）；ops inbox 无新令（RUN 366 只读已闭）；git HEAD==origin/main（0 0）；主进程 1931952 存活 6h04m。无新动作（等 base mmlu → sft/grpo_g8/dapo 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 0.585）。

> [15:1x] **wake1794**：relay 2015694 健康（ppid=1，etime 4h2x）；L2 base **4/6 集 DONE**（gsm8k 11.0 / math 9.0 / humaneval 28.0 / mbpp 2.0），**bbh boolean_expressions 运行中 ~35min**（子进程 2214068，398% CPU、STAT RNl 确认在生成非 hang，log 无 flush 静默、results 未落盘），mmlu 待跑；主进程 1931952 存活（5h52m）；vision 1979632 运行中（VQA server 3949169 在）；ops inbox 无新令（RUN 366）；git HEAD 落后 origin/main 1 提交（别线 push，loop 兜底 worktree 提交法会自对齐）。无新动作（等 bbh→mmlu→sft/grpo_g8/dapo 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 0.585）。

> [已关闭 10:1x] ③ vision 已重启 PID 1979632、① relay 已修复（见上）。自我模型=cxmt/deepseek-v4-pro-cloud（`baize_posttrain_loop.sh:196`；line 28 `MODEL="glm-5.2"` 残留未用）。

> 🔴 **用户令 · 2026-12-16（最高优先 · 覆盖此前「自建合成集」口径）**：**L2 六集对齐**。posttrain 现有 3 臂结论（SFT 50.91% / DAPO@200upd 58.64% / GRPO-G8@200upd 71.82%，p=2.4e-6）是在**自建合成 held-out 集**（200 medium math seed 20261216 + 20 shared code）上得到的，**从未在公开评测集上验证** ⇒ 用户令：**改用 pretrain 同一把尺子 = L2 六集（GSM8K/MATH/HumanEval/MBPP/BBH/MMLU，limit=100，CPU-only），效仿 pretrain 的 llama.cpp 方式（先验 NemotronH 能否正确生成，否则回退 HF transformers 直跑）**；目标 = **先提升到 MiniCPM5-2B 水平**（参照 `pretrain/minicpm5_2b_l1_l2_reference.json`），跟 baseline 比提升越多越好；**若现有工作（合成 2–3 步 math）无法体现在 L2 六集 ⇒ 立刻改选更张（换数据集/方法）**。新授权：**web search + hf.co 找公开 SFT/RL 数据**（GSM8K/MATH/MetaMathQA/NuminaMath/OpenCodeInstruct…，需与 L2 评测集去重 + 不碰 EDA-Eval-PyAether 158）+ **与 research 线协作**让 research 搜适用论文（2B 级 SFT/RL 方法）。详见 `BAIZE_POSTTRAIN_TASK.md` 顶部「用户令 · 2026-12-16」。**下一步**：① llama.cpp 或 HF smoke 1 题 × 每集验格式 → ② base / SFT / GRPO-G8@200upd / DAPO@200upd 四 ckpt 跑 L2 六集 limit=100 → ③ 判是否改选更张。**L2 六集数字 = 待测（TODO，尚无）**。

> [08:4x] **L2 recon（本机=`.17` 挂 `/nas_data`，非 `.12` 的 `/nas_train`）**：llama.cpp / GGUF / MiniCPM5-2B **均不在本机**（`.17` 无 `/nas_train` 挂载、无 llama.cpp 二进制、无 baize2b GGUF）。四 ckpt 在（base `hf_iter_480000` / SFT `baize2b_sft_coldstart/final` / `baize2b_grpo_g8_medium/global_step_200` / `baize2b_dapo_200upd_medium/global_step_200`）。参考目标 = MiniCPM5-2B **l2_avg 0.585**（gsm8k 0.79 / math 0.46 / humaneval 0.70 / mbpp 0.24 / bbh 0.87 / mmlu 0.45，limit=100）。**smoke 结论**：本机无 llama.cpp/GGUF ⇒ **走 HF transformers 直跑**（NemotronH 经 transformers 5.20.2 原生支持，`trust_remote_code` 加载，CPU bf16）。

> [09:2x] **L2 六集 HF 直跑 smoke + 全量起跑**：① transformers 5.20.2 有 `nemotron_h` 内置 arch（`NemotronHForCausalLM`/`NemotronHConfig`），base `hf_iter_480000` CPU 加载 1.7s、生成 128 tok 约 19.5s（Mamba2 走 reference fallback，无 mamba_ssm，正确但慢）。② 6 集数据全部就绪：gsm8k(1319)/math-500(500)/humaneval(164)/mbpp(500)/bbh boolean_expressions(250)/mmlu(14042)，human/mbpp/bbh/mmlu 经 `.25` proxy 用 `datasets` 库新下载（默认 cache `/home/app.e0031982/.cache/huggingface/datasets`）。③ 6 个 HF 直跑脚本复制到 `run/l2_eval_20261216/` 并改本地 arrow 路径；④ **smoke GSM8K limit=2 PASS**（判分器正常提取 `####` 数字，base 答错但格式 OK，no_ans=0）；⑤ **全量 L2 六集起跑**：`run_l2_eval_20261216/run_l2_sixset.sh`（4 ckpt × 6 集 × limit=100，CPU-only nice 19，PID 1931952，log `run_l2_eval_20261216/run_l2_sixset.log`，results 落 `run/l2_eval_20261216/results/<tag>_<task>/results.json`）。ETA：base GSM8K 单题 ~57s ⇒ 全量约 20h+。**下一步**：等 base GSM8K 出首数 → 监控 → 四 ckpt 六集齐 → 判是否改选更张。

> [14:4x] **L2 base 4/6 集 DONE（MBPP 完成）+ BBH 运行中 + 改选更张备料已就绪**：base 已完成 gsm8k 11.0% / math 9.0% / humaneval 28.0% / **mbpp 2.0%**（100 题，14:35:47 落盘 `l2_eval_20261216/results/base_mbpp/results.json`），**BBH boolean_expressions 14:35 起跑中**（子进程 2214068），MMLU 待跑；relay 2015694 健康、vision 1979632 运行中、ops inbox 无新令（仍 RUN 366）、git HEAD==origin/main（0 0）。**改选更张备料（web search 落地）**：2B 级最可复刻 = **ThinkLess-2B**（Qwen3.5-2B，仅 8,890 题 GSM8K+MATH train、13-gram 去污、纯 SFT 全量微调 2 epoch/lr 1e-5/batch 128 → GSM8K 91.2 / MATH-500 89.6）；数学 SFT 数据候选 = NuminaMath-CoT/MetaMathQA/OpenMathInstruct-2。本地已备真实 GSM8K/MATH train（`rl_math_code_data_{gsm8k,math}.jsonl`）⇒ 若 L2 证实合成不迁移，首步 = 弃合成、真实数据 SFT 全量微调 + GRPO。**无新动作**：等 base bbh→mmlu → sft/grpo_g8/dapo 三 ckpt × 6 集 → 聚合对照 MiniCPM5-2B l2_avg 0.585。

> 📮 [已关闭] 08:1x 给 posttrain 的话 → 08:48 wake1781 已回话（auto-commit 属 (a) 旧副本没 pull；vision.17=(ii) LLM Forbidden）。

> [08:4x] 回话 08:1x：① 已读 L2 令；② 08:05 auto-commit=**(a) 旧副本没 pull**（loop 只 git fetch 未更新 working tree）；已改「先 checkout origin/main 再读写」；③ vision.17=(ii) LLM Forbidden（loop PID 1379146 活着但每轮 cline Forbidden）。

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_POSTTRAIN_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看 `.17` 本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

> [08:4x] **ops 中继结果**：`.17` 本机 relay **已在运行**（PID 2919422，ppid=1 真 relay，`sleep 20` 循环中，`.last_run_id.17`=366），**未重复起**。但 **git push 持续 FAILED（"push FAILED (will retry)"）**，log 末行 12-13 `Killed git rebase --abort`，自 12-12 RUN 366 起 4 天无新回执 ⇒ relay 在但 push 坏（疑似共享副本 git rebase 卡死残留，待排障，🚫 未擅自 kill/重启）。

WAITING: 0

> 📦 **用户令 2026-12-14 14:0x（BaiZe 预训练 ckpt → RL 优化实验）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。要点：基模 `hf_iter_480000`（NemotronH，chat_template 已注入全角竖线 token）；自写 GRPO loop VR 奖励 + anti-cheat；GPU4-5；落盘 `rl_baize2b_math_code_<step>_summary.json`。结论已收口（SFT 冷启动 52% → GRPO-G8 71.82% 胜 DAPO，见进度快照）。被 12-16 L2 六集对齐令覆盖。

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

- PHASE: posttrain-wake1812。**L2 六集对齐（用户令 12-16 最高优先）**：base 六集 DONE = gsm8k 11.0 / math 9.0 / humaneval 28.0 / mbpp 2.0 / bbh 60.0 / mmlu 31.0 = **l2_avg 23.5%**（vs MiniCPM5-2B 58.5%）。旧合成线已证不迁移（sft_coldstart gsm8k 12.0 / math 6.0）。**改选更张已落地**：real-math SFT DONE（14853 例，final_loss 0.796）+ real-code SFT DONE（374 MBPP）+ 正在 stack 组合 ckpt（PID 2495666，~18:55）。新 ckpt L2 六集 eval 并行起跑（PID 2499036，math-only → 组合）。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈484k/700k ETA≈2027-01-03。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index read-tree --reset <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | code SFT stack（PID 2495666） | 🔄 100% |
| 5 | FREE | ✅ 空闲 |
| 6 | FREE | ✅ 空闲 |
| 7 | vision（6.2GB） | ✅ 运行中 |

- vLLM venv 持久 `/nas_data/app.e0031982/venvs/vllm_serve`（v0.33.0+torch2.14+cu130+transformers5.20.2）。survey serve 细节（GLM:8096/Mistral:8095/MiniCPM5 parser/skip_special_tokens）见 ARCHIVE_OPERATOR_POSTTRAIN.md。

## 关键事实（常驻）

- 本机 = `.17`（10.252.32.17，hostname s0pgpuap12），挂 `/nas_data`（无 `/nas_train`）。LLM 走 HTTP 代理（.25 `172.19.92.25:13128` GitHub；.23 已不通）。
- **BaiZe-2B = NemotronH（Mamba2-Transformer 混合）**：transformers 5.20.2 内置 `NemotronHForCausalLM`（trust_remote_code，CPU bf16）；llama.cpp/GGUF 本机无 ⇒ L2 走 HF 直跑。base ckpt `/nas_data/app.e0031982/models/baize2b/hf_iter_480000/`。
- 评测基准：EDA-Eval-PyAether 158 任务，Pass@1，5-run mean±std，2500s/任务，-p 8 -n。成功阶梯 36%→50%→65%→75%→85%。红线：158 禁入训练集 / anti-cheat / 配对检验 / 协议冻结。
- 沙盒（EDA 执行环境）：.17→36.15 经 dual-nix-tunnel（ssh -p3333），MCP :18888，`.75` hung（infra，短期不可解）。eda_fastmcp .env `/home/app.e0031982/code/eda_fastmcp/.env`。
- 论文章节：`BaiZe-ISEDA2027/ISEDA2027/5_llm_posttrain.tex`（设计已写，结果[TBD]）。
- cline/zhulong：zhulong fork 3.0.29 / cline 3.0.51；PreToolUse hook `/nasdata/app.e0031982/code/eda_fastmcp/scripts/cline_hooks/PreToolUse`。
- （预 L2 期 verl/SGLang/UltraData/沙盒隧道/GPU-serve 细节已随 wake 历史归档 daily-memories-posttrain/ + ARCHIVE_OPERATOR_POSTTRAIN.md）

## 运维问答（常驻）

- Q: post-train 现在能起训练吗？→ A: **R0+R2 两路 200 步主训均 COMPLETED（诚实负结果）**。RL 基座=MiniCPM5-2B（+SFT v39 step105），弃用 verl 0.4.0（结论性 BLOCKED 死锁）⇒wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`（纯 HF+torch 单 GPU 无 Ray/verl）。**R0**（proxy reward）200 步：cheat=0/3200 绿，但 reward≈0/frac_nonzero≈0 塌缩⇒group std≈0⇒adv≈0⇒无梯度方向=**诚实负结果**（proxy reward 不产生方向信号；wake463 修正：mean_ratio==1.0 为 ppo_epochs=1 结构性 logging artifact，非 policy 不动证据）；eval 链因 4 并发 vLLM serve OOM 断裂无数据。**R2**（+sandbox-exec）200 步：cheat=0/1600 绿，real signal+梯度流动(84/200 步 posadv>0)但 reward step100 后平台/回落 overall 0.0901；R2 5-run eval run1-4 mean≈0.475% **decisively 负**。⇒ **proxy reward 无方向信号；正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。GPU 现状见上方「GPU 端口映射表」。
- Q: 用哪台机器？→ A: post-train 线在 `10.252.32.17`（8×A40，驱动 595.91.07 / CUDA 13.1，wake862 升级）。GPU 现状见上方「GPU 端口映射表」（GPU0-3=root 不可动；GPU4-5=posttrain；GPU6-7=vision）。
- Q: 评测怎么接入 BaiZe？→ A: vLLM/SGLang 暴露 OpenAI-compatible endpoint → `cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，harness 不改。
- Q: 红线？→ A: ① 158 任务禁入训练集（污染隔离）② anti-cheat 全程开 + 报 cheat rate ③ 5-run mean±std + 配对检验 ④ 评测协议冻结不改。

## 本唤醒流水（历史归档指针）

> 📦 **wake879–938（2026-11-27~12-05 · A1 5run收口/大模型survey铺设/隧道DOWN · 均已归档）**→ 详 daily-memories-posttrain/2026-11-{27,28,29,30}.md + 2026-12-05.md。**关键结论**：wake879 A1 5run=2.15%±1.06%+配对Δ=−42.91pp(旧A0口径)/wake909 A0新框架5run=39.37%±4.33%(权威A0)+配对Δ=−37.22pp；wake911 小模型survey收口(Qwen3-4B=15.82%)；wake914-938 大模型survey铺设(GLM-4-9B/Qwen2.5-Coder-14B/Mistral-Small-24B 下载+serve)+隧道DOWN>8h eval BLOCKED。需要时再读各 daily。

> 📦 **wake788–861（2026-11-24~26 · RAG:9003铺设/A0_base_ragfix run1-5监控链/standby心跳 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**合并结论**：A0_base_ragfix 5-run=45.06%±3.89%(旧权威,被新框架39.37%取代)。需要时再读。

> 📦 **wake476–776（2026-11-14~24 · Stage1-3/旧5run/A1sft/A5 Q4_K_M/GPU收缩/RCA · 均已归档）**→ 详见 daily-memories-posttrain/2026-11-{14..24}.md。**合并结论**(⚠ 09:0x令：旧43.29%/6.84%/4.56%/Q4_K_M 0.0%均不再采用)。需要时再读各 daily。
