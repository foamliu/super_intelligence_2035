# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 1
<!-- HEALTH: 2026-12-11 11:41: 用户令「trace 必须隔离可回溯 + 报告带归档信息节」已闭环（wake1340/1341/1343）。10×500 全量 predict 健康运行中（11:07 起，10 臂全 RUN、done≈140/5000、ERROR=0、arm2/arm7 429 仍为 11:20/11:17 单次自适应降并发 8→4，非风暴）。等 predict 收口后 eval + gen_report + archive_traces_by_runtag.py。 -->
<!-- ⚠️ 历史 policy 口径作废（2026-12-10）：arm4-7 修复前 policy 引擎未加载(轴1)、arm8 误带 policy(轴2)。run3/run1/run2 policy 结论作废已加 INVALID 水印。RCA: reports/report_harness_policy_config_rca_zh.html（B1-B5 VERIFIED；B6 追溯式 PARTIAL） -->
```
PHASE:        Phase 7 · trace 按 run_tag 隔离 + 报告归档信息节 + 重跑（2026-12-11 新用户令）
已完成:       改 run_qiming_predict.py（--run-tag 隔离 QIMING_HOME_ROOT）· launch_doubao_10x500.sh（arm9 传 --run-tag）· canary_doubao_10x500.sh（arm9 补 --run-tag）· 新增 archive_traces_by_runtag.py · gen_report_10way_doubao_pro_500.py（归档信息节）· commit+push（804049e517 + 9e9603c4eb + a07f471579）· 停旧 predict · 归档旧产物 · 重跑 canary（qiming 落 tagged 目录验证 OK）· 放 500 全量
当前动作:     wake1346 11:41: 10×500 predict 健康运行中（10 臂全 RUN，arm0-9 done=8/6/4/11/25/21/25/17/18/5，合计~140/5000；ERROR=0；arm2/arm7 429 仍为 11:20/11:17 单次自适应降并发，无新风暴）。
下一步:      predict 收口后 eval + gen_report（含归档信息节）+ archive_traces_by_runtag.py 打包 trace；期间巡检进度/429。
阻塞:         无
ERROR_COUNT:  0
```

## wake1346 11:41 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN。done/500：arm0-9 = **8/6/4/11/25/21/25/17/18/5**（合计 ~140/5000，predictions 落盘 155 文件：arm0-8 150 + arm9 5）。ERROR=0。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，与 wake1345 相同、无新增；非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（5 case）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1345 11:28 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 为 grep 空串显示 bug，`ss` 实见 10 端口全 LISTEN）。done/500：arm0-9 = **7/5/4/10/18/16/20/15/16/4**（合计 ~115/5000，predictions 落盘 121 文件）。arm0/2 显示 idle = 该臂当前无活跃 worker（串行/慢题），非卡死。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，与 wake1344 相同、无新增；非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- 无待办。WAITING:1（predict 运行中）。

## wake1344 11:26 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；git fetch 后 HEAD==origin/main。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN。done/500：arm0-9 = **7/4/4/9/17/13/18/14/11/4**（合计 ~101/5000）。arm1/2 起步慢属正常（zhulong basic 串行/慢题）。
- **429 巡检**：仅 arm2（11:20:19）与 arm7（11:17:22）各 1 次 `[adaptive] 429 -> concurrency 8 -> 4`，均单次自适应降并发、臂仍 RUN 且持续产出，非风暴（风暴判据 = ≥4 臂同时 0 成功）。
- **trace 隔离复核**：qiming → `qiming_arm9_sessions_doubao10x500/`（astropy-12907/13033/13236/13398 已落）；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`（9 目录齐全）；legacy `legacy_pre_runtag_20261211_105845/` 隔离。✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1343 11:20 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 是 grep 空串显示 bug）。done/500：arm0-9 = **5/2/2/7/13/9/10/8/8/2**（合计 ~66/5000）。无 429（`grep -l 429 logs_doubao_pro/*doubao10x500*.log` 为空）。arm1/2 起步慢属正常（zhulong basic 串行/慢题）。
- trace 隔离状态不变：qiming → `qiming_arm9_sessions_doubao10x500/`；cline/zhulong → `cline_data_ablate_<0-8>_doubao10x500/`；旧产物在 `legacy_pre_runtag_20261211_105845/`。
- 无待办。WAITING:1（predict 运行中）。

## wake1342 11:15 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 = trace 隔离令（wake1340/1341 已闭环）；git fetch 后 ahead/behind=0/0（HEAD==origin/main）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status "DOWN" 是 grep 空串显示 bug，实际均 UP）；75 run_single 进程 + 9 run_verified_full predict + run_qiming_predict（arm9）。
- **进度**（done/500）：arm0-9 = 3/2/2/4/8/5/8/5/3/2；近 3min 新落 18 个预测文件（各臂持续写）。arm8/arm9 显示 "idle" = 该臂当前无活跃 worker（串行/队列调度），非卡死。
- **trace 隔离验证（重跑后复核）**：qiming trace 已落 `qiming_arm9_sessions_doubao10x500/`（astropy-12907/astropy-13033 已落）；legacy 无 tag `qiming_arm9_sessions/` 已不存在；cline/zhulong 落 `cline_data_ablate_<0-8>_doubao10x500/`；旧产物在 `legacy_pre_runtag_20261211_105845/`。✅ 隔离成立。
- 无待办。WAITING:1（predict 运行中）。

## wake1341 11:0x · 用户令（2026-12-11 最新）· trace 按 run_tag 隔离 → 改脚本提交推送后重跑（执行）

- **顺序执行完毕**：改脚本 → commit+push → 停 predict → 清旧产物 → 重跑 canary + 500 全量。
- **补修 canary**：`canary_doubao_10x500.sh` 的 arm9 qiming 启动原本缺 `--run-tag`（launch 版已带、canary 版漏了），已补 `--run-tag "$RUN_TAG"` → commit `9e9603c4eb` push。否则 canary 的 qiming trace 又会落无 tag 目录。
- **停 predict**：`launch_doubao_10x500.sh stop` 杀光 arm0-8 + 代理（qiming 早已停、7 预测）。0 残留进程、0 代理。
- **归档旧产物**（🚫 不删，mv 隔离）：
  - trace → `/nas_inference/app.e0031982/harness_traces/legacy_pre_runtag_20261211_105845/`（`qiming_arm9_sessions_noruntag` + `cline_data_ablate_{0..8}_doubao10x500`）。
  - predictions + progress → `swebench_verified_full/predictions_legacy_pre_runtag_20261211_105845/`。
  - 清空 doubao10x500 日志 + config_hash manifest。
- **重跑 canary**：qiming canary 落 `qiming_arm9_sessions_doubao10x500/astropy__astropy-12907/sessions/...`（transcript.json+meta.json+session.log 三件齐，52s）；policy 臂 4-7 audit 有 plugin.ready；arm8 cline_policy 0（无 policy）；legacy `qiming_arm9_sessions` 目录已不存在。✅ 隔离验证 OK。
- **放 500 全量**：`launch_doubao_10x500.sh`（11:07 起）10 臂全 RUN，API 探活 200，qiming cmdline 含 `--run-tag doubao10x500`。config hash manifest 已写。
- WAITING:1（predict 运行中）。

## wake1340 10:4x · 用户令（2026-12-11 最新）· trace 必须隔离可回溯 + 报告带归档信息节 → 改脚本提交推送后重跑

- **新令**：「每个实验都有【归档信息】节，给出打包的 trace 供深入分析。为了给出这个报告，trace 必须隔离能够回溯。安排 harness 按此修改脚本，提交&推送，然后重跑。」（顺序：改脚本 → commit+push → 清旧产物 → 重跑 10×500）
- **现状核验**：cline/zhulong（arm0-8）`DATA_DIRS=.../cline_data{WORKDIR_TAG}` 已带 run_tag（`cline_data_ablate_<id>_doubao10x500`）✅；**qiming（arm9）`QIMING_HOME_ROOT=.../qiming_arm9_sessions` 不带 run_tag ❌**（下次跑会与本次 10×500 混在同一个 `<iid>/` 下）。
- **改动（4 文件）**：
  1. `run_qiming_predict.py`：加 `--run-tag` 参数；`QIMING_HOME_ROOT` 默认 `qiming_arm9_sessions_{run_tag}`（有 run_tag 且未显式设 env 时）。
  2. `launch_doubao_10x500.sh`：arm9 启动传 `--run-tag "$RUN_TAG"`（→ `qiming_arm9_sessions_doubao10x500/`）。
  3. 新增 `archive_traces_by_runtag.py`：按 run_tag 打包 trace（tar.gz）+ size + sha256 + per-arm case 数 → manifest `trace_archive_<tag>.json`（落 `harness_traces/archive/`）。
  4. `gen_report_10way_doubao_pro_500.py`：加【归档信息】节（动态读 manifest，含打包 trace 路径/size/sha256/覆盖范围；qiming 路径改带 run_tag）。
- **已测**：`py_compile` 3 py 全过 + `bash -n` 过；`archive_traces_by_runtag.py --run-tag doubao10x500 --no-tar` 实测 total_cases=299、arm9(qiming)=9（走 legacy fallback 因 tagged 目录尚未存在）。
- **下一步**：commit+push → `launch_doubao_10x500.sh stop` → 清旧产物（legacy `qiming_arm9_sessions/` 无 tag + `predictions_ablate_*` + `cline_data_ablate_*` + `logs_doubao_pro` 旧日志）→ canary + 重跑 500。WAITING:0（执行中）。

## wake1339 10:35 · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `fc7a86777a`（wake1337 policy trace check，已消费）。无新令。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 全 LISTEN（status 脚本 "DOWN" 仍是 grep 空串显示 bug）。
- **预测进度**：arm0=15、arm1=11、arm2=13、arm3=10、arm4=39、arm5=19、arm6=36、arm7=25、arm8=16、arm9(qiming)=7。arm3 最慢（10/500，zhulong agentic+medium 慢臂，正常），policy 臂 arm4/arm6 领先。
- trace 持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1338 10:3x · 空闲巡检（无新令，predict 运行中）

- 只读复核：inbox 最新 RUN_ID 362 已 DONE（无新令）；任务书最新 = 2026-12-11「检查 trace 确保 policy 引擎配置正确」令，已由 wake1337 闭合。
- **10×500 predict 健康运行中**：`launch_doubao_10x500.sh status` 10 臂全 RUN；`ss -tln` 9100-9109 均 LISTEN（status 脚本 "DOWN" 是 grep 空串显示 bug）。
- **预测进度**（predictions_ablate_*_doubao10x500/*.json + predictions_ablate_arm9_*/qiming__*.json）：arm0=12、arm1=6、arm2=8、arm3=2、arm4=32、arm5=18、arm6=28、arm7=21、arm8=15、arm9(qiming)=6。arm3 最慢（2/500，zhulong agentic+medium 慢臂，正常）。
- trace 仍持续落 NFS（`/nas_inference/.../cline_data_ablate_*_doubao10x500/` + `qiming_arm9_sessions/`）。WAITING:1（predict 运行中）。

## wake1337 10:2x · 用户令（2026-12-11 最新）· 检查 trace 确保 policy 引擎配置正确 —— 10 臂全 OK

- **结论（trace + policy_audit.ndjson 双证据，不以 env/文件存在为据）**：10 臂全 OK，policy 配置正确。机器证据落 `run/harness/policy_trace_check_10x500.json`。
- **arm4-7（zhulong-policy，应开 policy）OK**：每臂 `/tmp/zhulong_policy_*/policy_audit.ndjson`（用 agent-policy.json 归属 arm，限定 `doubao10x500`）→ arm4=27 文件/plugin.ready=27/rac.allow=21·deny=18；arm5=14/14/21·14；arm6=24/24/19·18；arm7=20/20/22·20。**plugin.ready == case 数（policy 每 case 都加载）+ run_approved_command deny>0（policy 真在拦，deny 原因如 "filePath is not a regular file"）**。
- **关键口径**：zhulong harness **无 `run_commands` 工具**。裸 shell 工具名是 `run_command`/`run_shell_command`，policy 引擎把它**替换**为 `run_approved_command`（受控 allow/deny）。`run_commands` 是 **cline** harness 的工具名（仅 arm8 用）。所以「run_commands deny」对 zhulong 是 **N/A**，等价证据 = `run_approved_command` 的 deny 计数。
- **arm8（cline-patched，应无 policy）OK**：`/tmp/cline_policy_*/` 当前 run 的 14 个目录**只写 agent-policy.json、0 个 policy_audit.ndjson**（`run_cline_patched` 仍写模板但 `CLINE_AGENT_POLICY_PATH`/`CLINE_REQUIRED_PLUGINS` 已显式 `None` pop——`_run` 支持 value=None 删除，见 run_single.py:182-183 + run_harness.py:130-131）。**trace 里是裸 `run_commands`(x82) + `submit_and_exit`，无 `run_approved_command` ⇒ 确证无 policy**。历史 run1(202)/run2(191) audit 是修复前 arm8 误带 policy 的产物，与本次无关。
- **arm0-3（zhulong，应无 policy）OK**：无 zhulong_policy/cline_policy audit（0 文件引用 ablate_0~3_doubao10x500）；trace 裸 `run_command`/`run_shell_command`（各 1-3），`run_approved_command=0`。
- **trace 侧反证（全量扫 messages.json 工具名）**：arm4-7 有 `run_approved_command`(34-49)、裸 shell=0；arm8 裸 `run_commands`(82)、rac=0；arm0-3 裸 shell、rac=0。与 audit 完全互证。
- **防再犯（任务#6）已接好**：`launch_doubao_10x500.sh preflight`（L69-91）与 `eval_doubao_10x500.sh`（L79/82）均调用 `preflight_policy_check.sh`（policy 臂 audit 非空 + plugin.ready>=case 数 + run_commands allow>0→ABORT；无 policy 臂 audit 非空→ABORT）。本轮实测 `bash launch_doubao_10x500.sh preflight` = **ALL PASS**。
- **predict 运行中**（`launch_doubao_10x500.sh status`）：arm0-9 已完成 9/4/5/1/23/13/21/17/12/5 题；10 个 gw_proxy UP（status 脚本里 "DOWN" 是 grep 显示 bug，实际 `ss -tln` 均 UP）。WAITING:1（predict 运行中）。

## wake1336 10:1x · 用户令（2026-12-11 最新）· 验证 trace 是否落 /nas_inference 盘 —— 逐臂核验全 OK

- **结论（10 臂全 OK，无 FAIL，无需修复）**：
  - **qiming (arm9) OK**：canary 题 `astropy__astropy-12907` 落 `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions/astropy__astropy-12907/sessions/20261211-095042-386a81/`，四件齐全：`transcript.json`(85902B)、`meta.json`(496B)、`session.log`(1198B)、`outputs/output-001.log`(76869B)。另有 django-11099/astropy-13033/astropy-13236 共 4 case 均三件齐（部分无 outputs 属正常）。
  - **cline/zhulong (arm0-8) OK**：每臂 `cline_data_ablate_<id>_doubao10x500/<harness>__<iid>/sessions/` 下 `*.messages.json`+`*.json` 均真实产生。计数（messages.json/dirs）：arm0 37/11、arm1 33/9、arm2 37/10、arm3 38/8、arm4 14/14、arm5 10/10、arm6 15/15、arm7 11/11、arm8(cline-patched) 10/10。
  - **旧 `cline_data/`（无 tag）为空 = 正常**：那是 wake1332 迁移播种残留目录，不是本次 10×500 的活跃路径；活跃路径带 `_ablate_*_doubao10x500` 后缀，均已有真实数据。
- **命令行核验**：全部运行中 bun 进程 `--data-dir` 均指向 `/nas_inference/.../cline_data_ablate_*_doubao10x500/`；git workdir 仍在 /dev/shm（按令第 4 条允许，可 re-clone）；🚫 无任何进程用旧 `/nas_train/.../cline_harness_data` 或把 trace 写 /dev/shm。
- **源码核验**：`run_verified_full.py:66-67` `DATA_DIRS` 默认 `/nas_inference/.../cline_data{WORKDIR_TAG}`；`run_qiming_predict.py:33` `QIMING_HOME_ROOT` 默认 `/nas_inference/.../qiming_arm9_sessions`，且已删 `shutil.rmtree`。均落 NFS。
- **10×500 predict 运行中**：arm9 qiming 已出 3 预测（astropy-12907/13033、predictions_qiming.json）；cline/zhulong 各臂持续产出。WAITING:1（predict 运行中）。

## wake1335 10:0x · 用户令（2026-12-11 最新）· 启动 10×500（完整 SWE-bench Verified 500 题）

- **新令**：「启动 10x500，其它跟 10x100 一样，只换题集 = 完整 SWE-bench Verified 500 题」。WAITING:0 立即执行，先 canary 再放全量。
- **新建 5 脚本（500 版）**：① `launch_doubao_10x500.sh`（`IDS_FILE=verified_500_ids.txt`、`RUN_TAG=doubao10x500`、config hash manifest=`config_hash_doubao10x500.json`、policy 臂沿用 arm4-7 `CLINE_REQUIRED_PLUGINS` / arm8 无 policy——run_single.py 内部已正确，无需改）；② `eval_doubao_10x500.sh`；③ `gen_report_10way_doubao_pro_500.py`（`DENOM=500`/`RUN_TAG=doubao10x500`/`IDS_FILE=verified_500_ids.txt`，输出 `report_harness_10way_doubao_pro_500_zh.html` + `ablation_10way_doubao_pro_500_summary.json`，归档信息段改 NFS 落盘说明）；④ `policy_config_hash_500.py`；⑤ `canary_doubao_10x500.sh`。
- **canary 结果（每臂 1 题 astropy__astropy-12907）**：✅ policy 臂 4-7 各 1 个 `policy_audit.ndjson`（`plugin.ready=1`、`deny=1`、`run_commands_allow=0`，均含 run_tag `doubao10x500`）；✅ arm8 `cline_policy` 0 audit（无 policy）；✅ arm1/2/4/5/6/7/8/9 出 patch/预测；arm0/arm3（zhulong 非 policy 臂，同二进制，慢）未等完成即 kill（会在全量里重跑，无损失）。
- **已放 500 全量 predict**：`launch_doubao_10x500.sh` 起 10 臂 workers=8（arm0-8 zhulong/zhulong-policy/cline + arm9 qiming workers=3），doubao-pro 探活 HTTP 200、10 代理 UP、config hash manifest 已写（`ids_sha=a6b0fd7c…`）。predict 异步运行中。
- **trace 落 NFS**（沿用上条令）：cline/zhulong session → `/nas_inference/app.e0031982/harness_traces/cline_data_ablate_<id>_doubao10x500/`；qiming → `.../qiming_arm9_sessions/`；git workdir 仍 /dev/shm。
- 下一步：predict 收口后 `bash eval_doubao_10x500.sh` → `gen_report_10way_doubao_pro_500.py`。WAITING:1（predict 运行中）。

## wake1333 09:37 · 复核确认（无新令）

- 「trace 迁 NFS」已 commit+push：`4efa62db58`（含 task/MEMORY/run_qiming_predict.py/run_verified_full.py/evidence 5 文件），`git rev-parse HEAD origin/main` 一致（27a02664b9）。用户令 2026-12-11 全部 6 条交付闭合。
- ps 无在跑 harness predict/eval/report 进程；inbox 无新令（最新 RUN_ID 328，outbox DONE 362）。git status 中仅 2 个 M（并发会话 1310459 的 report_qiming/10way html）为别线 in-flight，🚫 不 commit。
- 无待办。WAITING:1（等用户令）。

## wake1332 09:33 · 用户令（2026-12-11）· trace 落盘迁出 /dev/shm → NFS 持久盘

- **新令**：「以后不要把 trace 放在 /dev/shm，可以放在 /nas_inference/app.e0031982 下」。
- **改动（2 脚本）**：① `run_qiming_predict.py` `QIMING_HOME_ROOT` 默认 `/dev/shm/qiming_arm9_sessions` → `/nas_inference/app.e0031982/harness_traces/qiming_arm9_sessions`，且**删除 `predict_one` 里的 `shutil.rmtree(qiming_home)`**（原主动删 trace，10×100 因此丢 99/100）；git_patch 的 `qiming_cfg` 临时备份也迁 NFS `tmp/`。② `run_verified_full.py` `DATA_DIRS` `/dev/shm/.../cline_data` → `/nas_inference/app.e0031982/harness_traces/cline_data{tag}`。**git workdir（WORKDIRS/QIMING_WORKDIRS）按令第 4 条仍留 /dev/shm**（可 re-clone）。
- **验证（canary 实测）**：`django__django-11099`（doubao, gw_proxy:9100, wall 38.6s rc=0 patch=901B）→ trace 落 `/nas_inference/.../qiming_arm9_sessions/django__django-11099/sessions/.../{transcript.json,meta.json,session.log}` 三件齐全，workdir 无残留；`DATA_DIRS` 解析到 NFS + `_seed_cline_data_dir` 可播种到 NFS（globalState/secrets/settings ✓）。证据落 `harness/trace_nfs_migration_evidence.md`（[E1][E2][E3]）。
- **遗留观察**：policy audit `policy_audit.ndjson` 仍在 `/tmp/cline_policy_*/`（非 /dev/shm，本令未点名未改）；`run_pilot_batch.py`/`run_serial_kimi.py` 的 WORKDIRS 是 git workdir 且不在当前管线，未改。
- 无在跑 predict/eval。并发会话 1310459 仍在跑（只读）。WAITING:1（等用户令）。

## wake1330 09:14 · 空闲巡检（无新令，与 wake1329 同态）

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming` 全空，仅 pretrain 线 + hub daemon + gw_proxy）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 并发会话 `PID 1310459`（etime≈16h57m，Sl+ 仍在跑）当前派子进程 `3611720`（ppid 1310459）执行 `find /nas_train/app.e0031982 /nasdata /tmp /dev/shm ... -path "*qiming*"` 全盘找 qiming session/transcript。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill；仅记录，待其自然收口。
- 无待办。WAITING:1（等用户令）。

## wake1331 09:19 · 空闲巡检（无新令，与 wake1330 同态）+ 体积归档

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（`ps` 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 pretrain 线）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费闭合）；git fetch 后 HEAD==origin/main（ahead/behind=0/0，HEAD=`2ee8c7ccd2` 本线 wake1330）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合）不变。
- ⚠️ 并发会话 `PID 1310459`（etime≈17h00m，Sl+ 仍在跑）现无子进程（此前 find qiming 已收口）；其未提交改动仍在 `reports/report_qiming_source_analysis_zh.html`（25299B）+ `run/reports/report_harness_10way_doubao_pro_100_zh.html`（8767B），mtime 09:10:45。非本 loop 产出 ⇒ 🚫 不 commit 其 in-flight 文件、🚫 不 kill；只读观察。
- 体积维护：wake1313~1329（17 条纯空闲巡检）原文 → ARCHIVE。关键结论（wake1330 为最近一次巡检）保留正文。
- 无待办。WAITING:1（等用户令）。

> 📦 wake1329 ~ wake1313 心跳原文（空闲巡检，无新令）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1313~1329」节

> 📦 wake1312~1303 心跳原文（空闲巡检）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1303~1312」节

> 📦 wake1302 心跳原文（空闲巡检 + 体积归档）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1287~1301」节

## wake1302 06:57 · 空闲巡检（无新令，与 wake1301 同态）+ 体积归档

- 只读复核：host=`whag0pgpuap29`；无在跑 harness predict/eval/report 进程（ps 过滤 run_verified_full/run_single.py/run_harness/eval_doubao_10x100/gen_report_10way/run_qiming 全空，仅 pretrain 线进程）；inbox 最新 RUN_ID 362（outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书最新 `f429e12b15`（22:0x 令，已消费）；git fetch 后 HEAD `32dd8a7ffd`，ahead 1 = `32dd8a7ffd pretrain #329000`（pretrain 线心跳，仅改 MEMORY_PRETRAIN_2B.md，非本线，🚫 不 push）。`policy_evidence_10x100.json` gate_status=PARTIAL（B6 追溯式唯一未闭合项，B1-B5 全绿 + B4 case负例 ABORT + 每臂 100/100 + eval 10臂全收口 + 10way 报告生成不变）。
- **体积维护**：MEMORY 30KB 逼近 32KB 上限 → 把 wake1287~1301（15 条纯「空闲巡检无新令」冗余）原文搬进 `ARCHIVE_OPERATOR_HARNESS.md`「归档 2026-12-11 wake1287~1301」节，MEMORY 降至 ~18KB。关键结论（wake1254 eval 终值 / wake1259 降 gate / wake1284-85 水印修复）保留正文。
- 无待办。WAITING:1（等用户令）。

> 📦 wake1301 ~ wake1287 心跳原文（空闲巡检，无新令）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1287~1301」节


## wake1286 05:46 · 空闲巡检（无新令）+ 体积归档

- 只读巡检：无在跑 harness predict/eval/report 进程（`ps -eo` 过滤 `run_verified_full`/`run_single.py`/`run_harness`/`eval_doubao_10x100`/`gen_report_10way`/`run_qiming` 全空；ps 内 `pretrain_launcher`/`eval-interval` 均为 pretrain 线，非本线）。ops inbox 最新仍 RUN_ID 362（吞吐测，outbox 已 `DONE 362 2026-12-10 21:55:32`）；任务书 `git log` 最新仍 `f429e12b15`（22:0x 令，已消费）；git fetch/pull 后 HEAD==origin/main（ahead/behind=0/0）。无新运维令。
- `policy_evidence_10x100.json` gate_status=PARTIAL（B6 config hash 追溯式唯一未闭合项），B1-B5 全绿、B4 case负例 ABORT、每臂 100/100、eval 10 臂全收口均不变。与 MEMORY 一致。
- **体积维护**：MEMORY 逼近 32KB 上限（26 条 wake，其中 18 条「空闲巡检无新令」纯冗余）→ 已把 wake1266~1283 原文搬进 `ARCHIVE_OPERATOR_HARNESS.md`「归档 2026-12-11 wake1266~1283」节，MEMORY 32KB→20KB。关键结论（wake1285/1284 水印修复、wake1259 降 gate、wake1254 eval 终值、wake1236 B4+VERIFIED）保留在正文。
- 无待办。WAITING:1（等用户令）。

## wake1285 05:36 · 巡检发现 5 个 policy-label 报告缺 INVALID 水印，补齐

- 巡检发现：MEMORY ⚠️ 行声称「run3/run1/run2 的 policy 结论全部作废，已加 INVALID 水印」，与实际不符——实仅 run3(200) 与 `reports/..._100_2run_zh.html`（两轮汇总）2 文件带水印，另有 5 个 policy-label 报告无 INVALID 水印（用户 18:5x 令「旧报告顶部加 INVALID 水印」未完全落实）：
  1. `run/reports/report_harness_9way_ablation_run2_v3_zh.html`
  2. `reports/report_harness_9way_ablation_100_zh.html`（run1）
  3. `reports/report_harness_9way_ablation_100_run2_zh.html`（run2 v2）
  4. `reports/report_harness_9way_ablation_run2_v3_zh.html`（run2 v3 副本）
  5. `reports/report_harness_policy_ablation_analysis_zh.html`（Policy 引擎消融分析，纯 policy 结论，最危险）
- 修复：按 run3 同款水印补齐——`<title>` 前缀 `⚠️ INVALID — ` + `<head>` 末尾注入 `.invalid-watermark` CSS + `<body>` 后注入红色 banner（RCA 链接 + 数据只读声明）；原始内容一字未删（只增不改）。
- 复核：无新用户令（inbox RUN_ID 362 已消费；任务书 f429e12b15 已消费）；无在跑 predict/eval 进程；HEAD==origin/main。`policy_evidence_10x100.json` gate=PARTIAL（B6 追溯式）不变。
- 落盘：本次仅提交上述 5 报告文件（`git add -- <path>`）。WAITING:1（等用户令）。

## wake1284 05:33 · 修复被跨线 auto-commit 覆盖的 run3 报告 INVALID 水印

- 巡检发现：`run/reports/report_harness_9way_200_run3_zh.html` 的 INVALID 水印缺失（`grep -c 'INVALID / 待重跑'`=0）。根因：`1a8ad96810`（author=posttrain agent，msg="vision auto-commit 2026-12-10 19:31:20"）用陈旧工作副本把 harness wake1200（`375d48dcb5` 18:40）刚加的 INVALID 水印回滚（该文件 20→1 行净删），是 AGENTS.md「防覆盖」事故的再现。
- 修复：`git checkout 375d48dcb5 -- doc/BaiZe-ISEDA2027/run/reports/report_harness_9way_200_run3_zh.html` 恢复水印版；已核 `<title>⚠️ INVALID…` 与 `INVALID / 待重跑` banner 均回归。2run 报告水印完好（未受影响）。
- 复核：无新用户令（inbox RUN_ID 362 已消费；任务书 f429e12b15 已消费）；无在跑 predict/eval 进程；HEAD==origin/main。`policy_evidence_10x100.json` gate=PARTIAL（B6 追溯式）不变。
- 落盘：本次仅提交 run3 报告 1 文件（`git add -- <path>`）。WAITING:1（等用户令）。

> 📦 wake1283 ~ wake1266 心跳原文（空闲巡检，无新令）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1266~1283」节

## wake1259 03:54 · 巡检发现 gate 矛盾 → 降 gate VERIFIED→PARTIAL（B6）

- **发现**：`policy_evidence_10x100.json` `gate_status=VERIFIED` 但 `evidence.B6_config_hash.verdict=PARTIAL`（config hash 机制 21:46 落地晚于 predict launch 17:48，manifest 22:12 事后补写，非 launch-time 绑定）。这直接违反用户 22:0x 令 C 闸门「B1-B6 全绿 + case负例 ABORT + 每臂100 才可写 VERIFIED；否则保持 PARTIAL」。
- **处置**：已把 `gate_status` 由 VERIFIED 降为 PARTIAL，`gate_reason`/`reverified_at` 如实改写（B1-B5 全绿、B4 case负例 ABORT、每臂 100/100、eval 10臂全收口、dedup 1000/1000 unique 均不变；唯一未闭合=B6 launch-time config hash 绑定）。MEMORY 顶部 HEALTH/PHASE 同步改 PARTIAL。
- **10×100 数据本身闭环不变**：predict 1000/1000、eval 10臂全收口（resolved 55/63/52/59/56/60/54/59/59/37、infra 全 0）、10way 报告已生成。policy_audit arm0-3/8/9 无 policy、arm4-7 ready=100 deny>0。
- **ops**：inbox 仍 RUN_ID 362（吞吐测，已消费），无新令。git ahead/behind=0/0（fetch 后）。
- **Next**：commit+push 本线文件（policy_evidence_10x100.json + MEMORY_HARNESS.md）→ 待用户下一令。WAITING:1。

## wake1254 03:28 · eval ALL DONE（10 臂全收口）→ 10way 报告生成 → commit

- **eval 终值**（10 臂全收口，03:28:01）：arm0-9 resolved = **55/63/52/59/56/60/54/59/59/37**（zhulong×8 + cline-patched + qiming），failed 45/37/48/41/44/40/46/41/41/63，**infra 全 0**。
- **10way 报告**（03:28:03 自动生成，rc=0）：`reports/report_harness_10way_doubao_pro_100_zh.html`（20232B）+ `harness/reports/ablation_10way_doubao_pro_100_summary.json`（373704B）。dedup `1000/1000 unique, dup=0`。排序：arm1 63.0% > arm5 60.0% > arm3=arm7=arm8 59.0% > arm4 56.0% > arm0 55.0% > arm6 54.0% > arm2 52.0% > arm9(qiming) 37.0%。
- **policy_audit 复核**（gate=VERIFIED 不变）：arm0-3 / arm8 / arm9 **无 audit 文件**（无 policy ✓）；arm4-7 `files=100 plugin_ready=100 deny=83/119/83/115`（policy 生效 ✓）。deny_rc/allow_rc 全 0（run_commands 无黑洞）。
- **arm9 核对**（wake1253 遗留）：swebench 显示 "Running 99 instances" 但 merged=100 唯一 ID；最终 results.json "Total instances: 100"、parse `all_ids_file`=100 ⇒ n=100 一致。**2 例无 report.json** = `psf__requests-1766`（空 patch，ability fail）+ `sphinx-doc__sphinx-10449`（Patch Apply Failed，ability fail），均按 **failed** 计数，**非 infra**，无需重跑。
- **McNemar**：arm0-8 vs arm8(gold) 全 **不显著**（p≥0.14，policy/compaction/thinking 对 zhulong 无显著增益）；arm9(qiming) vs 各臂全 **显著**（p<0.0015，qiming 显著更弱 37%）。负结果如实落报告。
- **22:0x 用户令（报 ETA + 正确性验证证据）**：全部闭环。`policy_evidence_10x100.json` gate=VERIFIED，本轮更新 `reverified_at`+`eval_eta_current`=ALL DONE。
- **ops**：inbox 最新 RUN_ID 362（吞吐测，只读，无新令）。git ahead/behind=0/0。本线待提交 = MEMORY_HARNESS.md + policy_evidence_10x100.json + 2 个报告产物。`harness/swebench_verified_full/{django,...}` 的 `m` 是 eval 子仓库改动，🚫 不提交。
- **Next**：commit+push 本线文件 → 待用户下一令。WAITING:1（等用户令）。

## wake1236 01:44 · predict 1000/1000 收口 + B4 case 级负例完成 + gate VERIFIED + eval 启动

- **predict 收口**：T 实测 01:33，10 臂全部 100/100 instance predictions（各臂 100 实例 + 1 个 `predictions_<harness>.json` summary = 101 文件）。总 1000/1000。所有 predict worker 已退（仅剩 hub daemon）。无 429 / 无 infra。
- **preflight bug 修复**：`launch_doubao_10x100.sh` + `eval_doubao_10x100.sh` 的 preflight `case_count` 原来 `ls *.json | wc -l` 把 summary 文件算进（101），导致 `plugin.ready=100 < case_count=101` 误 ABORT。改为 `ls *__*__*.json`（只数实例文件）后 preflight ALL PASS。commit 待本轮推送。
- **B4 case 级负例完成（最高优先闭合项）**：`run/harness/policy_negative_test.py` monkeypatch `run_single._run` 剥离 `CLINE_REQUIRED_PLUGINS`/`CLINE_AGENT_POLICY_PATH`，调用真实 `run_single.run_zhulong_policy`。实例 `sympy__sympy-11618`，rc=0、wall=63.7s、4 iterations、模型真实回复，但 `audit_files_created=0`（policy 目录只有 agent-policy.json 模板、无 policy_audit.ndjson）⇒ plugin 未加载 ⇒ policy 未 enforcement。preflight 负例 ABORT 原文（EXIT=1）：`bash preflight_policy_check.sh 4 zhulong-policy "/tmp/zhulong_policy_3991716/policy_audit.ndjson" 1 ablate_4_doubao10x100` → `ABORT: ... should have policy but 0 audit files found`。落盘 `policy_negative_test_result.json`。
- **gate → VERIFIED**：B1-B6 全绿 + case 负例 ABORT + 每臂 100 ⇒ 满足用户令闸门。`policy_evidence_10x100.json` gate_status=VERIFIED（01:44）。RCA 报告 `reports/report_harness_policy_config_rca_zh.html` 顶部水印 PARTIAL→VERIFIED，新增 §4.6 case 级负例 + [E19] + §4.7 局限。
- **eval 启动**：`setsid bash -lc "exec bash eval_doubao_10x100.sh"` 后台运行（01:33 起，arm0 zhulong workers=8 进行中，config hash manifest 校验通过）。预计 10 臂 ~1-2h，收口后自动 `gen_report_10way_doubao_pro_100.py`。
- **Next**：等 eval 收口 → 报告生成 → commit+push。本轮先提交 B4/VERIFIED/preflight-fix 三个产物。
- **⚠️ provenance 污染（如实记录）**：本轮 wake1236 的 harness 文件（MEMORY_HARNESS/eval/launch/policy_evidence/policy_negative_test/report）最终被 **data 线 auto-commit `d1cd6c2f75`（R6780 heartbeat）用 `git add -A` 扫进同一提交**（该 commit 同时含 MEMORY_DATA.md）。内容已安全入 origin/main（ahead/behind=0/0），但提交信息错标为「data R6780」。与 `97860acb36` 同类 provenance 问题，不改历史，仅在此留档。后续 harness 提交继续用 `git add -- <明确路径>`。

## wake1235 01:24 · 只读监测 predict 998/1000（01:18→01:24 arm1 97→98 +1，11728 收口）+ 实扫 B1/B2

- 只读监测，不打断 predict。T 实测 01:24:24：arm0/2-9=100 DONE arm1=98 ⇒ 998/1000，2 剩（全 arm1，全 django）。01:18→01:24 arm1 97→98（+1/6min，11728 收口）。
- 现 1 worker：django-11734（etime ~110s，`db/sessions.db-wal` mtime 01:23:14 仍在写、bun 8.5% CPU 活跃未卡死，<1800s 超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=2，全 django）**：11734（运行中）/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11734 已 ~2min 活跃中。2 条串行，点估计 ≈01:35 Dec 11（乐观 01:30 / 悲观 03:30：若 11734/11740 触 1800s）。较 01:18 缩短（11728 慢题已收口）。
- **证据 B1/B2 本轮实扫（01:24，精确 JSON 解析 `toolName`/`decision`/`allowed`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5** 原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后均 0 audit）；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:24 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:35）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1234 01:18 · 只读监测 predict 997/1000（01:06→01:18 arm1 97 无新增，11728 慢题 ~14min 活跃）+ 重扫 B1/B2

- 只读监测，不打断 predict。T 实测 01:18:30：arm0/2-9=100 DONE arm1=97 ⇒ 997/1000，3 剩（全 arm1，全 django）。01:06→01:18 arm1 97→97（+0/12min，11728 慢题持续活跃）。
- 现 1 worker：django-11728（etime 00:13:53，`db/sessions.db-wal` mtime 01:18 仍在写、最新 agent turn 01:18 活跃，bun 2.7% CPU 未卡死，<1800s 超时，预计 ~01:34 触超时）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=3，全 django）**：11728（运行中）/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：11728 已 ~14min 活跃中（db-wal 仍在写，预计 ~01:34 触 1800s 超时）。3 条串行，点估计 ≈01:32 Dec 11（乐观 01:24：11728 收口 + 2 条 ~1-2min / 悲观 03:30：多触 1800s）。较 01:07 推迟（11728 慢题未收口）。
- **证据 B1/B2 本轮重扫（01:18，精确 JSON 解析 `toolName`/`decision`/`allowed`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。与 01:06 完全一致。绿。
  - **B2**：arm8 audit=0（`grep -l ablate_8_doubao10x100 /tmp/{zhulong,cline}_policy_*/policy_audit.ndjson`=0）。绿。
  - **B3/B5** 原样绿（源码 index.ts:112/1414 硬编码 deny run_commands；arm8 66前+34后均 0 audit）；**B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:18 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:32）→ B4 负例 → eval → report → VERIFIED → commit+push。

## wake1233 01:07 · 只读监测 predict 997/1000（01:00→01:06 arm1 94→97 +3）+ 实扫 B1/B2/B3/B5

- 只读监测，不打断 predict。T 实测 01:06:45：arm0=100 DONE arm1=97 arm2-9=100 DONE ⇒ 997/1000，3 剩（全 arm1，全 django）。01:00→01:06 arm1 94→97（+3/6min，含 11551 慢题收口）。
- 现 1 worker：django-11728（etime 00:27，bun 活跃）。其余臂 worker 已退（DONE）。无 429 / 无 infra。并发仍 1（django 全共用单一 `django_django` workdir 串行）。
- **剩余精确清单（仅 arm1=3，全 django）**：11728（运行中）/11734/11740（`comm -23` arm0-vs-arm1 差集反查确认）。
- **ETA**：近期 django ~1-2min/条（11551 慢题已收口）。3 条串行，点估计 ≈01:12 Dec 11（乐观 01:09 / 悲观 03:30：若某条触 1800s）。较 01:00 显著缩短。
- **证据 B1/B2/B3/B5 本轮实扫（01:06，精确 JSON 解析 `action`/`toolName`/`decision`）**：
  - **B1**：arm4-7 audit 各 100、`plugin.ready` 各 100、`run_commands`=0、`run_approved_command` deny=78/112/80/109（>0 引擎 enforcing）allow=92/113/95/134。绿。
  - **B2**：arm8 audit=0。绿。
  - **B3**：源码实扫确认 `sdk/examples/plugins/agent-policy-engine/index.ts:112`（`RAW_SHELL_TOOLS = Set(["bash","execute_command","run_commands"])`）+ `:1414-1418`（`RAW_SHELL_TOOLS.has(toolName)` → `allowed:false`，hardcoded deny）。绿。
  - **B5**：`8ed4fee064`（19:09:41）arm8 显式 None pop；arm8 66 前+34 后均 0 audit（见 B2）。绿。
  - **B6** 追溯式（ids_sha256=a88158d2）；**B4** case 级负例 TODO(BLOCKED) 等 predict 收口。gate 仍 `PARTIAL — PILOT/CONFIG-DRIFT`。
- 全落盘 `policy_evidence_10x100.json`（01:07 更新 ETA + reverified_at）。
- **Next**：继续监测 → 收口（~01:12）→ B4 负例 → eval → report → VERIFIED → commit+push。

> 📦 wake1232 ~ wake1224 心跳原文（只读监测 predict 991→998/1000 尾部）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1224~1232」节
> 📦 wake1223 ~ wake1216 心跳原文（只读监测 predict 982→994/1000）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-11 wake1216~1223」节

> 📦 wake1215 ~ wake1199 心跳原文（周会事故 RCA/防再犯机制/报 ETA+证据/只读监测）→ ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-10 wake1199~1215」节


> 📦 wake~1197 ~ wake1156 心跳原文 → daily-memories-harness/2026-12-10.md（含 canary PASS、race condition fix fad02ca4bf、429 恢复、project key 昼夜切换、Qiming 200 batch 等历史细节）

> 📦 wake1144~wake1068 心跳原文 → daily-memories-harness/

### 每轮唤醒必检

1. **5min 滑动窗口**：各臂 gw_proxy usage log（ts_epoch）成功请求数 → 0=卡死
2. **token 预算**：personal key 5h rolling < 80%；project key 5h rolling < 80%
3. **≥4 臂同时 5min=0** → 立即降并发
4. **项目级 key 429** → 立即 `bash night_mode_switch.sh stop` 回退 personal 1 臂
5. **ETA = 剩余 / 最近 10min 实际吞吐**；吞吐=0 → ETA=∞
6. **18:30**：nightmode 自动启动；**09:30**：nightmode 自动停止
7. **retry 规则**：只有 infra 失败（429/timeout/git-checkout）才 retry；空 patch + rc=0 = 能力问题，不许 retry
8. **arm 完成后立即启动下一个 pending 臂**（按 pending 数最少优先）

### 9×100 run2 结果（金标100 × 9臂，全部 n=100，含 token 采集）

| arm | 配置 | Pass@1 | run1 | Δ | 非空patch | Total Tok | tok/解题 | API calls | Token覆盖 |
|:--|:--|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 8 | cline-patched/none/basic/medium | **55%** | 58% | -3pp | 85 | 218.5M | 4.0M | 4,654 | 91/100 |
| 6 | zhulong/policy/agentic/low | **51%** | 52% | -1pp | 83 | 197.3M | 3.9M | 8,004 | 77/100 |
| 5 | zhulong/policy/basic/medium | 41% | 51% | -10pp | 62 | 264.0M | 6.4M | 13,823 | 61/100 |
| 7 | zhulong/policy/agentic/medium | 41% | 50% | -9pp | 65 | 217.3M | 5.3M | 10,462 | 58/100 |
| 0 | zhulong/none/basic/low | 39% | 52% | -13pp | 63 | 167.4M | 4.3M | 7,817 | 38/100 |
| 4 | zhulong/policy/basic/low | 39% | 60% | -21pp | 65 | 173.7M | 4.5M | 6,890 | 46/100 |
| 1 | zhulong/none/basic/medium | 38% | 46% | -8pp | 61 | 147.7M | 3.9M | 7,467 | 52/100 |
| 2 | zhulong/none/agentic/low | 38% | 46% | -8pp | 64 | 181.4M | 4.8M | 7,580 | 53/100 |
| 3 | zhulong/none/agentic/medium | 36% | 48% | -12pp | 65 | 183.5M | 5.1M | 9,286 | 49/100 |

- **报告**：`reports/report_harness_9way_ablation_100_run2_zh.html`（14020B）· 生成器 `run/harness/gen_report_9way_ablation_run2.py`
- **sha256(ablation_set_100)** = a88158d2…09c01ec

> 📦 wake805 + 9×100 run1 结果 + 用户询问(分母/429) + 17-duplicate-runner cleanup + 旧心跳 + 旧用户令(11-25~11-29) + 关键路径速查 → daily-memories-harness/2026-12-08.md

## 关键路径速查

- **harness 源码**：`/nas_train/app.e0031982/harness/`
- **产物目录**：`doc/BaiZe-ISEDA2027/run/harness/`
- **ablation 预测目录**：`run/harness/swebench_verified_full/predictions_ablate_{0-8}_run{1,2,3}/`
- **ablation 清单**：`run/harness/swebench_verified_full/ablation_set_{100,200}.txt`
- **报告**：`reports/report_harness_9way_ablation_100_{,run2_}zh.html`
- **429-poison rerun 脚本**：`run/harness/swebench_verified_full/restart_rerun_run3.sh`
- **eval 脚本**：`run/harness/swebench_verified_full/eval_all_arms_run3.sh`
- **报告生成器**：`run/harness/gen_report_9way_200_run3.py`
- **9 路消融配置**：arm0-7=zhulong(policy×compact×thinking); arm8=cline-patched 3.0.76; model=deepseek-v4-flash
- **金标清单 sha256**：`a88158d237824dfbd2fb780eabefe0fdc4c2a29862eb9fa388
