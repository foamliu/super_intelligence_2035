# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

> 🚨🚨 **2026-12-20 11:49 仓库级事故 · 非 harness 造成，harness 仅在自愈本线**：commit `19c7245f8d`（"data wake1158" / paul.liu）在 11:44 推送了 **24,451 个文件删除（4,448,844 行）**，把 `run/` 下 harness/posttrain 等各线 MEMORY、脚本、以及 `chapters_v0_*` 小说目录从 git 删除，并**物理删除**了部分文件（实测 `run/harness/run_verified_full.py` 已从磁盘消失；`run_qiming_predict.py`/`eval_swebench_6x500_any_model.sh`/launch 脚本/`swebench_verified_full/` 尚在）。**建议运维 `git revert 19c7245f8d`（或按各线白名单从 `93b5e6cc31` 恢复）**。harness 已按白名单重新 `git add` 本线 MEMORY + daily 并 commit（见 `f0f5c18167` 之后的 harness 提交）；🚫 未动别线文件、未 revert、未 reset。**✅ 12-20 12:0x 已复核：事故已由运维解决**——HEAD==origin/main==`3395312b13`，`run/harness/` 3451 文件已全量重入 git（`git ls-tree -r HEAD --name-only run/harness/` = 3451），**物理 0 丢失**（此前误报 `run_verified_full.py` 消失系路径写错：实为 `swebench_verified_full/run_verified_full.py`，在盘；11 个 gitlink 目录 alibi-detect/django/matplotlib/pyvista/scikit_learn_repo/sphinx-*/sympy_fix/xarray 均在盘，早前 `-f` 探测误判为目录）。

> 🚨 **2026-12-20 12:2x 仓库级事故【复发】· posttrain `336a56c85e` 删除 24,452 文件 → ✅ 已由 data+posttrain 自行修复**：posttrain wake2213 的 auto-commit（msg "start Dolly+MetaMath 50K SFT"）把 `doc/BaiZe-ISEDA2027/run/` 全部 + 仓库根 `.gitignore`/`README.md`/`chapters_v0_*` 等从 git 删除（与 11:49 `19c7245f8d` 同 bug 复发）。**已闭环**：data wake1164 提交 `6a33dd360a`「EMERGENCY restore full tree (posttrain 336a56c85e collapsed 24452→3 files)」+ posttrain 提交 `637a4066c9`「FIX restore files deleted by broken pure-object-store commit」把全树恢复，**磁盘 0 丢失、harness 3451 文件已回 git**（`git ls-tree -r HEAD run/harness/`=3451）。harness 本线未动别线、未 revert/未 reset，仅记此一行。⚠️ 根因（auto-commit 用陈旧/纯对象存储误删全树）已连发 2 次，建议运维彻查各线 auto-commit 脚本。

> 🔴 **2026-12-21 08:35 自纠 · git 误伤别线在途改动（harness 本线操作失误，已诚实记录）**：本轮 push 被拒（non-fast-forward）后，我用了 worktree 隔离 push（正确），但随后在**共享 NFS 工作副本**上执行了 `git reset --hard origin/main`，把**别线未提交的在途改动一并回滚到 origin/main 状态**（posttrain/vision/research 的 MEMORY + daily + research 的 INDEX/SEEN/classic/daily + vision 的 survey raw json/html 均被 revert 到各自上一条 commit）。**好在**：这些线的 loop 均在运行、每轮会按自己内存重写 MEMORY/daily（posttrain/vision 已立即重写回 M 状态，research 每小时时窗重写），数据本身在其各自内存与日志中不丢。**教训**：共享副本上 🚫 绝不 `reset --hard`；push 用 worktree 隔离即可，本地同步只对**本线文件** `git checkout origin/main -- <pathspec>`。已在本 MEMORY + daily 记明，供运维/别线知悉。（`run/harness/` 3453 已回 git，但 `run/` 顶层各线文件、`doc/BaiZe-ISEDA2027/reports/` 238 个 HTML 未回）。harness 已补回本线 4 文件（`ARCHIVE_OPERATOR_HARNESS.md`/`baize_harness_sentinel.sh`/`harness_resource_guard.sh`/flash 报告 HTML，commit `c332e755ad`）；**其余属别线（pretrain/vision/data/posttrain/zhulong 的 `baize_p*`/`VISION_*`/`ARCHIVE_DATA_*`/`sft_*`/`rl_*`）与共享 infra（`baize_ops_relay.sh` 未跟踪）**，🚫 不越界代加，建议运维按各线白名单批量恢复。

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_HARNESS_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

> 🔴 **用户令 · 2026-12-20（最新·最高优先）· 用 RSI-Infra-Bench 做 2 对照实验（Arm1 harness / Arm2 模型）** —— 第一步「评测集确认 + 6 臂矩阵 + ETA」已出（本轮 09:25 交付，未开全量）：
> ① **RSI-Infra-Bench 是什么**（cimi_search/fetch 已核，来源 = github.com/DAGroup-PKU/ResearchBoost-Agent `bench` 分支，arXiv:2611.24395）：**8 题**（llava/yoco/nanochat/bagel_sft/r3/gaussian_splatting/slime_grpo/slime_opd），每题 = **真实 ML 训练/推理 workload 加速**（非终端题，非 pass/fail）；agent 在 Docker 容器内改上游代码提速，**冻结 judge** 校验数值等价（N0 bit-identical / N1 3σ），判分 = ln(speedup)/ln(best) + ECI fit（锚 Opus5.5=40/K3.1=10）。每题 **10h 预算** + 启动准备 1.5–7h/题（首试无 prep-pack）。依赖：Hopper GPU(H200 级 ≥130GB)×1-4、Docker、harbor==0.24.0、模型权重+数据集 assets、上游代码（构建需 CUDA base/pypi/GitHub）。
> ② **本地可用性**：harbor 0.24.0 ✅（正好是要求版本）、Docker 27.5.1+GPU ✅、Cline 3.0.61 ✅ / OpenCode 1.19.6 ✅ / Qiming（bun，`code/Qiming/`）✅。**任务获取方式已纠正**（09:50）：题目**不是** `harbor download` 拉注册表，而是 `git clone --branch bench --depth 1 https://github.com/DAGroup-PKU/ResearchBoost-Agent.git`（9.6MB，tasks/ 目录含全部 8 题 + judge + Dockerfile，已 clone 到 `/tmp/opencode/RSI-Infra-Bench`），跑法 `harbor run -p tasks -i <task> --env-file researchboost.env -a <agent> -m <model>`。assets/weights 另走 `RESEARCHBOOST_ASSETS_ROOT`（llava/yoco/bagel_sft 自动下载；其余手动 provision）。`.17` ssh 不通，harness 实为 `.29`（8×H100）。
> ③ **6 臂矩阵（5 唯一格子，共享 Cline×DeepSeek）**：Arm1（模型锁 DeepSeek-V4-Pro-Cloud，harness 变）= Cline×DS / OpenCode×DS / Qiming×DS；Arm2（harness 锁 Cline，模型变）= Cline×DS（**与 Arm1 共享只跑一次**）/ Cline×Doubao-Pro / Cline×GLM-5.2。
> ④ **ETA（按 benchmark 定义预算推，非实测——未开跑）**：每格 = 8 题 ×（10h + ~4h prep）≈ 112h ≈ 4.7 天；5 格 ≈ 560h ≈ **23 天**（串行）。且「Run one trial per host at a time」（timing 敏感），无法靠 8 GPU 大幅并行。
> ⑤ **🔴🔴 GPU 硬阻塞 = 已定性（09:50 源码实锤，非「风险」）**：benchmark 每个 `task.toml` 明文 `gpu_types = ["H200"]`，每个 `environment/bootstrap.py` 明文 `MIN_GPU_MEMORY_GIB = 130` + `RuntimeError('This task needs at least %d GiB per GPU, found %s')`，`scripts/validate_config.py` HARDWARE 表 8 题全 `("H200", 1~4 GPU)`，另有 compute cap 9.x 校验。本机/`.12`/`.29` 实测 = 8× **H100 80GB HBM3**（80GiB < 130GiB，name≠H200）⇒ **启动必被拒（双重理由：显存 + GPU 名）**，canary 已无意义（只会白烧镜像构建+assets 下载）。`.17`/`.36.15` ssh 不通。⇒ **Arm1/Arm2 在本机无法执行，需用户/运维给 H200 级（≥130GiB）GPU 主机，或裁定换评测集**。6 臂矩阵与 ETA 口径保留待硬件落定后复用。
> ⑥ 落盘：`daily-memories-harness/2026-12-20.md` + **`reports/report_rsi_infra_bench_arm1_arm2_zh.html`（10:52 补出 BLOCKED 报告：评测集口径 + 6 臂矩阵 + ETA + GPU 硬阻塞 + 判据①-⑥对照）**。

> 🔴 **用户令 · 2026-12-21 · 排查 kimi/flash/glm 三组 arm5 qiming 低分根因（先排 infra 再析结构性）** —— ✅ **已交付**（15:0x）：`reports/report_qiming_trace_rca_3group_zh.html` + `harness/swebench_verified_full/reports/rca_qiming_arm5_3group_20261221.json` + `harness/swebench_verified_full/rca_qiming_arm5_3group.py`。**结论（逐题拿证据，四向互斥分桶 resolved/empty/error/unresolved=500）**：① **infra 几乎为零**——kimi 0 / glm 0 / flash 仅 3 例 container_unavailable（`django-11095/14434/14500`，已单列不入能力 Pass@1，可错峰重跑）；三组 0 例 0-token 假 patch、0 例 429/quota。② **结构性失分主因 = patch 抽取失败（空 patch + 坏 patch/eval error）**：kimi 13+104=117（23.4%，arm0 仅 14）、glm 64+83=147（29.4%，arm0 49）、flash 72+100=172 中 169 非 infra（33.8%，arm0 17）；而 deepseek 1213 arm5 仅 18+18=36（7.2%）⇒ **80.4% 反超**。坏 patch 中 97~103 例「无 reason」= patch 无法 apply/破坏评测；有 reason 的（missing_module 6/3/5、no_tests_collected 4/8/9）落在 ambiguous 子集=patch 破坏 import/pytest 收集。③ token 循环是**放大因子**（flash arm5 失败中 262/295 input>1M，单题最高 17.85M/552 次调用），非 arm5 独有（arm0 也大量 >1M），落地形态=空 patch+坏 patch。④ **为什么 deepseek 80.4% vs flash 41%**：harness 不变（同一 bash-only 极简 harness），Pass@1 = 模型强度×harness 抽取能力的交互——强模型早产出干净 patch（抽取失败率 7.2%），弱模型跑飞（33.8%）；arm0-4 用结构化 patch 抽取压到 ~1 例 error，故弱模型在 arm0-4 也能 64%+。**判定：三组 qiming 低分=结构性（harness×弱模型交互），非 infra**；qiming 臂与 arm0-4 非同质，跨臂比较需谨慎。修正 12-20 RCA 口径：此前「missing_module 6+no_tests_collected 8 属 error」实为 ambiguous 子集（⊂unresolved），error 本体 97~103 例无 reason。

> 🔴 **用户令 · 2026-12-20 · 看 qiming trace 给出低分原因** —— ✅ **已交付**（09:30）：`reports/report_qiming_trace_rca_zh.html` + `harness/reports/qiming_trace_rca_zh.json`。**结论**：① 1213 deepseek arm5 25.8% = **infra**（319/500 0-token 假 patch Subproject 占位，12-14 key 错误，已 resume 重跑 → **重跑后 80.4%**，见下 ETA 行，deepseek 系 qiming 低分纯 infra 非结构性）；② glm/kimi/flash arm5 45.6/51.8/41.0% = **结构性 harness 劣势为主**（flash 逐项：empty patch 72 vs 16、eval error 100 vs 1、infra 仅 3；72 空 patch 全 token>0 且 61/72 输入>1M 超长循环；100 error 中 container_unavailable=3(infra)、missing_module=6+no_tests_collected=8(能力)、83 无 reason 待深挖）。qiming = 极简 bash-only harness（~400 token prompt/唯一工具 bash/无结构化 patch 抽取）⇒ 空 patch+坏 patch+token 循环失控。**qiming 臂与 arm0-4 非同质，跨臂比较需谨慎**。

> 🔴 **用户令 · 2026-12-21 16:15（最新）· qiming prompt 语言消融对照实验（zh vs en）** —— ✅ **已启动**（本轮 16:24 起跑，`--lang` 透传已加 + 60 题英文重跑已放量）。**预注册判据（先写死，跑完不改）**：
> - 救回率 ≥20% 且 McNemar p<0.05 ⇒ 语言是重要变量；救回率 <10% ⇒ 语言非主因（主因=极简无引导）；10-20% ⇒ 次要变量扩样本；负对照 10 题 ≥8/10 仍 pass（否则英文有损）。
> - **设计（唯一自变量=语言）**：模型=flash（qiming 41.0% vs arm0-4 64.6% 差最大）；题集=flash arm5 RCA 抽 **50 主样本（25 empty_patch + 25 eval_error 坏 patch，中文下全 fail=0%）+ 10 负对照（中文下已 pass）**；`--lang en` 重跑，其余参数（model/timeout 1800/maxTurns/判分）与中文轮逐字一致；串行 ~4-5 题/h ⇒ ~10-12h。配对 McNemar。**seed=42** 定样本。
> - **反作弊**：英文 prompt 逐字等价翻译（已核 `Qiming/packages/core/src/prompt.ts` zh/en 结构逐字一致，无加引导）；同一批题/同 check.py/同参数。
> - **落地**：`run_qiming_predict.py` 加 `--lang {zh,en}`（默认 zh，透传 qiming CLI `--lang`，commit 08a3ec3 已支持）；样本 `swebench_verified_full/qiming_lang_ablation_flash_en_1221_ids.txt`（60 题）+ `reports/qiming_lang_ablation_flash_en_1221_manifest.json`（seed/分桶/排除 3 infra django-11095/14434/14500）+ `launch_qiming_lang_ablation_flash_en_1221.sh`（`QIMING_WORKDIRS`/`QIMING_HOME_ROOT`/`GW_PROXY_PORT=9145`/`HARNESS_MODEL=deepseek-v4-flash`/`GW_USAGE_LOG` 全隔离，与 qwen arm5 9115 互不冲突）。
> - 🔴 **17:01 巡检 · flash key 429 quota 耗尽（infra 排障，非能力）→ 已处置**：首轮 3 题全 429 污染（Q1 django-11149 turn9 撞「额度已用完」tok_in=40949；Q2 django-11734/Q3 django-11815 turn1 即 429 tok_in=0 纯 infra）。kill 原进程 3108701 + 删 3 污染文件 → 挂 `/tmp/resume_qiming_lang_en_1221.sh`（sleep 至 18:07 exec 续跑）。flash 共享 key 白天同事抢，硬跑会产 60 个 infra 空 patch，须等 quota 释放错峰。
> - 🔴 **18:07~18:45 · resume 干净起跑 + 429 假阳性发现**：resume PID 1650178 到点 `exec launch` 60 题，`gw_proxy :9145 HTTP 200`，新 session 无回退无 429（meta `model=deepseek-v4-flash` ✅）。Q1 收口真 patch 4368B/2.6M tok。**关键发现**：log 行尾 `429` 系 token 数 `~42930 tokens` 子串假阳性（`run_qiming_predict.py` L305 `"429" in stdout`）；`rate_limited`/`blocked` 两标志**不落盘**（pred JSON 只写 instance_id/model_patch/usage），故不影响消融 eval 口径（eval 只看 model_patch 空/非空）。
> - 🔴 **20:24 · 8/60 收口，Q9 django-13417 推进中，全链无真实 429**：8 题中 7 出真 patch（Q1 4368B/Q3 4795B/Q4 795B/Q5 976B/Q6 1070B/Q7 1287B/Q8 django-13315 1222B·6.57M tok），Q2 django-11734 空 patch TIMEOUT wall=1920s(能力失败 tok_in=1.81M)。英文下 7/8 出真 patch（empty_patch 桶救回倾向持续，McNemar 待 60 题收口后定）。实测 ~14-32min/题 ⇒ 60 题串行 **ETA 12-22 白天**。PID 1650178 活(ppid=1)。qwen arm5 PID 3954096 活 **492/500**(剩 8 题 django 尾段)。relay 4104252 健康。0 本线 runaway(高 RSS ~54GB 全 pretrain `pt_data_worker` 别线，🚫 不碰)。
> - 🔴 **20:33 · 例行巡检（无新令，8/60 稳定推进，Q9 已跑 ~9min）**：flash en PID 1650178(ppid=1) 活(etime 3h31m)，bun 子 3610423 推进 Q9 django-13417(`--lang en` 已透传 ✅，题面 QuerySet.ordered GROUP BY)。产物仍 8/60 无新增(8 文件全 tok>0 干净，0 真实 429)。qwen arm5 PID 3954096 活 **492/500** 串行尾段。relay 4104252 健康。0 本线 runaway(高 RSS ~52GB×2 全 pretrain `pt_data_worker` 别线，🚫 不碰)。ERROR=0。
> - 🔴 **20:42 · 例行巡检（无新令，9/60 稳定推进，Q10 已起跑 ~8min）**：flash en PID 1650178(ppid=1) 活(etime 4h18m)，bun 子 135457 推进 Q10 django migration「Missing import statement」(NameError: models not defined)(`--lang en` 已透传 ✅，cwd=/dev/shm/harness_qiming_flash_lang_en/workdirs/django_django)。产物 9/60：8 题出真 patch(Q1 4368B/Q3 4795B/Q4 795B/Q5 976B/Q6 1070B/Q7 1287B/Q8 1222B/Q9 django-13417 624B·1.38M tok)，Q2 django-11734 空 patch(TIMEOUT tok_in=1.96M=能力失败)。英文下 8/9 出真 patch(empty_patch 桶救回倾向持续，McNemar 待 60 题收口后定)。实测 ~14-32min/题 ⇒ 60 题串行 ETA 12-22 白天。qwen arm5 PID 3954096 活 **493/500**(剩 7 题 django 尾段，bun 子 321071 正跑 form cleaned_data 题)。relay 4104252 健康(唯一)。0 本线 runaway(高 RSS ~51GB×6 全 pretrain `pretrain_launcher.py` 别线，🚫 不碰)。ERROR=0。
> - 🔴 **20:47 · 例行巡检（无新令，10/60 稳定推进，Q10 已收口）**：flash en PID 1650178(ppid=1) 活(etime 3h44m)。产物 10/60 = 9 真 patch + 1 空 patch(django-11734 TIMEOUT tok=1.96M 能力失败)，10 文件全 tok>0 干净(0 infra 0 真实 429)。最新 django-14580 真 patch 14111B/248k tok 20:46 收口，`--lang en` 已透传 ✅。英文下 9/10 出真 patch(empty_patch 桶救回倾向持续，McNemar 待 60 题收口后定)。实测 ~14-32min/题 ⇒ 60 题串行 ETA 12-22 白天。qwen arm5 PID 3954096 活 **493/500**(剩 7 题 django 尾段)。relay 4104252 健康(唯一)。0 本线 runaway(高 RSS ~52GB 全 pretrain 别线，🚫 不碰)。ERROR=0。
> - **交付**：`reports/report_qiming_lang_ablation_zh.html`（救回率+McNemar+逐题对照）+ 回写 MEMORY/daily。eval 需等 predict 收口（~18-24h）后另跑。

WAITING: 1
ETA: (实测 2026-12-18 10:27 刷新(T59) · 主窗口 T2=09:52→now + 短窗 T3=19:57→now · 速度=两时间点有效文件数差÷时长；有效=model_patch 非空；剩余工作=pending+infra(待 resume) · 证据 manifests/eta_t4_20261217.json + eta_compute.py)
          1213_deepseek: ✅✅ **全组收口 + arm5 重 eval 完成 + 报告重出（12-20 21:48，本轮闭合）**：arm5 qiming 重 eval 收口（scan 终扫 0-token=0 / fake patch=0 / empty=18(TIMEOUT wall=1920s output>0) / real=482；旧污染 eval resolved=129=25.8% 已备份 `.BAK_polluted_20261220_204307`）→ `eval_deepseek_6x500.sh` 6 臂全 OK → 报告 `reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html`(7658B) + summary JSON 21:48。**最终 Pass@1 = arm0 307/arm1 318/arm2 314/arm3 312/arm4 302/arm5 402 = 61.4%/63.6%/62.8%/62.4%/60.4%/80.4%**。🔴 **重要反转：deepseek qiming 臂修复后 = 80.4%（全 6 臂最高，比 arm3 高 +18.0pp）** —— 此前 25.8% 系纯 infra（12-14 key 错误 0-token 假 patch 284 例），非 qiming 结构性劣势；qiming「结构性劣势」结论仅对 glm/kimi/flash 成立（45.6%/51.8%/41.0%）。另修 `gen_report_6way_doubao_pro_500.py` 结论措辞（arm5 vs arm3 由硬编码「低」改为带符号「高 ±pp」，避免 qiming 反超时出现「低 -18.0pp」歧义）。
    kimi1214:     ✅ **全部收口+重 eval+报告完成（12-19 10:52:30）**：arm5 resume3 收口 → 删 94 infra → 重 eval（旧 results dir 已 mv `.BAK_polluted_20261219_095147`）→ `eval_swebench_6x500_any_model.sh` 6 臂全 OK。**新 Pass@1 arm0-5 = 345/317/366/347/371/259 = 69.0%/63.4%/73.2%/69.4%/74.2%/51.8%**（arm5 由污染 206/41.2% → 修正 259/51.8%）。报告 `run/reports/report_harness_6way_kimi_k2_6_cloud_500_1214_kimik266x500_zh.html`(7637B) + summary JSON 10:52:30。arm5 已复核 0 例 0-token（零 infra）；130 submodule+13 empty 均 tok>0=能力失败不重跑。⚠️ qiming 臂连续多组显著低于 arm0-4。
    glm1214:      ✅ **收口+eval+报告全完成（12-19 09:49）**：arm5 resume2 已收口(39/39)、arm1 resume 已收口 → scan 全 6 臂 0 infra → eval 6 臂收口 → 报告 `reports/report_harness_6way_glm_5_2_500_1214_glm526x500_zh.html`(09:49)。**Pass@1 = arm0 320/arm1 331/arm2 336/arm3 338/arm4 365/arm5 228**（arm5=45.6% 系 39 infra 已删后真实口径；60 例 empty tok>0 能力失败已修口径不删。⚠️ qiming 臂连续多组显著低于 arm0-4，报告须标注）
        flash1214:     ✅ **全部收口+eval+报告完成（12-20 04:34）**：6 臂全 500 收口，eval 全 OK，报告 `run/reports/report_harness_6way_deepseek_v4_flash_500_1214_deepseekv4flash6x500_zh.html`(7753B) + summary JSON(1.09MB)。**Pass@1 = arm0 323/arm1 307/arm2 328/arm3 318/arm4 337/arm5 205 = 64.6%/61.4%/65.6%/63.6%/67.4%/41.0%**（arm5 qiming 41.0%，infra=0、0 假 patch/0 empty 已复核）。⚠️ arm0-4 9 例 usage=null(真实 patch，报告已披露)。⚠️ qiming 臂连续多组显著低于 arm0-4：glm 45.6%/kimi 51.8%/flash 41.0%
            qwen1214:     收口 ETA **12-22 凌晨**(实测 arm5 串行 ~30min/题 timeout 密集，原 17:30 已失准) / 报告 ETA 12-22 早 · 瓶颈 arm5 qiming(串行)。✅ resume2 已收口(12:37，10/10)。✅ scan --apply 已删 28 infra(arm5=27 patch+0tok 假 patch + arm0=1 quota psf__requests-6028)。🔴 16:08 巡检：arm5 resume3(PID 3954096 活) **483/500 文件，剩 19 题全 django 尾段**(django-11087/11095/11099/11119/11133/11239/11265/11276/11292/11299/11333/11433/11451/11477/11490/11532/16256/16263/16429)，~30min/题(撞 1800s 超时)，django-11066 16:08 已收口(最新 mtime 16:08:17 活跃)；实测抽 django-10914=真 patch(204949 tok/16 调用)。arm2 已收口 499 有效 + sphinx-8638 BLOCKED infra(第 3 次 0B 超时，不再重跑)。arm0 残余 1 quota(psf__requests-6028 仍 _rate_limited+_quota_blocked=True patch 空，夜间错峰重跑未成，继续挂起)。arm0-4 均 500-501 文件收口。eval ~6h 需等 arm5 收口 + arm0 quota 补题。
                               TB 6x89:      ✅ **12-19 用户令「按计划重跑」· 已全收口+eval+对照报告（12-20 01:2x 交付）**：首轮 1214 只读不动(4.5%/5.6%/19.1%/23.6%/25.8%/25.8%，report 7826B intact)。enableBash 修复=fork commit `dba7a92b69e3f833e7069a2df439a201a4d70839`。✅ 全 6 臂 89/89 dedup 收口(arm5 qiming 串行瓶颈 01:21 收口)。✅ 新增 `gen_report_tb_6x89_rerun.py` 出对照报告 `reports/report_terminalbench_6x89_1219_doubao_tb6x89_zh.html`(5507B)。**首轮→重跑 Pass@1(分母89)：arm0 4.5%→25.8%(+21.3pp)、arm1 5.6%→32.6%(+27.0pp)、arm2 19.1%→23.6%、arm3 23.6%→22.5%、arm4 25.8%→34.8%、arm5 25.8%→23.6%** ⇒ enableBash 修复生效(zhulong-none 大幅回升)。infra 单列(超时为主 arm5=22)，不入能力 Pass@1。12-19 判据①-⑤全达标。
       区间口径: 最快=T2→now 主窗口题/h / 最慢=T3→now 短窗题/h(短窗噪声大，为0退主窗口)；eval+gen_report 固定≈6h(1211 实测 5.7h)。1213 报告已出；kimi eval 中；glm/flash/qwen 依次收口后逐组 eval(错峰：避免多组 docker eval 抢内存)。
               假设(对 ETA 方向): ①白天同事抢 key→429 降并发=延后，夜间爬坡=提前；②arm5 qiming 串行硬瓶颈=延后(qwen 最重 wr267，最大不确定项)；③infra 空patch 二次 resume=延后(已计入 wr)；④key 稳定=提前。逐臂 valid/剩余/速度全表见 manifests/eta_t4_20261217.json。
          <!-- 📦 wake2643~wake2681 心跳原文 ×39 条（例行巡检，无新令，原文已归档）→ daily-memories-harness/2026-12-18.md。关键保留：glm arm5 infra 实测=28(25 fake 0-token+3 empty 0-token)；glm/flash/qwen arm5 收口后必须 scan --apply 清假 patch(仅 patch+0tok/empty+0tok/empty+0out，🚫 不删 empty+output>0 能力失败) 再 eval。 -->
          <!-- 📦 wake2682~wake2703 心跳原文 ×22 条（例行巡检，无新令，原文已归档）→ daily-memories-harness/2026-12-18.md 与 2026-12-19.md -->
          <!-- 📦 wake2705~wake2706 心跳原文 → daily-memories-harness/2026-12-19.md -->
          <!-- 📦 wake2737~wake2738 心跳原文 → daily-memories-harness/2026-12-19.md -->
        <!-- 📦 wake2630~wake2633 心跳原文 ×4 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
     <!-- 📦 wake2619~wake2633 心跳原文 ×15 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->

<!-- 📦 wake2571~wake2586 心跳原文 ×16 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2550 关键保留：kept valid 集有 18 例 token>0 但纯 submodule 占位 patch(astropy×14+django×4)⇒ 原 eval 全 not resolved(0/18)=能力失败非 0-token infra，不需重跑，重跑后 Pass@1 报告须披露此 18 例。 -->
<!-- 📦 wake2545~wake2546 心跳原文（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
    <!-- 📦 wake2538~wake2543 心跳原文 ×6 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2531~wake2537 心跳原文 ×7 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2525~wake2530 心跳原文 ×6 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2524 心跳原文（例行巡检，无新令，续 wake2523：修复 qwen arm2 停滞(同 arm0/arm1 模式)——arm2 1263684 已退出留 63 infra 0-token 空 patch +1 pending ⇒ scan_rerun_queue --arms 2 --apply 删 63 → 重启 run_verified_full(zhulong-policy/low/9112) PID 3723287 resume loaded 500 重跑 64 题；glm arm4 3159395 已正常收口(473+27cap=500 0infra)；1213 eval 5/6 done arm5 qiming docker 版 06:15:56 起 ~16min@06:25 ~13s/it → ~1.7h → 报告 ETA ~08:15；ETA T45 06:25 复测(eta_compute.py)：kimi wr3(0.5h)/glm wr71(18.9~19.0h)/flash wr117(31.4~38.8h)/qwen wr276(144.4~166.8h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 343/323/380/406/405+a5=207·kimi 487/444/496/474/475+a5=417·glm 436/432/469/478/473+a5=375·flash 456/462/485/478/491+a5=339）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2523 心跳原文（例行巡检，无新令，续 wake2522：1213 eval 5/6 done arm0-4 全收(resolved 307/318/314/312/302)、arm5 qiming 06:15:56 起 docker 版 swebench eval 进行中(15/496@06:19 ~13s/it → ~1.7h → ~08:05 收)→报告 ETA ~08:15；ETA T44 06:19 复测(eta_compute.py)：kimi wr5(0.8h)/glm wr71(18.9h)/flash wr117(31.1~38.6h)/qwen wr276(143.1~166.0h)、progress 同 wake2522）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2522 心跳原文（例行巡检，无新令，续 wake2521：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~63min 近收、arm5 qiming 将起 ~62min → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 36min 同口径无实质变化)、progress 同 wake2521）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2521 心跳原文（例行巡检，无新令，续 wake2520：1213 eval 4/6 done arm4 cline-patched 05:12:29 起 PID 1978365 进行中 ~59min(将 06:15 收)、arm5 qiming 06:15 起 ~62min 收 → 报告 ETA ~07:30；ETA 不重测(T43 05:40 后 31min 同口径无实质变化)、progress 同 wake2520）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2520 心跳原文（例行巡检，无新令，续 wake2519：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~26min、T43 05:40 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr7(1.2h)/glm wr76(20.3~20.5h)/flash wr120(30.7~38.9h)/qwen wr279(150.5~172.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/321/377/403/405+a5=205·kimi 487/444/496/474/475+a5=414·glm 433/429/469/478/472+a5=372·flash 451/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
<!-- 📦 wake2519 心跳原文（例行巡检，无新令，续 wake2518：1213 eval 4/6 done arm4 cline-patched 05:12:29 起进行中 ~20min、T42 05:32 复测 eta_compute.py 刷新 manifests/eta_t4_20261217.json → kimi wr8(1.3h)/glm wr76(20.2~20.3h)/flash wr120(30.3~38.7h)/qwen wr279(148.8~171.6h)、progress 1213 433/439/455/441/406+a5=496✅·qwen 341/319/377/402/405+a5=205·kimi 487/444/496/474/475+a5=413·glm 432/429/469/478/471+a5=372·flash 450/462/485/478/491+a5=338、同口径无实质变化）→ daily-memories-harness/2026-12-18.md -->
 <!-- 📦 wake2507~wake2518 心跳原文 ×12 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
                                                          <!-- 📦 wake2340~wake2340 心跳原文 ×1 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-16.md -->
                                                          <!-- 📦 wake2341~wake2488 心跳原文 ×52 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-17.md -->
                                                          <!-- 📦 wake2489~wake2506 心跳原文 ×18 条（例行巡检，原文已归档）→ daily-memories-harness/2026-12-18.md -->
        <!-- 📦 wake2430~wake2441 心跳原文（12 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
         <!-- ✅ 2026-12-17 18:12 wake2441：例行巡检(无新令，续 wake2440)。ETA 用户令(12-17)已交付、TB zhulong-none RCA 已收口不动。✅ ops relay 健康(1 实例)。✅ predict 全活(9 run_verified_full + 5 run_qiming arm5 + 6 adaptive watcher + 38 gw_proxy，均 ppid=1)。0 runaway(本线无 >50GB RSS / >800%CPU，高RSS ~60G 全 pretrain py310 别线)。内存 ~293G 可用、load ~28(主 pretrain)。📊 进度(文件数，收口≈500；a2/a3=zhulong-policy、a4=cline-patched、a5=qiming)：1213 501/501/496/500/501+a5=491(arm0/1/3/4 收口、arm2 剩4、arm5 剩9=最接近收口)、qwen 492/497/464/467/471+a5=195(arm5 剩305 串行硬瓶颈)、kimi 501×5+a5=418(arm0-4 收口、arm5 剩82)、glm 501/449/501/501/417+a5=380(arm1/4/5 瓶颈)、flash 483/484/501/501/501+a5=377(arm0/1/5 瓶颈)。无组 6 臂全收口→不触发 eval(1213 最接近：arm2 剩4 + arm5 剩9)。ERROR=0。WAITING=0。 -->
        <!-- 📦 wake2437~wake2439 心跳原文(例行巡检，无新令)→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2414~wake2429 心跳原文（16 条例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->

      <!-- 📦 wake2409~wake2413 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
      <!-- 📦 wake2401~wake2408 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2379~wake2393 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2369~wake2378 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2357~wake2358 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2351~wake2356 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2345~wake2350 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-17.md -->
<!-- 📦 wake2315~wake2339 心跳原文（例行巡检/已归档）→ daily-memories-harness/2026-12-16.md -->
<!-- 📦 wake222~wake2314 心跳原文 ×140 条（例行巡检/已归档）→ daily-memories-harness/2026-12-15 与 2026-12-16.md -->
<!-- 📦 wake2121 归档 → daily-memories-harness/2026-12-15.md -->
<!-- 📦 wake1851~wake2120 心跳原文 ×12 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13 与 2026-12-14 与 2026-12-15 与 2026-12-16.md -->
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
            PHASE:        Phase 10 · 五组并发评测 ✅ 收口 + 🔴 新令 qiming 语言消融(flash zh vs en)18:07 干净起跑中：4/5 组 SWE-bench + TB 全收口出报告(deepseek 1213 61.4/63.6/62.8/62.4/60.4/80.4% · kimi/glm/flash 全完成 · qwen arm5 493/500 串行 · TB 6×89 + enableBash 重跑)；🔴 flash --lang en 60 题 18:07 relaunch 起跑(10/60 收口，无真实 429)；🔴 RSI 硬阻塞 BLOCKED(H200≥130GiB)
            当前动作:    12-21 20:47 巡检（✅ flash en 正常推进，无真实 429）：flash --lang en 60 题 PID 1650178(ppid=1) 活(etime 3h44m)。产物 10/60 = 9 真 patch + 1 空 patch(django-11734 TIMEOUT 能力失败 tok=1.96M)，10 文件全 tok>0 干净(0 infra)。最新 django-14580 真 patch 14111B/248k tok 20:46 收口。英文下 9/10 出真 patch(空 patch 桶救回倾向持续，McNemar 待 60 题收口)。qwen arm5(PID 3954096 活)493/500(慢速尾段，剩 ~7 题 django 尾段)。relay 4104252 健康。0 本线 runaway(高 RSS 全 pretrain 别线，🚫 不碰)。ERROR=0。
           下一步:   ① flash en 60 题串行收口(实测 ~18-32min/题 ⇒ ~15-24h，ETA 12-22 白天)→ 删 429 污染(若有)→ eval → McNemar 救回率 → 报告 report_qiming_lang_ablation_zh.html（预注册判据：救回率≥20%+p<0.05=语言重要 / <10%=语言非主因 / 10-20%=次要扩样本 / 负对照 10 题 ≥8/10 仍 pass）。② 等 qwen arm5 收口(剩 ~7 题)→ eval ~6h → 报告。③ 夜间错峰重跑 arm0 quota 题(psf__requests-6028)。④ 推心跳(只 add 本线，worktree 隔离 push)。⑤ RSI 等 H200 裁定。
   阻塞:        ① RSI-Infra-Bench 硬阻塞=无 H200 级(≥130GiB) GPU（本机/.12/.29 均 H100 80GB），需用户/运维给硬件或换评测集。② qwen arm0 残余 1 quota 题(psf__requests-6028，夜间错峰重跑)。③ qwen arm5 resume3 串行推进(剩 ~7 题 django 尾段)。④ arm2 sphinx-8638 已 3 次 1800s 超时 infra ⇒ BLOCKED 单列(不再重跑)。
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

<!-- 📦 wake 心跳原文 ×1 条（例行巡检/已归档）→ daily-memories-harness/2026-12-13.md -->