# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-14 ~13:0x wake2041：例行巡检(无新令，续 wake2040)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ 报告精简规范(最新令)复核通过：6way/10way 两脚本均 3 <h2>(核心结论/主表/归档)+title+meta+selfcheck=4 部分，8 冗余表不渲染(代码仍算 mi_rows/disc_rows/mc_all 但 html 不插入，summary JSON 保留数据)；commit 54b62672a0+156272ba0c 均 merge-base --is-ancestor origin/main=YES，工作树两脚本 0 diff。✅ deepseek 1213 仍跑(6 driver ppid=1 健康，etime~5h48m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ pred arm0-5 total/real=233/127、235/112、221/130、218/118、226/91、41/8(wake2040 232/125、234/110、219/128、218/117、224/89、40/6，~15min 净 +1/+1/+2/0/+2/+1，429 限流拖慢)。⚠️ gw_proxy 429 累计 arm0-5=3963/4287/3979/3373/4561/885(retry 自愈，RPM 限流非 quota 耗尽)。🔑 arm5 qiming 推进 django 段(django-11239@最新，已远离 astropy 大 token 段)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。✅ git behind/ahead=0/0，本线 0 自身改动(脏文件全 submodule workdir+别线 untracked)。TB 6×89 canary 干净仍等用户拍板放量(分批建议已给 B1/B2/B3，🚫 未擅自启动)。下一步：监控 deepseek 1213 收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- ✅ 2026-12-14 ~12:5x wake2040：例行巡检(无新令，续 wake2039)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ 报告精简规范(最新令)复核通过：6way/10way 两脚本均 3 <h2>(核心结论/主表/归档)+title+meta+selfcheck=4 部分，8 冗余表已删，commit 54b62672a0+156272ba0c 均在 origin/main(merge-base --is-ancestor 确认 YES)，工作树两脚本无 diff。✅ deepseek 1213 仍跑(6 driver ppid=1 健康，etime~5h42m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ pred arm0-5 total/real=232/125、234/110、219/128、218/117、224/89、40/6(wake2038 231/124、230/106、218/127、216/115、221/86、39/5，~15min 净 +1/+4/+1/+2/+3/+1，429 限流拖慢)。⚠️ gw_proxy 429 累计 arm0-5=3939/4260/3938/3349/4533/871(retry 自愈，RPM 限流非 quota 耗尽)。🔑 arm5 qiming 推进 django 段(django-11211@12:45，已远离 astropy 大 token 段)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。TB 6×89 canary 干净仍等用户拍板放量(分批建议已给 B1/B2/B3，🚫 未擅自启动)。下一步：监控 deepseek 1213 收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- ✅ 2026-12-14 ~12:4x wake2039：🔴 承接 wake2031 遗留，落地「429 自适应回退机制」三件套(WAITING0 令)。① scan_rerun_queue.py：通用化 infra 空 patch 重跑队列(arm0-4 empty+quota_blocked/rate_limited/零usage；arm5 empty+tok>0)，1213 实测 304 个 infra 空 patch(arm0-5=57/75/54/60/58/0，distinct 90，写入 manifests/rerun_queue_1213_deepseek6x500.json，--apply 可删重跑)。② adaptive_429_watcher.py：旁挂轮询 gw_proxy 日志 429 增量(记字节 offset 重启安全)→adaptive_concurrency.record per-run_tag，--once 实测 32605 行(1213 真实历史)。③ run_verified_full.py：AdaptiveConcurrency floor 2→1(8→4→2→1) + adaptive_starting_n() 读 per-run_tag 持久状态 current 作起始并发(不再盲目用 launch --workers，slug 与 adaptive_concurrency 一致)。④ .gitignore 补 manifests 通配(per-run_tag 状态/事件/watcher offset/rerun_queue，全机器态不入库)。⑤ DESIGN_429_adaptive_backoff.md 落地分工表全 ✅。commit ed8d17688c 已 push。✅ 报告精简规范(最新令)早已完成(54b62672a0+156272ba0c)。✅ deepseek 1213 仍跑(6 driver ppid=1 etime~5h39m 健康)。TB 6×89 canary 干净仍等用户拍板放量(🚫 未擅自启动)。下一步：监控 1213 收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- ✅ 2026-12-14 ~12:3x wake2038：例行巡检(无新令，续 wake2037)。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ deepseek 1213 仍跑(6 driver ppid=1 健康，etime~5h20m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ pred arm0-5 total/real=231/124、230/106、218/127、216/115、221/86、39/5(wake2037 229/122、227/103、217/126、214/113、221/86、38/4，~10min 净 +2/+3/+1/+2/0/+1，429 限流拖慢)。⚠️ gw_proxy 429 累计 arm0-5=3839/4158/3857/3224/4407/830(retry 自愈，RPM 限流非 quota 耗尽)。🔑 arm5 qiming 现卡 astropy 段但 gw_proxy_usage 末条 12:28:48 total_tokens=11988(小请求，较 astropy 480k-965k/题明显下降，疑似已过 astropy 大 token 段，待下轮确认)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。✅ git behind/ahead=0/0，本线 0 自身改动(脏文件全 submodule workdir+别线 untracked)。TB 6×89 canary 已干净仍等用户拍板放量(分批建议已给，🚫 未擅自启动)。下一步：监控 deepseek 1213 收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(deepseek predict 运行中 + 等用户拍板 TB 放量)。
<!-- ✅ 2026-12-14 ~12:2x wake2037：续 wake2036。① 🔴 TB canary 复跑(12:07) 6 臂全收口：arm0-5 result.json 齐，exception_info 全 None(无 infra/policy 阻塞)，agent_model 全 doubao-seed-2.0-pro-cloud(0 回退)，agent 名 arm0/1=zhulong、arm2/3=zhulong-policy、arm4=cline-patched、arm5=qiming。reward：arm3(zhulong-policy medium)=1.0(通过!)、arm0/1/2/4/5=0.0(medium 任务正常失败，canary 只验流程非通过率)。② 🔑 /app workdir 修复(85058a0ab0)已验证对 arm2 AND arm3 双 policy 臂生效：job.log policy grep=1(enforcing 仍加载)、grep 'outside policy|readableRoots|deny' 为空 ⇒ policy 臂不再被挡 /app 交付目录(此前 arm2/3 必全失败=消融污染)。③ → 报可启动状态：TB 6×89 全量可放(canary 干净)。分批启动建议(5 组并发，内存 441G 偏紧，deepseek 429 最重放最后)：B1=qwen3.8-27b(9110)+TB doubao(9150)；B2=kimi(9120)+glm(9130)；B3=deepseek-v4-flash(9140)。等用户拍板，🚫 未擅自启动(并发框架令「先不要擅自启动」+内存+端口冲突)。④ deepseek 1213 仍跑(6 driver ppid=1 健康)：pred arm0-5 total/real=229/122、227/103、217/126、214/113、221/86、38/4(arm5 qiming 仍慢 astropy token 配额 429=infra)；gw_proxy 429 累计 3810/4110/3810/3185/4343/810(retry 自愈)。⑤ 报告精简规范(最新令)复核通过：6way/10way 均 3 <h2>(核心结论/主表/归档)+title+meta+selfcheck，8 冗余表已删(54b62672a0+156272ba0c)。下一步：等用户拍板 TB 放量 → 监控 deepseek 收口→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。ERROR=0。WAITING=1(等用户拍板 TB 放量 + deepseek predict 运行中)。
<!-- ✅ 2026-12-14 ~12:2x wake2036：续 wake2035。① 报告精简规范(最新用户令)复核：6way/10way 两脚本均只剩 3 <h2>(核心结论/主表/归档)+title+meta+selfcheck，8 冗余表已删，commit 54b62672a0 在。补一处措辞：6way 核心结论 Thinking 行原「token 用量多」→「token 增」(对齐 10way 与用户令「更多说增 X%，不说差」)，commit 156272ba0c 已 push(先 git fetch→merge origin/main fast-forward 后提交)。② TB canary 复跑(12:07)进展 3/6：arm0/1/2 完成(n_errored=0，reward=0 为 canary 预期；arm0 verifier 显示 Rscript 未装=agent 未装 R 属能力非 infra)。🔑 关键验证：arm2(zhulong-policy low)完成 n_errored=0，全目录 grep 'readableRoots|outside policy' 为空 ⇒ /app workdir 修复(85058a0ab0)已验证生效，policy 臂不再被挡 /app 交付目录。arm3/4/5 仍运行中(12:07:45/48/51 起，medium 臂较慢)。③ deepseek 1213 仍跑(6 driver ppid=1 健康)，pred arm0-5 total=228/226/217/214/219/39 real(>800B)=122/103/126/114/84/5；arm5 qiming 慢(astropy token 配额 429，infra)。④ 无 runaway harness 进程(>200%cpu/>30GB RSS 均空；高 RSS 全 pretrain 非本线)。下一步(下轮)：canary 复跑收口(arm3/4/5) → 确认 arm3(policy medium)同样无 readableRoots 阻塞 → 报可启动状态，用户确认后放 89 全量。ERROR=0。WAITING=0(canary 复跑运行中 arm3/4/5)。
<!-- ✅ 2026-12-14 ~12:0x wake2035：续 wake2034。① TB canary 首跑 6 臂全部收口(arm0-5 各 1 题，0 err，均 reward=0.0=medium 任务正常失败，canary 目的是验证流程非通过率)。② 身份核验全通过：6 臂 agent_info.model_info.name=doubao-seed-2.0-pro-cloud(0 回退 doubao/glm/其他)，agent 名 arm0/1=zhulong、arm2/3=zhulong-policy、arm4=cline-patched、arm5=qiming；gw_proxy debug log 全 doubao，thinking low/medium 与臂一致。③ policy 臂核验：arm3 plugin state=enforcing + get_agent_policy_status×5；arm2 有 deny 事件("Directory is outside policy.readableRoots: /app"、run_approved_command Dynamic profile bash-runner 拒绝)。④ 🐛 发现真实 bug：TB 容器 WORKDIR=/app(交付目录，Dockerfile WORKDIR /app，90/96 任务)、但 4 个 adapter 的 cwd 默认 /root → policy 臂被挡在 /app 之外无法写交付物(arm2/3 必全失败=消融被污染)。修复：zhulong/zhulong-policy/qiming/cline-patched/_base.py 的 `workdir or "/root"`→`"/app"`(commit 85058a0ab0 已 push)。⑤ 修 launch 用法文档：status/stop/preflight/canary 子命令其实也必须带 MODEL(因按模型名读 key)，原文档漏 MODEL 会报 "model_keys.json 里没有 '9150'"(commit d29811d307 已 push)。⑥ 已重启 canary 复跑(6 新 docker 容器 + 新 gw_proxy 9150-9155)验证 /app 修复。deepseek 1213 仍在跑(6 driver ppid=1 健康，pred arm0-5 total=222/216/212/207/211/36 real=122/102/126/113/82/5)。下一步(下轮)：canary 复跑收口 → 核验 arm2/3 不再报 outside readableRoots:/app → 报可启动状态 → 用户确认后放 89 全量。ERROR=0。WAITING=0(canary 复跑运行中)。
<!-- ✅ 2026-12-14 ~11:45 wake2034：续 wake2033b。① 复核报告精简规范已落地：gen_report_6way_doubao_pro_500.py 与 gen_report_10way_doubao_pro_100.py 均只剩 3 个 <h2>(核心结论/主表/归档)+title+meta+selfcheck，8 冗余表已删(commit 54b62672a0 已在)。② TB canary 首跑(6 臂各 1 题)发现并修复真实 bug：launch_terminalbench_6x89_any_model.sh 的 `--agent "$imp"` 漏了 `:ClassName`，harbor 0.24 把 `terminalbench.agents.zhulong` 当内建名查找→报 "Agent name not valid"；改为 `--agent "${imp}:${cls}"`(commit 93388134e5 已 push)。修复后 dry-run OK("Dry run OK — 1 trial")，6 臂 canary 成功起 6 个 docker 容器(alexgshaw/adaptive-rejection-sampler:20251031)并进入 agent 安装：arm0 zhulong 走 /opt/bun 预挂载快路径 bun --version 通过→已到 Collecting main service artifacts；arm4 cline 走 /opt/node 快路径 node+cline --version 通过。③ deepseek 1213 仍在跑(6 driver ppid=1 健康)。下一步(下轮)：canary 收口后核验身份(modelInfo.id=doubao-seed-2.0-pro-cloud，arm5 meta model=qiming-doubao)+policy 臂 audit 有 deny→报可启动状态。ERROR=0。WAITING=0(canary 运行中待收口)。
<!-- ✅ 2026-12-14 ~11:5x wake2033b：🔴续 wake2033——报告精简规范用户令(2026-12-14 最新，task 顶部新增)落地。✅ gen_report_6way_doubao_pro_500.py 提交已就绪的简化改动(删 8 冗余表：模型身份核验/McNemar×2/空patch/口径风险/eval超时/429-quota单列/Token去重，核心结论改「评分差pp+token差%」措辞)；gen_report_10way_doubao_pro_100.py 补 Policy 配置动态校验 selfcheck 段(原本缺失②)。两脚本现均只 3 个 <h2>：核心结论/主表/归档 + title+meta + selfcheck(4 部分)。commit 54b62672a0(merge 后 dcd72fb9a8)已 push(经历一次 non-fast-forward→merge origin/main)。✅ 深层原因：之前 harness commit 499730f0e3 把简化回滚了，现已按新规范锁回精简版；冗余数据仍在 summary JSON 不丢。deepseek 1213 仍在跑(6 driver ppid=1 健康)。ERROR=0。WAITING=0(下轮 canary TB)。
<!-- ✅ 2026-12-14 ~11:3x wake2033：🔴续 wake2032——TB 6x89 自定义 harbor agent adapter 落地完成。① 恢复 terminalbench/agents/ 框架(_base.py/_init_/cline_patched.py/get-pip.py×2，曾被 designflow 误删 commit d4dd7d3a0f，从父 commit 8b5f2bf16 恢复)。② 新增 zhulong.py(bun run /opt/eda_platform/apps/cli/src/index.ts 无 policy)、zhulong_policy.py(+agent-policy-engine plugin、CLINE_REQUIRED_PLUGINS+CLINE_AGENT_POLICY_PATH+policy 模板内嵌)、qiming.py(bun run /opt/qiming/packages/cli/src/index.ts + qiming.json config)。③ cline_patched.py 增 thinking 选项(6 臂 medium 一致)；_base.py _install_bun 增 /opt/bun 预挂载快路径。④ overlay-network-host.yml 增挂 bun(~/.bun/bin/bun→/opt/bun/bun:ro)+eda_platform(/opt/eda_platform:ro)+Qiming(/opt/qiming:ro)+cline_policy_home(/opt/cline_policy_home:ro)。⑤ launch 脚本重写为 harbor run --agent terminalbench.agents.<mod>:<Class> per-arm(9150-9155 gw_proxy+TB_BASE_URL per-port+run_tag 隔离 jobs_arm<i>_<tag>+canary 用 -l 1)，替换原「harbor job start --config」错误 schema。⑥ eval 脚本修 jobs dir 按 arm 下标 jobs_arm<i>_<tag>(原按 harness 名会 zhulong arm0/1 撞车)。⑦ preflight 用 harbor 自带 py3.14 校验 import(系统 py3.10 无 typing.override 会误报)。✅ 验证：preflight 6 臂全 import OK；harbor run --dry-run -l 1 通过("Dry run OK — 1 trial; nothing run"，agent 无 options schema 是已知良性告警，旧 cline-patched 同样)。⚠️ 未放全量/未 canary 实跑(需 docker 起 6 容器，本轮预算不足)。下一步(下轮)：canary(每臂 1 题)实跑验证 docker 构建+agent install+gw_proxy 路由+身份核验(modelInfo.id=doubao-seed-2.0-pro-cloud，arm5 meta model=qiming-doubao) → 报可启动状态 → 用户确认后放 89 全量。deepseek 1213 仍在跑未停(6 driver ppid=1 etime~4h18m 健康，pred arm0-5=215/205/203/198/202/35)。ERROR=0。WAITING=0(canary 待下轮)。 -->
<!-- ✅ 2026-12-14 ~11:0x wake2032：🔴执行「TerminalBench 三阻塞已拍板」用户令(最新·WAITING0)。用户拍板：①TB 2.1=89 题(n_cases=89，82 是记错)；②6 臂与 SWE-bench 6x500 一致(zhulong×4+cline-patched+qiming)；③「没写就开始写嘛」→ 立即写 launch/eval 脚本。✅ 已交付：①experiment_registry.json 更新 TB 组(n_cases 82→89、run_tag 1214_doubao_tb6x89、去 TODO、launcher=launch_terminalbench_6x89_any_model.sh)；②launch_terminalbench_6x89_any_model.sh 写就(复用 framework:model_keys.json 读 key/gw_proxy per-arm 9150-9155/run_tag 隔离/harbor job config 生成/status·stop·preflight·canary 子命令，🚫不复用 run_verified_full.py)；③eval_terminalbench_6x89.sh 写就(parse harbor result.json reward["1.0"]→6 臂 resolve 矩阵→McNemar→中文 HTML，infra 单列)；④两脚本 bash -n + preflight 实测通过：TB dataset=~/terminal-bench/ 确认 89 题、arm0-4 cline-cli 内建 OK、arm5 qiming 非内建需 import_path 自定义 adapter。⚠️ 未放全量(canary 未跑)：6 臂→harbor agent 映射尚有缺口——zhulong 是本地 fork(/nas_train/app.e0031982/harness/eda_platform)、qiming 是独立 CLI(/nas_train/app.e0031982/code/Qiming)，均非 harbor 内建 agent，需写自定义 harbor agent adapter(terminalbench/agents/，旧 7-way adapter 已不在 repo)。只有 arm4 cline-patched 可直接映射内建 cline-cli。下一步(下轮)：写 zhulong/zhulong-policy/qiming 三个自定义 adapter(或 zhulong 走 cline-cli github_user/tarball_path) → canary(1 题)验证 TB 全流程+身份核验 → 报可启动状态。deepseek 1213 仍在跑未停(6 driver ppid=1 健康，无 runaway)。ERROR=0。WAITING=0(续写 adapter)。 -->
<!-- 📦 wake2030 例行巡检心跳原文（quota 耗尽 + delete_quota_blocked_1213.py --apply 删 42 条 infra 伪 patch）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2029 例行巡检心跳原文（quota 耗尽 + delete_quota_blocked_1213.py 修复数据丢失缺口，--apply 删 302 条）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 09:52 wake2028：例行巡检(无新令，续 wake2027)。✅ 6 predict driver 全活(ppid=1，etime~2h42m：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)+6 gw_proxy 全 UP(9100-9105)。✅ bun cline 26 进程全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm，另有 2 条 -m agi 为辅助)。✅ 预测计数 arm0-4 total/real(>800B)=222/122、186/102、223/126、215/113、207/82，arm5=26/5(wake2027 217/122、180/102、218/126、210/113、202/82、arm5 25/5；~7min 净 total +5/+6/+5/+5/+5/+1、real 全 0 增长 → 新产出仍为 429 quota 伪 patch)。⚠️ RPM 429 持续：gw_proxy 429 log 行 arm0-5=2637/2557/2686/1961/2857/454(新增 ~80/95/79/74/78/16)，gw_proxy retry 自愈，非 quota 耗尽。✅ arm5 qiming 推进中：django-10880(09:47)→django-10554(09:37)→django-10097(09:27)，django 段逐题推进，已远离 astropy 大 token 段。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无本线新令(RUN366=posttrain/.17、RUN365=.29 均非本线)。✅ git fetch 后 ahead/behind=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。下一步：监控 6 臂收口(arm5 最慢)→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report(含模型身份核验节)→trace 归档。BLOCKED=无。ERROR=0。WAITING=1(predict running)。 -->
<!-- 📦 wake2027 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2026 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2025 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2024 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2023 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2022 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2021 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2020 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2019 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2018 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2017 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2016 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2015 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2014 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2013 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2012 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2011 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2010 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2009 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2008 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2007 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2006 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2005 例行巡检心跳原文(quota 重置确认 + 6 臂 checkpoint resume 成功)→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2004 例行巡检心跳原文（quota 耗尽 + 6 driver 全死 + preds 164/132/171/172/157 无新增）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2003 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2002 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2001 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake2000 例行巡检心跳原文（quota 仍耗尽 + quota_blocked 空 patch 清理 11 个全删）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1991~wake1999 例行巡检心跳原文（quota 枯竭→reset→resume→RPM 429 全流程，逐轮 done/429 计数 + quota_blocked 空 patch 发现）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1989 / wake1990 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 限流，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1986~wake1988 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- ✅ 2026-12-14 04:19 wake1985：例行巡检(无新令，续 wake1984)。✅ 6 predict driver 全活(ppid=1，etime~2h14m，0%cpu/~29-32MB：5 run_verified_full workers=8 + 1 run_qiming_predict shard0 num-shards=1)。✅ bun cline 全 -m deepseek-v4-pro-cloud(33 进程，0 回退 doubao/glm)。✅ pred json arm0-5 inst=131/115/123/126/119/14(real>800B=91/75/96/91/62/2；wake1984 131/113/123/126/116/14，~5min 净 0/+2/0/0/+3/0)。⚠️ RPM 429 限流持续：gw_proxy 429 arm0-5=2532/1783/2807/2716/2395/489(wake1984 2412/1750/2691/2583/2294/472，~5min 新增 ~120/33/116/133/101/17)，gw_proxy retry 自愈，非 quota 耗尽。⚠️ arm5 qiming 仍卡 astropy 大 token：现 [12/497] astropy-14539，逐题 wall 360~1140s 后 429「当前请求额度已用完」(tok_in 232k~561k/题 token 配额非 RPM)，14 实例 real 仅 2(12907/13033)+12 stub/empty，持续无新 real。⚠️ arm0-4 逐题 wall 常触 1800s 超时上限(deepseek thinking 慢+RPM 429 retry 累积)，patch-produced 占比尚可、偶有 quota-blocked(arm1)。✅ 旧实验 1211_doubao6x500 只读完好(verdict=PRESERVED)。✅ config hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无新令(RUN366=posttrain/.17 非本线)。✅ git behind/ahead=0/0，本线 0 自身改动(脏文件全 submodule workdir + 别线 untracked；RSS>30GB 进程全 pretrain 非本线)。✅ 无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB)。结论：健康运行，arm5 astropy 持续 token 配额 429 属 infra(铁律2)，eval 阶段剥离 429 伪 patch。下一步：监控 6 臂收口(arm5 最慢，卡 astropy 段) → eval_deepseek_6x500.sh(剥离 429 伪 patch) → gen_report(含模型身份核验节) → trace 归档。BLOCKED=无(arm5 astropy 429 记 infra)。ERROR=0。 -->
<!-- 📦 wake1984 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1983 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1982 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1981 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1980 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1979 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1978 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1977 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1976 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1975 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1974 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1973 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1972 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1971 例行巡检心跳原文 → daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1946~wake1970 例行巡检心跳原文（quota 枯竭→reset→resume→RPM 429 限流全流程，逐轮 done/429 计数）→ daily-memories-harness/2026-12-14.md -->
<!-- 📦 wake1931~wake1945 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1924~wake1930 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，RPM 429 持续拖慢，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1921~wake1922 心跳原文（quota 恢复 + helper 自动重启 6 臂 resume / RPM 429 限流开始，无新令）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1907~wake1920 例行巡检心跳原文（deepseek 6×500 predict 运行中 / quota 枯竭与隔离 / helper 自动重启 全流程）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1905~wake1906 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，逐轮 done/429 计数，quota 枯竭观察）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1899~wake1904 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1882~wake1898 例行巡检心跳原文（deepseek 6×500 predict 运行中，无新令，无新增 429，逐轮 done/429 计数）→ daily-memories-harness/2026-12-13.md -->
<!-- ✅ 2026-12-13 16:45 wake1881：例行巡检+补报告「模型身份核验」节(§2.3 遗留 TODO)。① 给 gen_report_6way_doubao_pro_500.py 新增 scan_model_identity() + HTML/JSON 节：arm0-4 读 trace globalState.json.actModeOpenAiModelId、arm5 读 session meta.json.model，每臂抽≥3 trace 核验=deepseek-v4-pro-cloud，回退即 MISMATCH。已单测函数：arm0-4 各 8-9 样本全 OK(deepseek-v4-pro-cloud)，arm5 当前 2 样本(早，eval 时满 500)。② 6×500 predict 健康运行中(10min+)：6 臂 bun 进程均 -m deepseek-v4-pro-cloud(无回退)，arm0 resume loaded 1/pending 499，arm5 qiming 499 pending shard0/1，done 计数 arm0=2/arm1=2/arm2=3/arm3=2/arm4=2 增长中，CPU/RSS 无失控。③ 429 观察(deepseek 轮新值)：arm0=149/arm1=132/arm2=155/arm3=134/arm4=145/arm5=20，gw_proxy retry 自愈，按 §2.2 不放大并发(默认 8 workers)。④ commit 546bf27153 已 push。下一步：等 predict 收口→eval_deepseek_6x500.sh→gen_report(已含模型身份核验节)自动生成。ERROR=0。
<!-- 🔴 2026-12-13 16:38 wake1880：用户令·换模型复跑(deepseek-v4-pro-cloud 6×500)启动完成。
① 保全核验：verify_preserve_1211_doubao6x500.py 输出 VERDICT=PRESERVED（修了脚本 bug：qiming_sessions 计数只查顶层、实为 per-case 子目录 1002 json；改为 os.walk 递归后全通过）。manifest 落 reports/preservation_1211_doubao6x500.json；trace tar 140.2MB sha256 前缀 f3a52662 与 MEMORY 一致。
② key 就位：providers.json 原只有 doubao(72 位 key, gateway agi-gateway.cxmt.com/cloud/v1)；实测同 key 调 deepseek-v4-pro-cloud 得 HTTP 200（backend deepseek-v4-pro-260813）；已加 providers.json[deepseek] 条目(model=deepseek-v4-pro-cloud 同 key 同网关)，不入库。
③ canary 6 臂各 1 题全过：arm0/2/3/4/5 分别产出 patch(1478/1503/1660/1419/1833B)，arm1(medium 慢 1577s) 产出 1655B。身份核验全过：arm0-4 modelInfo.id=deepseek-v4-pro-cloud(cline -m deepseek-v4-pro-cloud / prediction model_name_or_path=zhulong|zhulong-policy|cline-deepseek-v4-pro-cloud)，arm5 meta model=deepseek-v4-pro-cloud；无回退 doubao/glm。policy audit：arm2 deny=1/arm3 deny=4 均 plugin.ready=1，arm4 无 audit(0)。
④ preflight ALL PASS(arm2/3 policy 有 deny、arm4 无 policy)。config hash manifest reports/config_hash_1213_deepseek6x500.json：model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。
⑤ 全量 6×500 已起跑(16:35)：arm0-4 workers=8、arm5 qiming shard 0/1，6 臂均 resume loaded 1 existing(跳过 canary 题)，pending 499/500 交叠 12 repos。⚠️ 429 观察：canary 期间已有 429(arm1=16/arm3=16/arm5=3 等，gw_proxy retry 自愈)；按 §2.2 不放大并发，用默认 8 workers，如实记录。
⑥ TODO(下一唤醒)：eval 收口后 gen_report_6way_doubao_pro_500.py 需新增「模型身份核验」节(每臂抽≥3 trace 显示 modelInfo.id=deepseek-v4-pro-cloud)，尚未加。下一步：等 predict 推进，监控 429。 -->
<!-- 📦 wake1871~wake1879 例行巡检心跳原文（doubao 6×500 全流程收口：arm5 eval 234 收口、6 臂 resolved 290/314/305/317/326/234、§六口径披露 3 节、trace 归档 133.7MB f3a52662、方案A 复核，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1836~wake1850 例行巡检心跳原文（done 全收口 / eval arm0→arm1 推进 / wake1842 preflight 拦下+修复重跑 里程碑，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- ✅ 2026-12-13 10:12 wake1851：例行巡检(无新令；方案A 早已落地无需重做)。eval 健康推进——arm0 已收口(290/500=58.0%, failed=210, infra=0, rc=0)。arm1(zhulong none medium) eval 运行中：已判 267/500(report.json 计数，较 wake1850 的 230 前进 37，当前 matplotlib 段，8 workers)。docker ps 8 个 sweb.eval.* 容器活跃(ablate_1 matplotlib 实例)。run_evaluation(3427891 ppid=3427888, rss~306MB/cpu3.4% 健康, etime 21:4x)。predict 进程全退(3000/3000 收口)。429 无新增：proxy 960/1009/522/800/918/161 未变(全历史值)。CPU/内存：eval 侧 docker 低占用无失控；高 CPU/RSS 全 pretrain 非本线。git behind/ahead=0/0。ERROR=0。下一步：eval 继续 arm1→2→3→4→5 顺序判题，全部收口后 eval_doubao_6x500.sh 自动调 gen_report_6way_doubao_pro_500 + archive。WAITING:1（eval running）。 -->
<!-- 📦 wake1830~wake1835 例行巡检心跳原文（done arm1 490→493，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1824~wake1829 例行巡检心跳原文（done arm1 485→489，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1820~wake1823 例行巡检心跳原文（done arm1 484→485，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1818~wake1819 例行巡检心跳原文（done arm1 484，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1817 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1816 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1815 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1814 例行巡检心跳原文（done arm1 482，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1811~wake1813 例行巡检心跳原文（done arm1 481→481，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1805~wake1810 例行巡检心跳原文（done arm1 473→481，django 尾串行，无新令，03:30/04:17 两次间歇 429 已自愈）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1803~wake1804 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1796~wake1802 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1787~wake1795 例行巡检心跳原文 → daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1784~wake1786 例行巡检心跳原文（done arm1 453，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1765~wake1783 例行巡检心跳原文（done arm1 436→453，django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
<!-- 📦 wake1757~wake1764 例行巡检心跳原文（方案A 已落地复核，done arm1 433→436，django 尾串行缓慢无进展，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1748~wake1756 例行巡检心跳原文（方案A 已落地复核，done arm0/1 428→433，arm1 django 尾串行，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1747 例行巡检心跳原文（done 500/428，arm1 django 尾部串行，无新令）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1746 例行巡检心跳原文（done 500/426，arm1 django 尾部串行，无新令）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1745 例行巡检心跳原文（方案A 已落地复核，done 500/426，arm1 django 尾部串行）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1739~wake1743 例行巡检心跳原文（done arm0/1 422→426，无新令，无新增 429，arm1 django 尾部串行）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1728~wake1738 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 406→422，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1726/wake1727 例行巡检心跳原文（done 399/402，无新令，方案A 落地后确认健康）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 wake1723~wake1725 例行巡检心跳原文（arm0 收口 500/500，done arm1 399，quota_blocked arm0=11/arm1=15 全已产出 patch 除 psf__requests-6028，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1712~wake1722 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 489→500 / 392→399，无新令，无新增 429，arm0 已收口）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1711 例行巡检心跳原文（done 488/391，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1700~1710 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 473→488 / 389→391，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1697 例行巡检心跳原文（done 462/386，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1699 例行巡检心跳原文（done 470/389，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1698 例行巡检心跳原文（done 467/387，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1696 例行巡检心跳原文（done 459/386，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1695 例行巡检心跳原文（done 458/382，方案A 落地后确认健康，无新令，arm0/1 均 django 尾部串行持续产出）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1694 例行巡检心跳原文（done 456/382，方案A 落地后确认健康，无新令）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1684~1693 例行巡检心跳原文（方案A 落地后逐轮确认健康，done arm0/1 448→456 / 379→382，无新令，arm1 16:02 一次 429 已自愈，无新增 proxy 429 spike）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1677~1683 例行巡检心跳原文（方案A 落地后逐轮确认健康，done 441→443/372→374，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md（已归档） -->
<!-- 📦 wake1624~1676 例行巡检心跳原文（方案A 落地后逐轮确认健康，done 412→442/341→372，无新令，无新增 429）→ daily-memories-harness/2026-12-12.md -->
<!-- 📦 方案A 落地详情原文（wake1623/⚡扩并发/ops RUN_ID 367/HEALTH/wake1621/wake1622）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-13 wake1845」节。核心结论：方案A 落地成功，arm1=20/arm0=14/arm5=3shard，六臂 gw_proxy 累计 429=960/1009/522/800/918/161（历史+间歇，非活跃限流），arm1 09:55 一次真实限流被 adaptive 吸收未回滚。-->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
<!-- 🟡 2026-12-12 用户令 · timeout 口径核实（1800s vs 2400s）— 结论：保持 1800s，影响可控
一、web search 核实（「SWE-bench Verified 超时=2400s」需纠正为准确口径）
  1800s = SWE-bench 官方 swebench/harness/run_evaluation.py 的 --timeout default=1_800（help 原文「Timeout for running tests for each instance」）；
          同文件 SWEBENCH_DOCKER_TIMEOUT default=1800；AgentCompass evaluation_timeout_seconds 默认 1800。⇒ 属官方规定，但是【评测阶段】不是 agent 推理阶段。
  2400s = AgentCompass 的 mini-SWE-agent harness 的 tool_timeout_seconds 默认 2400（= 单条终端命令时限）；OpenHands 同项 1800；
          evaluation_timeout_seconds: 2400 只出现在自定义示例。⇒ 不是 SWE-bench 官方规定，且与本线 --timeout 1800（整题墙钟）不是同一维度。
  ⇒ 澄清：SWE-bench 官方从未规定 agent 推理时长；官方只规定 eval 时长（默认 1800s）。我们的 1800s 与官方 eval 默认一致，不是违规。
二、影响范围（本仓实测）
  run_verified_full.py L41 TIMEOUT_RUN=1800 / L257 timeout=TIMEOUT_RUN+120 ⇒ 1920s 硬杀；L281 not timed_out ⇒ 超时不 rerun，但被杀时未落 pred_out ⇒ patch=0。
  ARCHIVE L2963 django-11333 1800.4s wall 已产出 3613B patch；L3126 astropy-7671 39945B patch wall=1800s ⇒ 大量题贴着 1800s 完成（2400s 唯一受益场景）。
  ARCHIVE L1619 cline 500 题超时卡死 18 题 = 18/500 = 3.6%（上限）；ARCHIVE L6364 1861 预测中 empty_patch=14=0.75%，全 _wall_s>10s=能力型空答，仅 2 个与 rate_limit/quota 相关。
三、结论：影响可控 ⇒ 本轮 1211_doubao6x500 保持 1800s 跑完
  改 2400s 增益上限 ≤3.6% 且多数踩线题已产出；真正撞墙丢 patch ≤0.75% 且多为能力型空答 ⇒ 对 6 臂相对排序影响可忽略。
  中途改会让 6 臂前后不一致（自造口径漂移），代价 > 收益。官方 eval 默认同为 1800s。
  执行动作：报告中把 wall>=1790 的题单列一列（标 timeout-budget），从能力结论中剥离（铁律2 infra≠能力）。下一轮是否改 2400s 由用户令决定。 -->
```
PHASE:        Phase 9 · 双线并进：(A) 换模型复跑 SWE-bench Verified 6×500（1213_deepseek6x500 运行中）· (B) TerminalBench 2.1 6×89 canary 复跑全收口干净，报可启动状态等用户拍板（2026-12-14 TB 三阻塞拍板）
              已完成:       (A) 1211_doubao6x500 保全 PRESERVED · deepseek 6×500 canary/preflight/全量起跑 · gen_report 模型身份核验节 · quota 多轮枯竭+隔离+resume。(B) 报告精简规范落地(6way/10way 对齐 4 部分，54b62672a0) + 6way 核心结论 token 措辞 多→增(156272ba0c) · experiment_registry TB 组更新 · launch/eval_terminalbench 脚本 + zhulong/zhulong-policy/qiming/cline-patched 自定义 harbor adapter 落地 · TB canary 首跑修复 `--agent` 漏 :ClassName bug(93388134e5) · TB canary 首跑收口(6 臂全完成 0 err，身份全 doubao 无回退，policy 臂 enforce+deny) · 发现并修复 workdir /root→/app bug(85058a0ab0) · 修 launch 用法文档(子命令需带 MODEL，d29811d307) · TB canary 复跑(12:07) 6 臂全收口：exception_info 全 None、arm3(policy medium)reward=1.0、双 policy 臂 job.log 无 outside policy/readableRoots/deny(/app 修复对 arm2+arm3 均验证生效)。
                          当前动作:   等用户拍板 TB 放量(分批启动建议已给，canary 已干净)。deepseek 1213 仍运行(6 driver ppid=1 健康，pred arm0-5 total/real=231/124、230/106、218/127、216/115、221/86、39/5，429 持续 RPM 限流，arm5 qiming 疑似已过 astropy 大 token 段)。
                           下一步:     等用户拍板 TB 放量 → 监控 deepseek 1213 收口→eval_deepseek_6x500.sh(剥离 429 伪 patch)→gen_report→trace 归档。
                          阻塞:         等用户拍板 TB 放量(非硬阻塞，canary 已干净)；deepseek 1213 predict 运行中(arm5 最慢)。
            ERROR_COUNT:  0
```

> 📦 wake1517~wake1539 心跳原文（23 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1517~1536 / wake1537~1539」节
> 📦 wake1540~wake1545 心跳原文（6 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1540~1545」节

> 📦 wake1546~wake1555 心跳原文（9 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1546~1555」节

> 📦 wake1511~wake1516 心跳原文（6 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1511~1516」节

> 📦 wake1510~wake1502 心跳原文（9 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1502~1510」节

> 📦 wake1501 心跳原文（空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1501」节
> 📦 wake1500~wake1496 心跳原文（5 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1496~1500」节

> 📦 wake1495~wake1485 心跳原文（11 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1485~1495」节

> 📦 wake1484~wake1483 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1483~1484」节

> 📦 wake1556~wake1557 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1556~1557」节
> 📦 wake1558~wake1559 心跳原文（2 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1558~1559」节

> 📦 wake1560~wake1563 心跳原文（4 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1560~1563」节

> 📦 wake1564 心跳原文 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1560~1563」节

> 📦 wake1575~wake1596 心跳原文（22 条空闲巡检，无新令，6×500 predict 运行中）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12 wake1575~1596」节

> 📦 已闭合历史段（trace 核验 6 臂 / ETA 预测 / wake1482·1481 / wake1418·1417 = 6 臂重启与 run_tag 日期前缀交付）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-13 wake1876」节。

<!-- 📦 wake1852~wake1869 例行巡检心跳原文（eval arm2→arm3→arm4 推进 / arm2-4 里程碑收口，无新令，无新增 429）→ daily-memories-harness/2026-12-13.md -->
