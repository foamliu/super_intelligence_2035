> 🔴 **用户令 · 2026-12-16 09:1x（最高优先 · 详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）**：**查自己模型 → ① 修 `.12` ops 中继 push（参考 `.29` 健康 relay） ② 换 data 模型 `baize_data_loop.sh` 的 `OPENCODE_MODEL="agi-gateway/glm-5.2"` → `deepseek-v4-pro-cloud` ③ 重启 data loop**（`pkill -f baize_data_loop.sh` → setsid 重起 → 看 log 不再 Forbidden）。已知：`baize_pretrain_loop.sh` 已是 `deepseek-v4-pro-cloud`✅；`baize_data_loop.sh` 还是 `glm-5.2`❌；data 自 12-14 17:41 无提交（~39h）。

> 📋 **心跳（18:01·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项核实）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime~3h40m·state=.last_run_id.12=366=inbox RUN366·behind=0 ahead=0·无 index.lock/rebase 残留·log 14:21后静默=无新令正常) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·etime~8h46m·无 Forbidden·17:57 第53轮巡检 commit+push d945933547..13ec0c43be✅)。训练健康(4×pretrain_launcher PID2183975-78·--fp8-recipe blockwise·--attention-backend flash·--lr-decay-style WSD·--train-iters 700000·master .12 rank0·step 7.74-8.19s avg≈8.0s·GPU~885-936TFLOP/s·lm loss=1.48·grad norm~0.08·lr=1e-3·0NaN·0skip·master log 18:00 仍每步写·worker last iter=506520@16:44→现≈5071xx)·ckpt=506000✅(checkpoints/iter_0506000·next=508000 ~20:00)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox 最高 RUN369=harness非本线·本线 state366=inbox top RUN366 无新增)·git synced✅(behind=0 ahead=0)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:54·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项复核）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·state=.last_run_id.12=366=inbox RUN366·log 14:21 "v2 started" 后静默=无新令正常；旧 rc=128 pull-rebase 失败均为14:21重启前旧版残留，已 reset--mixed 修根因) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·无 Forbidden)。训练健康(master .12 rank0·4×pretrain_launcher PID2011680-83·mamba2·blockwise FP8·flash·WSD·--train-iters 700000·step 7.74-8.78s avg≈8s·GPU~825-936TFLOP/s·master log 17:54 仍每步写)·ckpt=506000✅(15:35落盘·latest·next=508000 ~20:00)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=state366 非本线)·git synced✅(behind=0 ahead=0·别线在途文件未碰)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:48·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项核实）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime~3h27m·reset--mixed修根因·state=.last_run_id.12=366=inbox RUN366·无 index.lock/rebase 残留·仅3陈旧 index.stash.*.lock 0字节不阻塞·log 14:21后静默=无新令正常) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·无 Forbidden·17:45 第52轮例行巡检 commit·model=deepseek-v4-pro-cloud)。训练健康(4×pretrain_launcher PID2011680-83·blockwise FP8·flash·WSD·--train-iters 700000·master .12 rank0 nnodes=2·8卡100%≈75GB(GPU3=94%)·0NaN·0skip)·ckpt=506000✅(checkpoints/iter_0506000·next=508000 ~20:00)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=state366 非本线)·git 有别线在途(behind=1 ahead=1 正常·loop 会 pull --rebase 后提交)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:41·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项核实）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime~3h20m·state=.last_run_id.12=366=inbox RUN366·behind=0 ahead=0·sleep20 循环·无新令静默) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·无 Forbidden·17:3x 第50轮巡检)。训练健康(master .12 rank0 train.sh PID1987411·torchrun PID2003902·8×pretrain_launcher·worker .29 ssh PID1995247·step 7.74-8.78s avg≈8.0s·GPU~825-936TFLOP/s·lm loss=1.481·grad norm=0.081·lr=1e-3·0NaN·0skip·master log 17:40 仍每步写·worker last iter=506520@16:44→现≈50695x)·ckpt=506000✅(latest·next=508000 ~20:00=2000步×8s≈4.4h)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=state366 非本线)·git synced✅(behind=0 ahead=0·HEAD=origin f4cc4108f3)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:31·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项复核）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime 3h07m·state=.last_run_id.12=366·behind=0 ahead=0·无新令静默) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·17:29 opencode exit 0·无 Forbidden·WAITING=1 S3等S2)。训练健康(master .12 rank0 train.sh PID1987411·torchrun PID2003902·8×pretrain_launcher·worker .29 ssh PID1995247·step 7.74-8.78s avg≈8.0s·GPU~825-936TFLOP/s·lm loss=1.481·grad norm=0.081·lr=1e-3·0NaN·0skip·master log 17:31 仍每步写 Step Time·.12 8卡 active)。ckpt=506000✅(15:35落盘)·next=508000 ~20:00(save-interval 2000步×8s≈4.4h·修正早前~17:30估算)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=state366 非本线)·git synced✅(behind=0 ahead=0)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:25·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项复核）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·state=.last_run_id.12=366·behind=0 ahead=0·无新令静默) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop 健康(17:22 第47轮 commit c5e54b1fb2·无 Forbidden)。训练健康(master .12 rank0 torchrun PID2003902+4×launcher PID2011682-84·etime 9d12h·blockwise FP8·flash·WSD·master_addr=10.239.2.12·0NaN)·ckpt=506000✅(15:35落盘·next=508000 ~17:30 未落)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活·无新ops令(inbox RUN366=state366 非本线)·git synced✅(behind=0 ahead=0)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（17:20·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项逐条核实）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime~3h·state=.last_run_id.12=366·reset--mixed 修后·behind=0 ahead=0·无 index.lock/rebase 残留·log 静默=无新令正常) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·无 Forbidden·正下 Unsloth DS-V4.1 GGUF)。训练健康(master .12 rank0 train.sh PID1987411·4×pretrain_launcher PID2011680-83·blockwise FP8·flash·WSD·master_addr=10.239.2.12·nnodes=2·master log 17:19 仍在每步写 Step Time 8.0-8.6s avg≈8.0s·GPU~844-906TFLOP/s·0NaN·0skip·lm loss=1.481·grad norm=0.081·lr=1e-3·worker last iter=506520@16:44)·ckpt=506000✅(next=508000~17:30)·L1 500k=60.25%·L2 500k=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=state366 非本线)·git synced✅(behind=0 ahead=0)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step~8s**

> 📋 **心跳（16:57·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环复核✅（无新增·四项逐条核实）：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·sleep20循环中·state=.last_run_id.12=366·git_sync 已改 `reset --mixed` 修根因 pull-rebase→卡死·无 index.lock/rebase-merge 残留·仅 3 个陈旧 index.stash.*.lock 0字节不阻塞·log 14:21 静默=无新令正常) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30·已 commit 4b7271a0be) ④ data loop PID1334740 健康(16:46 第40轮 commit 2477b4a56f✅·无 Forbidden·用 opencode 直跑不涉 llm_rotate)。训练健康(master .12 rank0 train.sh PID1987411+ssh .29 worker PID1995247·step 7.97-8.11s avg≈8.0s·GPU~894-909TFLOP/s·.12 8卡94-100%·ckpt=506000✅ next=508000~17:30·0NaN)·L1 500k=60.25%·L2 500k=15.0%·无新ops令(inbox RUN366=state366)·git synced✅·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练+508k ckpt落盘+step~8s**

> 📋 **心跳（16:49·12-16）· 🔴用户令(09:1x)+(08:5x) 全闭环✅ 本轮复核无新增：① 我=deepseek-v4-pro-cloud✅(baize_pretrain_loop.sh:32) ② `.12` ops relay v2 PID2445821 健康(ppid=1·etime~2h28m·behind=0 ahead=0·无 index.lock/rebase 残留·log 14:21 重启后静默=无新令正常) ③ data 模型=deepseek-v4-pro-cloud✅(baize_data_loop.sh:30) ④ data loop PID1334740 健康(ppid=1·16:46 第40轮 commit 2477b4a56f ✅·无 Forbidden·WAITING=1 S3等S2)。训练健康(iter=506520@16:44·lm loss=1.481·grad norm=0.081·lr=1e-3·0NaN·0skip·step 7.79-8.15s avg≈8.0s·GPU 889-931TFLOP/s·.12 8卡94-100%≈75GB·blockwise FP8·flash·WSD·master .12 rank0 nnodes=2)·ckpt=506000✅(latest·next=508000 ~17:30)·L1 500k Avg=60.25%·L2 500k Avg=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·无新ops令(inbox RUN366=posttrain·state=366 非本线)·git synced✅(behind=0 ahead=0)·注:.git/index.stash.*.lock 3个陈旧0字节(Dec8/13/Nov24·非index.lock·不阻塞·未触碰)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step time~8s**

> 📦 16:45~09:05 12-16 全部监控心跳已归档 daily-memories/2026-12-16.md（09:1x/08:5x 令全闭环后逐轮复核无新增·relay v2 修根因 pull-rebase→reset--mixed·data 换 deepseek·ckpt 502k→506k·step~8s·0NaN）

> 🔴 **用户令 · 2026-12-16 08:5x（最高优先）· `.12` 本机 ops 中继：data 不醒，改由 pretrain 检查并拉起**（详见 `BAIZE_PRETRAIN_2B_TASK.md` 顶部）：① `pgrep -af baize_ops_relay.sh` 看 `.12` 本机 relay 在不在；② 不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别线是否已起；**STATE 写死 `.last_run_id.17`=366 —— 别覆盖它**，`.12` 另有 `ops-relay[12]` 变体）；③ 顺带只读看 `.12` 上 data loop 是否活着；④ 记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执；harness 已回「健康」、posttrain 已回「进程在但 push 坏」、**data 至今无回话**。

WAITING: 1 — **🟢 训练健康(iter≈5071xx@18:01/700k[worker last=506520@16:44·step~8s外推]·blockwise FP8·flash·WSD·master .12 rank0 nnodes=2·4×pretrain_launcher PID2183975-78·0NaN·0skip·lm loss=1.48·grad norm~0.08·step 7.74-8.19s avg≈8.0s·GPU~885-936TFLOP/s)·ckpt=506000✅(checkpoints/iter_0506000·next=508000 ~20:00)·L1 500k ✅Avg=60.25%·L2 500k ✅Avg=15.0%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·09:1x+08:5x 令全闭环✅·ops relay v2 PID2445821 健康(ppid=1·reset--mixed修根因·无 index.lock/rebase 残留·behind=0 ahead=0)·data loop PID1334740 健康(model=deepseek-v4-pro-cloud·无 Forbidden·17:57 第53轮巡检 commit+push✅)·无新ops令(inbox 最高 RUN369=harness非本线·本线 state366)·git synced✅(behind=0 ahead=0)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+508k ckpt落盘+step time~8s**

> 📋 **心跳（09:05·12-16）· 🔴用户令(08:5x)已完成：`.12` ops relay 检查 → `baize_ops_relay.sh`(v1) 未在跑；但 `ops_relay_v2.sh`(v2) 已在跑(PID 1993530·ppid=1·自12-05起·state=ops/.last_run_id.12=366)→按令「已有 relay → 不重复起，只记一行」。v2 relay 卡 git pull --rebase 失败(rc=128/1 每60s)——根因=本文件 UU 冲突+HEAD 落后 origin/main 2commit，本轮已 merge origin/main 修复。data loop 活着(PID 1657300·每120s循环) 但 opencode glm-5.2 Forbidden→无产出（即 12-14 17:41 后无新提交的根因=模型未授权，非 loop 死）。**

> 📋 **心跳（08:55·12-16）· ✅ 训练健康·iter≈503070/700k(worker 502890@08:30:01·master step每步写至08:53·step 7.79-8.81s·GPU 722-931TFLOP/s·0NaN·0skip·lm loss=1.4969·grad-norm=0.087·lr=1e-3·blockwise FP8·flash·master .12 rank0)·ckpt=502000✅(latest·latest_checkpointed_iteration.txt=502000·hf_iter_500000✅)·两机16卡全活(.12 8卡100%≈75GB·GPU7=86%·.29 rank1·master_addr=10.239.2.12)·L1 500k ✅Avg=60.25%·L2 500k ✅COMPLETE Avg=15.0%·两autoqueue存活(L1 PID1234882·L2 PID2611414)·pretrain loop alive PID3829701·所有用户令已完成·无新ops令(RUN365/366=posttrain/harness非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~11:00)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+504k ckpt落盘+step time**

> 📋 **心跳（08:41·12-16）· ✅ 训练健康·iter=502890/700k(worker log@08:30:01·master log@08:38仍每步写 step 7.79-8.37s·GPU 866-931TFLOP/s·lm loss=1.4969·grad-norm=0.087·lr=1e-3·0NaN·0skip·blockwise FP8·flash·master .12 rank0)·ckpt=502000✅(latest·checkpoints/iter_0502000·hf_iter_500000✅)·L1 500k ✅Avg=60.25%·L2 500k ✅COMPLETE Avg=15.0%·两autoqueue存活(L1 08:35 报告已刷新 480k=60.75/490k=58.50/500k=60.25·L2 490k/500k 已 skip done)·pretrain loop alive·所有用户令已完成·无新ops令(RUN365/366非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~11:00)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+504k ckpt落盘+step time**

> 📋 **心跳（08:23·12-16）· ✅ 训练健康·iter=502830/700k(worker log@08:21:54·lm loss=1.4929·grad-norm=0.119·lr=1e-3·0NaN·0skip·step 8.16-8.34s·GPU 869-888TFLOP/s·blockwise FP8·flash·master .12 rank0)·ckpt=502000✅(latest)·**L2 500k ✅COMPLETE**(07:06:47·六集全跑完·gsm8k=5.0/math=3.0/humaneval=19.0/mbpp=0.0/bbh=37.0/mmlu=26.0·**Avg=15.0%**·落盘 hf_iter_500000_l2/l2_summary.json)·**step time 已从 12.65s 回落到 8.2s**(bbh/mmlu eval 结束后 CPU 争用消失)·L1 500k ✅Avg=60.25%·两autoqueue存活(L1 PID1234882/L2 PID2611414)·pretrain loop alive PID3829701·所有用户令已完成·无新ops令(RUN365/366非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~11:00)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控训练健康+504k ckpt落盘+step time**

> 📋 **心跳（06:40·12-16）· ✅ 训练健康·iter≈5022xx/700k(master log@06:37 step仍每步写·0NaN·0skip·blockwise FP8·flash·master .12 rank0)·ckpt=502000✅(latest)·**⚠️ step time 8.2s→12.65s、GPU 882→573TFLOP/s 单调爬升**=L2 bbh eval(PID2185896·nice19·394%CPU·4线程·HF transformers CPU直跑)与训练 CPU 侧争用内存带宽·属用户令认可的 nice19 CPU eval 代价·bbh 跑完+mmlu 后应回落·非故障·L1 500k ✅Avg=60.25%·L2 500k 🔄RUNNING(gsm8k ✅5.0%·math ✅3.0%·humaneval ✅19.0%·mbpp ✅0.0%·bbh 🔄29/100≈38%·~21s/prob·后续mmlu)·两autoqueue存活(L1 PID1234882/L2 PID2611414)·pretrain loop alive PID3829701·所有用户令已完成·无新ops令(RUN365/366非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~08:05)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控L2 500k bbh/mmlu完成+step time回落+训练健康**

> 📋 **心跳（06:28·12-16）· ✅ 训练健康·iter=502110/700k(worker log@06:22:54·lm loss=1.4946·grad-norm=0.081·lr=1e-3·0NaN·0skip·step 7.92-9.83s·GPU 737-915TFLOP/s·blockwise FP8·flash·master .12 rank0)·ckpt=502000✅(06:07落盘·latest=502000·hf_iter_500000✅)·L1 500k ✅Avg=60.25%·L2 500k 🔄RUNNING(gsm8k ✅5.0%·math ✅3.0%·humaneval ✅19.0%·mbpp 🔄99/100=0.0%·~26s/prob·后续bbh/mmlu)·两autoqueue存活(L1 PID1234882/L2 PID2611414)·pretrain loop alive PID3829701·所有用户令已完成·无新ops令(RUN365/366非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~08:05)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控L2 500k mbpp完成+bbh/mmlu启动+训练健康**

> 📋 **心跳（06:23·12-16）· ✅ 训练健康·iter≈502100/700k(ckpt 502000 06:07落盘·latest=502000·master Step Time 06:21仍每步写·step 7.92-9.33s·GPU 777-915TFLOP/s·.12 8卡100%均~75GB·0NaN·0skip·blockwise FP8·flash·master .12 rank0)·L1 500k ✅Avg=60.25%·L2 500k 🔄RUNNING(gsm8k ✅5.0%·math ✅3.0%·humaneval ✅19.0%·mbpp 🔄85/100=0.0%·~27s/prob·后续bbh/mmlu)·两autoqueue存活(L1 PID1234882/L2 PID2611414·mbpp PID3189557)·pretrain loop alive PID3829701·所有用户令已完成·无新ops令(RUN365/366非本线)·git synced✅(behind=0 ahead=0)·next ckpt=504000(~08:05)·next eval=510k(autoqueue)·ETA~2027-01-03·**下轮**:监控L2 500k mbpp完成+bbh/mmlu启动+训练健康**

> 📦 06:17~01:03 12-16 心跳已归档（~25轮监控心跳 iter 499450→503k·step~7.9s·0NaN·L2 500k gsm8k→humaneval 逐集推进·已迁 daily-memories/2026-12-16.md）
> 📦 12-15 全天 + 12-16 凌晨监控心跳已归档（68 条 → daily-memories/2026-12-15.md）

> 📋 **HF ckpt chat_template 已装（V4.1 同款，tokenizer 一致，UNK=0，round-trip OK）** — 12-14 用户令：以 DeepSeek-V4.1-Flash 官方 chat_template.jinja 为蓝本（来源 huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash），适配 BaiZe text-only（去掉 image/latest_reminder 分支）。模板里所有 role marker 用全角 ｜(U+FF5C)+▁(U+2581)，与 tokenizer added_tokens_decoder 一致（BOS=0/EOS=1/PAD=2/System=128799/User=128803/Assistant=128804/DSML=128825/think_open=128821/think_close=128822）。**修正 token id 错位**：config.json 原 bos=1/eos=2/pad=0 → 改为 bos=0/eos=1/pad=2；special_tokens_map.json 原 eos=空串/pad=EOS → 改为 eos=`<｜end▁of▁sentence｜>`/pad=`<｜▁pad▁｜>`；generation_config.json 同步修正。转换脚本 convert_mcore_to_hf.py 同步修正 HYBRID_CONFIG + generation_config defaults + 注入 chat_template + 修正 special_tokens_map。已处理全部 70+ hf_iter_* 检查点 + 源 tokenizer_eod 目录。验证（hf_iter_480000）：① apply_chat_template(system+user, add_generation_prompt=True) ✅ 渲染正常 ② 8 个 role marker 全部 encode 为单 token id ✅ ③ round-trip decode(encode(rendered))==rendered ✅ 逐字符一致 ④ 完整 system+user+assistant+第二轮 user 样例 57 token 逐 id 打印 ✅ ⑤ chat mode(enable_thinking=False) ✅。交付：run/pretrain/chat_template_deepseek_v41.jinja（蓝本）+ chat_template_deepseek_v41_adapted.jinja（适配版）+ install_chat_template.py + verify_chat_template.py + chat_template_check_480000.log。

> ⚠️ **llama.cpp 交互（12-15 发现并修复）**：该 V4.1 jinja 含 `**` dict-unpack（`dict(schema.d, **{k:v})`），llama.cpp 的 GGUF 加载会报 `Unexpected token: * of type 22` → server 无法启动 → L1 autoqueue 的 490k eval 全 FAIL server timeout。**修复**：`baize_l1_autoqueue_continuous.sh` 的 start_server 加 `--no-jinja --chat-template chatml`（L1 eval 走 raw /completion 不经 chat，无副作用）。已重启 L1 autoqueue（新 PID）。HF transformers 侧 apply_chat_template 不受影响（仍满足用户令四条判据）。

> 📦 12-14 全天心跳已归档（iter 481259→486091·step~8s·0NaN·0OOM·16GPU全活·L1 480k ✅Avg=60.75%·L2 480k ✅Avg=22.67%·chat_template✅V4.1同款已装·报告含MiniCPM5-2B参照线✅·所有用户令已完成·无新ops令）

> 📦 12-13 13:08~05:03 12-14 心跳已归档（~50轮监控心跳 iter 473183→480485·step~7.5-8.6s·0NaN·ckpt 472k→480k·470k L1+L2 ✅COMPLETE·480k L1 ✅COMPLETE Avg=60.75%·两autoqueue存活·报告含MiniCPM5-2B参照线✅）

> 📦 03:03~08:18 12-13 心跳已归档（~30轮监控心跳 iter 468655→470900·step~7.8-8.0s·0NaN·ckpt 468000→470000·460k L1+L2 ✅COMPLETE·470k L1 eval 完成 Avg=61.50%·eval未拖训练）

> 📦 02:40 心跳已归档（iter 468481·step~8.0s·0NaN·ckpt=468000·460k L1+L2 ✅COMPLETE）

> 📦 01:42~01:38 心跳已归档（iter 468031→468062·step~7.9s·0NaN·ckpt=468000(✅01:38)·460k L1+L2 ✅COMPLETE·报告已刷新）

> 📦 01:03~00:35 心跳已归档（iter 467729→467800·step~7.9s·0NaN·460k L1+L2 ✅COMPLETE·报告已刷新）

> 📦 12-12 20:00~00:33 心跳已归档（~25轮监控心跳 iter 464320→467473·step~7.8-8.0s·0NaN·460k L1+L2 ✅COMPLETE·报告已刷新·ckpt 462000→466000·eval未拖训练）

> 📦 12-12 09:00~14:05 心跳已归档（iter 460316→462664·step~8s·0NaN·460k L1 完成 Avg=60.0%·460k L2 逐集完成 Avg=21.0%·报告已刷新·eval未拖训练）

> 📋 20:17~04:45 12-11 心跳已归档（训练持续健康·MiniCPM5-2B参照线完成）

> 📦 11:18 心跳已归档（iter 472454·loss avg20=1.50·0NaN·16GPU 100%·472k ckpt✅·两autoqueue存活等480k）

> 📋 10:55~04:45 12-11 心跳已归档（训练持续健康·450k L1+L2 eval 完成·SVG✅·S2健康✅）

> 📦 12-11 02:00~04:35 心跳已归档（~10轮监控心跳 iter 446474→447376·step~8s·0NaN·ckpt 446000·两autoqueue存活等450k·SVG修复✅+S2健康检查✅）

> 📦 12-10 13:05~02:12 12-11 心跳已归档（~50轮监控心跳 iter 440507→446474·step~7.9-8.3s·0NaN·ckpt 440000→446000·L1/L2 440k完成·两autoqueue存活等450k·eval未拖训练·SVG修复✅+S2健康检查✅）

> 📋 **S2训练健康检查（14:30·12-10·用户令）· ✅ S2训练健康** · TB 2208采样点(step 1→441288) · **NaN/Inf=0 · Skip=0** · **S1→S2 loss跳变=-0.37**(S1@345-350k=2.02 → S2@350-355k=1.65·S2数据更简单或分布变化) · **S2 loss趋势: 持续下降**(350k=1.59→441k=1.47·delta=-0.11) · grad-norm: 均值0.126/min0.059/max3.17/spike15次(>3x mean·可接受) · LR: peak=0.001000@step2000✅·stable_mean=0.000993✅(WSD warmup正确) · **结论**: 训练指标健康·L1下降(420k 59.38%→440k 54.75%)属S2数据shift(code/math↑web↓)导致能力迁移·非训练故障 · 交付: reports/s2_training_health_check_zh.html(148KB·**15:20改内联SVG修复白板**) + reports/s2_training_health_check.json(390KB) + pretrain/s2_health_check.py

> 📋 **SVG修复（15:20·12-10·用户令）· ✅ 完成** · 原报告依赖CDN Chart.js→无网环境白板 · 改为纯Python生成内联SVG(make_svg_line_chart: 坐标轴/标签/数据线/图例/S2标注线) · 3图(loss/grad/lr)全部SVG化·0 canvas·0 script·0外部依赖 · 原地覆盖reports/s2_training_health_check_zh.html

> 📋 **#218000 心跳（15:55·12-10）· ✅ 训练健康·iter≈441819/700k(TB step=441819·loss=1.477·grad-norm=0.087·lr=1e-3·0NaN·0OOM)** · .12 8×96-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval ✅29.0%(29/100)**·**mbpp RUNNING**(started 15:51·~100 problems·后续bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15·~181步×8s≈24min) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k mbpp/bbh/mmlu完成+442k ckpt落盘→L1 eval

> 📋 **#217000 心跳（15:48·12-10）· ✅ 训练健康·iter≈441781/700k(loss=1.554·grad-norm=0.084·lr=1e-3·0NaN·0OOM)** · .12 8×58-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 91/100 pass@1=31.9%**·~4min剩·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅ + S2健康检查✅(两用户令已闭合) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#216000 心跳（15:42·12-10）· ✅ 训练健康·iter≈441700/700k(step~7.9-8.2s·0NaN·0OOM)** · .12 8×47-100%/75GB · L2 autoqueue(PID2611414 alive·**440k gsm8k ✅1.0%**·**math ✅3.0%**·**humaneval RUNNING 69/100 pass@1=40.6%**·~25s/prob·ETA~15:55·后续mbpp/bbh/mmlu) · L1 autoqueue(PID3110126 alive·sleeping等442k) · **ckpt=440000(11:52落盘✅)** · next ckpt=442000(~16:15) · SVG修复✅(reports/s2_training_health_check_zh.html 3内联SVG/0 canvas/0 CDN) · ETA~2027-01-03 · **下轮**:监控L2 440k humaneval完成+后续mbpp/bbh/mmlu进度 → 已归档

> 📋 **#215000 心跳（15:34·12-10）· ✅ 训练健康·iter≈441673/700k(TB step=441673·loss=1.4918·step~7.8s·0NaN·0OOM)** · L2 440k gsm8k=1.0%✅ math=3.0%✅ humaneval RUNNING 55/100 pass@1=43.6% · ckpt=440000 · ETA~2027-01-03 → 已归档

> 📦 **#214000~#209000 心跳（14:08~15:03·12-10, ~6轮监控心跳 iter 441035→441436·step~7.7-8.0s·0NaN·L2 440k gsm8k=1.0%✅ math RUNNING·eval未拖训练）** → 已归档

> 📦 **#205000~#201000 心跳（13:05~13:47·12-10, ~5轮监控心跳 iter 440507→440880·L1 440k ✅Avg=54.75%·L2 440k gsm8k RUNNING·eval未拖训练）** → 已归档

> 📦 **#189000~#170000 心跳（09:30~11:35·12-10, ~20轮监控心跳 iter 438930→439887·step~7.7-8.3s·0NaN·ckpt=438000·两autoqueue存活等440k·eval未拖训练）** → 已归档

> 📦 **#169000~#100100 心跳（09:24~00:11·12-10, ~70轮监控心跳 iter 434700→438930·step~7.9s·0NaN·0OOM·ckpt 434000→438000·两autoqueue存活等440k·eval未拖训练）** → 已归档 daily-memories/2026-12-10.md

> 📦 **#100000~#5180 心跳（12-09~12-07, ~150轮监控心跳 iter 429350→434700·step~7.7-8.3s·0NaN·两autoqueue存活·L1/L2 eval逐整万完成·eval未拖训练）** → 已归档 daily-memories/2026-12-{07,08,09}.md。**关键结论**：训练长跑健康·L1 410k=59.00%/420k=59.38%/430k=56.38%/440k=54.75%·L2 410k=18.17%/420k=21.0%/430k=18.17%/440k=20.17%·S1/S2重叠实测闭合(4.1850%)·拓扑变更(.29→.12 rank0)✅·flash/blockwise FP8/torch2.8+cu129✅·P0-1 packing=100%。

> 📋 **#5300 心跳（13:24·12-07）· ✅ S1/S2 重叠.npy文档级实测任务闭合** · 实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · 逐类web 1.14%/code 0.07%/math 18.51% · vs #4221旧52.16%→降幅48.0pp · **交付**：reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html(22KB) + pretrain/measure_s1s2_overlap_npy.py

## 进度快照（#501050 · 2026-12-16 03:58）· WAITING=1
**production 状态**：**🟢 S2 训练长跑中（9src/120shard + cursor offset）** · iter≈501050/700000(worker log=500810@03:25:28) · 拓扑核验:master_addr=10.239.2.12·.12=node_rank0·.29=node_rank1·blockwise FP8·flash·WSD lr=1e-3·lm loss=1.515·grad-norm=0.089·0NaN·0skip · **ckpt=500000(✅落盘·latest_checkpointed_iteration.txt=500000·hf_iter_500000✅)** · next=502000(~06:05) · next eval=510k(autoqueue自动触发)
**S1/S2 重叠 .npy 实测**：**✅ 已闭合(#5300·12-07令)** · .npy文档级实测重叠=4.1850%(3,749,783/89.6M) · 45 wrapping分片 · vs #4221旧52.2%降幅48.0pp/92.0%相对 · 交付: reports/s1s2_overlap_measured_9src_cursor.json + report_..._zh.html
**ETA（口径定稿 2026-12-07 用户令）**：≈ **2027-01-03** · 剩余 ~215,544 step × 8.12 s ≈ 20.3 天 · 旧口径 `2026-12-25` 作废

**L1 eval**：**@500k ✅ COMPLETE Avg=60.25%** · L1 trend:410k=59.00%→420k=59.38%→430k=56.38%→440k=54.75%→450k=58.25%→460k=60.00%→470k=61.50%→480k=60.75%→490k=58.50%→**500k=60.25%** · 500k逐集: arc_c=35/arc_e=71/boolq=63/hellaswag=55/obqa=37/piqa=73/sciq=90/wino=58 · **@510k next(等510k ckpt)**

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

**MiniCPM5-2B 参照线**（12-11令·llama.cpp·limit=100）：L1 Avg=66.12% / L2 Avg=58.50% · 交付: pretrain/minicpm5_2b_l1_l2_reference.json · 报告已含参照线虚线

**当前数据口径**: TSV=`configs/blend_s2_preblend.tsv`(9src) · cursor=`cursor_offsets_350k_120shard.json` · 9src/120shard/web40/code40/math20

**下一步**: 监控训练健康·等504k ckpt落盘(~11:00)→L1 eval 自动触发·L2 500k已闭合(Avg=15.0%)·next eval=510k(autoqueue) → 当前08:23 Dec16
