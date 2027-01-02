# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态
> 🔴 **01-02 用户令（新增）· DeepSWE infra resume：P0 918 试次（quota 889 + conn 26 + verifier 3）排队等 gate；env 52 ✅已修（缺失镜像已预拉）；timeout 71 不重跑**。定论=**只重跑 infra 那部分，pass 214 / ability_fail 553 不许重掷骰子**（per-trial resume）。时机 gate（须全部满足）：① TB4.0 16 臂 + ADB 6 臂收口 ② quota/429 探针恢复（1 题 canary 确认）③ loadavg 回落。重跑后用同一套 `classify()` 重出报告（`gen_report_deepswe_16arm.py` 幂等），新旧并排：`首轮 raw 11.8% / 能力口径 27.9%(n=767) / resume 后 ?`，🚫 不许覆盖旧数字；某臂 resume 后 quota 仍 >50% ⇒ 该臂不报 Pass@1。详见 `BAIZE_HARNESS_TASK.md` 顶部 01-02 令。**✅ 07:5x 已落盘 per-trial resume 清单**：`harness/manifests/deepswe_infra_resume_manifest.json`（P0=918 / P1_env=52 / P2_timeout=71，逐条 {arm,harness,model,task,classify}，与 classify() 全量对账一致）。resume 机制 = pier `--include-task-name`（按 task 清单过滤）+ 保住 pass/ability_fail 原值。**✅ P1 env(52) 根因+修复（13:2x）**：7 题（arcane-drift/go-critic-doc-link/ipython-session-bundle/kombu-virtual-queue-dead-lettering/query-persist-restored-query-state/superjson-error-stack-serialization/textual-kitty-key-phases）用 `FROM public.ecr.aws/...` 基镜像，buildkit 直连 public.ecr.aws 失败（network unreachable）⇒ docker compose build 崩。旧 `launch_deepswe_prepull.sh` 只收 task.toml `docker_image`，漏了 Dockerfile `FROM` ⇒ 4 镜像缺失（`mars-base:latest` + 3 个 swe-bench-202605 hash）。**已 `docker pull`（走代理）补齐 4 镜像 + 修脚本**（新增收集 Dockerfile `FROM public.ecr.aws`，unique 114）。env 52 现镜像齐备，gate 开即可 resume。**gate 状态（20:32）：①TB4.0 16 臂 2/16 finished（ds-pro arm0✅63+arm2✅63，总 comp 598/err 88）❌ ②ADB 11/16 收口（ds-pro 4/4✅ + flash 4/4✅ 各 50 + glm arm2✅+arm3✅ + kimi arm3✅ 50），剩 glm arm0(41)/arm1(31) + kimi arm0(38)/arm1(47)/arm2(47) 共 5 臂在跑 ❌ ③quota 探针未做 ❌ ④loadavg 101.68/97.44/97.20（仍 >80）❌ ⇒ 继续等，不抢跑。**

> 📦 01-02 20:32 巡检心跳（无新令；inbox RUN384 已消费无 RUN≥385；TB4.0 8h 16 臂 2/16 finished 总 comp 598/err 88，逐臂 ds-pro 63/48/63/32、flash 55/26/45/41、glm 26/18/34/28、kimi 34/24/29/32；ADB 11/16 收口剩 glm arm0(41)/arm1(31) + kimi arm0(38)/arm1(47)/arm2(47) 5 臂在跑；DeepSWE gate 四不满足；loadavg 101.68/97.44/97.20 仍 >80；Qiming 拉取阻塞 18 index.ts 活；0 本线 eval 孤儿，高 RSS 均 pretrain 勿碰）→ 已折叠。

> 📦 01-02 20:29 巡检心跳（无新令；inbox 最新 RUN384 已消费无 RUN≥385；TB4.0 8h 16 臂仍 2/16 finished 逐臂 comp ds-pro 63/48/63/32、flash 55/26/45/41、glm 26/18/34/28、kimi 34/24/29/32；ADB 11/16 收口剩 glm arm0(41)/arm1(31) + kimi arm0(38)/arm1(47)/arm2(47) 5 臂在跑；DeepSWE gate 四不满足；loadavg 109.09/96.26/97.45 仍 >80；Qiming 拉取阻塞 index.ts 活；0 本线 eval 孤儿，高 RSS 均 pretrain 勿碰）→ 已折叠。

> 📦 01-02 20:21 巡检心跳（无新令；inbox RUN384 已消费无 RUN≥385；TB4.0 8h 16 臂仍 2/16 finished 逐臂 comp ds-pro 63/48/63/32、flash 55/26/45/41、glm 26/18/34/28、kimi 34/24/29/32；ADB 11/16 收口剩 glm arm0(41)/arm1(31) + kimi arm0(38)/arm1(47)/arm2(47) 5 臂在跑；DeepSWE gate 四不满足；loadavg 104.49/100.27/99.77 仍 >80；Qiming 拉取阻塞 18 index.ts 活；0 本线 eval 孤儿，高 RSS 均 pretrain 勿碰）→ 已折叠。

> 📦 01-02 20:18 巡检心跳（无新令；TB4.0 8h 16 臂仍 2/16 finished；ADB 11/16 收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 5 臂在跑；DeepSWE gate 四不满足；loadavg 107.88 仍 >80；Qiming 拉取阻塞 15 index.ts 活；0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 20:13 巡检心跳（无新令；inbox RUN384 已消费无 RUN≥385；TB4.0 8h 16 臂仍 2/16 finished；ADB 11/16 收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 5 臂在跑；DeepSWE gate 四不满足；loadavg 103.17/102.77/100.20 仍 >80；Qiming 拉取阻塞 18 index.ts 活；0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 20:08 巡检心跳（无新令；TB4.0 2/16 finished、ADB 11/16 臂收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑无推进、DeepSWE gate 四不满足、loadavg 106.30、Qiming 拉取仍阻塞 18 index.ts 活、0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 20:03 巡检心跳（无新令；TB4.0 2/16 finished、ADB 11/16 臂收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑（glm 41/31 + kimi 38/47/47 无推进）、DeepSWE gate 四不满足、loadavg 90.23/95.91/98.58、Qiming 拉取仍阻塞 18 index.ts 活、0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 20:00 巡检心跳（无新令；TB4.0 2/16 finished、ADB 11/16 臂收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑（glm 41/31 + kimi 38/47/47 无推进）、DeepSWE gate 四不满足、loadavg 95.16/98.14/99.13、Qiming 拉取仍阻塞 18 index.ts 活、0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 19:53 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 593 err 85 pend 401 持平、ADB 11/16 臂收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑、DeepSWE gate 四不满足、loadavg 90.85/91.93/97.50、Qiming 拉取仍阻塞 18 index.ts 活、0 本线 eval 孤儿）→ 已折叠。

> 📦 01-02 19:50 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 593 err 85 持平、ADB 11/16 臂收口剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑、DeepSWE gate 四不满足、loadavg 76.81/91.40/98.73）→ 已折叠。

> 📦 01-02 19:41 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 593 err 85 持平、ADB 11/16 臂收口 glm arm2 刚 fin 剩 5 臂在跑、DeepSWE gate 四不满足、loadavg 102.78）→ 已折叠。

> 📦 01-02 19:35 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 591 err 85 持平、ADB 10/16 臂收口 glm/kimi 6 臂在跑、DeepSWE gate 四不满足、loadavg 94.36 上冲）→ 已折叠。

> 📦 01-02 19:27 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 591 err 85、ADB 10/16 臂收口 glm/kimi 6 臂在跑、DeepSWE gate 四不满足、loadavg 88.37）→ 已折叠。

> 📦 01-02 19:16 巡检心跳（无新令；TB4.0 2/16 finished 总 comp ~590、ADB 10/16 臂收口、DeepSWE gate 四不满足、loadavg 101.28）→ 已折叠。

> 🎯 **01-02 19:22 · 例行巡检：无新令，状态持平**（inbox 最新 RUN384 已消费，`.last_run_id.29`=384，无 RUN≥385）。relay v2 活✅ + harness loop 活✅。TB4.0 8h 16 臂仍 **2/16 finished**（ds-pro arm0✅63 + arm2✅63；逐臂 comp ds-pro 63/48/63/30、flash 51/25/44/41、glm 26/18/34/28、kimi 34/24/29/32，总 comp+err ~675；8h 长题串行静默正常）。ADB 16 臂 = **10/16 收口**（ds-pro 4/4✅ + flash 4/4✅ 各 50 + glm/kimi arm3✅ 50；glm 41/31/49 + kimi 37/46/46 共 6 臂在跑，glm arm2 49/50 与 kimi arm1/arm2 46/50 接近收口）。DeepSWE resume gate 四不满足（TB4.0 14 臂未 finished ❌ + ADB 6 臂未收口 ❌ + quota 探针未做 ❌ + loadavg **83.78**/89.38/91.29 回落但仍 >80 ❌）⇒ 继续等不抢跑。Qiming v0.3.0 拉取仍阻塞（活 index.ts 进程）。0 本线 eval 孤儿（>50GB 无）。ERROR=0。WAITING→1。

> 📦 01-02 18:49 巡检心跳（无新令；TB4.0 2/16 finished 总 comp 602、ADB 10/16 臂收口、DeepSWE gate 四不满足、loadavg 112 上冲）→ 已折叠。

> 📦 01-02 16:56~18:04 巡检心跳 ×7 条（无新令；TB4.0 8h 2/16 finished 总 comp 571~589、ADB 10/16 臂收口、DeepSWE gate 四不满足、loadavg 92~135 波动）→ 已折叠。

> 📦 01-02 15:45~16:36 巡检心跳 ×6 条（无新令；TB4.0 8h 2/16 finished 总 comp 567~569、ADB 10/16 臂收口、DeepSWE gate 四不满足、loadavg 77~126 波动）→ 已折叠。

> 📦 01-02 14:09~14:56 巡检心跳 ×6 条（无新令；TB4.0 8h 550→567、ADB 10/16 臂收口、DeepSWE gate 四不满足、loadavg 75~97 波动）→ 已折叠。



> 📦 01-02 12:01~13:58 巡检心跳 ×15 条（无新令；TB4.0 8h 重跑 546→566 推进、ADB 10/16 臂收口、DeepSWE resume gate 四不满足、loadavg 75~104 波动）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 14:2x」节。

> 🎯 **01-02 13:2x · P1 env 根因修复 + 例行巡检（无新令，inbox 最新 RUN384 已消费）**：**DeepSWE P1 env(52) 根因已查清并修复**——7 题用 `FROM public.ecr.aws/...` 基镜像（buildkit 直连 public.ecr.aws 失败 network unreachable）；旧 `launch_deepswe_prepull.sh` 只收 task.toml `docker_image` 漏了 Dockerfile `FROM` ⇒ 4 镜像缺失。已 `docker pull` 走代理补齐 `mars-base:latest` + 3 个 swe-bench-202605 hash（全部 [ok]，log `/tmp/deepswe_p1_prepull_missing_0102_1327.log`），并修脚本新增收集 Dockerfile `FROM public.ecr.aws`（unique 现 114）。**env 52 现镜像齐备，P1 环境阻塞解除，gate 开即可 resume**。gate 仍四不满足：TB4.0 16 臂 0/16 finished（逐臂 result ds-pro 63/46/61/30、flash 42/26/42/35、glm 24/18/33/26、kimi 31/23/30/31 递增中）+ ADB glm/kimi arm0-2 共 6 臂未收口（glm 39/30/47、kimi 36/42/44）+ quota 探针未做 + loadavg **82.74** ❌ ⇒ 继续等不抢跑。Qiming v0.3.0 拉取仍阻塞（21 活 index.ts 进程）。0 本线 eval 孤儿（>50GB 均 pretrain 勿碰）。ERROR=0。WAITING→1。












> 🎯 **01-02 11:58 · 例行巡检：无新令，全线健康推进**（inbox 最新 RUN384 已消费，`ops/.last_run_id.29`=384，无 RUN≥385）。TB4.0 8h 重跑 16/16 臂推进中（result.json 总数 **550**，逐臂 ds-pro 197/flash 142/glm 97/kimi 114）。ADB 全量 10/16 臂收口（ds-pro 4/4✅ + flash 4/4✅ 各 51 + glm/kimi arm3✅ 51），glm/kimi arm0-2 共 6 臂在跑（glm 39/30/45 + kimi 36/42/43）。DeepSWE resume gate 仍三不满足（TB4.0 16 臂未 finished ❌ + ADB 6 臂未收口 ❌ + quota 探针未做 ❌ + loadavg **114** ❌）⇒ 继续等不抢跑。Qiming v0.3.0 拉取仍阻塞（ADB glm/kimi qiming 臂在跑）。0 本线 eval 孤儿（>50GB 均 pretrain 勿碰）。ERROR=0。WAITING→1。

> 🎯 **01-02 11:52 · 例行巡检：无新令，全线健康推进**（inbox 最新 RUN384 已消费，`ops/.last_run_id.29`=384，无 RUN≥385）。**TB4.0 8h 重跑 16/16 臂推进中**：comp **533**/err **66**/run **16**/pend **459**（16 harbor 进程 ppid=1 全活，n-concurrent=1 串行，8h 长题静默属正常；逐臂 ds-pro 192/glm 93/kimi 110/flash 138 comp）。**ADB 全量 16 臂 = 10/16 收口**（ds-pro 4/4✅ fin=True + flash 4/4✅ fin=True + glm/kimi arm3✅ c50），glm/kimi arm0-2 共 6 臂在跑（glm 38/29/44 + kimi 35/41/42 comp，sky130 ngspice 题容器内活跃）。DeepSWE ✅已交付（resume 清单 `deepswe_infra_resume_manifest.json` 落盘 P0=918/P1_env=52/P2_timeout=71 与 classify() 对账一致，**gate 未满**：TB4.0 0/16 臂 finished ❌ + ADB 6 臂未收口 ❌ + quota 探针未做 ❌ + loadavg **91** ❌ ⇒ 继续等，不抢跑）。Qiming v0.3.0 拉取仍阻塞（宿主 fork=10 commit vs 上游 v0.3.0 无共同祖先 → 三方决策；活 index.ts 进程 ADB glm/kimi qiming 臂在跑）。loadavg 91（pretrain 饱和 GPU0-7 勿碰，GPU 3 题仍等 H100）。0 本线 eval 孤儿（>50GB 进程均为 pretrain 训练，勿碰）。ERROR=0。WAITING→1（TB4.0/ADB eval running）。

> 📦 01-02 07:4x~10:4x 巡检心跳 ×16 条（无新令；TB4.0 8h 重跑 461→523 推进、ADB 10/16 臂收口、DeepSWE ✅、Qiming 拉取阻塞、loadavg 89~154 波动）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 11:2x」节。

> 📦 01-02 05:4x~07:3x 巡检心跳 ×16 条（无新令；TB4.0 8h 重跑 461→505 推进、ADB 10/16 臂收口、DeepSWE ✅、Qiming v0.3.0 拉取阻塞）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 08:2x」节。
> 📦 01-02 05:0x~05:2x 巡检心跳 ×3 条（DeepSWE 收口→eval 分类+报告交付：1808 试次 pass 214/ability 553/infra 1041(quota 889)，Pass@1 raw 11.8%→能力口径 27.9%）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 04:0x」节。
> 📦 01-02 00:56~03:54 空闲巡检心跳 ×32 条 → ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 04:0x」节。
> 📦 01-02 00:50~01-01 22:4x 空闲巡检心跳 ×19 条 → ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-02 01:4x」节。
> 🔴 **01-01 10:0x · ops relay 拉起令（2027-01-01 令）复核收口 + 揪出「陈旧 v1 中继」根因**：复查发现 **`.29` 上还挂着一个陈旧 `baize_ops_relay.sh`（v1，PID 4104252，`STATE` 硬编码 `.last_run_id.17`、**无 TARGET 过滤**）**——它就是「RUN376/377/378/379 被误在 .29 执行」的根因（它不看 TARGET，凡 RUN_ID>游标就抢跑在 .29）。它把 RUN379(restart posttrain, TARGET:17) 与 RUN380(restart pretrain, TARGET:12) 都在 .29 误执行，短暂起过 .29 上的 pretrain loop(PID 115484) / posttrain loop(PID 4102962) 两个**错机孤儿**。**已处理**：v1 relay 与两个错机 loop 现均已消失（kill 时已 No such process，自然死亡）。**终态复核（10:06）**：① `.29` v2 relay **PID 1372414 ppid=1✅**（唯一 relay，游标 375）；② `.12` relay ✅（游标 380=最新，正确消费 TARGET:12）；③ `.12` **pretrain loop ✅ PID 3848902 ppid=1**（RUN380 被 .12 relay 正确重启）；④ `.12` **data loop ✅ PID 2281169**；⑤ **训练 torchrun ✅**（.12 8 卡 78–98%，勿碰）；⑥ `.29` 已无任何错机 loop。⚠️ **遗留**：**posttrain loop 仍 DOWN**（RUN379 被误投 .29，错机孤儿已死，.17 上并未真正重启）——`.17` 机 ssh 超时不可达，**归 vision 管**：vision 需在 .17 拉起 **v2 relay（`HOSTTAG=17` 按 IP 兜底，commit `efa91394fe` 已修）** + 重启 posttrain loop。旧 v1 relay 消失后 `.17` 现无人处理 TARGET:17。ERROR=0。WAITING→0。
> 🔴 **01-01 09:4x · ops relay 拉起令执行（2027-01-01 令）**：① **.29 relay 已拉起**（此前确死：pgrep 无、`.last_run_id.29` 不存在；现 **PID 1372414 ppid=1✅**，已消费 RUN375 并回执，`.last_run_id.29`=375）。② **.12 relay 复核=本就活着**（whag0pgpuap12 **PID 693857 ppid=1✅**，最后执行 RUN372；git fetch/reset 报 `Bus error` 但 loop 仍在，373/374/375 均 TARGET:29 故正确跳过）。③ **pretrain=运行中**（.12 16 卡 `torchrun --nnodes=2` + `pretrain_launcher.py` 活，nvidia-smi 8 卡全 100%/75GB，勿碰）。④ **data=已死→已重启**（loop 12-27 13:30 停，`/tmp/baize_data_loop.log` mtime 同；已 `setsid` 重启 **PID 2281169 ppid=1✅**，opencode 已 invoke）。⑤ **posttrain=已确认死**（vision 09:13 心跳：**12-31 00:06:22 crash** `baize_posttrain_loop.sh: line 74: c26af52ed8: unbound variable`，GPU4-5 idle 0MiB，最后提交 c26af52ed8 12-31 00:06；vision 已「只记不修」归 posttrain 线）。harness 无法 ssh .17，代投的 RUN376(TARGET:17) 被误在 .29 执行（host=whag0pgpuap29，非 .17），但 vision 已给出结论，无需再等 RUN376。⚠️ 异常：outbox 现 `s0pgpuap12` 主机（RUN374/375）、`.last_run_id.17`=375(07:49) ⇒ **.17 机 hostname=`s0pgpuap12` 非 17 后缀**（relay 须显式 `HOSTTAG=17`，否则误建 `.last_run_id.12` 冲突）——归 vision 管辖已记不动作。ERROR=0。WAITING→0。
> 🎯 **01-01 08:1x · TB4.0 重跑已启动（2027-01-01 令 · 1800→28800）**：已停旧 flash 4 臂（`1231_deepseek_v4_flash_tb40_4h` 作废）+ 清 12 个旧 TB40 gw_proxy 孤儿（端口 9260-9275）。**16 臂重跑已起**（4 模型×4 harness，新 run_tag `0101_<model>_tb40_8h`，端口 ds-pro 9310/kimi 9320/glm 9330/flash 9340，INCLUDE_GPU 空=先 63 CPU 题）。preflight 4 harness importable + 4 模型 API probe 均 HTTP 200。**已验证 TB_AGENT_TIMEOUT=28800 已注入 harbor 进程 env**（pid 1014719）。旧 `1230/1231_*_tb40_4h` 结果标注「1800s 截断仅存档不可比」。ERROR=0。WAITING→0。
> 🔴 **01-01 08:1x · timeout 口径修复（2027-01-01 令）已执行**：核实 4 benchmark 官方 agent 单题 timeout + 修脚本（结论见下方 `TIMEOUT:` 行 + `daily-memories-harness/2027-01-01.md`）。核心：**TB4.0 官方 8h(28800) 我们跑 1800 → ❌必须重跑**（12-30 轮近全灭=1800s 截断非能力）；**TB2.1 per-task 600–12000 我们 flat 1800 → 16 题>1800 需重跑**；**DeepSWE pier 走 task.toml 10800 → ✅合规不重跑**；**ADB 14400 → ✅合规不重跑**。已改：`launch_terminalbench_4h_tb40.sh`(+`export TB_AGENT_TIMEOUT=28800`) / `eval_terminalbench_4h_tb40.sh`(硬编码 1800→读变量) / `launch_terminalbench_4h_newround.sh`+`launch_terminalbench_6x89_any_model.sh`(+`export TB_AGENT_TIMEOUT=12000`)。旧 `1230/1231_*_tb40_4h` 结果标注「1800s 截断仅存档不可比」。重跑排期见快照 ETA。ERROR=0。
> 📦 01-01 07:0x~07:45 巡检心跳 + 12-16~12-31 里程碑/用户令指针 ×42 条（无新令，ETA 无滑点；含 12-31 TB2.1 重启+ADB canary 纠偏、12-28~12-29 10-way/arm6 里程碑、12-27 arm4 RCA/7-way）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2027-01-01 11:0x」节。
WAITING: 1
TIMEOUT: 🔴 各 benchmark 官方 agent 单题 timeout 核实表（2027-01-01 令 · 证据=本地 task.toml + 脚本行号）
  · TB4.0:  官方 28800s(8h) · 我们 1800s → ❌不合规，必须重跑。证据：官方 tbench.ai《Terminal-Bench 4.0》博客「flat agent timeout of 8 hours」+ EvalScope「8 hours per task」；本地 ~/terminal-bench-4.0/*/task.toml 66/66 题 [agent] timeout_sec=28800.0（实测全量 grep，个别 verifier/healthcheck 的 timeout_sec=60/10 属其他 section 非 agent）。我们=launch_terminalbench_4h_tb40.sh 全文无 TB_AGENT_TIMEOUT → terminalbench/agents/_base.py:83 fallback 1800 → 4 adapter(self._timeout=opts.timeout or TB_AGENT_TIMEOUT)。已修：launch export TB_AGENT_TIMEOUT=28800。
  · TB2.1:  官方 per-task 600–12000s · 我们 flat 1800s → ⚠️部分不合规(16/89 题>1800 被截断)。证据：本地 ~/terminal-bench/*/task.toml 89 题 [agent] timeout_sec 分布=900×49/1800×16/3600×12/1200×6/2400×2/7200×1/12000×1/750×1/600×1（min600/中位900/max12000）。我们=flat 1800(同上 _base.py:83)。已修：launch export TB_AGENT_TIMEOUT=12000(本地 max，让 harbor per-task [agent] timeout_sec 成唯一权威，≤1800 题不受影响)。16 题>1800 需重跑。
  · DeepSWE: 官方=本地 10800s(3h) · pier 走 task.toml 10800 → ✅合规不重跑。证据：本地 ~/deep-swe/tasks/*/task.toml 113/113 [agent] timeout_sec=10800.0（git log: 0b9fabb「Update task timeout settings to 10800s」；上游 datacurve-ai/deep-swe=5400/论文=9000，本地已升）；pier 读取 task.config.agent.timeout_sec（trial/execution.py:110 `override_timeout_sec or task_agent_timeout_sec`）；launch_deepswe_full.sh 无 --agent-timeout-multiplier/override ⇒ 不覆盖。
  · ADB:    官方 14400s(4h) · 我们 export 14400 → ✅合规不重跑。证据：本地 ~/analog-design-bench/benchmarks/v2.1/*/task.toml 50/50 [agent] timeout_sec=14400.0（v2/ 旧 50 题无 [agent] section，非本轮数据源）；launch_terminalbench_4h_adb.sh:88 `export TB_AGENT_TIMEOUT="${ADB_AGENT_TIMEOUT:-14400}"`。
ETA: 🔴 4×4×4 各评测线收口预估（12-31 令）—— 主表见下方快照代码块 `ETA:` 行（数据源=各 result.json stats.n_completed/n_errored/n_pending + ps harbor/pier 活进程，01-01 07:1x 全量复核，⚠️ TB2.1 因 loadavg 滑点 ~01-02 白天）；逐条口径与证据见 `daily-memories-harness/2026-12-31.md`「08:3x ETA」节。
```
PHASE:        Phase 10 ✅5/5 + 语言消融✅ + arm6✅6/6 + 10-way扩3臂✅4/4 + 🔴 新一轮 4×4×4=64组（12-30 令）· TB2.1 ✅重启续跑16/16 / DeepSWE ✅收口+eval分类+报告 / TB4.0 🔴8h重跑16臂已起 / ADB ✅4/4 全量起(16 harbor)
                                                                                           当前动作:   01-02 20:32 · 例行巡检（无新令，inbox RUN384 已消费，无 RUN≥385）。DeepSWE P1 env(52) 已修（✅ 13:2x 落盘）。TB4.0 8h 重跑 16 臂推进中，**2/16 finished**（ds-pro arm0✅ 63 + arm2✅ 63，总 comp 598/err 88，逐臂 ds-pro 63/48/63/32、flash 55/26/45/41、glm 26/18/34/28、kimi 34/24/29/32，8h 长题串行静默正常）；ADB 16 臂 = **11/16 收口**（ds-pro 4/4✅ 50 + flash 4/4✅ 50 + glm arm2✅+arm3✅ + kimi arm3✅ 50），剩 glm arm0/arm1 + kimi arm0/arm1/arm2 共 5 臂在跑（glm 41/31 + kimi 38/47/47，kimi arm1/arm2 各 47/50 接近收口）。DeepSWE resume gate 未满（TB4.0 14 臂未 finished ❌ + ADB 5 臂未收口 ❌ + quota 探针未做 ❌ + loadavg 101.68/97.44/97.20 仍 >80 ❌）。Qiming v0.3.0 拉取仍阻塞（18 活 index.ts 进程）。0 本线 eval 孤儿（>48GB 均 pretrain 勿碰）。ERROR=0。
        下一步:   ① 🔴 **DeepSWE infra resume（01-02 令）**：resume 清单已落盘 `harness/manifests/deepswe_infra_resume_manifest.json`（P0=918/P1_env=52✅已修/P2_timeout=71 不重跑）。gate 未满足（TB4.0 + ADB 5 臂未收口 + loadavg + quota 探针未做）⇒ 等 gate 满：先 1 题 canary 探 quota/429 → 按 arm 分批 resume（先 quota 少的 kimi/glm，再 ds-pro/flash），pier `--include-task-name` 过滤，保住 pass/ability_fail 原值 → 复跑 `gen_report_deepswe_16arm.py` 新旧并排。② posttrain 仍 DOWN 归 vision。③ 盯 TB4.0 8h 重跑 16 臂 ETA。④ GPU 3 题 ~Jan-2 H100 释放后补跑。⑤ TB2.1 收口后 16 题>1800 重跑。⑥ ADB 收口→eval→4×4 报告。⑦ 🔴 Qiming v0.3.0 拉取：等 qiming 臂收口后三方决策。⑧ 🧹 gw_proxy 孤儿 ~124 待收口后清理。
           阻塞:        ① 🔴 DeepSWE infra resume（P0 918 试次）等 gate：TB4.0 16 臂 + ADB 5 臂收口 + quota 探针恢复 + loadavg 回落（四不满足 ⇒ 不抢跑；P1 env 已修非阻塞）。② TB4.0 3 GPU 题需 H100（.29 8×H100 被 pretrain 占至 ~Jan-2）。③ ADB 单题≤4h/verifier 1h → wall 大（Jan-2~9）。④ loadavg ~101.68/97.44/97.20（pretrain 饱和勿碰，5/15min 仍 >80）。⑤ 🔴 Qiming 拉取被评测阻塞（TB4.0/ADB qiming 臂在跑）；本地 fork + 上游 force-update 无共同祖先，`pull --ff-only` 必失败，需三方决策。
    ERROR_COUNT:  0
        ETA:        🔴 逐线（绝对时刻，口径见 daily 2026-12-31 + 2027-01-01；01-01 08:1x 重采样 + 新增 TB4.0 重跑排期）
            · TB2.1(16组·89题): completed **1406/1424=98.7%**（err 494 + pend 15 + run 3 = **剩 ~18**）。吞吐受 loadavg ~88 挤压 ~4/h。剩 ~18 @~4/h ⇒ **ETA ~01-02 白天**（保持）。err 494 待收口后统一 resume（infra timeout 重跑 / ability 单列）。
            · DeepSWE(16组·113题·-n2): **✅收口+eval分类+报告**（01-02 05:2x）。1808 试次 = pass **214** / ability_fail **553** / infra **1041**(quota 889+timeout 71+env 52+conn 26+verifier 3)。**Pass@1 raw 11.8% → 能力口径 27.9%**（kimi 主导 cline 59.8%/pi 58.5%/qiming 35.9%/opencode 4.2%）。token 10.6B / calls 105,049。infra 1041 resume 待收口后排期。
            · TB4.0 旧轮（1800s 口径）: **🚫 已作废**。12/12 CPU 臂 predict 756/756 + flash 4 臂 245/252 全部作废，结果标注「1800s 截断仅存档不可比」，旧 gw_proxy 已清、旧 harbor 已停。
                                                                                                                                                                                                                         · 🔴 **TB4.0 重跑（1800→28800，run_tag `0101_*_tb40_8h`）: ✅ 16 臂已起（01-01 08:1x），进度 ~591 comp / 2/16 finished（01-02 19:27，16 harbor 全活，ds-pro arm0✅+arm2✅）**。实测单题耗时分布（ds-pro arm0, n=59）median 567s / mean 809s / 11 题跑满 1800s 被截断(~19%)；大多提前收口(42 题<10min)。8h 口径下 wall 由 ~19% 跑满题决定：中位估算 52×13.5min+11×~3h≈45-56h/臂 ⇒ **16 臂并发总 wall ~2-2.5 天（最坏 4 天若 11 题全跑满 8h）→ ETA ~Jan-3 早（中位）/ ~Jan-5（最坏）**。GPU 3 题 ~Jan-2 H100 释放后 +3×8h≈24h → ~Jan-3~6。⚠️ 5 题全臂系统性 error（cumulative-layout-shift/kv-live-surgery/legacy-utility-triage/intrastat-meldung/live-database-cutover）= task 级 infra 疑，report 时单列。
            · ADB(50题×4臂·≤4h/题·串行): canary5 实测 2/4 reward=1.0（opencode✅pi✅；qiming/cline 0=真实能力）。**全量 16 臂 done 10/16（ds-pro 4/4✅ fin=True + flash 4/4✅ fin=True 各 50 + glm arm3✅ + kimi arm3✅；glm/kimi arm0-2 共 6 臂在跑，glm 41/31/49 + kimi 38/46/47，glm arm2 与 kimi arm1/arm2 接近收口）** ⇒ ~Jan-2 ~ Jan-9（wall 大，保守口径）。
        · 4×4 报告: DeepSWE ✅已出（01-02 05:2x，report_harness_newround_deepswe_zh.html）；TB2.1 ~01-02（因滑点后移）、TB4.0 ~Jan-2(等 flash+GPU)、ADB ~Jan-3~9。
        · flash 429: **已恢复（12-31 13:32）**；flash 线按各 benchmark 正常 ETA 收口（TB4.0 ~Jan-2、ADB ~Jan-2~9）。
```
> 📦 wake1483~wake1596 心跳原文（~110 条空闲巡检）+ 已闭合历史段（trace 核验 6 臂 / ETA / 6 臂重启 / run_tag 日期前缀）→ ARCHIVE_OPERATOR_HARNESS.md + daily-memories-harness/*.md

