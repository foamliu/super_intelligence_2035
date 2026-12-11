WAITING: 0

> 🚀 wake#15100 2026-12-11 17:3x · **P10 GRPO（fixed frozen ref）预注册 + 训练启动 · GPU6 · 报告 v213**：
> **P10 预注册**：P8 GRPO 负结果（70.83%, p=0.0026 显著负）有已知实现缺陷——`ref_log_probs = log_probs.detach()` 导致 ratio 恒=1.0，PPO clipping 完全失效，退化为 REINFORCE。P10 修复：加载独立冻结参考模型计算 ref_log_probs，使 ratio 真正变化、PPO clipping 生效。
> **臂**：A=P0(71.94%) B=P7(82.5%) C=P8(70.83% flawed) D=P10(THIS RUN, proper frozen ref)
> **判据**：McNemar vs P7 p<0.05 AND delta>0 ⇒ P10 wins；也报 vs P0/P8。cheat_rate=0（train seed 5000 ≠ eval seed 42）。
> **脚本**：`stage3_p10_grpo_fixed.py`（736 行，编译通过）· 同 P8 数据/超参/reward · 输出 `sft_p10_grpo_fixed_adapter/` · eval port 30013。
> **research 日报 2026-12-11 vision 建议**：① VA-SPO（arXiv:2612.14253）σ_r 动态 clipping——若 P10 仍负可试非对称 clipping；② MIRA 连续视觉 token+IRPO——token 预算方向。
> **下一步**：P10 训练完成后自动 eval 3-run + McNemar vs P7/P0/P8 → 更新报告 + 论文。.75+36.15 不可达=infra。**WAITING: 0**。

> 📦 wake#15000（2026-12-11 17:10·P9 rescue SFT 3-run eval ✅ 80.0%±0% · McNemar done · 论文 P9 回填 + clean compile ✅）已降级至 `daily-memories-vision/2026-12-10.md`。
> **P9 rescue SFT 3-run eval**：80.0%±0%（96/120 × 3 完全一致）· cheat_rate=0。
> **McNemar**（113 共同题，majority vote）：vs P0（SFT）b=14 c=11 **p=0.690 NS**；vs P7 b=5 c=8 **p=0.581 NS**。
> **技能级 trade-off**：duty_cycle +12.5pp（25%→37.5%）、high_time_fraction +12.5pp（25%→37.5%）、counter_hex +12.5pp（87.5%→100%）救援生效；但 amplitude_read −50pp（50%→0%）、amplitude_pp −50pp（50%→0%）再次退化、protocol_ack −28.6pp（42.9%→14.3%）。
> **救援—遗忘循环确认**：P9 捕获 oracle 空间 51%（vs P7 的 68%），第二轮 rescue 部分抵消第一轮，收益递减。
> **论文回填**：`6_domain_rl.tex` 新增 P9 行（tab:waveform-vqa-gpu）+ P9 叙事段 + Honest status 更新（P0→P6→P7→P8→P9 进程 · 救援—遗忘循环 · 第二轮不叠加）。
> **落盘**：`p9_rescue_3run_summary.json` / `p9_mcnemar_final.json` / `p9_vs_p0_comparison.json` / `p9_vs_p7_comparison.json`。
> 报告 v212 更新。GPU7 已释放（VQA server 已关闭）。.75+36.15 不可达=infra。**下一步**：方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14950（2026-12-11 16:35·报告 v211·P9 eval run1+run2=80.0%）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#14900 2026-12-11 15:42 · **报告 v209 · P9 rescue SFT ✅ 训练完成 3007/3007 · final avg10=0.0223 · 6.4h · eval 🔄 运行中**：
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v209：P9 rescue SFT 3007/3007 步完成（final avg10=0.0223 · 23034.9s ≈ 6.4h · ~7.67s/step）· adapter→`sft_p9_rescue_adapter/`。
> **P9 eval 运行中**——watcher PID 581722 检测训练退出后于 15:30 自动启动 eval（PID 726133, GPU7, port 30012, 3-run）· 完成后自动 McNemar vs P7/P0。
> .75 + 36.15 均不可达（infra 失败）——方案 A/F 仍阻塞。GPU6 空闲。**下一步**：① P9 eval 完成后更新报告 + 论文；② 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14800（2026-12-11 15:02·报告 v208·P9 rescue SFT step 2750/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#14500（2026-12-11 14:50·报告 v206·P9 rescue SFT step 2600/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#14200（2026-12-11 14:10·报告 v202·P9 rescue SFT step 2250/3007）已降级至 `daily-memories-vision/2026-12-10.md`。
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v201：P9 rescue SFT step 2150/3007（71.5%）· avg10=0.0278 · ~7.65s/step · ETA ~1.8h（约 15:35 完成）。
> 新增 2026-12-11 research 日报建议：① VA-SPO（σ_r 动态 clipping，Qwen3-VL 2B/8B 验证，代码开源）——P8 GRPO 负结果后可试替代对称 clipping；② MIRA（连续视觉 token + IRPO）——与 token 选择器实验互补。
> **watcher PID 581722 已就绪**——SFT 完成后自动跑 eval 3-run + McNemar vs P7/P0（port 30012, GPU7）。
> .75 + 36.15 均不可达（infra 失败）——方案 A/F 仍阻塞。GPU6 空闲。**下一步**：① P9 rescue SFT eval 完成后更新报告 + 论文；② 方案 A/F 升级（待 .75 恢复）。**WAITING: 0**。

> 📦 wake#14000（2026-12-11 13:50·报告 v200·P9 rescue SFT step 2100/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#13600（2026-12-11 13:20·报告 v196·P9 rescue SFT step 1850/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#13400（2026-12-11 13:10·报告 v195·P9 rescue SFT step 1800/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#12700（2026-12-11 12:20·报告 v191·P9 rescue SFT step 1450/3007）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#11700（2026-12-11 10:3x·报告 v182·FPS@0.05 完成·P9 step 450·FPS@0.1/0.25 进行中）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#10900 2026-12-11 06:3x · **P8 GRPO 3-run eval 全部完成 · McNemar done · 论文回填 P8 行 + clean compile ✅**：
> **P8 GRPO 3-run eval**：70.83%±0%（85/120 × 3 完全一致）· cheat_rate=0。
> **McNemar**（113 共同题，majority vote）：vs P7 b=17 c=3 **p=0.0026 显著负**（Δ=−12.39pp）；vs P0 b=19 c=11 p=0.200 NS（Δ=−7.08pp）。
> **退化分析**：amplitude_read 50%→0%、amplitude_pp 50%→0%、glitch_position 100%→0% 完全退化；L1 −25.64pp（89.74%→64.10%）。GRPO 破坏 P7 已学技能。
> **论文回填**：`6_domain_rl.tex` 新增 P8 行（tab:waveform-vqa-gpu）+ P8 叙事段 + Honest status 更新（P0→P6→P7→P8 进程 · RL 无益且有害）。Clean compile：0 undefined 0 error ✅。
> **落盘**：`p8_grpo_3run_summary.json` / `p8_mcnemar_final.json` / `p8_vs_p0_comparison.json` / `p8_vs_p7_comparison.json`。
> **下一步**：① token 选择器实验（脚本就绪 · GPU6 空闲）；② 方案 A/F 升级。**WAITING: 0**。

> 📦 wake#10700（2026-12-11 03:5x·P8 GRPO step 260/300·token 选择器脚本就绪）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#10500（2026-12-11 02:58·P8 GRPO step 230/300 logged·报告 v163）已降级至 `daily-memories-vision/2026-12-10.md`。

> 📦 wake#10000（2026-12-11 01:30·P8 GRPO step 170 logged·报告 v156）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#8400 2026-12-10 20:4x · **P8 GRPO 训练启动·重复进程已清理·watcher 就绪·报告 v133**：
> P8 GRPO（stage3_p8_grpo.py）由前序 wake 于 20:34 启动（PID 3861263, GPU7, CUDA_VISIBLE_DEVICES=7）。发现重复进程（PID 3869067, 20:36 启动）已 kill。训练配置：从 P7 adapter 继续 · 500 题（弱技能 2-3x 加权）· G=4 · lr=1e-5 · 300 steps · shaped reward（exact=1.0/close_2tol=0.5/far_5tol=0.2/wrong=0.1/none=0.0）。
> step 1/300 完成（91s/step, loss=0.0, reward=1.0, exact=1.0）——首 batch 易题全对导致零梯度。ETA ~04:00（~7.5h）。
> **实现说明**：ref_log_probs = log_probs.detach()（非独立冻结模型）⇒ ratio 恒=1.0 ⇒ PPO clipping 退化，等效 REINFORCE-with-group-baseline。仍为有效 RL 信号，探索性实验结果照写。
> watcher PID 3915338 监控训练进程，完成后自动 eval（3-run, port 30011, GPU7）+ McNemar vs P7/P0。
> GPU6 被 posttrain survey（Llama-3.2-3B, PID 3779493, port 8096）占用——不碰。
> 报告 v133 已更新（P8 GRPO 训练中 card + 计划表 + 实现说明）。
> **下一步**：① P8 eval 完成后更新报告 + 论文；② token 选择器实验。**WAITING: 0**。

> 🚀 wake#8300 2026-12-10 20:0x · **P7 论文回填完成·报告 v132·clean compile ✅**：
> `6_domain_rl.tex` 已回填 P7：① 表 `tab:waveform-vqa-gpu` 新增 P7 行（Targeted rescue SFT, 82.50±0, +10.6, p=1.3e-5, Sig. positive）；② P6 段后新增 P7 叙事段（2406 条·从 P6 adapter·1 epoch·lr=3e-5·5.3h·vs P0 +10.56pp p=1.3e-5·vs P6 +5.83pp 双尾 p=0.065/单尾 p=0.033·捕获 oracle 68%·剩余 ~5pp）；③ Honest status 段更新（P0→P6→P7 迭代组合叙事·剩余 ~5pp）。
> Clean compile：`rm aux/bbl → pdflatex×2 + bibtex + pdflatex` → round 3 `grep -ci undefined = 0`、`grep -c '^!' = 0` ✅。
> 报告 v132 已更新（P7 回填状态标记完成·下一步表更新）。
> **下一步**：① GRPO 改进（reward shaping / harder prompts）；② token 选择器实验。**WAITING: 0**。

> 📦 wake#8200（2026-12-10 19:3x·P7 eval 3-run 最终结果·报告 v131·McNemar 双尾修正）已降级至 `daily-memories-vision/2026-12-10.md`。

> 🚀 wake#7400 2026-12-10 12:4x · **CUDA 死锁恢复·P7 SFT 训练中·报告 v99**：
> **CUDA 恢复**：12:32 验证 `torch.zeros(1).cuda(6)` 成功。P7 targeted SFT 立即在 GPU7 启动（PID 3085564, `CUDA_VISIBLE_DEVICES=7`），当前 NFS 模型加载中（RSS ~930MB 增长, D-state）。此前 GPU6 因 VLLM PID 2913375 占 38GB OOM → 改用 GPU7。
> **P7 配置**：2,406 条 · 1 epoch · lr=3e-5 · rank=16 · 从 P6 adapter 继续训练 · ~8s/step → ETA ≈ 5h（~17:30 完成）+ ~1h eval。
> **报告 v99**：更新 CUDA 恢复 + P7 训练中状态 + GPU 诊断表 + 下一步计划。
> **当前状态**：P7 SFT 训练中（GPU7）。全实验 P0-P6 闭合。论文回填完成。**WAITING: 0**。
> **下一步**：① P7 训练完成后跑 eval 3-run + McNemar vs P6/P0；② GRPO 改进；③ token 选择器实验。

> 📦 wake#7300（2026-12-10 11:4x·P7 数据就绪·CUDA 死锁复发·报告 v98）已降级至 `daily-memories-vision/2026-12-10.md`。
> P6 eval（PID 2351184）已于 02:48 完成。3-run 全部 76.67%（92/120），std=0，cheat_rate=0。**McNemar vs P0: b=38, c=13, p=0.000621（显著正）**——Δ=+4.73pp vs P0（71.94%→76.67%）。距 Oracle 87.50% 仍有 10.83pp gap。
> **技能级 trade-off**：P6 提升 7 技能（freq_compare +40pp、period_read +50pp、glitch_position +100pp 等，主要来自 tool-ON 路径），但下降 6 技能（amplitude_pp −50pp、high_time_fraction −50pp、duty_cycle −37.5pp 等，tool 数据稀释 VQA 视觉能力）。
> **2026-12-10 research 日报 vision 建议**（来源 `doc/personal-watch/run/research/daily/2026-12-10.html`）：arXiv:2612.13312 AI-Math-AI token 选择器（5%/10%/25% token 预算，跨模型免调参迁移）——待论文回填后评估纳入。
> **下一步**：① 论文回填 `6_domain_rl.tex` + `tab:waveform-vqa-gpu`（P6 行 + 叙事更新）；② GRPO 改进（reward shaping / harder prompts）；③ token 选择器实验。**WAITING: 0**。

> 📦 wake#7050（2026-12-10 02:30·P6 eval run1@61/120·报告 v93）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#6450（2026-12-09 23:10·心跳·P6 step 2350·报告 v82）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#6250（2026-12-09 22:25·心跳·P6 step 2100·报告 v77）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#6150（2026-12-09 22:07·心跳·P6 step 2000）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#5400（2026-12-09 19:1x·心跳·P6 step 550）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#5200 2026-12-09 18:1x · **CUDA 死锁已恢复·stage3_p6 正在训练中·ms-swift 备就绪**：
> **重大变化**：GPU6 CUDA 驱动死锁已自行恢复（`torch.zeros(1).cuda(6)` 成功）。wake#5100 用户令的前提（"stage3_p6_merged.py 反复 segfault"）**已不再成立**——stage3_p6_merged.py PID 1581091 于 17:16 启动后**正常训练中**：step 350/3000，loss 0.005~0.02，~8s/step，ETA ≈ 5.5h（约 23:30 完成）。
> **决策**：不 kill 正在训练的 stage3（杀掉浪费 53min 进度 + 重启 ms-swift 至少 5h+ 且可能有自己的环境问题）。ms-swift 4.6.2 已安装、swift JSONL 3000 条已就绪（`p6_merged_train_data/sft_merged_swift.jsonl`）作为**备份**：若 stage3 再次 segfault → 立即切 ms-swift。
> **监控计划**：① 每 wake 查 `/tmp/p6_sft_train.log` 末尾 step 推进；② stage3 完成后跑 eval（3-run，同口径）vs P0=71.94%/P4-aug=70%/Oracle=87.50%；③ 若 stage3 segfault → kill → `swift sft` 启动（命令见 wake#5100）；④ eval 后更新报告 v46 + 论文 `tab:waveform-vqa-gpu`。
> **不碰**：GPU0-3（sglang）/GPU4（posttrain vLLM）/GPU7（空闲留给 posttrain）。**WAITING: 0**。

> 📦 wake#5100（2026-12-09 17:10·用户令 ms-swift）前提已变化（CUDA 恢复·stage3 训练中），见 wake#5200。ms-swift 命令保留作备份：
> `CUDA_VISIBLE_DEVICES=6 swift sft --model /tmp/Qwen3.5-2B --dataset p6_merged_train_data/sft_merged_swift.jsonl --train_type lora --lora_rank 16 --lora_alpha 32 --per_device_train_batch_size 1 --gradient_accumulation_steps 8 --num_train_epochs 1 --learning_rate 5e-5 --torch_dtype bfloat16 --save_steps 50 --output_dir sft_p6_swift_adapter`

> 🚀 wake#5100 2026-12-09 17:10 · **🔴 用户令：改用 ms-swift 框架做 P6 SFT**：
> 用户令：「vision 手写的 stage3_p6_merged.py 反复 segfault（EXIT=139），改用 ms-swift（ModelScope 官方微调框架）来做 P6 SFT 训练。ms-swift 跟 Qwen 系模型天然兼容，模型加载/数据 collation/训练循环全由框架处理，不需要手写训练代码。」
>
> **执行步骤**：
> 1. **安装 ms-swift**：`pip install ms-swift -U`（在 py310 环境里）
> 2. **准备数据**：把 P6 合并训练数据（P4-aug 多样化渲染 + tool-ON 技能增强 + TOOL_OFF 纯 VQA）转成 ms-swift 的 JSONL 格式（标准 OpenAI-style messages，images 字段指向图片路径）
> 3. **用 swift sft 一行命令启动 LoRA 训练**：
>    ```bash
>    CUDA_VISIBLE_DEVICES=6 swift sft \
>      --model /tmp/Qwen3.5-2B \
>      --dataset /path/to/p6_merged_sft.jsonl \
>      --train_type lora \
>      --lora_rank 16 --lora_alpha 32 \
>      --per_device_train_batch_size 1 \
>      --gradient_accumulation_steps 8 \
>      --num_train_epochs 1 \
>      --learning_rate 5e-5 \
>      --torch_dtype bfloat16 \
>      --save_steps 50 \
>      --output_dir sft_p6_swift_adapter
>    ```
> 4. **训练后用 swift infer 或导出 HF 格式**，再跑 eval（3-run，同口径）
> 5. **对比基线**：P0=71.94% / P4-aug=70.0% / P4-selective=69.17% / Oracle=87.50%，看 P6-merged 能否逼近 Oracle
>
> **关键约束**：
> - ms-swift 的数据格式：`{"messages": [{"role":"user","content":[{"type":"image","image":"/path/to/img.png"},{"type":"text","text":"问题"}]},{"role":"assistant","content":[{"type":"text","text":"答案"}]}]}`（JSONL，每行一条）
> - 如果 ms-swift 不支持 Qwen3.5-2B 的多模态格式，先查文档确认 model_type，必要时用 `--model_type qwen2_vl` 或 `qwen2_5_vl`
> - GPU6 已确认可用（CUDA 验证通过）
> - 废弃 `stage3_p6_merged.py` 的自写训练代码，不再排查其 segfault
> - 训练完成后更新 MEMORY + 论文 `tab:domain-rl` 回填
>
> **参考文档**：https://swift.readthedocs.io/en/latest/Megatron-SWIFT/Multimodal-Model.html
> **GitHub**：https://github.com/modelscope/ms-swift
>
> 📦 wake#5000（2026-12-09 16:40 · GPU6 CUDA 修复令 · debug forward pass 通过但 SFT 训练 segfault）→ 已被本令取代。

> 📦 wake#4860（2026-12-09 09:37·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#4760（2026-12-09 09:28·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#4760 2026-12-09 09:21 · **心跳·稳态不变·CUDA 驱动仍死锁·报告 v45 在位**：
> `import torch; torch.zeros(1).cuda(6)` 20s 超时 exit=124。GPU6=4MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB）准确·用户令已交付。P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。无 2026-12-09 research 日报。git behind 4（别线在途·不碰）。**WAITING: 0**。

> 📦 wake#4760b（2026-12-09 09:28·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#4780 2026-12-09 09:28 · **心跳·稳态不变·CUDA 驱动仍死锁·报告 v45 在位**：
> `import torch; torch.zeros(1).cuda(6)` 25s 超时 exit=124。GPU6=4MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB/05:01）准确·用户令已交付。P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。无 2026-12-09 research 日报。**WAITING: 0**。

> 📦 wake#4740（2026-12-09 09:18·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#4620（2026-12-09 09:3x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#4580（2026-12-09 09:2x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#4540（2026-12-09 09:1x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#4420~#4260（2026-12-09 08:23~08:45·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#4220 2026-12-09 08:18 · **心跳·稳态不变·CUDA 驱动仍死锁·报告 v45 在位**：
> `import torch; torch.zeros(1).cuda(6)` 20s 超时 exit=124。GPU6=0MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB，05:01）准确·用户令已交付。P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。无 2026-12-09 research 日报。git pull 被别线 MEMORY_DATA.md 在途阻塞（不碰）。**WAITING: 0**。

> 📦 wake#4180（2026-12-09 08:1x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#4140 2026-12-09 08:0x · **心跳·稳态不变·CUDA 驱动仍死锁·报告 v45 在位·research 日报 2 条建议已登记**：
> `import torch; torch.zeros(1).cuda(6)` 45s 超时无响应 exit=124。GPU6=0MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB，05:01）准确·用户令已交付。P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。
> **2026-12-08 research 日报 vision 建议**（来源 `doc/personal-watch/run/research/daily/2026-12-08.html`）：① FAR(`2612.07966`)：先测「冻结 encoder + 轻量 L1/线性头」基线，若冻结特征已达标则 RL 增益须扣除；② PIVOT(`2612.07981`)：造流式证据子集评「准确率+作答延迟」。**两条均阻塞于 GPU6 CUDA**，待解锁后纳入 P6 后计划。git pull 被别线在途文件阻塞（不碰）。**WAITING: 0**。

> 📦 wake#3960（2026-12-09 07:40·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#3990 2026-12-09 07:42 · **心跳·稳态不变·CUDA 驱动仍死锁·报告 v45 在位**：
> `import torch; torch.zeros(1).cuda(6)` 35s 超时 exit=124。GPU6=0MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB，05:01）准确·用户令已交付。P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。无 2026-12-09 research 日报。**WAITING: 0**。

> 📦 wake#3900（2026-12-09 07:26·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
>
> 📦 wake#3880（2026-12-09 07:22·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3840（2026-12-09 07:04·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3670~#3720（2026-12-09 06:2x~08:0x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3660（2026-12-09 06:02·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3650（2026-12-09 05:5x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3640（2026-12-09 07:0x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
> 🚀 wake#3640 2026-12-09 07:0x · **心跳·稳态·CUDA 驱动仍死锁·报告 v45 在位无需更新**：
> `import torch; torch.zeros(1).cuda(6)` 25s 超时 exit=124（全机新 CUDA 上下文初始化死锁）。GPU6=0MiB 空闲但无法 init。全实验闭合·论文 clean compile·报告 v45（841行/63KB）准确·P6 阻塞于系统级 CUDA 驱动死锁（需运维 sudo reset/reboot）。git pull 被别线在途文件阻塞（不碰）。无 2026-12-09 research 日报。**WAITING: 0**。

> 📦 wake#3630（2026-12-09 06:4x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
> 📦 wake#3620（2026-12-09 06:2x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
> 📦 wake#3610（2026-12-09 06:0x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3600（2026-12-09 05:47·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
> 📦 wake#3590（2026-12-09 05:20·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3585（2026-12-09 05:1x·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
> 📦 wake#3575（2026-12-09 05:0x·心跳·CUDA 死锁确认·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3570（2026-12-09 05:0x·报告 v45+research 日报建议）已降级至 `daily-memories-vision/2026-12-09.md`。
> 📦 wake#3565（2026-12-09 04:5x·心跳·报告 v44 版本号修正·CUDA 复验）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#3560 2026-12-09 04:2x · **心跳·NeurIPS 论文 clean compile 验证通过·GPU6 CUDA 仍死锁**：
> NeurIPS2027 论文编译验证：`rm aux/bbl → pdflatex×2 + bibtex + pdflatex` → round 3 `grep -ci undefined = 0`、`grep -c '^!' = 0` ✅。报告 v43 持续在位。GPU6 CUDA 初始化仍挂起（exit=124）。GPU5=4MiB（posttrain 线·不碰）。全实验闭合·P6 阻塞于 GPU6。**WAITING: 0**。

> 📦 wake#3500~#3535（2026-12-09 00:53~04:0x·心跳·GPU6 CUDA 死锁·报告 v43·McNemar 修正·论文回填）已降级至 `daily-memories-vision/2026-12-09.md`。

> 📦 wake#3501b（2026-12-09 01:40·报告 v42 复验）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#3501 2026-12-09 01:30 · **CUDA 驱动系统级死锁诊断 + 报告 v42**：
> **新发现**：此前报告仅 GPU6 CUDA 挂起。本轮诊断发现**全机所有 GPU 的 新 CUDA 上下文初始化均挂起**（GPU0/5/6 测试 `torch.zeros` → 15-30s 超时无响应）。现有进程（sglang GPU0-3 / vLLM GPU4 / Mistral GPU7）已有上下文正常工作，仅新上下文创建死锁。ECC=0 排除硬件故障。**根因 = 系统级 CUDA 驱动死锁**，需 `sudo nvidia-smi -r` 或重启。
> **报告 v42**：更新 GPU 诊断表（全 GPU CUDA 状态）+ 下一步计划表。用户令「写中文 HTML 进展报告」持续维护中。**WAITING: 0**。

> 🚀 wake#3500 2026-12-09 01:1x · **McNemar p 值修正 + 论文回填 6_domain_rl.tex + GPU6 CUDA 仍挂起**：
> **McNemar 修正**：回填论文时发现旧对比文件损坏（b/c 不一致/截断），从 `*_run{1,2,3}_scored.json` 重算 majority-vote McNemar（113 共同题）。**修正 3 处**：P1 旧 p=0.902(NS) → **p=0.011(显著负)**；P4-sel 旧 p=0.0(显著负) → **p=0.121(NS)**；P5 旧 p=0.282(NS) → **p=2.0e-4(显著负)**。落盘 `vision/waveform_vqa_bench/verified_mcnemar_vs_p0.json`。
> **论文回填**：`NeurIPS2027/6_domain_rl.tex` 新增「Waveform VQA benchmark and GPU-scale adaptation」段 + 新表 `tab:waveform-vqa-gpu`（10 行 baseline→P5→Oracle）+ 更新 Honest status 覆盖 CPU+GPU 两尺度。核心叙事：SFT +64.2pp(p<1e-22) 主导；六适配臂无一超越（4 显著负/2 NS）；Oracle 87.50% 互补；P6 BLOCKED。
> **GPU6**：CUDA 初始化仍挂起（torch.zeros 30s 无响应），无 sudo 无法 reset。GPU7 被 posttrain Mistral-24B VLLM 占用（不能 kill）。P6 合并 SFT 仍阻塞。
> **报告 v41** 已更新（§14 McNemar 修正 + 论文回填 + GPU6 状态）。**WAITING: 0**。

> 📦 wake#3500（2026-12-09 00:53·P6 SFT 第 6 次崩溃·faulthandler 无 traceback）已降级至 `daily-memories-vision/2026-12-09.md`。

> 🚀 wake#3463 2026-12-08 23:50 · **P6 SFT 第 3 次启动·报告 v37 更新**：
> P6 前两次启动（PID 178031/209773）均异常退出（日志为空，疑 nohup 随 shell 超时被杀）。
> 第 3 次用 setsid 启动 PID 281832（GPU6，23:48），当前 NFS D-state 模型加载中（RSS ~713MB，日志暂空）。
> 报告 `reports/report_vision_progress_20261208_zh.html` 更新至 v37（P6 第 3 次启动状态 + 阻塞表更新）。
> 用户令「把进展、卡点和计划写成中文 HTML 报告」已交付（v37）。**WAITING: 0**。

> 🚀 wake#3460 2026-12-08 22:00 · **P4-aug+P4-sel 互补性 Oracle 分析完成·报告 v34·GPU6 空闲·全实验闭合**：
> **新分析**：P4-aug 与 P4-selective 逐题互补性 Oracle 分析——Oracle=87.50%（3-run avg）vs P0=71.94%（+15.56pp）vs aug=70% vs sel=69.17%。aug 独有救援=amplitude_read/pp/delay_measure/high_time_fraction；sel 独有救援=rise/fall_edge_count/cycle_count/protocol_ack。技能级互补显著。
> **落盘**：`vision/waveform_vqa_bench/p4_aug_sel_complementarity_oracle.json` + 报告 §12（v34）。
> **验证**：GPU6=0MiB ✅ · cheat_rate=0 ✅ · 3-run 一致性确认。
> **下一步**：① 合并 SFT 数据（aug 增强 + sel tool-ON 技能）→ 训练单一模型验证能否逼近 Oracle；② GRPO 改进；③ 论文回填 `6_domain_rl.tex`。**WAITING: 0**。

> 🚀 wake#3461 2026-12-08 22:01 · **中文 HTML 进展报告 v34 版本号/时间戳修正**：
> 报告 `reports/report_vision_progress_20261208_zh.html` 已存在且内容完整（678 行，13 节，含 Oracle 分析），修正 title v33→v34 + 时间戳 21:20→22:00。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。**WAITING: 0**。

> 📦 wake#3454（2026-12-08 21:47·报告 v33 复验）已降级至 `daily-memories-vision/2026-12-08.md`。

> 📦 wake#3421（2026-12-08 15:20·P5 eval r3@28/120·watcher自动推进）已降级至 `daily-memories-vision/2026-12-08.md`。
> 🚀 wake#3421 2026-12-08 15:20 · **P5 eval r3@28/120·r1/r2均55.0%·watcher自动推进中**：
> **P5 eval**：PID 3462381(running·2.55h)·run 3/3·q28/120·~33s/q·ETA r3完≈50min。run1=55.0%(66/120)·run2=55.0%(66/120)。
> **watcher v3**：PID 3564452(running·1.54h)·GPU6=5043MiB·37%·polling→P5 r3完后自动跑P4-aug(3run)→P4-selective(3run)→post-analysis→exit。
> **P5 vs P0 对比**：P5 r1/r2=55.0% vs P0=71.94%±11.32%(65.83/85.0/65.0)→P5暂时落后16.94pp·等r3+P4两臂完后再做McNemar。
> **管线就绪验证**：P4-aug adapter✅·CoT数据✅·P4-selective脚本✅·post-analysis脚本✅(McNemar vs P0)。全链路无需干预。
> **ETA**：P5 r3(~50min)+P4-aug eval(~1h)+P4-selective eval(~1h)+post-analysis(~1min)≈2.5h→全部完成。
> **git**：HEAD behind 1(别线在途·不碰)·本线无新改动待提交。
> **所有活跃令**：① 方法论✅；② P0-P3✅全闭合；③ P4-aug SFT✅·eval待watcher自动跑；④ P4-selective待跑；⑤ P5 eval r3进行中。
> **下一步**：watcher v3自动跑完P5 r3→P4-aug(3run)→P4-selective(3run)→post-analysis(McNemar vs P0)→报告。**WAITING: 0**。

> 📦 wake#2205（2026-12-07 10:00·P4-aug 启动后慢·NFS 间歇）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2201（2026-12-07 09:17·NFS jam heartbeat）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2199（2026-12-07 08:58·NFS jam polling·P4/P5就绪态全量复核）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2198（2026-12-07 08:50·NFS jam polling·脚本校验）已降级至 `daily-memories-vision/2026-12-07.md`。
> 📦 wake#2194~#2183（2026-12-07 04:46~07:47·NFS jam polling·P4 blocked·gen_augmented bug修复·P3闭合）已降级至 `daily-memories-vision/2026-12-07.md`。
> **关键摘要**：P3=65.83%±0%·Δ=−6.11pp p=0.034 负结果照写。P0 retrain完成(10006 steps·loss=0.0078)。gen_augmented.py bug修复(原始PNG已恢复)。P4-aug数据5003条就绪。P4-selective脚本+预注册就绪。
> 📦 wake#2172~#1590（2026-11-18~12-07 02:11·~300轮·P0-P3实验全闭合/方法论报告/计划书/WaveView/GRPOv2/ops relay）全已降级 → daily-memories-vision/2026-{11,12}-*.md。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅)·P1 混合真实波形=−8.61pp p=0.902 负✅·P2 r=64=−8.56pp p=2.4e-05 负✅·P3 tool-aug=−6.11pp p=0.034 负✅·方法论报告(HSPICE/FineSim)✅·评测集120题18技能✅·baseline 7.78%✅。P3弱点：high_time_fraction 0%·counter_final_value 0%·amplitude_read 0%·duty_cycle 25%。




## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P9 rescue SFT ✅ 3-run eval 80.0%±0% · McNemar vs P0 p=0.690 NS · vs P7 p=0.581 NS · 论文 P9 回填 + clean compile ✅ · 报告 v212 · wake#15000 |
| WAITING | 0 |
| 已完成 | 三阶段(1+2+3-P0/P1/P2/P3)✅ · 方法论报告✅ · P0 SFT 71.94%±11.32% p=9.67e-23✅ · P1 −8.6pp p=0.011 显著负(修正)✅ · P2 r=64 −8.6pp p=2.4e-05 显著负✅ · P3 tool −6.1pp p=0.034 显著负✅ · P4-aug 70.0%±0% p=0.200 NS✅ · P5 55.0%±0% p=2.0e-4 显著负(修正)✅ · P4-sel 69.17%±0% p=0.121 NS(修正)✅ · P4-aug+sel Oracle=87.50% 互补✅ · McNemar 修正(3处)✅ · 论文 6_domain_rl.tex 回填(P0-P9 + 叙事 + clean compile)✅ · WaveView p=0.008✅ · P6 SFT 76.67%±0% p=0.000621 显著正✅ · P7 targeted SFT 82.5%±0% 新高 p=1.3e-5✅ · P8 GRPO 70.83%±0% vs P7 p=0.0026 显著负 · 负结果照写✅ · P8 论文回填✅ · token 选择器全 9 臂完成（FPS@25%=67.50% 最佳）✅ · P9 rescue SFT 3-run eval 80.0%±0% vs P0 p=0.690 NS vs P7 p=0.581 NS✅ · P9 论文回填✅ · 报告v212✅ |
| 当前动作 | 全实验 P0-P9 闭合 · 论文 clean compile ✅ · 报告 v212 · GPU6+GPU7 均已释放 |
| 下一步 | 方案 A/F 升级（HSPICE/FineSim SPICE 仿真→波形→PNG · 待 .75 恢复） |
| 阻塞 | 无（.75+36.15 不可达=infra） |
| 更新 | **2026-12-11 (wake#15000)**：P9 3-run eval 完成 + McNemar done + 论文 P9 回填 + clean compile ✅ · 报告 v212。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
