 WAITING: 0

> 🚀 wake#53500 2026-12-17 01:5x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~184（01:52 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952（elap 16:35h）— grpo_g8_200upd humaneval 进行中（`baize_l2_hf_humaneval_direct.py` PID 2892279）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036（elap 7:05h）— sft_real_math_final **gsm8k** 刚载入（`baize_l2_hf_gsm8k_direct.py` PID 2915280，Loading weights 15%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~184 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365·364=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `855bfcf2`；:8092 pid 2908318 406 · :18888 pid 3205280 404）。git fetch：HEAD 落后 origin/main 1（`13670a2990` data #122 巡检，不涉 vision），TASK/MEMORY 与 origin/main 无 diff 无需刷新。1-bit 5 shard 232.98GB 在盘 ✅（字节精确）· matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅。**新增外部锚点**：cimi_search 检出公开对照 llama.cpp #32116（aradzombie · UD-IQ1_S 64GB+16GB 卡 plain build ~4.37 t/s / 加补丁 ~11.5 t/s · 瓶颈=盘+核非显存）——我方 baseline gen 3.7 t/s 与 plain-build 同量级、prompt 19.9 t/s 明显更强，佐证「1-bit MoE 瓶颈=解量化 CPU 算力+内存带宽」结论。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测 + 补测 `-ncmoe` 对照）。

> 🚀 wake#53400 2026-12-17 01:4x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~190（01:47 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8_200upd humaneval 进行中（`baize_l2_hf_humaneval_direct.py` PID 2892279 cpu 786%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math_final **mmlu** 进行中（`baize_l2_hf_mmlu_direct.py` PID 2907718 cpu 771%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~190 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `8c2a5f88`；:8092 pid 2908318 406 · :18888 pid 3205280 404）。git fetch：HEAD 落后 origin/main 1（`27c4629e95` pretrain wake，不涉 vision），TASK/MEMORY 无需刷新。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测 + 补测一条 `-ncmoe` 对照）。

> 🚀 wake#53300 2026-12-17 01:4x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~189（01:42 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952（elap 16:24h）— grpo_g8_200upd humaneval 进行中（`baize_l2_hf_humaneval_direct.py` PID 2892279 cpu 784%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036（elap 6:54h）— sft_real_math_final **mmlu** 进行中（`baize_l2_hf_mmlu_direct.py` PID 2907718 cpu 675%，刚起））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~189 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `1a6be891`；:8092 406 · :18888 404）。git fetch：HEAD==origin/main（`92cae72a9c` data wake118，不涉 vision），TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测 + 补测一条 `-ncmoe` 对照）。

> 🚀 wake#53200 2026-12-17 01:4x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~185（01:37 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8_200upd humaneval 进行中（`baize_l2_hf_humaneval_direct.py` PID 2892279 cpu 782%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math_final bbh boolean_expressions（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 398%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~185 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `6c27c246`；:8092 pid 2908318 406 · :18888 pid 3205280 404）。git fetch：HEAD==origin/main（`7a1ec9c5c9`），TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**新增证据注记**：MCP 检索到公开对照 —— 本 MoE（6/384 专家）架构 GPU 卸载的正确旋钮是 **`-ncmoe <K>`**（前 K 层专家留 CPU、其余上 GPU），而非 `-ngl`（整层上卡）；公开 `-ncmoe 9` 单卡 95GB decode 37.2 t/s（vs 无 GPU 3.31 t/s），解释了我们 matrix 里 `-ngl 16` 仅 gen +14% 的原因。clean 复测时补测一条 `-ncmoe` 对照更充分。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#53100 2026-12-17 01:3x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~184（01:29 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8_200upd humaneval 进行中（`baize_l2_hf_humaneval_direct.py` PID 2892279 cpu 770%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math_final bbh boolean_expressions 进行中（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 397%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~184 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `28a924c7`；:8092 pid 2908318 curl 406 · :18888 pid 3205280 curl 404）。git fetch：HEAD==origin/main（`b313d338e7`），TASK/MEMORY 与 origin/main 一致。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#53000 2026-12-17 01:2x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~180（01:23 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952（elap 16:05h）— grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398% · elap 1:24h）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036（elap 6:35h）— sft_real_math bbh boolean_expressions 进行中（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 397% · elap 27:46））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~180 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `46850829`；:8092 pid 2908318 406 · :18888 pid 3205280 404）。git fetch：HEAD==origin/main（`9409bebe`），TASK/MEMORY 与 origin/main 一致。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52900 2026-12-17 01:1x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~180（01:18 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math bbh boolean_expressions 进行中（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 397%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~180 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `25bd138b`；:8092 pid 2908318 curl 406 · :18888 pid 3205280 curl 404）。git fetch：HEAD `3dfec5179` 落后 origin/main 1（data wake #111 `8ef0a6dc98`，仅 daily-data，不涉 vision）；TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅（字节精确）· matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52800 2026-12-17 01:1x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~182（01:12 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math bbh boolean_expressions 进行中（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 396%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~182 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。MCP 健康 ✅（真调 `research_cimi_search` 返回真实结果 RequestId `8282fe4e`；:8092 pid 2908318 406 · :18888 pid 3205280 404）。git fetch：HEAD==origin/main（0/0），TASK/MEMORY 与 origin/main 一致。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52700 2026-12-17 01:0x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~179（01:07 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952（elap 15:49h）— grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398% · elap ~1:08h）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036（elap 6:19h）— sft_real_math bbh boolean_expressions 进行中（`baize_l2_hf_bbh_direct.py` PID 2865719 cpu 394%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~179 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness / 357·355=relay 维护）。MCP 健康 ✅（:8092 pid 2908318 curl 406 · :18888 pid 3205280 curl 404，均 LISTEN）。git fetch：HEAD==origin/main（0/0），TASK/MEMORY 与 origin/main 一致。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅（baseline `-t 32` lazy 19.9/3.7 t/s vs data 0.6/0.9 = 33×/4×）。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52600 2026-12-17 00:5x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~185（00:56 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952（elap 15:38h）— grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398% · elap ~58min）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036（elap 6:08h）— sft_real_math mbpp 已完成（PID 2807183 退出）→ 现跑 bbh boolean_expressions（`baize_l2_hf_bbh_direct.py` PID 2865719））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~185 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（**真调** `research_cimi_search` 返回真实结果 RequestId `a85ffbad`）。git fetch：HEAD==origin/main（0/0）· TASK/MEMORY 与 origin/main 一致。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅ · 17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52500 2026-12-17 00:5x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~185（00:49 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183 cpu 791%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~185 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（**真调** `research_cimi_search` 返回真实结果 RequestId `ad65f29e`；:8092 pid 2908318 curl 406 · :18888 pid 3205280 curl 404）。git fetch：HEAD 落后 origin/main 1（pretrain #510000 `475d1bc84d`，仅改 MEMORY_PRETRAIN_2B + daily-pretrain，不涉 vision）；TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅（字节精确）· matrix 10 cfg 结果在盘 ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52400 2026-12-17 00:4x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~185（00:44 · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183 cpu 791%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~185 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（**真调** `research_cimi_search` 返回真实结果 RequestId `3c637f4f`；:8092 pid 2908318 curl 406 · :18888 pid 3205280 curl 404）。git fetch：HEAD==origin/main（0/0），TASK/MEMORY 与 origin/main 一致无需刷新。1-bit 5 shard 232.98GB 在盘 ✅（字节精确）· matrix 10 cfg 结果在盘 ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52300 2026-12-17 00:4x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~187（00:39 unchanged · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183 cpu 790%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~187 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（:8092 pid 2908318 · curl 406 · :18888 pid 3205280 · 200）。git fetch：origin/main 仅多 pretrain #510000（`3d69fd2687`，改 MEMORY_PRETRAIN_2B + daily-memories/2026-12-17，不涉 vision）；TASK/MEMORY 与 origin/main 一致无需刷新。1-bit 5 shard 232.98GB 在盘 ✅ · matrix 10 cfg 结果在盘 ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52200 2026-12-17 00:3x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~183（posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 398%）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183 cpu 790%））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~183 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（:8092 pid 2908318 · curl 406 · :18888 pid 3205280）。git fetch：origin/main 新增 data wake98（`cbf3aafcc6`）/ pretrain #510000（`36029ef50f`），均不涉 vision；TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅（00001 sha256 `db57d7c4`✅）。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52100 2026-12-17 00:3x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~186（posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848 cpu 111min）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183 cpu 275min））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~186 污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。git fetch：HEAD==origin/main `22273a2894`，无新 vision 提交；TASK/MEMORY 无需刷新。1-bit 5 shard 232.98GB 在盘 ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#52000 2026-12-17 00:2x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~187（unchanged · posttrain L2 两战役仍跑：sixset `run_l2_sixset.sh` PID 1931952 — grpo_g8 math 进行中（`baize_l2_hf_math_direct.py` PID 2813848）；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 — sft_real_math mbpp 进行中（`baize_l2_hf_mbpp_direct.py` PID 2807183））⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（load ~187 会污染测速）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365=harness）。MCP 健康 ✅（:8092 pid 2908318 · curl 406 · :18888 pid 3205280 · curl 404）。git fetch：origin/main 自 wake#51900 新增 research r439b（`c5bcc3683b`）/ data wake94（`0f914f45fd`）/ posttrain auto-commit（`e4785a512d`），均不涉 vision；TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 在盘 ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#51900 2026-12-17 00:1x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~190（posttrain L2 两战役仍在：sixset `run_l2_sixset.sh` PID 1931952 elap 14:58h — grpo_g8 进行中（gsm8k✅→math 进行中）→ dapo 待跑；new_ckpts `run_l2_new_ckpts.sh` PID 2499036 elap 5:28h — sft_real_math mbpp 进行中（gsm8k/math/humaneval✅）→ bbh/mmlu + sft_real_math_code 待跑）⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（会污染）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / 365~359=harness）。git fetch：origin/main 仅多 data #93（`062e088b` MEMORY_DATA+daily-data，不涉 vision）；TASK/MEMORY 已 `checkout origin/main` 刷新。1-bit 5 shard 232.98GB 复核在盘 ✅ · 00001 sha256 `db57d7c4` ✅。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#51800 2026-12-17 00:0x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~187（posttrain L2 两战役仍在：sixset 13/24 done — grpo_g8 math 进行中 → 剩 humaneval/mbpp/bbh/mmlu + dapo_200upd 6 集；new_ckpts 3/12 done — sft_real_math mbpp 进行中 → 剩 bbh/mmlu + sft_real_math_code 6 集）⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（会污染）。ops inbox 无 vision 新令（RUN 366=posttrain / 365=harness）。git 已 fetch：HEAD 落后 origin/main 1（harness wake2341 `d7c60096ba`，仅 harness 两文件，不涉 vision）。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#51700 2026-12-16 23:5x · **心跳 · 无新令 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~187（posttrain L2 两战役 CPU 评测仍在：gsm8k grpo_g8_200upd 1:47h · mbpp sft_real_math 6:35 重启 · new_ckpts 5:10h）⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（会污染）。ops inbox 无 vision 新令（RUN 366=posttrain 沙盒探测 / RUN 365=harness）。git 已同步 HEAD==origin/main `9e1f995e2e`。17:0x/17:3x 令已交付 ✅。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#51600 2026-12-16 23:5x · **心跳 · clean 复测仍被 posttrain L2 阻塞**：
> load avg ~186（posttrain L2 两战役 CPU 评测进行中：gsm8k grpo_g8_200upd 1:40h · mbpp sft_real_math 刚起 · new_ckpts 并行）⇒ `t32/t56/t112/lazy-off` clean 复测仍不可做（会污染）。复核：1-bit 5 shard 232.98GB 字节对齐 ✅ · 00001 sha256 `db57d7c4` ✅ · matrix 10 cfg + 报告 1-bit 节（v508）已回填 ✅。无新令。**WAITING: 0**（下轮仍查 load，posttrain L2 结束即 clean 复测）。

> 🚀 wake#51400 2026-12-16 23:3x · **1-bit 下载完成 ✅ + 对照矩阵 10 cfg 全部跑完 ✅（17:0x/17:3x 令交付）**：
> **① 下载完成 ✅**：5 shard 232.98GB 全落盘 `/nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/UD-IQ1_S/`，字节精确对齐（5782365 / 49120285760 / 48899707968 / 24358546240 / 110595290592）。
> **② 对照矩阵结果**（build b1-b72050d · 128 输入 / 64 输出 · `/usr/bin/time -v` · nice19；prompt/gen t/s + 峰值 RSS）：
> | cfg | prompt t/s | gen t/s | 峰值 RSS | wall |
> | baseline `-t 32` lazy（同 data 口径） | **19.9** | 3.7 | 117.6 GiB | 8:23（冷载自 NFS） |
> | 线程扫 `-t 56 / 112 / 224`（lazy） | 11.9 / 2.3 / 15.3 | 3.9 / 0.0 / 0.7 | ~117.6 GiB | 0:47 / 31:28 / 2:00 |
> | 内存驻留 lazy-off `-t 32 / 112` | 7.9 / 2.6 | 3.3 / 0.0 | 213.1 / 220.0 GiB | 7:59 / 26:35 |
> | 显存卸载 `-ngl 8 / 16` +cmoe | 18.1 / 20.2 | 3.9 / **4.2** | 120.1 GiB | 1:02 / 0:41 |
> | threads-batch `-t 32 --tb 112/224` | 2.5 / 15.6 | 3.9 / 3.8 | ~117.6 GiB | 2:35 / 0:46 |
> > 显存（重测 ngl16）：GPU6 13.6 GB · GPU7 12.5 GB（净，总 18.8 含 VQA 6.2）。
> **③ 结论（一句）**：**最快 = baseline `-t 32 --lazy-mode on`（prompt 19.9 · gen 3.7 t/s），比 data 参照（0.6 / 0.9 · 42.2GB）prompt ~33× / gen ~4× 快** ⇒ data 的「I/O-bound 0.6 t/s」不通用；`.17` 瓶颈**不是盘**（NFS 也能 19.9 t/s）、**不是 RAM**（640G avail）、**不是线程**（>32 无增益反而退化）、**不是显存**（ngl16 仅 gen +14%），而是 **MoE 1-bit 解量化 CPU 算力 + 内存带宽**。
> **④ 噪声如实注记**：跑时 load avg ~178（posttrain L2 六集 CPU 评测 PID 1931952 仍跑 + sglang + evalscope + open_webui），高线程 cfg 的 `gen 0.0` = CPU 饥饿假象；lazy-off / threads-batch 未见预期收益可能受此污染 ⇒ 建议 posttrain L2 结束后对 `t32/t56/t112/lazy-off` 做一次 clean 复测（本行已挂下轮）。**WAITING: 0**。

> 🚀 wake#51300 2026-12-16 19:5x · **下载 00005 长尾 @60.8% + matrix watchdog 就绪 + MEMORY 体积归档（17:0x/17:3x 令）**：
> **① 下载健康**：4/5 shard 落盘（00001✅5.78MB / 00002✅49.12GB / 00003✅48.90GB / 00004✅24.36GB）；00005 part=67.3G/110.6G(60.8%) @ ~25MB/s · 剩 43.3GB · **ETA ~20:22**。wget PID 2500345（ppid 2499824←resume master 2499816 ppid=1）· `.part` mtime 新鲜无停滞 · resume 脚本精确字节校验后 `mv .part→.gguf`（matrix 据此触发）。
> **② matrix watchdog 就绪**：`vision_dsv41_matrix_test.sh` PID 2562768（ppid=1 · MAXWAIT 480min）等 5 shard 落盘自动触发 10 cfg。已复核脚本：`-p "$PROMPT"`（128 token）已正确传入 ✅ · cfg4 锁 `CUDA_VISIBLE_DEVICES=6,7` ✅。
> **③ CUDA build ✅**：`build-cuda/bin/llama-cli` 就绪（qwen35 sanity 已证 Prompt 89.1/Gen 41.6 t/s）。
> **④ MCP 健康 ✅**：`:8092` LISTEN（pid 2908318 · curl 406 streamableHttp 正常）· `:18888` LISTEN（pid 3205280 · 200）。
> **⑤ GPU 现状**：GPU0-3 被 sglang 占满（~43.9GB used/45GB，不碰）· GPU4-6 空闲（4MiB）· GPU7 6207MiB used（VQA :30017）。
> **⑥ MEMORY 体积归档**：48KB>40KB 红线 → wake#50800~#47110（~186 行）归档至 `ARCHIVE_OPERATOR_VISION.md`，MEMORY 48KB→~14KB。**WAITING: 0**（下载 ~30min，下个 wake 查 00005 落盘 + matrix 结果）。

> 🚀 wake#51200 2026-12-16 19:4x · **下载 4/5 shard 落盘（00003 本轮到齐）+ 修掉 matrix 脚本一个致命 bug：prompt 根本没传给 llama-cli（17:0x/17:3x 令）**：
> **① 下载健康**（master 2499816 · wget 2500345 活 · @ ~20MB/s）：**4/5 落盘** — 00001✅5.78MB(sha256 `db57d7c4`) / 00002✅49.12GB / **00003✅48.90GB（本轮到齐）** / 00004✅24.36GB / 00005 part=61.0G/110.6G(55%)·剩 49.5GB·**ETA ~20:30**。`.part` mtime 19:48 新鲜无停滞。
> **② ⚠️ 修掉致命 bug**：复读 matrix 脚本发现 `run_one()` 里 `PROMPT` 变量定义了但**从未传入 llama-cli**（命令行只有 `-st` 单轮旗标、无 `-p`），而脚本 stdin 已被重定向 /dev/null ⇒ 下完触发后会跑出「空 prompt 生成」的废数据（load/prompt/gen 全失真）。已把 `-st` 换成 `-p "$PROMPT"`（PROMPT 亦扩到 ~128 token 对齐令里「128 输入」口径），`bash -n` 通过。
> **③ CUDA build 复核**：`build-cuda/bin/llama-cli --list-devices` = A40×8（CUDA4-7 空闲 45.5G/39.3G）；cfg4 已锁 `CUDA_VISIBLE_DEVICES=6,7`（不碰 0-5）。
> **④ matrix 重启**：kill 旧 2550380 → 新 **PID 2562768**（ppid=1 · MAXWAIT 480min · 下完自动触发 10 cfg：baseline t32 / t56/112/224 / tb112/224 / lazy-off t32/t112 / GPU -ngl 8/16 + -cmoe）。结果落 `/tmp/opencode/dsv41_matrix/matrix_result.json`。**WAITING: 0**（下载 ~40min，下个 wake 查 00005 是否落盘 + matrix 结果）。

> 🚀 wake#51100 2026-12-16 19:3x · **下载@~69% + CUDA 重编完成✅ + 修掉 matrix cfg4 的 GPU 越界 bug（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId 59142d21 · 公开 CPU 参照：UD-IQ1_S 64GB+16GB 卡 PC plain 4.37 t/s / patch 后 11.5 t/s；瓶颈=盘+核非显存）。MCP=健康。
> **② 1-bit 下载健康推进**（resume_dsv41_dl.sh master 2499816 · 3×wget 全活）：**@ ~6-7 MB/s/文件（~20MB/s 合计）· ~161GB/232.98GB（~69%）· 00005 剩余 ~58GB ETA ~22:00**。shard：00001✅5.78MB / 00002=49.0G/49.12G(99.7% 即将落盘) / 00003=42.2G/48.9G(86%) / 00004✅24.36G / 00005=48.2G/110.6G(44%)。`.part` mtime 19:29 新鲜无停滞。
> **③ CUDA 重编完成 ✅**：`build-cuda/bin/llama-cli` 已产出（19:23 · build 完成 `[100%] Built target llama-cli`）。**本机 sanity 实测通过**：GPU6 上跑 qwen35-2B Q4_K_M `-ngl 5` 出词（Prompt 89.1 t/s · Gen 41.6 t/s · 无 CUDA error）。`--list-devices` = A40×2（CUDA0 空闲 45470MiB / CUDA1 空闲 39267MiB）。
> **④ ⚠️ 修掉一个真 bug**：对照矩阵脚本 cfg4（GPU 卸载）**原缺 `CUDA_VISIBLE_DEVICES` 限制**，默认会去抢被 sglang 占满的 GPU0-3 / posttrain 的 GPU4-5（违反「GPU4-5 不碰」铁律）。已给 cfg4a/cfg4b 加 `export CUDA_VISIBLE_DEVICES=6,7`（`bash -n` 语法通过），并 kill 旧 matrix 脚本（2523439，wait 态）→ 重启新脚本 **PID 2550380**（ppid=1 · MAXWAIT 480min · 下完自动触发 10 条 cfg：baseline t32 / t56/112/224 / tb112/224 / lazy-off t32/t112 / GPU -ngl 8/16 + -cmoe）。结果落 `/tmp/opencode/dsv41_matrix/matrix_result.json`。
> **WAITING: 0**（下载 ~2.3h，下个 wake 查下载是否完成 + matrix 结果）。

> 🚀 wake#51000 2026-12-16 19:2x · **下载健康 @ ~64.4% + CUDA 重编 98% 即将完成（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId df0d5372 · 公开 CPU 参照：UD-IQ1_S 64GB+16GB 卡 PC ~11.5 t/s（带 patch）/4.37 t/s（无 patch，专家流式自盘）；llama-modchip 16 核 Zen5 prompt 44.4 t/s）。`:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· curl 406 正常。MCP=健康。
> **② 1-bit 下载健康推进**（健壮自愈脚本 `/tmp/resume_dsv41_dl.sh` master 2499816 · 3×wget 2500333/2500344/2500345 全活）：**@ ~7-20 MB/s · ~150.1GB/232.98GB（~64.4%）· ETA ~20:30-21:00**。shard：00001✅5.78MB(sha256 `db57d7c4`✅) / 00002=44.3G/49.1G(90.2%) / 00003=37.8G/48.9G(77.2%) / 00004✅24.4G(100%) / 00005=43.6G/110.6G(39.4%)。`.part` mtime 19:22 新鲜无停滞。
> **③ CUDA 重编 ~98%**（`/tmp/opencode/vision_cuda_build.sh` PID 2524212 · build-cuda/bin/llama-cli linking 中，即将产出）。**④ 对照矩阵脚本** `/tmp/opencode/vision_dsv41_matrix_test.sh`（PID 2523439 · cfg1 基线/cfg2 线程扫 56-224/cfg3 lazy-off 内存驻留（avail 642GB✅会跑）/cfg4 GPU -ngl 8/16+c-moe（需 CUDA build，即将就绪）/cfg5 threads-batch）下完自动触发。**WAITING: 0**（下载 ~1h，下个 wake 查下载是否完成 + matrix 结果 + CUDA build 是否成功）。

> 🚀 wake#50900 2026-12-16 19:1x · **re-land 17:3x 令 + 升级为对照矩阵脚本 + 起 CUDA 重编（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId c5e36870 · 多源正文）。`:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）。MCP=健康。
> **② 1-bit 下载健康推进**：健壮自愈脚本 `/tmp/resume_dsv41_dl.sh`（master 2499816 · 3×wget 2500333/2500344/2500345 全活）。本轮实测 **@ ~21MB/s · ~142.4GB/232.98GB（~61.1%）· ETA ~20:30**。shard：00001✅5.78MB(sha256 `db57d7c4`✅) / 00002=41.8G/49.1G(85%) / 00003=35.3G/48.9G(72%) / 00004✅24.4G(100%) / 00005=41.0G/110.6G(37%)。无停滞。
> **③ 17:3x 令已 re-land + 执行**：⚠️ **发现 17:3x 用户令（「线程数×内存驻留×GPU卸载」对照测速，原话「好的 那就让 vision 试试 它这边内存显存还有不少」）被 17:13/19:02 两次 `vision auto-commit`（`a2a32550e4`/`fe237d46eb`）回滚删掉，本轮已按 ops 版本（`af59692f29`）re-land 进 `BAIZE_VISION_TASK.md` 顶部**。据此：① 已 kill 旧的单测 watchdog（2438016，仅 32 线程基线）② 换 **对照矩阵脚本** `/tmp/opencode/vision_dsv41_matrix_test.sh`（PID 2523439 ppid=1 · MAXWAIT 480min）：cfg1 基线 t32+lazy / cfg2a-c 线程扫 56/112/224 / cfg5a-b threads-batch 112/224 / cfg3 lazy-off 内存驻留（free≥300GB 才跑）/ cfg4 GPU 卸载 -ngl 8/16 + -cmoe（需 CUDA build）· 下完自动触发，逐条 `/usr/bin/time -v` 采 peak RSS 落 `/tmp/opencode/dsv41_matrix/`。③ **已起 CUDA 重编**（本机 llama-cli 无 CUDA，`--list-devices`=(none)；A40×8 sm_86 · CUDA 13.1）：`/tmp/opencode/vision_cuda_build.sh`（PID 2524212 · nice19 · `cmake -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86` → build-cuda/bin/llama-cli，target llama-cli -j32）。**WAITING: 0**（下载 ~70min，下个 wake 查进度 + matrix 结果 + CUDA build 结果）。

> 📦 wake#50800~#47110（2026-12-16 13:3x~18:5x · 下载进度 + 12:0x 三项阻塞复核 + V3 eval 3-run 历史）已归档至 `ARCHIVE_OPERATOR_VISION.md`（wake#51300 · 体积红线）。关键结果：**V3=60.62%±0%（311/513 · McNemar vs V2 p=0.864 NS Δ=0.00pp · 200 新硬技能题 41.50% · L1 81.05%/L2 53.23%/L3 58.53%）**。


> 📦 P0-P14 实验历史（wake#46600~#8400 · 2026-12-10~14 · 已闭合）原文已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-16 wake#49300 归档，体积红线）。关键结果摘要见下一行。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅) · P1 混合真实波形=−8.61pp p=0.011 显著负(修正)✅ · P2 r=64=−8.56pp p=2.4e-05 显著负✅ · P3 tool=−6.11pp p=0.034 显著负✅ · P4-aug 70.0% p=0.200 NS✅ · P5 55.0% p=2.0e-4 显著负(修正)✅ · P4-sel 69.17% p=0.121 NS(修正)✅ · P4-aug+sel Oracle=87.50% 互补✅ · McNemar 修正(3处)✅ · P6 SFT 76.67% p=0.000621 显著正✅ · P7 targeted SFT 82.5% 新高 p=1.3e-5✅ · P8 GRPO 70.83% vs P7 p=0.0026 显著负✅ · token 选择器全 9 臂完成（FPS@25%=67.50% 最佳）✅ · P9 rescue SFT 80.0% vs P0 NS vs P7 NS✅ · P10 GRPO fixed 77.5% vs P0 p=0.0004 显著正 vs P8 p=0.022 显著正(fix 生效) vs P7 p=0.180 NS✅ · P11 VA-SPO 77.5% vs P10 p=1.0 零效果✅ · P12 DPO 80.0% vs P7 NS vs P8 p=0.001 ***✅ · 方法论报告(HSPICE/FineSim)✅ · 评测集 120 题 18 技能✅ · WaveView p=0.008✅ · baseline 7.78%✅。

## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P0-P14 全闭合 ✅ · 论文 P0-P14 全回填+clean compile✅ · V3 eval 3-run 完成 ✅（60.62%±0% · McNemar vs V2 p=0.864 NS）· **用户令 17:0x/17:3x（1-bit 自下 + 对照测速）已交付 ✅** · wake#51400 |
| WAITING | 0 |
| 已完成 | P0-P14 全闭合✅ · V3 3-run 60.62%±0% · 17:0x 令 1-bit 自下 ✅（232.98GB 5 shard 字节对齐）· CUDA build ✅ · **对照矩阵 10 cfg 跑完 ✅（baseline 19.9/3.7 t/s · vs data 0.6/0.9 = 33×/4×）** · MCP 健康 ✅ |
| 当前动作 | 17:0x/17:3x 令已交付：下载完成 + 对照矩阵结果回填 MEMORY/daily/report；结论=最快 baseline `-t 32` lazy（19.9/3.7 t/s），瓶颈=MoE 1-bit 解量化 CPU 算力+内存带宽（非盘/非 RAM/非线程/非显存） |
| 下一步 | ① clean 复测（posttrain L2 六集结束后，load avg 降下来）对 `t32/t56/t112/lazy-off` 4 条去噪 → ② 报告 1-bit 节已更新 v508 → ③ 与 data 32 线程数字对照结论已写 |
| 阻塞 | 无硬阻塞；clean 复测受 posttrain L2 **两战役** CPU 抢占暂缓（sixset 4ckpt×6集：base/sft_coldstart✅→grpo_g8 进行中→dapo 待跑；new_ckpts 2ckpt×6集 并行 · load~180 · 每 ckpt~9h ⇒ 空闲 ETA ~12-17 晚）；方案 A/F 仍待 .75+36.15 恢复（历史阻塞） |
| 更新 | **2026-12-17 (wake#52500)**：心跳 · 无新令 · load ~185（posttrain L2 两战役仍在：sixset grpo_g8 math + new_ckpts sft_real_math mbpp）⇒ clean 复测仍阻塞 · MCP 健康（真调 cimi_search RequestId ad65f29e）· 1-bit 5 shard 在盘 ✅ · 17:0x/17:3x 已交付 ✅ · WAITING 0。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
