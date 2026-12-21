> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push ② 换 data 模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 data loop**。已闭环。

> ⚠️ **git 共享 index UU 残留（复发）**：vision 线 merge 残态会周期性留下 UU 未合并项（`MEMORY_VISION.md` / `daily-memories-vision/*`）。🚫 不碰别线 UU 文件、不 `reset`、不 `git add -A`、不 abort/continue 别线 rebase。**本线提交一律 worktree 隔离**：`git worktree add --detach /tmp/gitpush_pretrain origin/main` → cp 本线 2 文件 → `git add -- <本线白名单>` → commit → `git push origin HEAD:main` → `git worktree remove --force`。commit 前必查 `git diff --cached --name-only` 仅含本线文件。

> ⚠️ **git 事故档案（12-20~12-21，磁盘物理 0 丢失）**：① data wake1057 `06f6b58303` 误删 29465 文件（data 自推 restore，我不代推）；② posttrain wake2213 `336a56c85e` 误删 24452 文件（posttrain 已推 FIX `637a4066c9` 恢复）；③ **data #1333 `be6612b1f5`（12-21）误删 27239 文件**（含全部 run/ 下 MEMORY/TASK/loop 脚本/reports）→ **本线已自推 restore 210 文件（commit `e60b1a3939`，12-21 05:3x）**；其余各线（vision/harness/data/posttrain）自推自恢复；④ 共享树多次 stuck rebase / autostash 堆积 → 一律 worktree 隔离，🚫 动共享树 rebase/stash。

> **WAITING: 0**

> 📋 **心跳（23:23·12-21·例行巡检·无新令）**：训练健康——iter=**562920**/700000（worker 权威 562920@23:20:07·elapsed 7886.0ms·lm loss **1.4731**·grad norm 0.080·0 NaN/0 skip）·lr 1e-3(WSD stable)·loss scale 1.0·blockwise FP8·flash·Step Time 7.80–8.10s 基线(瞬时尖峰已回落)·GPU 8 卡 util 57–96%(卡3瞬时57%·其余87–96%)·mem ~75G/卡·**ckpt 562000 ✅**（latest_checkpointed_iteration.txt=562000·hf_iter_560000 ✅）·进程全活 ppid=1：relay v2 **693857**(5d4h) / data loop **3569874**(deepseek) / L1 autoq **1288663**(560k ✅60.75%) / L2 autoq **2611414**(560k ✅Avg 22.5%·sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(torchrun 3337202·node_rank=1) 全活·inbox 无新令(RUN 366 只读·mtime 12-12·last_run_id=366)·git behind=0/ahead=0 已同步·next ckpt **564000≈12-22 01:4x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（23:17·12-21·例行巡检·无新令）**：训练健康——iter=**562900**/700000（worker 权威 562900@23:17:27·elapsed 7973.6ms·lm loss **1.4624**·grad norm 0.159·0 NaN/0 skip）·lr 1e-3(WSD stable)·blockwise FP8·flash·GPU 8 卡 util 100%·mem ~75G/卡·**ckpt 562000 ✅**（latest_checkpointed_iteration.txt=562000·hf_iter_560000 ✅）·进程全活 ppid=1：relay v2 **693857**(5d4h) / data loop **3569874**(deepseek·13h55m) / L1 autoq **1288663** / L2 autoq **2611414**(sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·mtime 12-12·last_run_id=366)·git behind=0 已同步·**更正 L1 @560k=60.75%**(原记 60.50% 系误·逐集 arc_c 39/arc_e 66/boolq 67/hellaswag 49/obqa 42/piqa 74/sciq 85/wino 64)·next ckpt **564000≈12-22 01:4x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（23:11·12-21·例行巡检·无新令）**：训练健康——iter=**562850**/700000（worker 权威 562850@23:10:49·elapsed 8074.6ms·lm loss **1.4658**·0 NaN/0 skip）·lr 1e-3(WSD stable)·blockwise FP8·flash·master log 23:10 仍写 Step Time 7.86–8.10s·GPU 824–922 TFLOP/s/GPU·**ckpt 562000 ✅**（latest_checkpointed_iteration.txt=562000·hf_iter_560000 ✅）·进程全活 ppid=1：relay v2 **693857**(5d4h) / data loop **3569874**(deepseek·无 Forbidden) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·mtime 12-12·last_run_id.17=366)·git behind=0/ahead=0 已同步·next ckpt **564000≈12-22 01:4x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（23:06·12-21·例行巡检·无新令）**：训练健康——iter=**562760**/700000（worker 权威 562760@22:58:49·elapsed 8324.6ms·lm loss **1.475131**·0 NaN/0 skip）·lr 1e-3(WSD stable)·blockwise FP8·flash·master log 23:05 仍写 Step Time 7.99–8.10s·GPU 894–908 TFLOP/s/GPU·nvidia-smi 本机 8 卡 util 100%·mem ~75G/卡·**ckpt 562000 ✅**（latest_checkpointed_iteration.txt=562000·hf_iter_560000 ✅）·进程全活 ppid=1：relay v2 **693857** / data loop **3569874**(deepseek·无 Forbidden) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·mtime 12-12·last_run_id.17=366)·git behind=0/ahead=0 已同步·next ckpt **564000≈12-22 01:4x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（23:00·12-21·例行巡检·无新令）**：训练健康——iter=**562760**/700000（worker 权威 562760@22:58:49·elapsed 8324.6ms）·lm loss **1.4751**·grad norm 0.089·loss scale 1.0·**0 NaN / 0 skip**（3490 条迭代日志 nan/skip 全 0）·lr 1e-3(WSD stable)·blockwise FP8·flash·Step Time 7.85–8.35s / GPU 868–924 TFLOP/s·两机 16 卡全活（.12 8卡 util 94–100% / mem ~75G）·train.sh 1987411(.12 rank0) + torchrun 2003902(node_rank=0·master_addr 10.239.2.12 ✅) + .29 rank1 1995247 全活·进程全活 ppid=1：relay v2 **693857** / data loop **3569874**(deepseek ✅) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅ COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop **2403755**·ckpt **562000 ✅**（checkpoints/iter_0562000·save 21:11）·inbox 未变（mtime 12-12 08:55·last_run_id.17=366·无新令）·next ckpt **564000≈12-22 01:4x**（更正原记 04:3x 偏晚）·next eval **570k≈12-22 14:2x**。观察不干预。

> 📋 **心跳（22:56·12-21·例行巡检·无新令）**：训练健康——iter≈**562700**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·master log 22:55–22:56 Step Time 8.53–9.99s·GPU 616–850 TFLOP/s/GPU)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·nvidia-smi 本机 8 卡 util 86–100%·mem ~75G/卡·进程全活：relay v2 **693857**(ppid=1·5d4h) / data loop **3569874**(deepseek·ppid=1·无 Forbidden) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop 2403755·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·.12 SKIP·last_run_id.17=366·mtime 12-12)·git behind=0 已同步·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:55·12-21·例行巡检·无新令）**：训练健康——iter≈**562700**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·master log 22:51 仍写 Step Time 8.7–12.8s·GPU 566–834 TFLOP/s/GPU·瞬时 I/O 尖峰非持续)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·nvidia-smi 本机 8 卡 util 89–96%·mem ~75G/卡·进程全活：relay v2 **693857**(ppid=1·5d4h) / data loop **3569874**(deepseek·ppid=1) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop 2403755·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·.12 SKIP·last_run_id.17=366·mtime 12-12)·git behind=0 已同步·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:50·12-21·例行巡检·无新令）**：训练健康——iter≈**562700**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·master log 22:48 Step Time 8.5–11.8s·GPU 616–834 TFLOP/s/GPU)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·nvidia-smi 本机 8 卡 util ~100%·进程全活：relay v2 **693857**(ppid=1) / data loop **3569874**(deepseek·ppid=1·22:48:12 收尾 exit 0 WAITING=0) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop 2403755·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·posttrain 线·mtime 12-12)·git behind=0 已同步·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:45·12-21·例行巡检·无新令）**：训练健康——iter≈**562690**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·现外推≈562690)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·step ~8.0s 基线，22:44 有瞬时 I/O 尖峰(9.3→12.8s·GPU 566 TFLOP/s)后 22:45 回落 8.69s(834 TFLOP/s)·非持续·nvidia-smi 本机 8 卡 util 95-100%·mem ~75G/卡·进程全活：relay v2 **693857**(ppid=1·5d3h) / data loop **3569874**(deepseek·ppid=1) / L1 autoq **1288663**(560k ✅60.50%) / L2 autoq **2611414**(560k ✅COMPLETE Avg 22.5%·sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1 全活·inbox 无新令(RUN 366 只读·mtime 12-12)·git HEAD=origin/main 同步(behind=0)·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:40·12-21·例行巡检·无新令）**：训练健康——iter≈**562650**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·master log 22:37 仍写 Step Time 8.0–10.9s·GPU 667–905 TFLOP/s/GPU)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·nvidia-smi 本机 8 卡 util ~100%·mem ~75G/卡·进程全活：relay v2 **693857**(ppid=1) / data loop **3569874**(deepseek·ppid=1) / L1 autoq **1288663** / L2 autoq **2611414**(560k L2 ✅ COMPLETE·sleep 待 570k) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(master_addr 10.239.2.12)+.29 rank1(ssh 1995247) 全活·inbox 无新令(RUN 366 只读·mtime 12-12)·git HEAD=origin/main(13acd39870·已 pull)·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:35·12-21·例行巡检·无新令）**：训练健康——iter≈**562620**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·master log 22:35 仍写 Step Time≈8.0s·~900 TFLOP/s/GPU)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅**·nvidia-smi 本机 8 卡 util ~100%·进程全活：relay v2 **693857** / data loop **3569874**(deepseek·ppid=1) / L1 autoq **1288663** / L2 autoq **2611414** / pretrain loop **2403755**·train.sh+torchrun(.12 rank0·master_addr 10.239.2.12)+.29 rank1 全活·inbox 无新令(RUN 366 只读·mtime 12-12)·git HEAD=origin/main(9924c59d1e)·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📋 **心跳（22:28·12-21·例行巡检·无新令）**：训练健康——iter=**562240**/700000(worker 最后迭代行 562240@21:44:30·lm loss **1.4589**·grad norm 0.081·0 nan/0 skip·现外推≈562570)·lr 1e-3(WSD stable)·blockwise FP8·flash·**ckpt 562000 ✅ 已存盘**+hf_iter_560000 ✅)·nvidia-smi 本机 8 卡 util ~100%·进程全活：relay v2 **693857**(ppid=1·etime 5d3h·state=366 无新令) / data loop **3569874**(deepseek·ppid=1) / L1 autoq **1288663**(ppid=1·560k L1 ✅ 60.50%) / L2 autoq **2611414**(ppid=1·**560k L2 ✅ COMPLETE Avg=22.5%**·gsm8k 1.0%·math 7.0%·humaneval 28.0%·mbpp 5.0%·bbh 69.0%·mmlu 25.0%·mmlu done@22:27:46) / pretrain loop **2403755**·train.sh 1987411(.12 rank0)+torchrun 2003902(node_rank=0·master_addr 10.239.2.12)+.29 rank1 全活·inbox 无新令(RUN 366 只读·inbox mtime 12-12)·git HEAD=origin/main 同步·next ckpt **564000≈12-22 04:3x**·next eval 570k(12-22 14:2x)。

> 📦 12-21 07:52~08:57 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 555950→556330 健康·0NaN·relay/data loop/L1+L2 autoq 均 ppid=1）

> 📦 12-21 04:50~07:01 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 554550→555640 健康·0NaN·relay/data loop/L1+L2 autoq 均 ppid=1）

> 📦 12-21 00:04~04:42 例行巡检心跳已归档 → daily-memories/2026-12-21.md（均无新令·训练 552300→554550 健康·step 7.68–8.52s·lm loss 1.49–1.51·0 NaN/0 skip·ckpt 552000/554000 ✅·hf ckpt hf_iter_550000 ✅·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1·L2 550k 六集 DONE 19.83%·math OverflowError 已修+后台重跑完成）

> 📦 12-20 07:17~23:04 全天 ~60 条例行巡检心跳已归档 → daily-memories/2026-12-20.md（均无新令·训练 544k→551980 健康·lm loss 1.38~1.58·0 NaN/0 skip·ckpt 544000→552000 ✅·L1 540k 60.50%·L1 550k GGUF DONE 18:44:58·L2 540k COMPLETE 22.67%·relay v2 693857/data loop 520833 deepseek/L1 autoq 1288663/L2 autoq 2611414 均 ppid=1 健康）

> 📦 12-19 全天 + 12-20 凌晨 ~40 条例行巡检心跳已归档 → daily-memories/2026-12-{19,20}.md（均无新令·训练 532k→542k 健康·ckpt 538000→542000·L1 540k 60.50%·L2 540k COMPLETE 22.67%·relay v2/data loop deepseek/L1+L2 autoq 均健康）

> 📦 12-15~12-17 心跳已归档 → daily-memories/2026-12-{15,16}.md（含 12-16 08:5x 令闭环 + L2 500k 逐集推进 + 旧 WAITING 行纠正）

> 🔴 **用户令 · 2026-12-16 08:5x（已闭环）· `.12` ops 中继拉起 + data loop 检查**：详见 TASK 顶部。结果：`.12` relay 由旧 `baize_ops_relay.sh`（push 坏）换成 **`ops_relay_v2.sh`（PID 693857，健康）**；data loop 换 deepseek-v4-pro-cloud 后重启 **PID 520833**。STATE `.last_run_id.17`=366 未覆盖。

> 📋 **HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）** — 12-14 用户令：以 DeepSeek-V4.1-Flash 官方 chat_template.jinja 为蓝本（来源 huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash），适配 BaiZe text-only（去掉 image/latest_reminder 分支）。模板里所有 role marker 用全角 ｜(U+FF5C)+▁(U+2581)，与 tokenizer added_tokens_decoder 一致（BOS=0/EOS=1/PAD=2/System=128799/User=128803/Assistant=128804/DSML=128825/think_open=128821/think_close=128822）。**修正 token id 错位**：config.json 原 bos=1/eos=2/pad=0 → 改为 bos=0/eos=1/pad=2；special_tokens_map.json 原 eos=空串/pad=EOS → 改为 eos=`<｜end▁of▁sentence｜>`/pad=`<｜▁pad▁｜>`；generation_config.json 同步修正。转换脚本 convert_mcore_to_hf.py 同步修正 HYBRID_CONFIG + generation_config defaults + 注入 chat_template + 修正 special_tokens_map。已处理全部 70+ hf_iter_* 检查点 + 源 tokenizer_eod 目录。验证（hf_iter_480000）：① apply_chat_template ✅ ② 8 个 role marker 全部 encode 为单 token id ✅ ③ round-trip 逐字符一致 ✅ ④ 完整样例 57 token 逐 id 打印 ✅ ⑤ chat mode(enable_thinking=False) ✅。交付：run/pretrain/chat_template_deepseek_v41.jinja（蓝本）+ chat_template_deepseek_v41_adapted.jinja（适配版）+ install_chat_template.py + verify_chat_template.py + chat_template_check_480000.log。

> ⚠️ **llama.cpp 交互（12-15 发现并修复）**：该 V4.1 jinja 含 `**` dict-unpack，llama.cpp GGUF 加载报 `Unexpected token: * of type 22` → server 无法启动 → L1 autoqueue 490k eval 全 FAIL。**修复**：`baize_l1_autoqueue_continuous.sh` 的 start_server 加 `--no-jinja --chat-template chatml`（L1 eval 走 raw /completion 不经 chat）。已重启 L1 autoqueue。HF transformers 侧不受影响。

> 📦 12-11~12-14 心跳已归档 → daily-memories/2026-12-{11,12,13,14}.md（训练 460k→486k 健康·step~7.5-8.6s·0NaN·L1 480k 60.75%·L2 480k 22.67%·chat_template✅·MiniCPM5-2B参照线✅）

> 📦 12-10~12-11 心跳已归档 → daily-memories/2026-12-{10,11}.md（训练 440k→447k 健康·450k L1+L2 ✅·SVG修复✅+S2健康检查✅·MiniCPM5-2B参照线完成）

> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47) · grad-norm 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)·非训练故障 · 交付: reports/s2_training_health_check_zh.html + .json + pretrain/s2_health_check.py

> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网白板 · 改纯Python内联SVG(make_svg_line_chart) · 3图(loss/grad/lr)全部SVG化·0外部依赖 · 原地覆盖 reports/s2_training_health_check_zh.html

> 📦 12-07~12-10 心跳已归档 → daily-memories/2026-12-{07,08,09,10}.md（训练 429350→441819 健康·L1 410k=59.00%→440k=54.75%·L2 410k=18.17%→440k=20.17%·**S1/S2重叠实测闭合 4.1850%**·拓扑变更 .29→.12 rank0 ✅·flash/blockwise FP8/torch2.8+cu129 ✅·P0-1 packing=100%）

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#562920 · 2026-12-21 23:23）· WAITING=0
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · worker 最后迭代行 562920(worker log 23:20:07)·lm loss 1.4731·grad norm 0.080·loss-scale 1.0 · Step Time ~8.0s 基线(7.80–8.10s)·0 skip/0 nan · GPU 8 卡 util 57–96%·mem ~75G/卡 · **ckpt 562000 已存盘成功**(`checkpoints/iter_0562000`+`latest_checkpointed_iteration.txt=562000`·`hf_iter_560000` ✅) · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3 · next=564000(≈12-22 01:4x) · **@560k L1 ✅60.75% / L2 ✅COMPLETE Avg=22.5%**（gsm8k 1.0%·math 7.0%·humaneval 28.0%·mbpp 5.0%·bbh 69.0%·mmlu 25.0%）
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~148,000 step × 7.9 s ≈ 13.5 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@560k ✅ COMPLETE Avg=60.75%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→500k=60.25%→510k=60.62%→520k=59.50%→530k=59.50%→540k=60.50%→**550k=60.50%→560k=60.75%** · 540k逐集: arc_c=29/arc_e=63/boolq=73/hellaswag=54/obqa=41/piqa=76/sciq=85/wino=63 · **@570k next(下次整万 ~12-22 14:2x)**

**L2 六集 eval（12-07令·每整万ckpt·limit=100）**：
- **@410k ✅ COMPLETE**: Avg=18.17% · gsm8k=8.0%·math=4.0%·humaneval=18.0%·mbpp=0.0%·bbh=57.0%·mmlu=22.0%
- **@420k ✅ COMPLETE**: Avg=21.0% · gsm8k=4.0%·math=4.0%·humaneval=24.0%·mbpp=2.0%·bbh=64.0%·mmlu=28.0%
- **@430k ✅ COMPLETE**: Avg=18.17% · gsm8k=1.0%·math=5.0%·humaneval=21.0%·mbpp=0.0%·bbh=60.0%·mmlu=22.0%
- **@440k ✅ COMPLETE**: Avg=20.17% · gsm8k=1.0%·math=3.0%·humaneval=29.0%·mbpp=2.0%·bbh=67.0%·mmlu=19.0%
- **@450k ✅ COMPLETE**: Avg=16.67% · gsm8k=2.0%·math=5.0%·humaneval=24.0%·mbpp=0.0%·bbh=41.0%·mmlu=28.0%
- **@460k ✅ COMPLETE**: Avg=21.0% · gsm8k=7.0%·math=4.0%·humaneval=26.0%·mbpp=2.0%·bbh=60.0%·mmlu=27.0%
- **@470k ✅ COMPLETE**: Avg=20.50% · gsm8k=4.0%·math=7.0%·humaneval=21.0%·mbpp=3.0%·bbh=60.0%·mmlu=28.0%
- **@480k ✅ COMPLETE**: Avg=22.67% · gsm8k=12.0%·math=6.0%·humaneval=28.0%·mbpp=2.0%·bbh=60.0%·mmlu=28.0%
- **@490k ✅ COMPLETE**: Avg=22.83% · gsm8k=8.0%·math=4.0%·humaneval=27.0%·mbpp=0.0%·bbh=70.0%·mmlu=28.0%
- **@500k ✅ COMPLETE**: Avg=15.0% · gsm8k=5.0%·math=3.0%·humaneval=19.0%·mbpp=0.0%·bbh=37.0%·mmlu=26.0%
- **@510k ✅ COMPLETE**: Avg=20.67% · gsm8k=8.0%·math=2.0%·humaneval=31.0%·mbpp=0.0%·bbh=51.0%·mmlu=32.0%
- **@520k ✅ COMPLETE**: Avg=21.83% · gsm8k=12.0%·math=4.0%·humaneval=35.0%·mbpp=4.0%·bbh=47.0%·mmlu=29.0%
- **@530k ✅ COMPLETE**: Avg=18.67% · gsm8k=4.0%·math=4.0%·humaneval=22.0%·mbpp=2.0%·bbh=58.0%·mmlu=22.0%
- **@540k ✅ COMPLETE**: Avg=22.67% · gsm8k=3.0%·math=3.0%·humaneval=26.0%·mbpp=3.0%·bbh=71.0%·mmlu=30.0%
- **@550k ✅ COMPLETE**: Avg=19.83% · gsm8k=5.0%·math=5.0%·humaneval=26.0%·mbpp=0.0%·bbh=50.0%·mmlu=33.0%（math OverflowError 已修 + 后台重跑，01:12:23 完成自再生 l2_summary.json）
- **@560k ✅ COMPLETE**: Avg=22.5% · gsm8k=1.0%·math=7.0%·humaneval=28.0%·mbpp=5.0%·bbh=69.0%·mmlu=25.0%（mmlu done@22:27:46·六集全落盘 `lm_eval_results/hf_iter_560000_l2/`）

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·ckpt 562000 ✅已落盘(21:11)·下个 ckpt 564000(≈12-22 01:4x)·L1/L2 560k 已全评完(L1 60.75%·L2 Avg 22.5%)·下个整万点 = 570k(≈12-22 14:2x)·无新令·例行巡检即可
