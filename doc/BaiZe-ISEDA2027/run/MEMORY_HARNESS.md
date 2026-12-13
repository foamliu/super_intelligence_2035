# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-13 20:41 wake1917：例行巡检(无新令，quota 等待中，状态与 wake1916 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，低 CPU/RSS，每 10min 重试)，log 最新 attempt5 20:32:55 返 429「等28分钟57秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume(attempt6 20:42:55/attempt7 20:52:55 仍 429 属预期，attempt8 ~21:02 应成功)。✅ 6 gw_proxy 全活(ppid=1)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ 0 bun 残留(0 回退 doubao/glm)。✅ 自检无 runaway：高 CPU/RSS 全为 pretrain_launcher.py(非本线，18.8%cpu/76GB rss)，harness 侧 0 异常。inbox 首块=RUN366 posttrain 沙盒探测(非本线)。git 本线 0 自身改动(eval 子仓 dirty 属正常)。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:37 wake1916：例行巡检(无新令，quota 等待中，状态与 wake1915 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，低 CPU/RSS，每 10min 重试)，log 最新 attempt5 20:32:55 返 429「等28分钟57秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume(attempt6 20:42:55/attempt7 20:52:55 仍 429 属预期，attempt8 ~21:02 应成功)。✅ 6 gw_proxy 全活(ppid=1)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ 0 deepseek bun 残留(无回退 doubao/glm)。✅ 保全+绑定复核：preservation_1211_doubao6x500.json verdict=PRESERVED(predictions 0-5 各 501 文件)✓；config_hash_1213_deepseek6x500.json model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ 自检无 runaway：高 CPU/RSS 全为 pretrain_launcher.py(非本线)，harness 侧 0 异常。inbox 首块=RUN366 posttrain 沙盒探测(非本线)。git 本线 0 自身改动(eval 子仓 dirty 属正常)。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:31 wake1915：例行巡检(无新令，quota 等待中，状态与 wake1914 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，低 CPU/RSS)，log 最新 attempt4 20:22:55 返 429「等38分钟57秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume(attempt5 20:32:55 仍 429 属预期，attempt6/7 ~21:02 应成功)。✅ 6 gw_proxy 全活(ppid=1)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ 0 deepseek bun 残留(无回退 doubao/glm)。✅ 复核剩余 preds(总 .json 口径) arm0-5=48/40/44/41/42/9 与 wake1914 一致；quarantine manifest total_moved=209 ✓。✅ 自检无 runaway：高 CPU/RSS(~22GB×142%) 全为 pretrain_launcher.py(非本线)，harness 侧 0 异常。inbox 首块=RUN366 posttrain 沙盒探测(非本线)。git 本线 0 自身改动(eval 子仓 dirty 属正常)。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:25 wake1914：例行巡检(无新令，quota 等待中，状态与 wake1913 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，etime 1944s，低 CPU/RSS)，log 最新 attempt4 20:22:55 返 429「等38分钟57秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume。✅ 6 gw_proxy 全活(ppid=1，etime~13820s)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ 0 bun 残留(无回退 doubao/glm)。✅ 复核剩余 preds(目录名实际为 predictions_ablate_<arm>_1213_deepseek6x500 无 arm 前缀，计数已纠正) arm0-5=48/40/44/41/42/9 与 wake1913 一致；quarantine manifest total_moved=209 ✓。429 累计 arm0-5=3537/3252/3877/3489/4074/533(历史+quota 窗口，非活跃限流)。自检无 runaway。inbox 首块=RUN366 posttrain 沙盒探测(非本线)。git 本线 0 自身改动(eval 子仓 dirty 属正常)。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:19 wake1913：例行巡检(无新令，quota 等待中，状态与 wake1912 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，低 CPU/RSS，27min etime，每 10min 重试)，log 最新 attempt3 20:12:55 返 429「等48分钟58秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume。✅ 6 gw_proxy 全活(ppid=1)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ 0 bun 残留(无回退 doubao/glm)。✅ 精确复核剩余 preds(在 repo harness/swebench_verified_full 下) arm0-5=48/40/44/41/42/9 与 wake1912 一致；quota quarantine per-arm=29/48/46/48/34/4=209(manifest total_moved=209 ✓，arm5 隔离 4 个 qiming stub astropy-14182/14309/14365/14369)。✅ 自检无 runaway：高 CPU/RSS 全为 pretrain_launcher.py(非本线)，harness 侧 0 异常。inbox 无新令(RUN366=posttrain 沙盒探测/RUN365=.29 trace 只读，均非本线)。git：本线 0 自身改动(swebench_verified_full 下 eval 子仓 dirty 属正常)，别线未提交文件不碰。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:15 wake1912：例行巡检(无新令，quota 等待中，状态与 wake1911 一致)。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PID 1572335 ppid=1，etime 1346s，每 10min 重试)，log 最新 attempt3 20:12:55 返 429「等48分钟58秒」→ quota 约 21:01 恢复即自动 launch 重启 6 臂 resume。✅ 6 gw_proxy 全活(ppid=1，etime~13225s)。✅ 6 predict driver 全退(quota 硬枯竭 19:36，非本线故障)。✅ deepseek bun 进程 0 残留(无回退 doubao/glm)。✅ 精确盘点(在 repo harness/swebench_verified_full 下)：剩余 preds arm0-5=48/40/44/41/42/9，隔离 quarantine per-arm=29/48/46/48/34/4=209(manifest 55644B，20:08 已修复 2 假阳性 astropy-12907)。inbox 无新令(RUN366=posttrain/RUN365=.29，均非本线)。git 工作树有 pretrain 等别线未提交文件，本线 0 改动。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:11 wake1911：例行巡检(无新令，quota 等待中，状态与 wake1910 一致)。✅ 复核：helper /tmp/restart_deepseek_6x500_after_quota.sh 存活(PPID 1572335 ppid=1 low CPU/RSS，18:38 etime)，log 最新 attempt2 20:02:55 返 429「等58分钟58秒」→ 预计 attempt3 20:12:55 仍 429，quota 约 21:01 恢复即自动 launch 重启 6 臂 resume。✅ 6 gw_proxy 全活(ppid=1)。✅ 6 predict driver 全退(quota 硬枯竭，19:36 静默退出，无 traceback/OOM/资源失控，非本线故障)。✅ 自检无 runaway：CPU>800%/RSS>50GB 全为 pretrain(pretrain_launcher.py ~18%cpu/76GB rss 非本线)，harness 侧 0 异常；deepseek bun 进程 0 残留(无回退 doubao/glm)。✅ quota 隔离核验：quarantine_manifest.json(55644B, 20:08 已修复 2 假阳性 astropy-12907 后 total_moved=209)。剩余 preds arm0-5=47/39/44/40/42/arm5(qiming 命名不同，helper 重启后 resume 重跑)。inbox 无新令(RUN366=posttrain 沙盒探测/RUN365=.29 trace 只读，均非本线)。git 0/0。ERROR=0。下一步：quota ~21:01 恢复 → helper 自动 launch → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- ✅ 2026-12-13 20:08 wake1910：例行巡检(无新令，quota 等待中)。✅ 复核 wake1909 quota 隔离正确性并修复 2 假阳性：① 隔离判据「usage 缺省 OR output_tokens==0」对 209 个真 quota 空答正确——这些文件 patch=0B 且 _rerun_done+wall>10s(357s 级)，若留在原地会被 is_predicted() 判「能力空答」跳过不重跑，移出后 f.exists()=False→resume 必然重跑 ✓；② 2 个假阳性：arm2/arm4 的 canary 题 astropy-12907(真实 patch 1503B/1418B，usage 缺省但 patch 非空)被误隔离，已 mv 回 predictions 目录 + manifest total_moved 211→209 + restored_false_positives 注记；③ 复核剩余 preds 干净：arm0-4 剩余空 patch 全部 out_tok>0(真能力空答，正确保留)，0 个 quota 嫌疑残留；arm5 隔离的 4 个是 qiming quota stub(202B gitlink + out_tok=0)正确隔离。✅ helper /tmp/restart_deepseek_6x500_after_quota.sh 仍在跑(每 10min 重试)：attempt1 19:52 429「等1h8m58s」、attempt2 20:02 429「等58m58s」→ quota 约 21:01 恢复，届时自动 launch 重启 6 臂。剩余 preds arm0-5=47/39/44/40/42/8(per-question)，隔离 per-question arm0-5=29/48/45/48/33/4。无新令。ERROR=0。下一步：helper 约 21:01 自动重启 predict(resume 重跑 207 隔离空答 + 未跑题，跳过 47/39/44/40/42/8 真结果) → 监控 resume loaded N / 429 / 不回退模型。WAITING:1(quota ~21:01 恢复)。 -->
<!-- 🔴 2026-12-13 19:53 wake1909：⚠️⚠️ 6 predict driver 全部死亡(约 19:36 静默退出，无 traceback/无 OOM/无 relay 命令/无资源失控，gw_proxy×6 仍活)——arm0-4 log 止于 19:36:03「infra」、arm5 止于 19:32:58；孤儿 bun 已自然退出。deepseek key quota 硬枯竭(infra 铁律2)：helper 实测 probe 19:52:55 返 HTTP 429「额度已用完，请等待1小时8分钟58秒」→ **quota 约 21:02 恢复**。✅ 已处理 quota 污染：按「usage 缺省 OR output_tokens==0」判据(逐文件核验，真能力空答 out_tok>0 全保留、quota 空答 out_tok=0 全隔离)，把 **211 个 quota 空 patch** 移入 `swebench_verified_full/quota_quarantine_1213_deepseek6x500/`(manifest 已落)；剩余 preds arm0-5=47/39/43/40/41/8(真实 patch + 真 no-patch)。✅ 已起 restart helper `/tmp/restart_deepseek_6x500_after_quota.sh`(setsid，每 10min 重试 probe，quota 恢复即自动 `launch_deepseek_6x500.sh` 重启 6 臂 resume)。下一步：helper 自动重启 predict → 监控 resume(loaded N)与 429 → 6 臂收口 → eval_deepseek_6x500.sh → gen_report。⚠️ 待办：重启后确认 resume 只重跑被隔离的 211 题、不回退模型、429 观察。ERROR=0。WAITING:1(helper 等待 quota 自动重启)。
<!-- ✅ 2026-12-13 19:24 wake1908：例行巡检(无新令)。⚠️⚠️ deepseek key token 额度硬枯竭(infra，非能力，铁律2)：arm5 qiming log 19:22「本次Token额度已用完，请等待1小时39分钟后重试」→ quota 约 21:01 恢复；arm0-4 自 19:01 起 model 快速返回空响应→no-patch(patch=0B wall~357s，非 1800s 贴边)，佐证 gw_proxy_usage_arm0.jsonl 末条 18:52 后无成功调用(全 429 拒绝)。量化空 patch 拆分为 wall<900s(=quota 嫌疑) vs wall>=900s(=真能力空答)：arm0 22/10、arm1 36/8、arm2 35/5、arm3 37/6、arm4 23/17。⚠️ 关键风险(下一唤醒待办)：run_verified_full.py is_predicted() 对 wall>10s 空 patch 判 done(能力空答)不重跑 ⇒ quota 窗口空 patch 会混入 Pass@1 当能力失败。计划(quota 恢复后执行)：删 arm0-4 wall<900s 且空 patch 的 pred 文件→predict resume 重跑→eval。429 累计 arm0=3275/arm1=2924/arm2=3603/arm3=3157/arm4=3697/arm5=477。6 predict driver ppid=1 低 CPU/RSS 无失控。inbox 无新令。ERROR=0。下一步：quota ~21:01 恢复后重跑 quota 窗口空 patch，其余等 6 臂收口。WAITING:1(predict running)。 -->
<!-- ✅ 2026-12-13 19:16 wake1907：例行巡检(无新令)。6×500 deepseek predict 健康推进 ~2h41m(16:35 起)：done arm0=58/arm1=57/arm2=62/arm3=58/arm4=56/arm5=10(qiming 单 shard 串行，现跑 [10/499] astropy-14365)。6 predict driver(5 run_verified_full + 1 run_qiming_predict) ppid=1 低 CPU/RSS(~28-32MB) cpu0.0% 无失控，无 RUNAWAY(CPU>800%/RSS>50GB 均 0)。37 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；另见 2 个 -m agi 为瞬态无关进程已退)。config_hash 核验：reports/config_hash_1213_deepseek6x500.json model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓(未绑定风险排除)。⚠️ 429 继续涨：arm0=3205/arm1=2812/arm2=3491/arm3=3046/arm4=3586/arm5=463(wake1906 为 3143/2712/3393/2946/3488/450，deepseek key 限流持续收紧)，且 arm5 qiming 现硬额度枯竭：log 19:12 命中「本次Token额度已用完，请等待1小时49分钟后重试」→ error status(空 patch rc=1)。arm0-4 近期 log 多 no-patch(patch=0B wall~357s，非 1800s 贴边)，说明模型快速返回空结果，疑似 quota/限流下空响应(报告需单列 timeout 与 quota)。按 §2.2 不放大并发(8 workers)如实观察，不隐瞒。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 只读，均非本线)。git merge 掉 1 个 zhulong 提交(非本线)后 0/0。ERROR=0。下一步：等 6 臂 predict 收口 → eval_deepseek_6x500.sh → gen_report(已含模型身份核验节) → trace 归档。WAITING:1(predict running)。 -->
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
PHASE:        Phase 9 · 换模型复跑 SWE-bench Verified 6×500（run_tag=1213_deepseek6x500 · deepseek-v4-pro-cloud · 2026-12-13 用户令）
          已完成:       1211_doubao6x500 保全核验 PRESERVED(修 verify 脚本 qiming 计数 bug) · providers.json 加 deepseek provider(同 key 同网关) · canary 6 臂各 1 题全过(身份核验全 deepseek-v4-pro-cloud) · policy audit arm2 deny=1/arm3 deny=4/arm4=0 · preflight ALL PASS · config hash manifest(model=deepseek-v4-pro-cloud) · 全量 6×500 起跑(16:35 arm0-4 workers=8 + arm5 qiming) · gen_report 新增「模型身份核验」节(arm0-4 globalState / arm5 meta.json，抽≥3 trace，防回退)
                   当前动作:   wake1917 20:41: 6 predict driver 已全退(19:36 quota 硬枯竭静默退出)。helper 自动重启中(每 10min 重试 probe，attempt5 20:32:55 返 429「等28m58s」→ quota ~21:01 恢复即自动 launch resume 重跑 209 隔离空答 + 未跑题)。剩余 preds arm0-5=48/40/44/41/42/9(quota 隔离 per-question arm0-5=29/48/46/48/34/4=209)。
               下一步:      quota ~21:01 恢复 → helper 自动 launch 重启 6 臂 resume(跳过已完成题) → 监控 resume loaded N / 429 / 不回退模型 → 6 臂收口 → eval_deepseek_6x500.sh → gen_report(含模型身份核验节) → trace 归档。
              阻塞:         deepseek key token 额度硬枯竭(infra，quota ~21:01 恢复)，helper 等待自动重启(WAITING:1)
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
