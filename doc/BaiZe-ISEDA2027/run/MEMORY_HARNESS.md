# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-13 22:44 wake1935：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict)，34 bun cline 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm)。pred json arm0-5=75/69/66/67/67/15(real>800B=51/45/48/48/33/2，wake1934 70/65/60/63/63/14，~10min 净 +5/+4/+6/+4/+4/+1)。arm1 log 22:37 仍出 patch-produced(7742B wall=1800.3s)真实产出。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=2108/2176/1611/2143/2291/343(wake1934 1940/2033/1465/1986/2120/315，~10min 新增 ~168/143/146/157/171/28)，gw_proxy retry 自愈，preds 缓慢推进。✅ arm1 [adaptive] 429→concurrency 8→4 生效(单进程内自动降并发)。⚠️ arm5 qiming 单 shard(num-shards=1)慢：15 pred 中 13 个 429 伪 patch(real 仅 2，eval 需剥离 429 stub)，现 [8/492] astropy-14995。quarantine 静态(total_moved=209，per-arm 29/48/45/48/33/6，无新增)。无 runaway(0 进程 >200%cpu/0 RSS>30GB；高 CPU/RSS 全 pretrain 非本线)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:34 wake1934：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS，5 run_verified_full + 1 run_qiming_predict)，31 bun cline 全 -m deepseek-v4-pro-cloud(0 回退；ps 里 -m doubao/-m requests.help 为题面文本 python -m requests.help 误报，非模型回退)。pred json arm0-5=70/65/60/63/63/14(real>800B=48/42/45/44/33/3，wake1933 69/61/58/62/61/13)。arm0-4 均产新鲜 patch(arm2 22:31、arm1 22:30、arm4 22:29、arm3 22:26、arm0 22:23)。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=1940/2033/1465/1986/2120/315(wake1933 1815/1919/1372/1850/1997/299，~7min 新增 ~125/114/93/136/123/16)，gw_proxy retry 自愈，preds 缓慢推进。⚠️ arm5 qiming 单 shard(num-shards=1)慢：14 pred 中 11 个 429 伪 patch(real 仅 3，eval 需剥离 429 stub)。quarantine 静态 7(无新增)。无 runaway(0 进程 >200%cpu / 0 RSS>30GB；高 CPU/RSS 全 pretrain 非本线)。inbox 无新令(RUN366=posttrain 非本线)。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:26 wake1933：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict)，38 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm，2 -m agi 瞬态无关)。pred json arm0-5=69/61/58/62/61/13(real>800B=47/38/44/43/32/2，wake1932 69/62/58/60/60/14)。arm0/3/4 产新鲜 patch(arm3 22:26:58、arm4 22:25:04、arm0 22:23:04；arm1/2 22:09、arm5 22:12)。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=1815/1919/1372/1850/1997/299(wake1932 1703/1806/1282/1740/1874/284，~5min 新增 ~112/113/90/110/123/15)，gw_proxy retry 自愈，preds 缓慢推进。⚠️ arm5 qiming 单 shard(num-shards=1)慢：13 pred 中 11 个 429 伪 patch(real 仅 2，eval 需剥离 429 stub)。quarantine 静态 7(无新增)。无 runaway(0 进程 >200%cpu / 0 RSS>30GB)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:22 wake1932：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict)，38 bun 全 -m deepseek-v4-pro-cloud(2 -m agi 瞬态无关，0 回退 doubao/glm)。pred json arm0-5=69/62/58/60/60/14(real>800B=48/39/44/41/32/3，wake1931 68/61/58/59/59/13)。arm0-4 均产新鲜 patch(arm4 22:20、arm0 22:17、arm3/arm5 22:12)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1703/1806/1282/1740/1874/284(wake1931 1632/1722/1226/1655/1773/269，~4min 新增 ~71/84/56/85/101/15)，gw_proxy retry 自愈。⚠️ arm5 qiming 单 shard(num-shards=1)慢：14 pred 中 11 个 429 伪 patch(stub rc=1，eval 需剥离)。quarantine 静态 7(无新增)。无 runaway(高 CPU/RSS 全 pretrain 非本线，harness 侧 0 异常)。inbox RUN366=posttrain 非本线(无新令)。git 本线 0 自身改动。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:18 wake1931：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict)，38 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；2 -m agi 瞬态无关)。real preds arm0-5=68/61/58/59/59/13(wake1930 66/61/57/57/58/13，~7min 净 +2/0/+1/+2/+1/0)。arm0-4 均产新鲜 patch(arm0 22:17:07、arm3/arm5 22:12:57，其余 22:09:5x)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1632/1722/1226/1655/1773/269(wake1930 1443/1540/1102/1476/1567/239，~7min 新增 ~189/182/124/179/206/30)，gw_proxy retry 自愈，preds 仍在推进。⚠️ arm5 qiming 单 shard 慢(num-shards=1)：13 pred 中 10 个 429 伪 patch(482-485B stub rc=1，eval 需剥离)。quarantine 静态(无新增)。无 runaway(0 进程 >200%cpu / 0 RSS>30GB)。inbox RUN366=posttrain 非本线。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:11 wake1930：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict)，34 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm)。pred json arm0-5=66/61/57/57/58/13(wake1929 63/57/57/56/53/11，~6min 净 +3/+4/0/+1/+5/+2)。arm0-4 均在产新鲜 patch(最新 mtime 22:03~22:08)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1443/1540/1102/1476/1567/239(wake1929 1257/1327/947/1273/1348/204，~6min 新增 ~186/213/155/203/219/35)，gw_proxy retry 自愈，preds 仍在推进。⚠️ arm5 qiming 单 shard 慢(launch_deepseek 设计 num-shards=1)：13 pred 中 10 个 429 伪 patch(482-485B stub rc=1，eval 需剥离)，现卡 astropy-14369。quarantine 静态 arm0-5=29/48/46/48/34/4(无新增)。无 runaway(0 进程 >200%cpu)。inbox RUN366=posttrain 非本线。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 22:05 wake1929：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~28-32MB，5 run_verified_full + 1 run_qiming_predict)，36 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm)。real preds arm0-5=63/57/57/56/53/11(wake1928 60/51/53/50/53/11，~9min 净 +3/+6/+4/+6/0/0)。arm0-4 均在产新鲜 patch(最新 mtime 22:03:16~22:04:57)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1257/1327/947/1273/1348/204(wake1928 1153/1229/885/1162/1235/191，~9min 新增 ~104/98/62/111/113/13)，gw_proxy retry 自愈，preds 仍在推进。⚠️ arm5 qiming 单 shard 慢：现 [4/492] astropy-14369(21:51 越过 astropy-14365 TIMEOUT 1920s)，11 pred 中 9 个 429 伪 patch(203B stub rc=1，eval 需剥离)。quarantine 静态 209(无新增)。无 runaway(0 进程 >200%cpu)。inbox 无新令(RUN368 方案A=旧 doubao 轮已落地)。git 本线 0 自身改动。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 21:56 wake1928：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~28-32MB，5 run_verified_full + 1 run_qiming_predict)，37 bun 全 -m deepseek-v4-pro-cloud(2 -m agi 瞬态无关，0 回退 doubao/glm)。real preds arm0-5=60/51/53/50/53/11(wake1927 59/50/53/50/52/11，~4min 净 +1/+1/0/0/+1/0，RPM 429 拖慢)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1153/1229/885/1162/1235/191(wake1927 1023/1091/802/1034/1099/165)，gw_proxy retry 自愈。⚠️ arm5 qiming 已越过 astropy-14365(21:51 TIMEOUT 1920s rc=-1)，现 [4/492] astropy-14369；11 pred 中 9 个 429 伪 patch(482-485B stub rc=1，eval 需剥离)。arm1 log 21:52 仍出 patch-produced(607B wall=900s)真实产出。quarantine 静态 210(per-arm 29/48/46/48/34/4，无新增)。无 runaway(0 进程 >200%cpu)。inbox RUN366=posttrain 非本线。git behind/ahead=0/0 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 21:52 wake1927：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~28-32MB，5 run_verified_full + 1 run_qiming_predict)，36 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm)。real preds arm0-5=59/50/53/50/52/11(wake1926 56/50/53/50/51/10，~8min 净 +3/0/0/0/+1/+1，RPM 429 拖慢)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=1023/1091/802/1034/1099/165(wake1926 897/950/731/918/965/145，~8min 新增 ~126/141/71/116/134/20)，gw_proxy retry 自愈。⚠️ arm5 qiming 仍卡 astropy-14365；11 pred 中 9 个 429 伪 patch(482-485B stub rc=1，eval 需剥离)。quarantine 无新增。无 runaway(0 进程 >200%cpu)。inbox RUN366=posttrain 非本线。git 本线 0 自身改动。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 21:44 wake1926：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~28-32MB，5 run_verified_full + 1 run_qiming_predict)，36 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；2 -m agi 瞬态无关)。preds 缓慢推进：arm0-5=56/50/53/50/51/10(wake1925 为 56/48/52/48/50/10，10min 净 +0/+2/+1/+2/+1/0)。arm1 log 21:38 仍出 patch-produced(1292B/1616B wall=915/1627s)真实产出。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=897/950/731/918/965/145(wake1925 693/750/609/714/758/121，~10min 新增 ~204/200/122/204/207/24)，gw_proxy retry 自愈。⚠️ arm5 qiming 仍卡 [3/492] astropy-14365；10 个 pred 中 8 个是 429 伪 patch(482-485B stub rc=1，eval 需剥离)，qiming 在 RPM 限流下持续空转。quarantine 静态 209(per-arm 29/48/46/48/34/4，20:08 后无新增)。无 runaway(0 进程 >200%cpu)。inbox RUN366=posttrain 非本线。git 本线 0 自身改动。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 21:29 wake1924：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~28-32MB，5 run_verified_full + 1 run_qiming_predict)，38 bun 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；另 2 个 -m agi 瞬态无关已退)。preds 基本停滞：arm0-5=51/42/47/42/44/10(21:22 为 50/43/47/43/43/11，7min 净 +1/-1/0/-1/+1/-1，RPM 429 拖慢)。⚠️ RPM 429 持续：fresh gw_proxy 429 arm0-5=543/590/497/558/600/104(21:22 为 375/413/369/381/417/74，~7min 新增 ~168/177/128/177/183/30 条)，gw_proxy retry 自愈；qiming probe 现「当前请求额度已用完等0秒」=RPM 非 token 额度(可快速重试)。⚠️ arm5 qiming 仍卡 [3/492] astropy-14365(21:19 429 空答 rc=1，eval 需剥离 429 伪 patch)。quarantine 静态 209(20:08 后无新增移动，manifest total_moved=209 ✓)。arm0 log 21:25 仍出 patch-produced(1697B wall=1366s)说明真实产出在推进。按 §2.2 不放大并发如实记录。无 runaway(高 CPU/RSS 全 pretrain 非本线，harness 侧 0 异常)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长/不回退模型 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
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
PHASE:        Phase 9 · 换模型复跑 SWE-bench Verified 6×500（run_tag=1213_deepseek6x500 · deepseek-v4-pro-cloud · 2026-12-13 用户令）
           已完成:       1211_doubao6x500 保全核验 PRESERVED(修 verify 脚本 qiming 计数 bug) · providers.json 加 deepseek provider(同 key 同网关) · canary 6 臂各 1 题全过(身份核验全 deepseek-v4-pro-cloud) · policy audit arm2 deny=1/arm3 deny=4/arm4=0 · preflight ALL PASS · config hash manifest(model=deepseek-v4-pro-cloud) · 全量 6×500 起跑(16:35 arm0-4 workers=8 + arm5 qiming) · gen_report 新增「模型身份核验」节(arm0-4 globalState / arm5 meta.json，抽≥3 trace，防回退) · quota 枯竭(19:36)后 209 空答隔离 · helper 自动重启 6 臂 resume(21:03:35 LAUNCH OK)
                    当前动作:   wake1935 22:44: 6 臂 predict 健康运行(6 driver ppid=1 + 34 bun cline 全 deepseek-v4-pro-cloud 0 回退)。RPM 429 持续(429 arm0-5=2108/2176/1611/2143/2291/343)，gw_proxy retry 自愈中。pred json arm0-5=75/69/66/67/67/15(real>800B=51/45/48/48/33/2)。✅ arm1 adaptive 429→8→4 生效。⚠️ arm5 qiming 单 shard 慢(15 pred 中 13 个 429 伪 patch)。
               下一步:      监控 RPM 429 收敛 / preds 增长 / 不回退模型(deepseek-v4-pro-cloud) → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch) → gen_report(含模型身份核验节) → trace 归档。
               阻塞:         deepseek key RPM 请求限流(infra，铁律2；gw_proxy retry 自愈 + adaptive 降并发中，非硬阻塞；如实记录不放大并发)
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
