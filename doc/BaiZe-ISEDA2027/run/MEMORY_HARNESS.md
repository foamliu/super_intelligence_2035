# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态
> 📦 **12-27 20:4x 例行巡检（无新令；10-way arm7/8/9 predict 健康推进 + codex arm9 quota 慢推 + qwen arm6 resume 串行健康 + arm4 RCA 已交付）**：pred 落盘 arm7 ds262/kimi173/glm350/flash242、arm8 ds170/kimi167/glm251/flash286、arm9 ds133/kimi150/glm151/flash97（各/500，vs 20:5x 的 258/172/348/241·168/167/249/285·132/149/145/94 全推进；glm arm9 145→151、flash arm9 94→97、glm arm7 348→350 稳步；codex arm9 最慢=白天 quota）；run_single 34 活（opencode/pi/codex × 4 模型，bun/opencode/codex 子进程活跑）；qwen arm6 resume 串行健康（父 1169401 ppid=1 `--lang en` 9161 etime 1-13:30，bun 1519669 活跑；pred 目录已 500 qiming__ 文件=首轮满+resume 补 infra）；opencode 1.19.6 ✅；relay 4104252 ppid=1 健康（etime 11-05:5x）；gw 9170-9181 全 12 LISTEN；inbox 顶部 RUN 374/373=只读诊断 .29（TARGET 29，relay 处理，非 harness 新令）；load 125 / mem avail 181G；0 卡死 0 runaway（top CPU/RSS 全别线 pretrain 不碰）；git HEAD==origin/main 无分叉；任务书两条用户令完好。ERROR=0。

> 📦 12-27 16:0x~20:4x 例行巡检 ×16（无新令；10-way arm7/8/9 predict 健康推进 + codex arm9 quota 慢推 + qwen arm6 resume 串行健康 + arm4 RCA 已交付；pred arm7 227→256 / arm8 144→164 / arm9 108→147 稳步；19:29 详解 17:00→19:28 心跳空窗=loop 全程存活、高 load SKIP）→ 原文见 daily-memories-harness/2026-12-27.md。










> 📦 12-27 13:0x~15:5x 例行巡检 ×~40（无新令；10-way arm7/8/9 predict 健康推进 + codex arm9 quota 待 resume + qwen arm6 resume 健康 + arm4 RCA 已交付）→ 原文见 daily-memories-harness/2026-12-27.md。

> 🎯 **12-27 13:0x · 10-way 扩 3 臂（arm7=opencode/arm8=pi/arm9=codex）canary ✅ + 4 组全量已起（用户令 ①）**：三臂 canary（deepseek 1213 · pallets__flask-5014）全过——opencode 433B / pi 1409B / codex 928B，模型身份均 = deepseek-v4-pro-cloud（gw_proxy usage 核验）。**关键修复**：① codex 0.172.0 在 node v12.22.9 下静默退出（rc=0 wall=0.5s 0 patch），`CodexDriver` 改用 bun 跑 `codex.js` + `-c model_providers.deepseek-gateway.base_url=<port>`（config.toml 硬编码 9090、不吃 OPENAI_BASE_URL env）→ 修复后正常出 patch；② opencode/pi 用 per-arm config（`OPENCODE_CONFIG` / `PI_CODING_AGENT_DIR`）把 gw 指到本臂端口。**全量已起 12 predict 进程**（4 模型 × 3 臂；deepseek 9170-9172 / kimi 9173-9175 / glm 9176-9178 / flash 9179-9181，workers=8）。产物 `predictions_ablate_arm<7|8|9>_<run_tag>/<harness>__*.json`。脚本：`launch_swebench_arm789_any_model.sh` / `eval_swebench_arm789_any_model.sh` / `gen_report_10way.py` / `canary_arm789_any_model.sh`（均已写好）。待 predict 收口 → eval → 4 份 10-way 报告。

> 🎯 **12-27 12:2x · arm4(cline) RCA 已交付（用户令 ② 先做本排查）**：`reports/report_harness_cline_deepseekv4pro_arm4_rca_zh.html`（14176B）。**结论**：①已证实 模型身份=deepseek-v4-pro-cloud（globalState actModeOpenAiModelId，无回退）；②94 空 patch 全部 tt>0（均值1.31M / max 6.2M）、**0 infra**（无 429/quota）——模型一直在产出 token，非限流；③**54/94 = 1800s wall-clock 超时截断**（wall_s≈1800.4–1800.8s，trace 见 sphinx-10323 28 msg 反复 thinking+run_commands 被杀）；④40/94 = 非超时无 patch（wall 257–1613s）。**推断根因**：cline(`--thinking low`)+deepseek 强推理 → 多轮长思考+高频工具调用（arm4 api_calls 42,485 全臂最高）→ 1800s 超时不足。**60.4% 是真实值但被超时系统性压低，属 harness-配置不匹配而非纯能力**。**建议重跑 54 条超时题**（3600s 串行≈54h 或关 thinking≈27h）。10-way 前置已核：opencode=1.19.6 ✅ / codex ✅ / pi ✅ / DRIVERS 全在。

> 🔴 **【12:2x · 今早用户令第 2 轮（曾被 auto-commit 回滚，现已恢复）· 立即执行】** — 用户 12-27 08:12 的两条令已重新写回 `BAIZE_HARNESS_TASK.md` 顶部（54 行 + 防再覆盖注记）。**此前每轮巡检写的「无新令」= 没看到：该令 08:13（`2393d07fb1`）、10:16（`417afe843f`）两次被 harness auto-commit 删掉（`.29` 上 loop 的陈旧工作副本 `git add` 覆盖），现已第 2 次写回。**
>
> ① **10-way 扩 3 臂**：在 arm0-6 上加 **arm7=opencode / arm8=Pi / arm9=codex**（复用 `run/harness/run_harness.py` 现成 OpencodeDriver/PiDriver/CodexDriver，先 canary 1 题再全量；opencode 锁 v1.19.6）；SWE-bench Verified 4 组（deepseek 1213 / kimi / glm / flash 1214）→ `gen_report_10way.py` → 4 份 `run/reports/report_harness_10way_<model>_500_<run_tag>_zh.html` + 同名 summary JSON。
>
> ② **deepseek-v4-pro arm4（cline-patched）结果可疑 → trace 级 RCA**：arm4 Pass@1 60.4%（302/500）= deepseek 7 臂最低、空 patch 94（4 模型 arm4 最高）→ 空 patch 归因（ability vs infra）/ 跨臂跨模型对比 / harness 侧排查 / 结论+是否重跑；交付 `run/reports/report_harness_cline_deepseekv4pro_arm4_rca_zh.html`。**先做本排查。**
>
> ⚠️ 令原文见 `BAIZE_HARNESS_TASK.md` 顶部（若再被覆盖以 git 历史 `255ba00e3b` / `06fb06d6f3` 为准）；qwen arm6 收口不受影响。**WAITING: 0**。

> 📦 12-27 12:15 例行巡检（7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:57，bun 2986047 活跑 django runserver 0:8000 题 26min<1800s 内推进；python 重核 real 345/ability 47/infra 108/共500 与 12:10 持平，~4 题/h ETA ~12-28/29；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；整机 load 29.2 / mem avail 241G，无卡死无 runaway；inbox 顶部 RUN 372 全 posttrain/vision 通知无 harness 新令；git 检出并合并 origin/main 的 10-way+arm4 RCA 用户令 → 原文见 daily-memories-harness/2026-12-27.md）。

> 📦 12-27 12:10 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161，bun 2986047 活跑 django runserver 0:8000 题（22min<1800s 内推进，最新写盘 django-16139 11:48）；python 重核 real 345/ability 47/infra 108/共500（~4 题/h ETA ~12-28/29）；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 12:06 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:48，bun 2986047 活跑 django runserver 0:8000 题 <1800s 内推进；python 重核 real 345/ability 47/infra 108/共500（与 12:02 持平，~4 题/h ETA ~12-28/29）；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 12:02 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161，bun 2986047 活跑 django UserAdmin to_field 404 题 <1800s 内推进；python 重核 real 345/ability 47/infra 108/共500（与 11:57 持平，~4 题/h ETA ~12-28/29）；目录 500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 11:57 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:44，bun 2986047 活跑 django runserver 0:8000 题 <1800s 内推进；python 重核 real 345/ability 47/infra 108/共500（与 11:52 持平，~4 题/h ETA ~12-28/29）；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372/370/369 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 11:52 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161，bun 2986047 活跑 django runserver 题 <1800s 内推进；python 重核 real 345/ability 47/infra 108/共500（vs 11:47 的 344/47/109，+1 real/-1 infra），~4 题/h ETA ~12-28/29；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 11:47 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:32，bun 1901272 活跑 django UserAdmin to_field 404 题 <1800s 内推进；python 重核 real 344/ability 47/infra 109/共500（与 11:41 持平，~4 题/h ETA ~12-28/29）；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372/370 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 11:41 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:23，bun 1901272 活跑 django UserAdmin to_field 404 题 <1800s 内推进；python 重核 real 344/ability 47/infra 109/共500（与 11:36 持平，~4 题/h ETA ~12-28/29）；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372/370 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 11:36 例行巡检（无新令，7-way 报告 5/5 已交付 commit 3755aa5864 不变；qwen arm6 resume2 串行健康=最后一路 6/6 收口中，父 PID 1169401 ppid=1 `--lang en` 9161 etime 1-04:18，bun 1901272 活跑 django UserAdmin to_field 404 题 <1800s 内推进；python 重核 real 344/ability 47/infra 109/共500（vs 11:31 的 343/47/110，+1 real/-1 infra），~4 题/h ETA ~12-28/29；目录 501=500 qiming__+1 stray predictions_qiming.json 待收口 eval 前清；relay 4104252 ppid=1 健康；inbox 顶部 RUN 372/370/369 全 posttrain/vision 通知无 harness 新令；git HEAD==origin/main 无分叉，本地未提交均他线不碰）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-27 03:xx~11:24 例行巡检 ×~30（无新令，7-way 报告 5/5 已交付不变；qwen arm6 resume2 串行全健康=最后一路 6/6 收口中，real 317→343 / ability 42→47 / infra 141→110，~4 题/h ETA ~12-28/29）→ 原文见 daily-memories-harness/2026-12-27.md。

> 📦 12-26 例行巡检 ×~90（无新令，两路 arm6 resume 全健康，qwen real 252→307 / flash 4→478/500）→ 原文见 daily-memories-harness/2026-12-26.md。

> 🎯 **12-27 07:4x · 语言普适性 7-way 报告（用户令 2026-12-27）5/5 交付**：新写 `gen_report_7way.py`（SWE 500×4 模型，7 臂=arm0-5+arm6 qiming 英文，格式对齐 6way 参考报告）+ `gen_report_tb_7way.py`（TB 89 题，reward 口径）。产出 5 份 HTML + 5 份 summary JSON 落 `run/reports/` / `run/harness/reports/`。核心结论（arm6 en vs arm5 zh）：deepseek +9.0pp(救回75.5% p≈0)·kimi +33.6pp(76.8% p≈0)·glm +25.8pp(56.2% p≈0)·flash +30.2pp(61.7% p≈0) 全显著；TB doubao +2.6pp(救回16.2% p=0.5078 **不显著**)。qwen 未收口(不含，待补第 6 路)。**语言普适性 SWE 4 组显著、TB 组不显著**。→ 原文见 daily-memories-harness/2026-12-27.md。

> 🎯 **12-27 02:5x · flash arm6 单路交付（第 5/6 路）· arm5 zh 41.0% → arm6 en 71.2%（Δ+30.2pp，救回 b=182/c=31 救回率 61.7% McNemar p≈0 ⇒ 语言在 flash 组显著）**（无新令）：flash arm6 单路 eval 收口（`/tmp/eval_qiming_arm6_1222_deepseekv4flash6x500_arm6_en.log` rc=0，run_evaluation 478 实例全判完 resolved=356/failed=144/infra=0；空 patch 22 全 token>0 ability + scikit-learn-14710 timeout 1800s）。eval JSON `eval_ablate_arm6_1222_deepseekv4flash6x500_arm6_en.json` resolved 356/failed 144/infra 0 ⇒ Pass@1 71.2%（356/500）。单路报告 `reports/report_arm6_en_vs_arm5_1222_deepseekv4flash6x500_arm6_en_zh.html`（47629B）：arm5 中文基线 205/500（41.0%）→ arm6 en 356/500（71.2%），McNemar b=182/c=31 救回率 61.7% p≈0 ⇒ 语言在 flash 组也重要。**语言普适性 5/6 已交付**（TB/deepseek/kimi/glm/flash），剩 qwen resume 串行中（real 315/ability 42/infra 143/共500，~4 题/h ETA ~12-28/29）。六路单路报告出完后合成总表（可选）。0 卡死 0 runaway；relay 4104252 唯一 ppid=1；inbox 无 harness 新令。ERROR=0。WAITING=1。

> 🎯 **12-26 15:2x · flash arm6 首轮收口（500/500）→ resume 已起（第 5/6 路收口在望）**：**flash arm6 首轮 DONE 15:16:57**（500/500 全跑完，merged 496 predictions；python 重核判据=空 patch 且 usage.total_tokens 0/None⇒infra：**real 419 / ability 19 / infra 58 / missing 4**）。**resume 已起**（PID 3097163 ppid=1 `--lang en` 9164，bun 3097725 活，resume 清单 62 = 58 infra + 4 missing，`manifests/resume_flash_arm6_en_20261226.txt`，首题 astropy-14096）。qwen arm6 resume 继续串行（PID 1169401 ppid=1 `--lang en` 9161，bun 1966949 活）。0 卡死 0 runaway。relay 4104252 唯一 ppid=1；inbox 顶部 RUN 372/370/369/368 全 posttrain/vision 通知，无 harness 新令。语言普适性 4/6 已交付（TB/deepseek/kimi/glm），剩 qwen（resume 串行 ~3.6 题/h ETA ~12-28/29）+ flash（resume 62 题刚起，串行 ~3-4 题/h ⇒ ETA ~12-28 前后）。无新交付。ERROR=0。WAITING=1。

> 📦 **归档指针（2026-12-27）**：12-26 git 防覆盖/自纠 ×3、12-24/12-21 git 自纠 ×2、RSI-Infra-Bench、qiming 三组 RCA、qiming trace RCA、qiming 语言消融(60题)交付、arm6 500×5 启动、单路 eval 工具链、matplotlib 排障、flash infra 口径纠偏 —— 全部已闭合 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-27」节。
> 🎯 **12-26 09:05 · glm arm6 单路交付（第 4/6 路）· arm5 zh 45.6% → arm6 en 71.4%（Δ+25.8pp，救回 b=153/c=24 救回率 56.2% McNemar p≈0 ⇒ 语言在 glm 组显著）**：① glm arm6 单路 eval 收口（run_evaluation 475 real 全判完；scikit-learn-14710 / sympy-19040 两题 timeout 1800s 判 fail）；② **修口径 bug**：eval 脚本原把「无 report.json」27 题一律判 infra（会虚高 Pass@1），实为 25 ability 空 patch（token>0）+ 2 timeout，已改 `eval_qiming_arm6_en.sh` 抽取逻辑（空 patch 0-token⇒infra / 空 patch token>0⇒ability failed / 非空 patch 无 report⇒timeout failed），glm eval JSON 已重分类 **resolved=357/failed=143/infra=0 ⇒ Pass@1 71.4%（357/500）**；③ 报告 `reports/report_arm6_en_vs_arm5_1222_glm526x500_arm6_en_zh.html`（46632B）。**结论：语言普适性 4/6 显著（TB/kimi/deepseek/glm），剩 qwen（resume 串行中）+ flash（首轮 462/500 + 15 infra 待 resume）**。0 卡死 0 runaway。relay 4104252 唯一 ppid=1；inbox 无 harness 新令。ERROR=0。

> 📦 12-26 06:01~12-25 23:54 例行巡检 ×~18 + 🎯 deepseek arm6 单路交付(04:45 Δ+9.0pp 救回率75.5% p≈0) + 🎯 kimi arm6 单路交付(02:57 Δ+33.6pp 救回率76.8% p≈0) + 12-25 23:54 git 自纠(`pull --rebase --autostash` 误用已恢复) → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-26 06:0x」节

> 🔴 **用户令 · 2026-12-23 · arm6 六路独立收口（哪路先完成就自行 eval/报告，不互相等待）** —— 每路 predict 收口即对该路独立 eval + 出单路中文报告（arm6 vs 同组 arm5 配对 McNemar + 救回率），🚫 不等其他 5 路；判据沿用 12-22 arm6 预注册不变；六路单路报告出完后再合成总表（可选）。收口顺序 TB→deepseek→kimi/glm/flash→qwen。已落盘任务书顶部。WAITING: 0。

> 🔴 **12-24 10:0x · 事故修复（无新令）· `code/Qiming` 被移走导致 arm6 SWE 五路全断，已修好**：`/nas_train/app.e0031982/code/Qiming` 目录 12-24 08:54 被**用户移动到 `harness/Qiming`**（用户已澄清，非删除、非别线操作；目的=统一 harness 源码目录）。`run_qiming_predict.py` 硬编码 `QIMING_REPO=/nas_train/app.e0031982/code/Qiming` ⇒ 五路 08:55 起全部 `bun` 报 `error: Module not found ".../Qiming/packages/cli/src/index.ts"`，wall=0.0s rc=1 空 patch 秒回（垃圾空 patch，非能力非 quota）。**修法**：① `ln -s /nas_train/app.e0031982/harness/Qiming /nas_train/app.e0031982/code/Qiming`（正牌 repo 在 `harness/Qiming`，HEAD=08a3ec3 含 --lang，node_modules/src 完整）；② `run_qiming_predict.py` 改 `QIMING_REPO` 为候选列表 fallback（code → harness）。**已核恢复**：symlink 后 usage log 复流（qwen 10:04:21 / deepseek 10:04:49），bun 子进程现正常 `--lang en` 跑。**损伤（空 patch 无 usage = 需重跑，清单已存 NFS `swebench_verified_full/manifests/resume_infra_*.txt`）**：deepseek 52 / qwen 217 / kimi 57 / glm 32 / flash 38 题。**待办**：各路收口后 resume 补齐这些空 patch 题（复用收口后 resume 机制）。

> 🔴 **用户令 · 2026-12-22 · 新增 arm6 = qiming + 英文（500 题 × 五组）** —— 预注册已落盘任务书顶部（设计 / 判据 / 五组执行清单）。启动器 `run/harness/launch_qiming_arm6_en.sh`（canary → full）。范围五组 deepseek-pro/qwen/kimi/glm/flash，每组 500 题 `--lang en`（逐字等价翻译 commit 08a3ec3），唯一自变量 = 语言。判据 = arm6 vs arm5 逐组 McNemar 配对（救回率 p<0.05 ⇒ 语言该组重要；仅 flash 显著 ⇒ 语言 flash 特有；多数组显著 ⇒ 跨模型普适）。端口 9160-9164，trace `qiming_arm6_sessions_<tag>`。**范围边界（2026-12-23 用户确认）：arm6 = 5 路 SWE-bench + 1 路 TB 2.1 + doubao（89 题）共 6 路。TB 2.1 已启动（`QimingTB` 加 `--lang` 支持 + `launch_tb_arm6_en.sh`，run_tag `1222_doubao_tb6x89_arm6_en`，端口 9156，canary reward=1.0 通过，89 题全量 harbor 跑中）。** WAITING: 0。

> 📦 2026-12-20 仓库级事故 ×2（`19c7245f8d`/`336a56c85e` 误删全树 24k 文件）· ✅ 均已闭环、磁盘 0 丢失、`run/harness/` 3451 文件已回 git → 原文见 daily-memories-harness/2026-12-20.md 与 2026-12-21.md。

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

> - 📦 **12-24 18:25~23:59 例行巡检 ×~14（无新令，五路全活，原文流水→ daily-memories-harness/2026-12-24.md）**：arm6 SWE 五路 real 数（qiming__*.json /500）deepseek 376→390 / qwen 348→366 / kimi 375(resume 2531279) / glm 299→305(resume 185178) / flash 276→297。**里程碑 2 条**：① kimi 首轮 18:47 DONE → resume 2531279（pending=57 infra+126 nofile）；② glm 首轮 19:29 DONE → resume 185178（pending=32 infra+205 nofile）。五父 ppid=1 均 `--lang en`（3316226/3315942/2531279/185178/3316522）全程未变，bun 各恰 1 活无卡死无 runaway（RSS 48-69MB/父 53-113MB）。relay 4104252 唯一 ppid=1；inbox 无 harness 新令。TB 第 6 路已单路收口交付（`reports/report_tb_arm6_en_vs_arm5_zh.html` 08:30）。无 SWE 路到 500 可 eval。resume_infra 清单(52/217/57/32/38)已存 NFS 待收口后补。ERROR=0。

WAITING: 1
ETA: Phase 10 五组 SWE + TB 全闭合（各 Pass@1 详见 run/reports/*.html + summary JSON；arm5 中文基线 = deepseek 402/500、kimi 259/500、glm 228/500、flash 205/500、qwen 280/500、TB 21/89）。timeout 口径核实(1800s vs 2400s，结论保持 1800s)已归档 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-23」节。

```
PHASE:        Phase 10 · 五组并发评测 ✅ 5/5 全收口出报告 + 🔴 qiming 语言消融 ✅ + arm6=qiming 英文 500×5 组 ✅(7×500，qwen resume 串行中) + 🔴🔴 **10-way 扩 3 臂(arm7=opencode/arm8=pi/arm9=codex) canary✅ 全量 4 组×3 臂=12 predict 已起(55 run_single 活跃)** + 🔴 RSI 硬阻塞 BLOCKED(H200≥130GiB)
                          当前动作:   12-27 20:4x · 10-way 扩 3 臂 predict 推进中(pred arm7 ds262/kimi173/glm350/flash242 · arm8 ds170/kimi167/glm251/flash286 · arm9 ds133/kimi150/glm151/flash97 各/500，run_single 34 活，gw 9170-9181 全 LISTEN)；qwen arm6 resume 串行健康(bun 1519669 活跑，pred 目录 500 满)；arm4 RCA 已交付(报告在 reports/)。
                      下一步:   ① 10-way：等 12 路 predict 收口(含 infra/quota 空 patch resume)→ `eval_swebench_arm789_any_model.sh` 出 eval_ablate_arm<7|8|9>_* → `gen_report_10way.py` 出 4 份 report_harness_10way_<model>_500_<run_tag>_zh.html + summary JSON。② qwen arm6 resume 收口→单路报告(第6/6路)→补 qwen 7-way。③ arm4 超时54题重跑(可选)。
                阻塞:        ① RSI-Infra-Bench 硬阻塞=无 H200 级(≥130GiB) GPU。② codex arm9 白天 429/quota 重(自适应回退已生效，infra 空 patch 待 resume；codex 单题 token 极重烧配额，收口时需重点 resume)。③ qwen arm6 白天 429 配额风险(串行错峰)。
    ERROR_COUNT:  0
```

> 📦 wake1483~wake1596 心跳原文（~110 条空闲巡检，无新令，6×500 predict 运行中）+ 已闭合历史段（trace 核验 6 臂 / ETA 预测 / 6 臂重启与 run_tag 日期前缀交付）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11/12/13」各节 + daily-memories-harness/2026-12-13.md
