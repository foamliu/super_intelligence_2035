# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- ✅ 2026-12-14 01:45 wake1961：例行巡检(无新令，续 wake1960)。✅ helper 存活(PID 1601642 ppid=1，attempt 6/24，01:35:33 返 429「等27m26s」⇒ 额度重置 ≈02:03，attempt7≈01:45:33 触发)。✅ predict 0 driver(0 run_verified_full / 0 run_qiming / 0 bun cline，符合 quota 下预期)。✅ pred 定格复核：arm0-5=98/88/89/92/91/3(目录计数 predictions_ablate_{0..4}+arm5 = 99/89/89/93/91/4 含各自 summary json，与 MEMORY 一致)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位(manifest.json + manifest_ep2.json)。✅ preservation_1211_doubao6x500.json verdict=PRESERVED；config_hash model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ 旧实验 1211_doubao6x500 6 目录只读完好。✅ inbox 无新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ git 本线 0 自身改动(脏文件全 submodule workdir+别线)。✅ 无 runaway(0 harness 进程超 CPU/RSS 限)。结论：infra(铁律2) 额度耗尽，🚫 不伪造/不降级。下一步：helper ≈02:03 自动 launch resume → 6 臂收口 → eval_deepseek_6x500.sh → gen_report(含模型身份核验节) → trace 归档。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:37 wake1960：例行巡检(无新令，续 wake1959)。✅ helper 存活(PID 1601642 ppid=1，attempt 6/24)。✅ attempt6 01:35:33 返 429「等27m26s」⇒ 额度重置 ≈02:03 不变(attempt9≈02:05 应 LAUNCH OK)。✅ predict 0 driver(0 run_verified_full / 0 run_qiming / 0 bun cline，符合 quota 下预期)。✅ pred 定格复核：arm0-5=98/88/89/92/91/3(arm5 目录 = predictions_ablate_arm5_1213_deepseek6x500 含 3 qiming json + predictions_qiming.json，与 MEMORY 一致)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位。✅ 旧实验 1211_doubao6x500 只读完好。✅ inbox 无新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ git 本线 0 自身改动(脏文件全 submodule workdir+别线)。结论：infra(铁律2) 额度耗尽，🚫 不伪造/不降级。下一步：helper ≈02:03 自动 launch resume → 6 臂收口 → eval → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:32 wake1959：例行巡检(无新令，续 wake1958，5min 无变化)。✅ helper 存活(PID 1601642 ppid=1，attempt 5/24，每10min重试)。✅ attempt5 01:25:32 返 429「等37m26s」⇒ 额度重置 ≈02:03 不变(attempt9≈02:05 应 LAUNCH OK)。✅ predict 0 driver(0 run_verified_full / 0 run_qiming，符合 quota 下预期)。✅ git pull 已拉 vision auto-commit 04b9bc8a13，本线 0 自身改动(脏文件全 submodule workdir+别线)。✅ inbox 无新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。结论：infra(铁律2) 额度耗尽，🚫 不伪造/不降级。下一步：helper ≈02:03 自动 launch resume → 6 臂收口 → eval → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:27 wake1958：例行巡检(无新令，续 wake1957)。✅ helper 存活(PID 1601642 ppid=1，attempt 5/24)。✅ attempt5 01:25:32 返 429「等37m26s」⇒ 额度重置 ≈02:03 不变(attempt9≈02:05 应 LAUNCH OK)。✅ predict 0 driver(0 run_verified_full / 0 run_qiming，符合 quota 下预期)。✅ pred 定格复核：arm0-5=98/88/89/92/91/3(real>800B=55/50/59/56/25/-)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位。✅ 旧实验 1211_doubao6x500 只读完好。✅ inbox 无新令(RUN366=posttrain 非本线)。✅ git 本线 0 自身改动(脏文件全 submodule workdir+别线)。结论：infra(铁律2) 额度耗尽，🚫 不伪造/不降级。下一步：helper ≈02:03 自动 launch resume → 6 臂收口 → eval → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:21 wake1957：例行巡检(无新令，续 wake1956)。✅ helper 存活(PID 1601642 ppid=1)。✅ attempt4 01:15 返 429「等47m26s」⇒ 额度重置 ≈02:03 不变，attempt5 应 01:25 触发。✅ 复核 pred 定格(ep2 隔离后)：arm0-5=99/89/89/93/91/4(arm5 较 wake1956 4，原 3 为旧读法)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位(quarantine_manifest.json + quarantine_manifest_ep2.json)。✅ 旧实验 1211_doubao6x500 只读完好。✅ inbox 无新令(RUN366=posttrain/RUN365=.29 均非本线)。✅ git 本线 0 自身改动(脏文件全 submodule workdir+别线)。结论：infra(铁律2) 额度耗尽，🚫 不伪造/不降级。下一步：helper ≈02:03 自动 launch resume → 6 臂收口 → eval → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:17 wake1956：例行巡检(无新令，续 wake1955，7min 内无变化)。✅ helper 存活(PID 1601642 ppid=1)。✅ attempt4 01:15:32 返 429「等47m26s」⇒ 额度重置 ≈02:03 不变(attempt9≈02:05 应 LAUNCH OK)。✅ predict 0 driver / 0 bun cline(符合预期=quota 下无 driver)。✅ inbox 无新令。✅ git 本线 0 自身改动(脏文件全 submodule workdir+别线)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。下一步：helper ≈02:03 自动 launch resume → 监控 6 臂收口 → eval → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:10 wake1955：例行巡检(无新令，续 wake1954)。✅ restart helper 存活(PID 1601642 ppid=1，每10min probe)。✅ attempt3 01:05:32 返 429「等57m26s」⇒ 额度重置 ≈02:03 不变(attempt9≈02:05 应 LAUNCH OK)。✅ predict 全线停摆确认(0 run_verified_full / 0 run_qiming / 0 bun cline driver，符合预期=quota 下无 driver)。✅ 剩余 preds 定格(ep2 隔离后)：arm0-4=99/89/89/93/91、arm5=3(12907/13033/7606；与 wake1954 一致)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位(manifest.json + manifest_ep2.json)。✅ 旧实验 1211_doubao6x500 只读完好。✅ inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。✅ git 本线 0 自身改动(脏文件全 submodule workdir + 别线)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。下一步：helper ≈02:03 自动 launch resume → 监控 6 臂收口 → eval_deepseek_6x500.sh → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 01:05 wake1954：例行巡检(无新令，续 wake1953)。✅ restart helper 存活(PID 1601642 ppid=1，每10min probe)。✅ predict 0 driver 确认(0 run_verified_full / 0 run_qiming，ps 干净)。attempt2 00:55 返 429「等1h7m26s」⇒ 额度重置 ≈02:03 不变，attempt3 应 01:05 触发。✅ inbox 无新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。✅ 旧实验 1211_doubao6x500 目录只读完好。✅ git 本线 0 自身改动(脏文件全 submodule workdir + 别线)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。下一步：helper ≈02:03 自动 launch resume → 监控 6 臂收口 → eval_deepseek_6x500.sh → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 00:58 wake1953：例行巡检(无新令，续 wake1952)。✅ restart helper 存活(PID 1601642 ppid=1，每10min probe)。attempt2 00:55 返 429「等1h7m26s」⇒ 额度重置 ≈02:02 不变。✅ predict 全线停摆确认(0 run_verified_full / 0 run_qiming / 0 bun cline driver，符合预期=quota 下无 driver)。✅ 剩余 preds 定格(ep2 隔离后)：arm0-5=98/88/89/92/91/3(与 wake1952 一致)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位(manifest.json + manifest_ep2.json)。✅ config hash 复核 model=deepseek-v4-pro-cloud run_tag=1213_deepseek6x500 ✓。✅ inbox 无新令(RUN366=posttrain/.17、RUN365=.29 trace 均非本线)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。helper attempt 序列充足(24次×10min≈04:45 才 give up，attempt9≈02:05 应 LAUNCH OK)。下一步：helper ≈02:02 自动 launch resume → 监控 6 臂收口 → eval_deepseek_6x500.sh → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:02 重置)。ERROR=0。 -->
<!-- ✅ 2026-12-14 00:53 wake1952：例行巡检(无新令，续 wake1951)。✅ restart helper 存活(PID 1601642 ppid=1，07:46)，attempt1 00:45 返 429「等1h17m27s」⇒ 额度重置 ≈02:03 不变，每 10min 自动重试，≈02:03 应 LAUNCH OK。✅ predict 全线停摆确认(0 run_verified_full / 0 run_qiming / 0 bun cline，符合预期=quota 下无 driver)。✅ 剩余 preds 定格(ep2 隔离后)：arm0-4=99/89/89/93/91、arm5=4(与 wake1951 一致，无变化)。✅ quota_quarantine_1213_deepseek6x500/ 两 manifest 在位(manifest.json + manifest_ep2.json)。✅ inbox 无新令(RUN366=posttrain/RUN365=.29 均非本线)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。下一步：helper ≈02:03 自动 launch resume → 监控 6 臂收口 → eval_deepseek_6x500.sh → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- 🔴 2026-12-14 00:47 wake1951：quota 二次枯竭处理(ep2)。① predict 全线停摆(0 driver/0 bun)确认；probe 00:38 返 429「等1h24m」、helper attempt1 00:45 返 429「等1h17m27s」⇒ 额度重置 ≈02:03。② ✅ 隔离 ep2 quota 污染(00:07-00:17 段 + arm5 429 stub)：arm0-4 空patch+usage缺省/out_tok=0 各 27/9/16/20/15，arm5 纯 gitlink(160000) stub 19，合计 **106** 移入 quota_quarantine_1213_deepseek6x500/(manifest_ep2.json)。③ ✅ 复核剩余 preds 干净：arm0-4 real/ability_empty=67/31、56/32、67/22、65/27、50/41(0 quota 残留)；arm5 real=2(12907/13033)+empty=1(7606 out_tok>0 真能力空答保留)。④ ✅ 起 restart helper(PID 1601642 ppid=1，每10min重试，attempt~9 ≈02:05 应 LAUNCH OK)。⑤ inbox 无新令(RUN366=posttrain/RUN365=.29 均非本线)。下一步：helper ≈02:03 自动 launch resume(重跑 106 隔离+未跑题)→ 监控 6 臂收口 → eval_deepseek_6x500.sh → gen_report。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- 🔴 2026-12-14 00:31 wake1950：例行巡检(无新令，续 wake1949)。✅ 确认 predict 仍全线停摆(0 driver / 0 bun cline，ps 确认)。✅ 现探 deepseek 网关 HTTP 429「本次Token额度已用完，请等待1小时31分钟7秒后重试」⇒ 额度重置 ≈02:03(非 wake1949 估的 ≈02:00，实测延迟)。✅ pred json arm0-5=125/97/105/112/106/23(较 wake1949 125/97/105/112/106/22，arm5 停前 +1；real>800B 同前 66/56/66/64/47/2)。✅ 旧实验目录只读完好(1211_doubao6x500 6 目录在位)。✅ inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。✅ 本线 git 0 自身改动(脏文件全 submodule workdir + 别线文件)。结论：属 infra(铁律2) 额度耗尽，🚫 不伪造分数/不降级本地模型。下一步：等额度重置(≈02:03)后重跑 bash launch_deepseek_6x500.sh 自动 resume(arm0-4 checkpoint + arm5 shard)。BLOCKED=deepseek token 额度耗尽(≈02:03 重置)。ERROR=0。 -->
<!-- 🔴 2026-12-14 00:26 wake1949：⚠️ predict 全线停摆——deepseek token 额度耗尽(infra，铁律2)。① 6 predict driver 全死(0 进程：5 run_verified_full + 1 run_qiming_predict 全无，ps/pgrep 确认)。② 根因 = deepseek-v4-pro-cloud key token 额度耗尽：arm5 log 显式 429「本次Token额度已用完，请等待2h2m59s/1h53m后重试」；arm0-4 log 00:17:41 突发 infra(patch=0B wall=33~463s) 后停更。③ 重启尝试：bash launch_deepseek_6x500.sh → Step0 probe HTTP 429 中止(「请等待1h34m57s后重试」)，额度 ≈02:00 重置。④ 进度定格：pred json arm0-5=125/97/105/112/106/22(real>800B=66/56/66/64/47/2)，~20-25% 完成，距 500 收口甚远。⑤ 属 infra，🚫 非能力结论、🚫 不伪造分数、🚫 不降级本地模型。⑥ 下一步：额度重置后(≈02:00) 重跑 launch_deepseek_6x500.sh 自动 resume(arm0-4 checkpoint + arm5 shard)。BLOCKED=deepseek token 额度耗尽。ERROR=0。 -->
<!-- ✅ 2026-12-14 00:03 wake1948：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict num-shards=1)。22 bun cline 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；1 非 deepseek 为题面文本 python -m 误报)。pred json arm0-5=111/94/97/101/99/22(real>800B=67/57/66/65/47/3，wake1947 99/88/89/92/86/20，~11min 净 +12/+6/+8/+9/+13/+2)。arm0-4 均产新鲜 patch。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=3689/3380/3209/3822/4098/622(wake1947 3505/3307/3081/3693/3895/590，~11min 新增 ~184/73/128/129/203/32)，gw_proxy retry 自愈。⚠️ arm5 qiming 单 shard 严重 429 空转：last REAL patch 17:07(7h+前，仅 astropy-12907/13033 两条)，22 pred 中 19 个 429 伪 patch(最新 astropy-8707 仅 397B stub)，现卡 astropy 序列。quarantine 静态 total_moved=210。无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB；高 CPU/RSS 全 pretrain 非本线)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 23:52 wake1947：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict num-shards=1)。32 bun cline 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；其余 -m smoke/agi 为题面文本 python -m 误报)。pred json arm0-5=99/88/89/92/86/20(real>800B=67/57/66/65/46/2，wake1945 92/79/80/80/82/19，~11min 净 +7/+9/+9/+12/+4/+1)。arm0-4 均产新鲜 patch(arm0 23:51、arm2/arm4 23:50、arm1/arm3 23:49)。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=3505/3307/3081/3693/3895/590(wake1945 3332/3085/2840/3446/3629/550，~11min 新增 ~173/222/241/247/266/40)，gw_proxy retry 自愈。⚠️ arm5 qiming 单 shard 严重 429 空转：last REAL patch 17:07(6.8h+前，仅 astropy-12907/13033 两条)，20 pred 中 18 个 429 伪 patch(model_patch 为 astropy_helpers 子模块 gitlink 160000 模式)，现卡 astropy-7671。quarantine 静态 total_moved=210。无 runaway(0 harness 进程 >200%cpu/0 RSS>30GB；高 CPU/RSS 全 pretrain 非本线)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动(脏文件全 submodule+别线)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
<!-- ✅ 2026-12-13 23:54 wake1946：例行巡检(无新令)。✅ 6 predict driver 全活(ppid=1 低 CPU/RSS ~29-32MB，5 run_verified_full + 1 run_qiming_predict num-shards=1)。36 bun cline 全 -m deepseek-v4-pro-cloud(0 回退 doubao/glm；2 smoke/2 agi 为题面文本 python -m 误报)。pred json arm0-5=93/81/81/84/83/19(real>800B=64/55/61/62/45/2，wake1945 92/79/80/80/82/19，~10min 净 +1/+2/+1/+4/+1/0)。arm0-4 均产新鲜 patch(arm0 23:45:17、arm3 23:42:58、arm1 23:42:04、arm2 23:39:58、arm4 23:40:00)。⚠️ RPM 429 持续：gw_proxy 429 arm0-5=3431/3222/2984/3608/3780/576(wake1945 3332/3085/2840/3446/3629/550，~13min 新增 ~99/137/144/162/151/26)，gw_proxy retry 自愈。⚠️ arm5 qiming 单 shard 严重 429 空转：last REAL patch 17:07(6.8h+前)，19 pred 中 17 个 429 伪 patch(271-535B stub rc=1，real 仅 2)，现卡 astropy-7606(qiming 每 case tok_in 巨大 452k~1.2M 抢额严重)。quarantine 静态(total_moved=210)。无 runaway(0 进程 >200%cpu/0 RSS>30GB；高 CPU/RSS 全 pretrain 非本线)。inbox 无新令(RUN366=posttrain/RUN365=.29 trace 均非本线)。git 本线 0 自身改动(脏文件全 submodule workdir)。下一步：监控 RPM 429 收敛/preds 增长 → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch)→ gen_report(含模型身份核验节)→ trace 归档。ERROR=0。WAITING:1(predict running，RPM 429 观察)。 -->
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
PHASE:        Phase 9 · 换模型复跑 SWE-bench Verified 6×500（run_tag=1213_deepseek6x500 · deepseek-v4-pro-cloud · 2026-12-13 用户令）
            已完成:       1211_doubao6x500 保全核验 PRESERVED(修 verify 脚本 qiming 计数 bug) · providers.json 加 deepseek provider(同 key 同网关) · canary 6 臂各 1 题全过(身份核验全 deepseek-v4-pro-cloud) · policy audit arm2 deny=1/arm3 deny=4/arm4=0 · preflight ALL PASS · config hash manifest(model=deepseek-v4-pro-cloud) · 全量 6×500 起跑(16:35 arm0-4 workers=8 + arm5 qiming) · gen_report 新增「模型身份核验」节 · quota 枯竭(19:36)后 209 空答隔离 · helper 自动重启 6 臂 resume(21:03:35) · quota 二次枯竭(00:17)后 ep2 隔离 106 空答/gitlink stub · restart helper 重启(00:45)
             当前动作:   wake1961 01:45: 例行巡检。helper 存活(PID 1601642)每10min probe，attempt6 01:35 429「等27m26s」⇒ ≈02:03 重置。剩余 preds 定格 arm0-5=98/88/89/92/91/3(ep2 隔离后)。
                    下一步:      helper ≈02:03 自动 launch resume(重跑隔离+未跑题) → 6 臂收口 → eval_deepseek_6x500.sh(剥离 429 伪 patch) → gen_report(含模型身份核验节) → trace 归档。
                  阻塞:         deepseek key token 额度耗尽(infra，铁律2；429「本次Token额度已用完」，实测重置 ≈02:03；不伪造分数、不降级本地模型，记录 BLOCKED)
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
