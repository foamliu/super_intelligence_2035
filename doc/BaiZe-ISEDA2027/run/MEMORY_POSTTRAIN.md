# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

> [01:23] **wake1987 · 心跳（5 任务全健康 · 进展平稳）**：relay **3859513** 活（ppid=1,1d12h）；ops inbox 无新令（RUN 366）；git HEAD behind origin by 2（wake1986 自身 + data#734，工作副本 posttrain 文件 == origin/main）。① **raw SFT (PID 2316845 GPU4)** step **2700/3125**(86.4%,epoch 2/2,loss=0.20-0.37,8.7s/step,ETA~35min~02:00)；② **combined_large 200K SFT (PID 1632592 GPU5)** step **5275/12244**(43.1%,epoch 1/2,loss=0.35-0.97,12.3s/step,ETA~23h~01:00 12-20)；③ **combined_math L2 eval (PID 2165922)**：gsm8k=21/math=13/humaneval=35 DONE，**mbpp 运行中**（PID 2811769, since 01:04, ~19min, CPU nice 19 Mamba2 ref fallback 慢；后续 bbh→mmlu）；④ **wait_raw_sft_then_l2 (PID 2336923)** 活（等 raw SFT 完→自动起 raw_metamath L2 六集）；⑤ **GRPO g6 (PID 2714692 GPU6)** step **87/200**（cheat=0/800 绿，math reward 0-0.31 震荡，**code=0.000 全程**=预期负结果，~47s/step,ETA~1.3h~02:35）；⑥ vision 活（PID 2121613,GPU7 6.2GB）。GPU4=25.5GB@100%/GPU5=41GB@100%/GPU6=26GB@71%/GPU7=6.2GB。**下一步**：等 combined_math mbpp/bbh/mmlu 出齐→raw SFT 完(~02:00)→wait 起 raw_metamath L2→GRPO g6 完(~02:35)→评 GRPO g6 L2→聚合总表。

> [01:16] **wake1986 · 心跳（5 任务全健康 · 进展平稳）**：relay **3859513** 活；ops inbox 无新令（RUN 366）；git HEAD behind origin by 2（pretrain+data 提交，不涉 posttrain 文件；工作副本 posttrain 文件 == origin/main）。⚠️ 共享工作副本 index 有 UU（`MEMORY_PRETRAIN_2B.md` + `daily-memories/2026-12-19.md`，stash-pop 冲突残留，非本线文件不碰）。① **raw SFT (PID 2316845 GPU4)** step **2650/3125**(84.8%,loss=0.17-0.37,8.7s/step,ETA~02:24)；② **combined_large 200K SFT (PID 1632592 GPU5)** step **5250/12244**(42.9%,loss=0.35-0.79,12.3s/step,ETA~01:55 12-20)；③ **combined_math L2 eval (PID 2165922)**：gsm8k=21/math=13/humaneval=35 DONE，**mbpp 运行中**（PID 2811769, since 01:04）；④ **wait_raw_sft_then_l2 (PID 2336923)** 活；⑤ **GRPO g6 (PID 2714692 GPU6)** step **79/200**（cheat=0/800，math reward 0-0.44，code=0 全程，~46.6s/step,ETA~02:51）；⑥ vision 活（PID 2121613,GPU7 6.2GB）。GPU4=25.5GB@90%/GPU5=41GB@100%/GPU6=26GB@71%/GPU7=6.2GB。**下一步**：等 combined_math mbpp/bbh/mmlu 出齐→raw SFT 完(~02:24)→wait 起 raw_metamath L2→GRPO g6 完(~02:51)→评 GRPO g6 L2→聚合总表。

> [01:08] **wake1985 · 心跳（5 任务全健康 · combined_math humaneval=35% NEW）**：relay **3859513** 活（ppid=1）；ops inbox 无新令（RUN 366）；git `0 0` 对齐。① **raw-format SFT (PID 2316845 GPU4)** step **2575/3125**(82.4%,epoch 2/2,loss=0.17-0.59,8.7s/step,ETA~80min~02:25)；② **combined_large 200K SFT (PID 1632592 GPU5)** step **5175/12244**(42.3%,epoch 1/2,loss=0.43-0.79,12.3s/step,ETA~24h~01:15 12-20)；③ **combined_math L2 eval (PID 2165922)**：gsm8k=21.0% ✅, math=13.0% ✅, **humaneval=35.0% ✅ NEW**（+7pp vs base 28%，best after metamath 36%），**mbpp 运行中**（01:04 起，后续 bbh→mmlu）；④ **wait_raw_sft_then_l2.sh (PID 2336923)** 活（等 raw SFT 完→自动起 raw_metamath L2 六集）；⑤ **GRPO g6 on sft_real_math (PID 2714692 GPU6)** step **63/200**（cheat=0/800 绿，reward math=0-0.31 震荡，**code=0.000 全程**=预期负结果），~50s/step ETA~1.9h~03:00；⑥ vision 活（GPU7 6.2GB）。**十 ckpt L2 总表**（l2_avg）：base 23.5 / sft_coldstart 20.7 / grpo_g8 22.7 / dapo 21.0 / sft_real_math **27.0**(最佳) / sft_real_math_code 27.0 / sft_metamath 26.8 / sft_numinamath 26.0 / sft_openmath2 25.3 / sft_combined_math 3/6(gsm8k21/math13/humaneval**35**)（vs MiniCPM5-2B 58.5%）。GPU4=25.5GB@98%/GPU5=41GB@100%/GPU6=26GB@68%(GRPO)/GPU7=6.2GB。**下一步**：等 combined_math mbpp/bbh/mmlu 出齐→raw SFT 完(~02:25)→wait 起 raw_metamath L2→GRPO g6 完(~03:00)→评 GRPO g6 L2→聚合总表。

> [00:12] **wake1979 · GRPO g6 起跑成功（GPU6 已空）**：relay **3859513** 活；git 对齐（HEAD==origin）。① **raw-format SFT (PID 2316845 GPU4)** step **2125/3125**(68%,epoch 2/2,loss=0.24-0.37,8.7s/step,ETA~2.4h~02:30)；② **combined_large 200K SFT (PID 1632592) GPU5** step **4875/12244**(39.8%,epoch 1/2,loss=0.19-0.44,12.3s/step,ETA~25h~01:15 12-20)；③ **L2 eval combined_math (PID 2165922)**：gsm8k=21.0% ✅, math=13.0% ✅, **humaneval 运行中**（PID 2700067, CPU nice 19, Mamba2 ref fallback 慢；后续 mbpp→bbh→mmlu）；④ **wait_raw_sft_then_l2.sh (PID 2336923)** 活（等 raw SFT 完→自动起 raw_metamath L2 六集）；⑤ **GRPO g6 on sft_real_math ✅ 起跑成功**（PID 2714692 GPU6，模型从 `/tmp/baize2b_sft_real_math_local/` local disk 加载~7min NFS rpc_wait 缓慢但最终通过；g=8/batch=2/200step/lr=3e-6/kl=0/temp=0.7，step 3/200 reward=0.06-0.31 math=0.06-0.31 code=0.000 ~44s/step ETA~2.4h~02:30；kill 了冗余 wait_raw_sft_then_grpo.sh PID 2705754 因 GPU6 已空无需等 GPU4）；⑥ vision 活（VQA server GPU7 6.2GB）。GPU4=25.5GB@100%/GPU5=41GB@100%/GPU6=26GB@76%(GRPO)/GPU7=6.2GB。

> 📦 **wake1956–1976（2026-12-18 19:0x~22:53 · 心跳 · 已归档）**→ 要点同上（raw SFT 475→1775 / combined_large 3675→4625 / combined_math gsm8k DONE=21.0%→math 运行中）。

> [09:39] **wake1949 · 心跳**：relay **3859513** 活；ops inbox 仍 RUN 366（无新令）；git `0 0` 对齐。① **OpenMath2 L2 gsm8k=20.0%(20/100) ✅ DONE**，**math 运行中**（PID 1764534，~43min，CPU nice 19，Mamba2 ref fallback 慢；后续 humaneval→mbpp→bbh→mmlu 串行，wait_openmath2 PID 357532 管）；② **combined_math 80K SFT** step **4575/5049(90.6%,epoch 2/2,loss=0.35,10.6s/step,ETA~50min~10:30,GPU4 PID 634181 活)**；③ **200K combined_large SFT** step **675/12244(5.5%,epoch 1/2,loss=0.33,12.3s/step,ETA~39.5h~12-21,GPU5 PID 1632592 活)**。wait_combined_math(PID 638596?)等 combined_math 退出→自动起 combined_math L2 eval。vision 活（loop PID 3457544 + VQA server GPU7 6.2GB）。GPU4=100%/GPU5=100%/GPU6=0/GPU7=6.2GB。**下一步**：等 OpenMath2 五集出齐→combined_math 完(~10:30)→wait 起 combined_math L2 eval→聚合 10+ ckpt 总表。

> 📦 **wake1938–1947（2026-12-18 08:05~09:2x · 心跳流水 · 均已归档）**→ 要点同上（combined 4025→4525 / 200K 200→650 / OpenMath2 L2 gsm8k=20.0% DONE + math 起跑）。

> 📦 **wake1899–1936（2026-12-18 02:0x~07:45 · 心跳流水 · 均已归档）**→ 要点同上（OpenMath2 2675→3100→DONE / combined 3100→3950）。**八 ckpt L2 总表**（l2_avg）：base 23.5 / sft_coldstart 20.7 / grpo_g8 22.7 / dapo 21.0 / sft_real_math **27.0**(最佳) / sft_real_math_code 27.0 / sft_numinamath 26.0 / sft_metamath **26.8**。MiniCPM5-2B 目标线=58.5%。

> 📦 **wake1893–1895（2026-12-18 01:0x~01:2x · 心跳流水 · 均已归档）**→ 要点同上（NuminaMath 6/6 闭 + MetaMath 4/6 BBH running + OpenMath2 1700→1775 / combined 1650→1750）。

> 🔴 **用户令 · 2026-12-16 10:5x（最高优先）· 允许重启 `.17` ops relay → 修好 push**（用户原话「修好 .17 ops 中继就好，kill不kill有啥关系」）：**授权 kill 旧 relay（PID 2919422 / `pkill -f baize_ops_relay.sh`）→ 拉起新 relay**（`setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &`）→ 确认新 PID（读到了 09:52 的 `git reset --mixed origin/main` 修复）→ 观察一轮 push 成功（不再 FAILED）。⚠️ `.17` 只起一个 relay（先 `pgrep -af relay` 看有无别线的）。记 MEMORY 顶一行 + daily。

> 📦 **wake1886–1892（2026-12-18 00:0x~00:51 · 心跳流水 · 均已归档）**→ 要点同上（NuminaMath 逐步收口 6/6 + MetaMath 3/6→4/6 + OpenMath2 1475→1700 / combined 1275→1650）。

> 📦 **wake1886–1891（2026-12-18 00:0x~00:45 · 心跳流水 · 均已归档）**→ 要点同上（NuminaMath 逐步收口 6/6 + MetaMath 3/6 MBPP running + OpenMath2 1475→1650 / combined 1275→1550）。

> 📦 **wake1880–1885（2026-12-17 21:3x~22:28 · 监控心跳 · 均已归档）**→ 要点同上（NuminaMath 3→5/6 + MetaMath 1→2/6 + OpenMath2 1000→1125 / combined 550→750）。

> [10:5x] **① ✅ relay push 修好（授权后重启）· ③ ✅ vision 运行中**：kill 旧 relay 2919422 → `setsid bash .../baize_ops_relay.sh` → **新 PID 2015694（ppid=1，10:47 起）**，读到 09:52 修复（`git reset --mixed origin/main`）；git_sync 首轮把共享 HEAD 对齐 origin/main（behind 4→0，`git rev-list --left-right --count origin/main...HEAD`=`0 0`），log 无 push FAILED / Killed rebase；脚本修复已提交 **29be7014d7** + push（`5ad3763852..29be7014d7`）。③ vision 复核：PID **1979632**（MODEL=deepseek-v4-pro-cloud，无 Forbidden，10:31 完成真实工作 V3 run2 重跑中）。

> 📦 **wake1877–1878（2026-12-17 21:2x · 监控心跳 · 已归档）**→ 要点同上（NuminaMath humaneval + MetaMath math 起跑；OpenMath2 850→900 / combined 375→425）。

> 📦 **wake1874–1876（2026-12-17 20:5x~21:1x · 监控心跳 · 已归档）**→ 要点同上（NuminaMath humaneval + MetaMath math 起跑；OpenMath2 800→850 / combined 275→375）。

> 📦 **wake1859–1872（2026-12-17 17:1x–20:3x · 四臂 SFT/L2 监控 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-17.md`。要点：NuminaMath SFT DONE→L2 gsm8k=22%（+11pp vs base 首强正信号）→ math=13% DONE；MetaMath SFT DONE→L2 gsm8k=22% DONE；OpenMath2+combined 80K SFT 起跑；web research 完成（SFT>RL 对小模型 / concise CoT / question diversity）。

> 🔬 **research 发现（2026-12-17 web search · 2B 级 SFT/RL 方法 · 供后续迭代参考）**：
> - **SLM-Math（1.5B）**：SFT 最大杠杆（+14.2pp GSM8K），GRPO 额外 +2.4pp，agentic solver-verifier 再 +6.4pp。Qwen2.5-Math-1.5B base 65.8%→SFT 81.6%→GRPO 82.4%。**SFT > RL** 对小模型。
> - **Pure RL on small models**：仅对 math-specialized base 有效（Qwen2.5-Math-1.5B）；通用 base 提升有限；0.5B 反降（capacity limit）。BaiZe-2B=通用 base → **必须 SFT 冷启动后再 RL**（与已有结论一致）。
> - **Re-distillation（arXiv:2505.17988）**：RL 训练后的模型生成 SFT 数据 → 仅 SFT 即可达 RL 级性能（Qwen2.5-1.5B + 500 样本≈Instruct 水平）。**潜在路线**：先 RL → 蒸馏 SFT 数据 → 再 SFT。
> - **OpenMathInstruct-2 关键发现**：① concise CoT > verbose（短 40% 的解 +3.9%）；② strong teacher > weak student（+7.8%）；③ SFT 对 ≤20% 低质量数据鲁棒；④ **question diversity 是关键**（1K→6.5K unique = +10.5%）。
> - **CoT-Bridge（浙大）**：修复 CoT 推理链中的「思维跳跃」→ MetaMathQA/NuminaMath SFT +5.87%。
> - **结论**：当前 MetaMathQA+NuminaMath SFT 方向正确；后续可试 ① concise CoT 格式 ② re-distillation ③ CoT-Bridge 修复 ④ OpenMath2 49889 已备料作下轮。

> 📦 **wake1842–1853（2026-12-17 12:3x–16:0x · 双 SFT 起跑→监控→OpenMath2 去污 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-17.md`。要点：MetaMathQA 50K SFT GPU4 + NuminaMath 30K SFT GPU5 双臂并行；OpenMathInstruct-2 50K 下载+去污完成（49889/50000）；L2 eval 脚本就绪。

> 📦 **wake1842–1848（2026-12-17 12:3x–14:5x · 双 SFT 起跑→监控 metamath 800→1750 + numinamath 450→1275 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-17.md`。要点：NuminaMath-CoT 下载去污(859K→30K)起 GPU5 SFT；MetaMathQA 50K SFT GPU4；六 ckpt L2 全闭(base 23.5/sft_real_math 27.0 最佳)；relay push 修好；stray rebase-apply 清理。

> [10:1x] **wake1832 · 六 ckpt L2 全闭 + 起 MetaMathQA 50K SFT**：relay 2015694 健康（ppid=1，~24h，log 0 FAILED）；ops inbox 无新令（RUN 366，mtime 12-12）；git `0 0` 对齐。① **dapo_200upd 六集全闭**：bbh=57.0 / mmlu=24.0 ⇒ **l2_avg=21.0%（-2.5pp vs base，净负迁移）**，与 grpo_g8(22.7%) 一致坐实合成 RL 全负。② **六 ckpt L2 六集总表**（l2_avg）：base **23.5** / sft_coldstart(合成) **20.7**(-2.8) / grpo_g8(合成RL) **22.7**(-0.8) / dapo_200upd(合成RL) **21.0**(-2.5) / sft_real_math **27.0**(+3.5,最佳) / sft_real_math_code **27.0**(+3.5,code中性) ⇒ **改选更张坐实**：真实 math SFT 唯一正杠杆，合成数据/RL 全负。③ **起 MetaMathQA 50K SFT**（GPU4 PID 3490038，2 epoch / 3125 step / lr 1e-5 / 10s/step / ETA ~8.8h）：`sft_metamath_50k.jsonl`（395K→50K subset，20-gram 去污 drop 1034，落盘 `sft_metamath_data.jsonl` 全量 393966 条备用），数据格式对齐 L2 eval（GSM→`#### N`/MATH→`\boxed{}`）。落盘 `rl_baize2b_l2_summary.json`（六 ckpt 全闭）。GPU4=SFT 训练中、GPU5/6 空闲、GPU7 vision。

> 📦 **wake1826–1831（2026-12-17 04:2x–09:3x · dapo/sft_real_math_code 六集逐步收口 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-17.md`。要点：sft_real_math_code 六集=27.0%（code SFT 中性）；dapo 逐步出 bbh57/mmlu24→21.0%（净负）。需要时读 daily。

> 📦 **wake1812–1819（2026-12-16 18:4x–23:3x · 真实 math/code SFT 铺设→L2 迁移确证期 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-16.md`。要点：real-math SFT(14853例 GSM8K+MATH) 18:42 落盘；组合 ckpt `sft_real_math_code/final` stack 起跑落盘；新 ckpt L2 eval(2499036) 起跑；sft_real_math_final gsm8k 14.0%/math 16.0% 落盘确证真实 math SFT 迁移（合成 sft_coldstart 六集全闭=净负迁移）。需要时读 daily。

> 📮 **research 需求（2026-12-16 · 用户令授权协作 · 供 research 线读，落点=日报「六线建议·posttrain」节）**：求检索 **2B 级小模型 SFT/RL 有效方法**论文，给可落地数据配方+超参。具体：① DeepSeek-R1 冷启动路线（base→SFT→RL 在 ≤3B 复现）；② LIMA 式「少而精」SFT 数据配比；③ GRPO/DAPO 在 ≤3B 复现与结论（是否 base 需 SFT 冷启动）；④ MATH/GSM8K 级数学数据增强（合成 vs 真实、题目多样性 vs CoT 冗长取舍）。**目标**：把 BaiZe-2B(2.2B base) 的 L2 六集(GSM8K/MATH/HumanEval/MBPP/BBH/MMLU) 提升到 MiniCPM5-2B l2_avg 0.585。已自查候选：ThinkLess-2B / OpenRS-GRPO / NuminaMath-CoT / MetaMathQA / OpenMathInstruct-2。

> 📦 **wake1794–1811（2026-12-16 15:1x–18:2x · L2 六集 base 收口 + 真实 math/code SFT 铺设期 心跳流水 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-16.md`。要点：base 六集 DONE(23.5%)；sft_coldstart(合成) gsm8k 12.0%/math 6.0% 证实不迁移；改选更张=真实 math SFT(14853例)+code SFT(374 MBPP) 起跑至落盘。需要时读 daily。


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

> 📦 **wake1749–1779（2026-12-15 10:0x~12-16 04:4x · DAPO 实现/medium 双臂/3-way eval 收口 · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-{15,16}.md`。要点：DAPO 4 改进实现（Clip-Higher/Dynamic Sampling/Token-level PG/Overlong filter）；两次 OOM 修复（log_softmax bf16 / lm_head chunked-logits）；medium 双臂 DONE（GRPO-G8 cheat=0/1600 / DAPO cheat=0/2512）；3-way 对称 200upd eval 收口 SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（全配对 McNemar p≤2.4e-6）；**DAPO 4 改进在 2.2B 未复现 32B 结论**。预注册判据见原文。

> 📦 **wake1745–1748（2026-12-14 16:0x~12-15 09:5x · SFT 冷启动完成+后测基线+GRPO v2 起跑+数据扩 GSM8K/MATH · 均已归档）**→ 原文迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 冷启动期 wake 流水」。要点：SFT 冷启动完成（base 24.0%→SFT 52.0% McNemar p=0.0125，code 5%→85%，cheat=0/100）；GRPO v2 on SFT ckpt 起跑（code reward 持续=1.0，修复 v1 code=0 根因）；DAPO 数据扩 GSM8K(7473)+MATH(7496)+reward_fn v2（LaTeX 路径）。GSM8K 数据后续发现对 2.2B 太难（solve≈8.3%）→ wake1755 改用可解合成数学。

> 📦 **wake1700–1744（2026-12-13 23:1x~12-14 14:2x · BaiZe-2B RL 起跑 + sandbox .75 hung 期 · 均已被 wake1745+ 取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`「归档：BaiZe-2B RL 探索期 wake 流水」。要点：BaiZe-2B 模型验证 + RL 三脚本建 + GRPO v1 full 200-step RUNNING(PID 4184747)；sandbox .75 自 12-12 16:20 起 hung（>69h kernel hang，需 root/IPMI，infra 铁律2）；survey2 9 codegen done 全 block；GLM-5.2 rerun4=73.42%；survey1 17 模型闭合。

> 📦 **用户令 2026-12-11 17:0x（survey 补 9 模型 + 反欺诈 V1-V5 协议）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。结论：survey2 9 模型 codegen 全完成、survey1 17 模型闭合、MiniCPM5-1B 造假 verify=0.0%、eval 因 sandbox .75 hung blocked（infra）。反欺诈协议 V1-V5 详见 archive。

> 📦 **survey 期 wake 流水（wake882–1488 · 均已被取代）**→ 原文已迁 `daily-memories-posttrain/2026-12-15.md`（含 A0/A1 收口、skip_special_tokens fix、survey 17+14 模型、GLM-5.2 方差根因、MiniCPM5-1B 造假 verify）。需要时读该 daily 或各 12-{05..10}.md。

> 📦 **用户令 2026-11-28 09:0x（A0/A1 口径定案）· ✅ 已闭合** → 原文迁 `ARCHIVE_OPERATOR_POSTTRAIN.md`。结论：**A0 = A0_base_ragfix = 45.06%±3.89%**（5-run 权威，has-RAG）；A5→改名 A1（Qwen3.5-2B 同口径）；原 A1=SFT v39 step105→改名 A1sft（4.56% 不再采用）；早先 3.04%/6.84%/43.29% 全部作废。

> 📦 **预注册(2026-11-20)+A0_base_ragfix(✅ 收口 wake842)+wake871-873(11-28)+llama.cpp(11-23) · 均已归档**→ 要点：A0_base_ragfix 5-run=45.06%±3.89%(权威,has-RAG); A1=2.15%±1.06%(Qwen3.5-2B); A1sft=4.56%(SFT v39,不再采用); 旧 43.29%/3.04%/6.84% 不再采用; B1-B5 验收全过; cline_mcp_settings.json HOME-wipe 已修. 详 daily-memories-posttrain/2026-11-{20..30}.md.

> 📦 **wake507–776 闭块合并（2026-11-14~24 · Stage1-3/旧5run/GPU收缩/A1sft/A5 Q4_K_M/llama.cpp/RCA/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{14,16,17,20,23,24}.md + 下方流水 wake476-776/wake788-861 块。**关键结论**(⚠ 09:0x 令：旧 6.84%/4.56%/Q4_K_M 0.0% 不再采用)：wake628 旧5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；wake637 GPU 收缩到 4-5；wake632 clean_5run guard exit 7；wake634 kill_gpu_serve child-PID bug 修复；wake734 三条令恢复+A0深度报告；wake744 v3 server THROUGHPUT-INFEASIBLE 停跑；wake760 llama.cpp Q4_K_M run1=0.0%(禁配对)；wake745 A0报告独立复算 byte-identical；wake752 agentic 轨迹收割25条(🔴禁入SFT,仅行为模板参考)；llama.cpp CPU 测速 FEASIBLE(132.52 tok/s,被 vLLM fp16 取代)。需要时再读各 daily。

## 进度快照

- PHASE: posttrain-wake1985。**L2 六集对齐（用户令 12-16 最高优先）**：**十 ckpt L2 总表**（l2_avg）：base **23.5** / sft_coldstart(合成) **20.7**(-2.8) / grpo_g8(合成RL) **22.7**(-0.8) / dapo_200upd(合成RL) **21.0**(-2.5) / **sft_real_math(真实 GSM8K+MATH 14853) 27.0**(+3.5,最佳) / sft_real_math_code(+374 MBPP) 27.0(+3.5) / sft_numinamath(30K) 26.0(+2.5) / **sft_metamath(50K) 26.8**(+3.3) / sft_openmath2(50K) **25.3**(+1.8,6/6闭) / sft_combined_math 3/6(gsm8k=21/math=13/**humaneval=35**=+7pp vs base,mbpp/bbh/mmlu running)（vs MiniCPM5-2B 58.5%）。**改选更张坐实：真实 math SFT 唯一正杠杆；合成数据/RL 全负**。**SFT 进展**：① raw-format SFT (MetaMathQA 50K raw completion) GPU4 PID 2316845 step 2575/3125(82.4%) loss=0.17-0.59 ETA~02:25 12-19；② combined_large 200K SFT GPU5 PID 1632592 step 5175/12244(42.3%) loss=0.43-0.79 ETA~01:15 12-20；③ combined_math 80K SFT DONE，L2 eval rerun 中（gsm8k=21/math=13/humaneval=35 DONE, mbpp running, PID 2165922）；④ wait_raw_sft_then_l2 PID 2336923 活(等 raw SFT 完→自动起 raw_metamath L2)；⑤ **GRPO g6 on sft_real_math** GPU6 PID 2714692 step 63/200（cheat=0/800,math reward 0-0.31,code=0 预期负）~50s/step ETA~03:00。落盘 `rl_baize2b_l2_summary.json`。
- PREV PHASE: **DAPO vs GRPO 收口（对称 200upd · 负结果）**：SFT=50.91% < DAPO@200upd=58.64% < GRPO-G8@200upd=71.82%（GRPO-vs-DAPO p=2.4e-6，cheat=0/660）⇒ DAPO 4 改进在 2.2B 未复现 32B 结论，朴素 GRPO-G8 最优。落盘 rl_baize2b_dapo_summary.json。
- survey1 17 模型 + survey2 9 codegen 已闭（eval 因 sandbox .75 hung 阻塞=infra）。pretrain iter≈484k/700k ETA≈2027-01-03。
- git 铁律(condensed): ⚠ NFS stale-ref：fetch 后绝不用符号 ref origin/main read-tree，用显式 hash；工作树 NFS 巨大，pull --rebase/reset --mixed hang D-state ⇒ 纯对象库提交法（temp-index read-tree --reset <hash>→hash-object→update-index 仅本线→write-tree→commit-tree→update-ref→push）+verify diff 只含本线；push 前重 fetch 用最新 origin。提交前缀 posttrain；不用 -A，用 git add -- 本线路径。
- 🔧 fixes(condensed): verl0.4.0 GRPO 结论性 BLOCKED(死锁)→自写单进程 GRPO loop；SDPA patch；R2 OOM=--batch-prompts 1；kill_gpu_serve child-PID bug 已修。

## GPU 端口映射表（.17 · 8×A40 · 驱动 595.91.07/CUDA 13.1）

| GPU | 用途 | 状态 |
|:--:|:--|:--|
| 0-3 | root SGLang Qwen3.8-27B TP4（🚫不可动） | ✅ root |
| 4 | raw-format SFT (PID 2316845) step 2575/3125 (82.4%) loss=0.17 | ✅ 训练中 |
| 5 | combined_large 200K SFT (PID 1632592) step 5175/12244 (42.3%) loss=0.43 | ✅ 训练中 |
| 6 | GRPO g6 on sft_real_math (PID 2714692) step 63/200, math reward 0-0.31, code=0 | ✅ 训练中 |
| 7 | vision VQA (PID 3949169, 27.3GB@72%) | ✅ vision 在用 |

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
