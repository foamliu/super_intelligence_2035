# BAIZE_HARNESS_TASK.md

> ## 🔴 用户令 · 2026-12-27（第二轮）— **7-way 扩 3 臂（arm7=opencode / arm8=Pi / arm9=codex）**
>
> **用户原话**：「安排 harness，现有 7way 实验再加三臂：arm7 opencode，arm8 pi agent，arm9 codex。」
>
> **范围**：在现有 7 臂（arm0-6）基础上再加 **3 臂 → 10 臂**；**SWE-bench Verified 4 组（deepseek 1213 / kimi / glm / flash 1214）** 全部铺开（TB 2.1 组视 harbor 可行性自定，先做 SWE 4 组）。
>
> **新臂定义（沿用 6/7-way 的 arm 口径；harness 名 = 该臂的 predict 文件前缀）**：
> | arm | harness | policy | thinking | 说明 |
> |:--:|:--|:--|:--|:--|
> | **arm7** | **opencode** | none | 默认（不加 thinking 开关） | opencode v1.19.6（`opencode run --dir <wd> --model <gw/模型> --auto`） |
> | **arm8** | **pi** | none | 默认 | Pi（`@...pi` CLI，print mode） |
> | **arm9** | **codex** | none | 默认 | codex CLI（`codex exec --cd <wd> --model <模型> --sandbox workspace-write --skip-git-repo-check --json`） |
>
> **复用现成 driver（不要重写）**：`run/harness/run_harness.py` 里已有 `OpencodeDriver` / `PiDriver` / `CodexDriver`（`DRIVERS` 注册表 `name=` 分别是 `opencode` / `pi` / `codex`）——`run_harness.py --harness <name>` 可直接调。本机历史已实证可用（codex 0.172.0 / opencode 1.19.6 / Pi 均跑过 SWE-bench pilot）。**先 canary 1 题验模型身份 + 打分出 patch**，再放全量。
>
> **做法（沿用 7-way 的启动/评测/报告管线）**：
> 1. **predict**：复用 `launch_swebench_6x500_any_model.sh` 的 `CONFIGS` 机制 → 扩到 arm7/8/9（每臂 1 个 gw_proxy 端口，参考 arm0-6 的分配规则；端口段不够就申请/复用已释放段——agent 自行判断）；`predictions_ablate_arm<7|8|9>_<run_tag>/`，文件名前缀 = harness 名（`opencode__*.json` / `pi__*.json` / `codex__*.json`）。
> 2. **eval**：复用 `eval_swebench_6x500_any_model.sh` / `eval_ablate_*` 口径（同 500 题 `verified_500_ids.txt`，同 `check.py`，同 timeout 1800，同判分）→ `eval_ablate_arm<7|8|9>_<run_tag>_<harness>.json`。
> 3. **报告**：复用 `run/harness/gen_report_7way.py` → **`gen_report_10way.py`**（把 CONFIGS 扩到 arm0-9，`N_ARMS=10`；arm7-9 的 harness/policy/thinking 列相应填 `opencode/none/—` 等）；输出 **`run/reports/report_harness_10way_<model>_500_<run_tag>_zh.html`**（4 份，每模型一份）+ 同名 summary JSON；核心结论加 arm7/8/9 vs arm4( cline-patched ) / arm5 / arm6 的 Δpp + McNemar；`all_mcnemar` 自然扩到 10 臂 45 对。
> 4. **数字带口径**（模型 / run_tag / N / harness / 语言）；**负结果照写**；infra/空patch 按同口径单列（arm7-9 的 ERROR/ABSENT/空patch(infra)/token 覆盖）。
>
> **要注意（务必先查再动手）**：
> - **opencode 在 v2.4 有 `tools.edit()` 不写文件 bug → 本机锁 v1.19.6**（见 `run_harness.py` 注释）；**确认当前 opencode 版本仍是 1.19.6**（`opencode --version`），不是就换回。
> - **opencode 的 prompt 有特殊处理**（strip GitHub URL + 加「必须编辑现有文件、不要在 /tmp 建文件」的 5 条指令，见 `OpencodeDriver.run`）——沿用，别另改。
> - **codex ≥0.95 只用 Responses API**，gw_proxy 做 `/v1/chat/completions` ↔ Responses 的翻译——确认 gw_proxy 已支持（历史跑过就是支持的）。
> - **Pi 的 print mode (-p)** 是历史上最干净的（JSON event stream，无交互）——沿用。
> - 三个 harness 的 **system prompt / 工具集不同**（这是自变量本身，不要试图对齐）；但要**记录每个 harness 的版本号 + 命令行**进报告脚注（可定位）。
>
> **交付**：4 份 10-way HTML（deepseek / kimi / glm / flash）+ 同名 summary JSON，落 `run/reports/`；`MEMORY_HARNESS.md` 顶部更新 + daily 记录。**qwen 仍待 arm6 收口（不影响本令）**。
>
> **WAITING: 0（立即执行；先 canary 后全量）**。

> ## 🔴 用户令 · 2026-12-27（第二轮）— **排查 deepseek-v4-pro + cline（arm4）结果可疑：看 trace、给结论**
>
> **用户原话**：「另外 deepseek-v4-pro+cline 这个实验结果有点可疑，安排 harness 看下 trace，排查一下。」
>
> **可疑点（已核，供你直接下手）**：
> - **deepseek-v4-pro 的 arm4（cline-patched）Pass@1 = 60.4%（302/500），是 4 个模型里唯一一个 arm4 不是 top-2 的**：flash 67.4%（top1）/ glm 73.0%（top1）/ kimi 74.2%（top2，仅次于 arm2 73.2% 之上）；而 **deepseek 的 arm4 是 7 臂里最低（倒数第 1）**：arm6 89.4% > arm5 80.4% > arm1 63.6% > arm2 62.8% > arm3 62.4% > arm0 61.4% > **arm4 60.4%**。
> - **arm4 的空 patch = 94（500 题）**，是 4 模型 arm4 中最高的（flash 9 / glm 27 / kimi 25）——**约 19% 的题没有任何 patch**；其它臂 deepseek 也有大量空 patch（arm0 67/arm1 61/arm2 45/arm3 59），但 arm4 最高。
> - arm4 的 `token 覆盖 497/500`（缺 3 条 usage）。
>
> **要做的（trace 级排查，结论要可定位）**：
> 1. **trace 在哪**：`/nas_inference/app.e0031982/harness_traces/cline_data_ablate_4_1213_deepseek6x500/`（arm4 的 cline session data）；predict 落盘 `predictions_ablate_4_1213_deepseek6x500/cline-patched__*.json`；eval `eval_ablate_4_1213_deepseek6x500_cline-patched.json`；policy audit `/tmp/cline_policy_*/policy_audit.ndjson`（arm4 应为空）。**先确认这些路径/文件在现网存在**（本地 doc 镜像可能不全）。
> 2. **94 个空 patch 的归因**：逐条看是「模型真没改文件（ability fail）」还是「harness/环境导致（infra）」——参考 `scan_disclosures` 口径（`_quota_blocked` / `_rate_limited` / `_wall_s>=1790` / total_tokens=0）。**给出分类计数**（ability vs infra）。
> 3. **与同模型其它臂对比**：arm4 的 94 空 patch vs arm0-3 的 45-67、「arm4 的 token 用量 1.22B 是否异常（相对同模型 arm0 1.86B/arm1 1.58B 偏低？读 tokens 列核对）」「arm4 的 API calls 42,485 是否异常」；**与其它模型的 arm4 对比**（为什么只有 deepseek 掉）。
> 4. **检查 harness 侧是否有 bug/配置错**：cline-patched 的「patched」是什么 patch（读 `run_single.py` / `run_harness.py` 的 ClineDriver）；arm4 在 1213 是否有 preflight/配置异常（参考 6way 报告的 `policy_audit` 自检：arm4=OK no audit）；**模型身份核验**（抽 ≥3 条 trace 看 `actModeOpenAiModelId` 是否 = deepseek-v4-pro-cloud，参 `scan_model_identity`）。
> 5. **给结论**：是「真结果」还是「可疑/需重跑」；若需重跑 → 给最小重跑集（哪几条）+ 预算/ETA；若是真结果 → 说明为什么 cline 在 deepseek 上特别差（例如 prompt 长度/工具调用/thinking 不兼容等，带 trace 证据）。
>
> **交付**：一份中文 HTML 排查报告，落 **`run/reports/report_harness_cline_deepseekv4pro_arm4_rca_zh.html`**（自包含 HTML）；含 ①可疑点摘要（带数字）②空 patch 分类计数 ③与其它臂/其它模型对比 ④trace 证据（可定位到 case id/文件路径）⑤结论 + 是否需要重跑 + 建议。**同时把结论写进 MEMORY_HARNESS.md 顶部 + daily**。
>
> **取证纪律（不编造）**：每个数字要能追到文件/字段（给路径 + case id）；拿不到就写 `TODO(BLOCKED: 原因)`；**结论分「已证实 / 推断 / 待查」**三档。
>
> **WAITING: 0（立即执行；可与上面 10 臂令并行，先做本排查）**。

> ⚠️ **防再覆盖注记（2026-12-27 12:2x · 第 2 次 re-apply）**：本令 08:12 写入（commit `255ba00e3b`）→ 08:13 被 harness auto-commit `2393d07fb1` 删除 54 行 → 10:15 `06fb06d6f3` 恢复 → 10:16 再被 harness auto-commit `417afe843f` 删除 → **12:2x 第 2 次写回**（本次 commit）。根因：`baize_harness_loop.sh` 的 `git_sync_and_push` 先用 `git reset --mixed origin/main`（不动工作树）再 `git add BAIZE_HARNESS_TASK.md`，把 `.29` 上**陈旧的工作副本**重新提交 → 删掉用户令。**若再被覆盖：请以 git 历史 `255ba00e3b` / `06fb06d6f3` / 本次 commit 为准恢复本段（54 行）。** 本段含两条令：① 10-way 扩 3 臂（arm7=opencode / arm8=Pi / arm9=codex）；② deepseek-v4-pro arm4(cline) 结果可疑 → trace 级 RCA（**先做本排查**）。**WAITING: 0（立即执行）。**

---

> ## 🔴 用户令 · 2026-12-27 — **语言普适性 ablation：把已完成的 5/6 路（TB / deepseek / kimi / glm / flash）合成 1 份 7-way 报告**
>
> **用户原话**：「交付类似 report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html 格式的报告，只不过参考报告是 6way，新报告是 7way」。
>
> **解读**：参考报告 `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html` 是「单模型 · arm0-5 共 6 臂」的 6-way 消融报告（主表：臂 / 配置 / n / resolved / Pass@1 / ERROR / ABSENT / 空patch(infra) / Token 覆盖 / Input·Output·Total tok / API calls / tok/解题 / Mean / Median；外加核心结论 + 归档信息 + selfcheck）。**新报告 = 同款格式的 7-way 版：在 arm0-5 基础上加入 arm6（qiming + 英文 system prompt）→ 共 7 臂**（arm0-6）。
>
> **范围**：语言普适性 ablation 已收口且已交付单路报告的 **5 路** —— TB 2.1（doubao，89 题）/ deepseek-v4-pro（1213）/ kimi-k2.6（1214）/ glm-5.2（1214）/ deepseek-v4-flash（1214）。**qwen3.8-27b 尚未收口（ETA ~12-28/29），本轮 7-way 报告不含 qwen**（待 qwen 收口后按同法补第 6 路）。
>
> **7 臂定义（同一批 500 题 / TB 89 题，与 6way 报告逐字对齐）**：
> | arm | harness | policy | thinking | 说明 |
> |:--:|:--|:--|:--|:--|
> | arm0 | zhulong | none | low | — |
> | arm1 | zhulong | none | medium | — |
> | arm2 | zhulong | policy | low | — |
> | arm3 | zhulong | policy | medium | — |
> | arm4 | cline-patched | none | medium | — |
> | arm5 | qiming | none | none | **qiming 中文（基线）** |
> | **arm6** | **qiming** | **none** | **none** | **qiming 英文（`--lang en`，唯一自变量=system prompt 语言）** |
>
> **数据来源**：
> - arm0-5 = 同组 6way 评测数据（`predictions_ablate_<arm>_<run_tag>/` + `eval_ablate_<arm>_<run_tag>_<harness>.json`），与 6way 报告同批；
> - **arm6 = `predictions_ablate_arm6_<run_tag>_arm6_en/`（或 `..._merged.json`）+ `eval_ablate_arm6_<run_tag>_arm6_en.json`**（run_tag = `1222_<模型>6x500_arm6_en`；TB 组 = `1222_doubao_tb6x89_arm6_en`，走 harbor 框架）；
> - arm6 的 harness 名 = `qiming`（predict 文件名前缀 `qiming__*.json`）。
>
> **做法（复用现有脚本，🚫 另起炉灶）**：
> 1. 复制 `run/harness/gen_report_6way_doubao_pro_500.py` → **`run/harness/gen_report_7way.py`**（或同目录 `gen_report_7way_<model>.py`），把 `CONFIGS` 扩到 7 臂（补 arm6），`N_ARMS=7`；
> 2. arm6 的 `pred_dir` 解析 = `predictions_ablate_arm6_{RUN_TAG}_arm6_en`（或读 `..._merged.json`）；`load_eval` 读 `eval_ablate_arm6_{RUN_TAG}_arm6_en.json`；`harness_name_for(arm6) = "qiming"`；
> 3. **核心结论**加一条 arm6 vs arm5 的语言对比（Δpp + 救回率 + McNemar 配对，可从 `gen_report_arm6_vs_arm5.py` 复用 `mcnemar_exact`）；`all_mcnemar` 自然扩到 7 臂 21 对；
> 4. 输出 = **`run/reports/report_harness_7way_<model>_500_<run_tag>_zh.html`**（5 份，每模型一份）+ 同名 summary JSON；TB 组用 89 题口径（`DENOM=89`，同 `report_harness_6way_doubao_pro_500_1211_doubao6x500_zh.html` 风格另出一份）；
> 5. 报告头部标注：`7-way（arm0-5 + arm6=qiming 英文）· 唯一自变量增量=system prompt 语言`；数字带口径（模型 / run_tag / N / 语言）；
> 6. 负结果照写；arm6 的 ERROR/ABSENT/空patch(infra)/token 覆盖等列与 arm0-5 同口径（`eval_ablate_arm6_*` 的 infra_or_quota 计入 ERROR 列）。
>
> **已确认数据现状（本地 doc 镜像）**：4 份 arm6 merged predictions（deepseek / flash / glm / kimi，各 500 条）已在 `run/harness/swebench_verified_full/predictions_ablate_arm6_*_merged.json`；**arm6 的 eval JSON 不在本地镜像**（仅 `.json.pre` 残留）→ 需在 `.17`/`.29` 现场重新生成/读取；TB 组数据同现网。
>
> **参照文件（格式基准，逐字对齐其版式/表头/列口径）**：
> - `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html`
> - 生成器：`run/harness/gen_report_6way_doubao_pro_500.py`
> - 单路中文对照：`run/reports/report_arm6_en_vs_arm5_1222_*_zh.html`（Δpp / 救回率 / McNemar / 逐题对照）
> - 单路生成器：`run/harness/gen_report_arm6_vs_arm5.py`
>
> **交付**：5 份 7-way HTML（deepseek / kimi / glm / flash / TB-doubao）+ 同名 summary JSON，落 `run/reports/`；`MEMORY_HARNESS.md` 顶部更新 + daily 记录。
>
> **WAITING: 0（立即执行；不阻塞 qwen 收口）**。

> ## 🔴 用户令 · 2026-12-23 — **arm6 六路独立收口：哪路先完成就自行 eval/报告，不互相等待**
>
> **要求**：arm6 共 6 路（SWE 五组 + TB 2.1 doubao）。**每一路 predict 收口后，立即对该路独立 eval + 出报告**（该路 arm6 vs 同组 arm5 中文基线的配对 McNemar + 救回率），🚫 **不需要等其他 5 路收口再统一出报告**。
>
> **改动（相对 12-22 arm6 用户令「收口后统一 eval + 六路报告」）**：
> 1. **收口判据 = 单路收口**（该路 total 到 500 或 89，且该路 infra 已 resume 补齐），不是六路全收口；
> 2. **单路 eval**：该路 arm6 predictions + 同组 arm5 中文基线，配对 McNemar（同 instance_id zh vs en）；
> 3. **单路报告**：单路中文 HTML（arm6 vs arm5 救回率 + McNemar + 逐题对照），落 `run/reports/`；
> 4. 六路各自的单路报告出完后，最后再合成一份六路总表（可选，🚫 不再阻塞单路交付）。
>
> **判据不变**（沿用 12-22 arm6 预注册）：救回率显著 + McNemar p<0.05 ⇒ 语言该组重要；仅 flash 显著 ⇒ flash 特有；多组显著 ⇒ 跨模型普适。TB 组同理（89 题，arm6 vs arm5 配对）。
>
> **收口顺序参考**（不必等）：TB → deepseek → kimi/glm/flash → qwen（最慢，~12-29）。
>
> **WAITING: 0（立即执行，从第一路收口起生效）**。

> ## 🔴 用户令 · 2026-12-22 — **新增 arm6 = qiming + 英文（500 题 × 五组）**
>
> **目的**：在 Phase 10 五组并发评测（arm0-5，arm5=qiming 中文）基础上，新增 arm6 = qiming + 英文 system prompt，检验「语言」在 qiming 臂上的**跨模型普适性**（是否仅 flash 单独成立，还是 glm/kimi/qwen/deepseek 各组都受语言影响）。
>
> **范围**：全部五组 —— deepseek-v4-pro（1213）/ kimi-k2.6（1214）/ glm-5.2（1214）/ deepseek-v4-flash（1214）/ qwen3.8-27b（1214）。
>
> **范围边界（2026-12-23 用户确认）**：arm6 = **5 路 SWE-bench 五组 + 1 路 TB 2.1 + doubao（89 题）**，共 6 路。TB 2.1 走 harbor 框架（`terminalbench.agents.qiming:QimingTB`，89 题），需先给 `QimingTB` 加 `--lang` 选项（复用 qiming CLI 的 `--lang zh|en`，与 SWE-bench `run_qiming_predict.py` 同源），再以 arm6 身份跑 `--lang en`。
>
> **设计（唯一自变量 = system prompt 语言，其余全冻结）**：
> 1. 每组 N=500（`verified_500_ids.txt`），与同组 arm0-5 完全对齐，即各组成 7×500；
> 2. arm6 = qiming harness + `--lang en`（逐字等价翻译，commit 08a3ec3，已核 zh/en 结构逐字一致、无加引导）；
> 3. 其余参数（model / timeout 1800 / maxTurns / check.py / 判分）与同组 arm5（qiming 中文）**逐字一致**；
> 4. arm6 每组 1 个 gw_proxy 端口（9160-9164）；trace 落 `qiming_arm6_sessions_<run_tag>`（NFS，按 run_tag 隔离，与 arm5 trace 不混）。
>
> **执行清单（六路）**：
> | 模型 | arm6 run_tag | 端口 | 原组 arm5 中文 tag |
> |:--|:--|:--|:--|
> | deepseek-v4-pro | `1222_deepseek6x500_arm6_en` | 9160 | 1213_deepseek6x500 |
> | qwen3.8-27b | `1222_qwen3827b6x500_arm6_en` | 9161 | 1214_qwen3827b6x500 |
> | kimi-k2.6-cloud | `1222_kimik266x500_arm6_en` | 9162 | 1214_kimik266x500 |
> | glm-5.2 | `1222_glm526x500_arm6_en` | 9163 | 1214_glm526x500 |
> | deepseek-v4-flash | `1222_deepseekv4flash6x500_arm6_en` | 9164 | 1214_deepseekv4flash6x500 |
> | **doubao（TB 2.1，89 题）** | `1222_doubao_tb6x89_arm6_en` | 9156 | 1219_doubao_tb6x89（arm5 qiming） |
>
> **预注册判据（先写死，跑完不改）**：
> - 每组 arm6 vs 同组 arm5 做 **McNemar 配对检验**（同批 500 题 zh vs en，配对题 = 同 instance_id）；
> - 某组「救回率」（arm5 fail → arm6 pass）显著且 McNemar p<0.05 ⇒ 语言在该组也是重要变量；
> - 仅 flash 显著、其余组不显著 ⇒ 语言是 flash 组特有变量（与 12-22 flash 消融救回率 70% 一致），普适性不成立；
> - 全部/多数组显著 ⇒ 语言是 qiming 臂跨模型的普适变量（结论升级）。
>
> **反作弊**：英文 prompt 逐字等价翻译（🚫 趁机改措辞/加引导）；同一批题 / 同 check.py / 同参数；数字带口径（模型 / run_tag / N / 语言）。
>
> **启动器**：SWE-bench 五组 = `run/harness/launch_qiming_arm6_en.sh`；TB 2.1 = `run/harness/launch_tb_arm6_en.sh`（harbor 框架，需先给 `terminalbench/agents/qiming.py` 加 `--lang` 支持）。均先 canary 1 题验 gw_proxy 路由 + 模型身份 + `--lang en` 生效，通过后放全量。
>
> **TB 2.1 已启动（2026-12-23 09:1x）**：`QimingTB` 已加 `--lang`（`QimingOptions.lang` + `__init__` 解析 + `run()` cmd 透传 `--lang {self._lang}`，默认 zh 兼容 arm5）；canary `adaptive-rejection-sampler` reward=1.0 通过（qiming CLI 命令行 `--lang en` + 英文 prompt 已核）；89 题全量已起（jobs_dir `terminalbench/jobs_arm6_1222_doubao_tb6x89_arm6_en`，端口 9156）。
>
> **交付**：五组 arm6 收口 + eval + 报告（7×500 矩阵 + arm6 vs arm5 逐组配对救回率 + McNemar）。
>
> **WAITING: 0（立即执行）**。

> ## 🔴 用户令 · 2026-12-21 — **qiming prompt 语言消融对照实验（zh vs en）**
>
> **目的**：验证「中文 system prompt 是否 glm/kimi/flash 在 qiming 臂低分的原因」。qiming 已新增 `--lang <zh|en>` 参数（commit `08a3ec3`，默认 zh，内容逐字等价翻译）。
>
> **假设**：若中文 prompt 是主因，英文 prompt 重跑同一批失败题 Pass@1 应显著回升；若不回升，主因是「极简无引导」（与语言无关）。
>
> **前置（先做）**：`run_qiming_predict.py` 加 `--lang` 透传（qiming CLI 的 `--lang zh|en`，默认 zh，环境变量或命令行参数均可）；改完 commit + push，并在 MEMORY 记一行。
>
> **设计（唯一自变量 = prompt 语言，其余全冻结）**：
> 1. **模型**：flash（qiming 41.0% vs arm0-4 64.5%，差异最大）。若显著再扩 glm/kimi。
> 2. **题集**：从 flash arm5 的 `rca_qiming_arm5_3group_20261221.json` 分类里抽 **50 题** = empty patch 25 + eval-error 坏 patch 25（这两类是 harness 抽取失败，最可能被语言改善）。
> 3. **英文重跑**：同一 50 题，`--lang en`，其余参数（model/timeout/max_turns/判分）与中文轮**完全一致**。串行 ~4-5 题/h ⇒ ~10-12h。
> 4. **负对照**：抽 flash arm5 中文下已 pass 的 10 题，也用 `--lang en` 重跑，确认英文不退化。
> 5. **配对比较**：中文 baseline（这 50 题全 fail=0%）vs 英文重跑救回率，McNemar。
>
> **判据（预注册，先写 MEMORY 再跑，跑完不许改）**：
> - 救回率 ≥20% 且 McNemar p<0.05 ⇒ 语言是重要变量；
> - 救回率 <10% ⇒ 语言非主因（主因=极简无引导）；
> - 10-20% ⇒ 次要变量，扩样本；
> - 负对照 10 题 ≥8/10 仍 pass（否则英文本身有损）。
>
> **反作弊**：英文 prompt 逐字等价翻译（🚫 趁机改措辞/加引导）；同一批题/同一 check.py/同参数；数字带口径（模型/题数/run 数/语言）。
>
> **交付**：`reports/report_qiming_lang_ablation_zh.html`（救回率 + McNemar + 逐题对照表）+ 回写 MEMORY/daily。
>
> **WAITING: 0（立即执行）**。

> 📦 用户令（2026-12-21 · 排查 kimi/flash/glm 三组 arm5 qiming 低分根因）· ✅ 已交付（结论：三组 qiming 低分=结构性非 infra；kimi 0 / glm 0 / flash 3 infra）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：qiming 臂与 arm0-4 非同质，跨臂比较需谨慎。

> 📦 用户令（2026-12-20 · RSI-Infra-Bench 对照实验 Arm1/Arm2）· ✅ 已交付（6 臂矩阵 + ETA + GPU 硬阻塞 BLOCKED：需 H200≥130GiB）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

> 📦 用户令（2026-12-20 · 看 qiming trace 给低分原因）· ✅ 已交付（报告 report_qiming_trace_rca_zh.html）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**结论保留**：deepseek 1213 arm5 25.8%=infra（重跑后 80.4%）；glm/kimi/flash arm5=结构性 harness 劣势。

> 📦 用户令（2026-12-19 · TB 2.1 enableBash 重跑）· ✅ 已交付（首轮→重跑 arm0 4.5%→25.8% / arm1 5.6%→32.6% / arm4 25.8%→34.8%）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

> 📦 用户令（2026-12-18 · 排查 1213 qiming 低分根因 + 修口径 + 重跑假 patch）· ✅ 已交付（1213 qiming 重跑后 25.8%→80.4%，全组最高；修口径「非空但 0-token ⇒ infra」已落地）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：`model_patch 非空 且 total_tokens=0 ⇒ 判 infra 失败`。

> 📦 用户令（2026-12-17 · 补 ETA）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。**常驻保留**：ETA 块由 eta_compute.py 持续刷新，证据 manifests/eta_t4_20261217.json。

> ## 🔴 用户令 · 2026-12-16 08:2x — **本机 ops 中继：若不在 → 拉起来**（详见 `MEMORY_HARNESS.md` 顶部）
> 做法见 `MEMORY_HARNESS.md` 顶部一行 · **WAITING: 0**

> 📦 运维指令（2026-12-15 · TB 2.1 zhulong-none RCA）· ✅ 已收口 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-18」节。**结论保留**：TB zhulong-none 低分 = harness 缺陷（TB 容器内 zhulong 无命令工具），非能力失败；enableBash 修复后重跑另计（依赖 SWE 收口）。

---

> 📦 用户令（2026-12-15 · deepseek-v4-pro 换新 key）· ✅ 已执行（key tail4=785e 生效，1213 组恢复并最终 Pass@1 61.4/63.6/62.8/62.4/60.4/80.4%）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-21」节。

---

### 🔴 用户令（2026-12-14 · **次新**）· **修复 TB 组完成数计数 bug（141 是虚高，实际只有 27 task）**

> **用户原话**：「把发现的问题传达给 harness，请他想办法解决」

**问题描述（运维已定位）**：
1. TB doubao 6×89 的「有效数」报了 arm2=141，但 TB 全量只有 89 题——明显虚高。
2. **根因（三层）**：
   - TB 每个 arm 有 **3 个 job 目录**（canary 第 1 轮 11-40、canary 第 2 轮 12-07、全量 13-44），计数时把 3 轮的产物**重复叠加**了。
   - 每个 task 目录里还有多个 json（`result.json`/`log.json`/`config.json` 等），被当成 case 数。
   - 全量那轮（13-44）arm2 实际只跑了 **27 个 task**（89 还没跑完）。

**要求（harness 想办法解决，自主定实现，但要满足判据）**：
1. **TB 完成数 = 去重后的 task id 数**（即 `*__*` 目录数，按 task name 去重），不是 `jobs_arm*/*/*.json` 文件数。
2. **跨轮去重**：canary 的 2 轮（11-40、12-07）和全量轮（13-44）里同一个 task 只算 1 次。判断「有效」的标准 = 该 task 在全量轮（最新 job 目录）里有 `result.json` 且 reward 通过（非 infra）。
3. 这与「有效口径」指令（只报非 infra 空 patch 的有效数）对齐：TB 的「有效数」也应该是「去重后的、通过判分的 task 数」，上限恒为 89，🚫 不许超过 89。
4. 顺带检查 SWE-bench 各组是否也有同类「跨轮/多文件重复计数」问题，若有同样修正（去重键 = arm × case_id）。

**判据（做完自查）**：任何一组的「有效完成数」**绝不能超过该组总题数**（SWE-bench=500、TB=89）。超过即计数 bug，必须修。

**WAITING: 0（立即执行）**。

---

### 🔴 用户令（2026-12-14 · **次新**）· **汇报完成 Case 数口径：只报「有效」Case（已完成且非 infra 空 patch）**

> **用户原话**：「以后汇报各评测完成 Case 数时，只报已完成、且明确非 infra 导致空 patch 的 Case 数吧」

**要求（常驻口径，所有评测汇报适用）**：

1. **汇报各臂/各组的完成 Case 数时，只报「有效完成数」** = 该 case 已产出**非空 patch**，且**不是 infra 导致的空 patch**（即排除了 429/quota 污染、超时、网络/沙箱故障导致的空 patch）。

2. **🚫 不再把「total 文件数」当完成数汇报**——之前 `total/real` 里 total 会混入 429 污染的伪 patch（文件存在但 patch 是空壳），容易虚高。汇报口径统一为 real（= 非空 patch 且非 infra）。

3. **判定标准**：
   - `model_patch` 非空 ⇒ 有效
   - `model_patch` 为空 且 `total_tokens>0` ⇒ **能力失败**（模型真没解出，算完成但不是有效）
   - `model_patch` 为空 且 `total_tokens=0`（或 `_rate_limited`/`_quota_blocked` 标记）⇒ **infra 失败**（不算有效，需重跑）

4. **MEMORY 心跳 / 进度快照 / 报告**里的完成数，一律用「有效完成数」，若要同时给 total 供调试，必须明确标注「其中有效 X / 能力失败 Y / infra Z」，不能让 total 单独冒充进度。

5. 这条与「429 自适应回退」机制配套：infra 空 patch 会进重跑队列，最终收口时有效数应趋近总题数（500/89）。

**WAITING: 0（立即执行）**。从下一轮心跳起生效。

---

### 🔴 用户令（2026-12-14 · **次新**）· **SWE-bench 其余 4 组正式放行（不要停在等确认）**

> **用户原话**：「SWE-bench 其余4组放行」

**要求（明确放行，🚫 不要再停在"等用户拍板"，直接放）**：
1. **qwen3.8-27b / kimi-k2.6-cloud / glm-5.2 / deepseek-v4-flash 这 4 组 SWE-bench 6×500 立即启动**，端口段 + run_tag 按 `experiment_registry.json`（9110-9115 / 9120-9125 / 9130-9135 / 9140-9145）。
2. 每组先 canary（1 题）验 gw_proxy 路由 + 模型身份核验，通过后**直接放 500 全量**，不再等用户逐组确认。
3. 429 自适应回退每组独立启用（per-run_tag 状态，已落地）。
4. 每组启动后在 MEMORY 记一行（run_tag / 端口段 / 起始并发 / canary 结果 / 放量时间）。
5. 与 TB 89 全量、deepseek-v4-pro(1213) 并行跑，端口段已隔离互不冲突。

**WAITING: 0（立即执行，本轮就启动，别拖到"下轮再说"）**。

---

### 🔴 用户令（2026-12-14 · **次新**）· **放 TB 89 全量 + 启动 SWE-bench 其余 4 组**

> **用户原话**：「1. 放 TB 89 全量。2. SWE-bench 其它几个模型实验呢？」

**要求**：

**1. TerminalBench 6×89 放全量**：
- canary 已干净，**立即放 89 题全量**（run_tag `1214_doubao_tb6x89`，端口 9150-9155，模型 doubao-seed-2.0-pro-cloud）。
- 用 `launch_terminalbench_6x89_any_model.sh` 放全量，eval 收口后出中文 HTML 报告（复用精简模板：核心结论 + 主表 + 归档）。

**2. SWE-bench 其余 4 组立即启动**（之前因等分批拍板 + TB 阻塞一直未启）：
- 用通用脚本 `launch_swebench_6x500_any_model.sh` 逐组启动，端口段 + run_tag 按 `experiment_registry.json`：
  | 模型 | 端口段 | run_tag |
  |:--|:--|:--|
  | qwen3.8-27b | 9110-9115 | 1214_qwen3827b6x500 |
  | kimi-k2.6-cloud | 9120-9125 | 1214_kimik266x500 |
  | glm-5.2 | 9130-9135 | 1214_glm526x500 |
  | deepseek-v4-flash | 9140-9145 | 1214_deepseekv4flash6x500 |
- 每组先 canary（1 题）验证 gw_proxy 路由 + 模型身份核验（model id 正确），通过后放 500 全量。
- **429 自适应回退**（已落地的机制）每组独立启用：按 run_tag 分状态，429 降并发/暂停、clean 爬坡找饱和点、infra 空 patch 标记重跑。

**3. 并发 / 资源**：
- 内存充裕（单组 ~6GB，全开 ~30GB，可用 437GB），**可并行启动，不必分批**。
- 端口段已隔离（9110-9155 各 6 端口），互不冲突。
- 当前 deepseek-v4-pro（1213，9100-9105）仍在跑，不要停、不要占它端口。

**4. 顺序建议**：TB 89 全量先放（canary 已过，最快收口），然后 4 组 SWE-bench 依次 canary + 放量。qwen/kimi/glm 是全新 key 无历史 429 包袱，可先启；deepseek-v4-flash 历史 429 最重，放最后或单独观察。

**WAITING: 0（立即执行）**。每启动一组，在 MEMORY 记一行（run_tag / 端口段 / 起始并发 / canary 结果 / 放量时间），供巡检。

---

### 🔴 用户令（2026-12-14 · **次新**）· **报告精简规范：消融报告只保留 4 部分，删除冗余表格**

> **用户原话**：「给 harness 明确指令」（针对 6way 报告表格被反复加回、覆盖的问题）

**要求（常驻，适用于所有 SWE-bench 消融报告，含 6way/10way 及后续任意模型复跑）**：

1. **消融报告（如 `report_harness_*way_*.html`）只保留以下 4 部分，其余表格一律删除：**
   - ① 标题 + meta 摘要行（生成时间/模型/run_tag/N/清单 sha256/臂构成）
   - ② Policy 配置动态校验（防再犯机制①，单行 selfcheck，非表格）
   - ③ 核心结论（每条同时给出评分差 + token 用量对比，如「medium 评分低 3.6pp、token 增 73.1%」）
   - ④ 主表（各臂 Pass@1 + Token 成本）+ 归档信息

2. **🚫 必须删除的冗余表格/章节**（这些信息仍保留在 summary JSON 里，不丢失，只是不进人读 HTML）：
   - 模型身份核验表
   - McNemar 配对检验（关键对比）表
   - McNemar 全量两两对比表
   - 空 patch 扫描表
   - 口径风险披露
   - eval 超时单列表
   - 429 / quota-blocked 单列表
   - Token 去重自检表

3. **核心结论措辞规范**：每条结论必须同时写「评分差（pp）+ token 用量差（省/增 %）」，不能只给评分或只给 token。token 更少说「省 X%」，更多说「增 X%」，不说「差」。

4. **🚫 不要再把这套完整表格加回报告**。之前 `gen_report_6way_doubao_pro_500.py` 的简化改动被 harness 的 commit `499730f0e3` 覆盖回滚了，导致表格又出现。以后**报告脚本只做数据口径修正（如 qiming pred_dir 路径修复），不做「恢复冗余表格」这类反向改动**；若你认为某个被删表格是必要的，先在 MEMORY 记一行理由，不要直接加回。

5. **适用范围**：本条是常驻规范，后续 deepseek/glm/kimi/qwen/TerminalBench 的报告生成脚本一律遵循（脚本可复用 `gen_report_6way_doubao_pro_500.py` 的精简模板）。

**WAITING: 0（立即执行）**。本轮先把 `gen_report_6way_doubao_pro_500.py` 与 `gen_report_10way_doubao_pro_100.py` 都对齐到上面 4 部分精简结构，并 commit+push（用 `git add -- <明确路径>`，只加本线文件）。

---

> 📦 用户令（2026-12-14 · TerminalBench 三阻塞已拍板：TB=89 题 / 6 臂同构 / 立即写脚本）· ✅ 已交付（TB 全量已收口并出报告）→ 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

---

### 🔴 用户令（2026-12-14 · **次新**）· **设计并落地 429 自适应回退机制：降到最优并发、标记 infra 空 patch 重跑**

> **用户原话**（三段合并）：
> 1. 「在白天所有的 key 都可能 429，这就需要 harness 设计一个回退机制：遇到 429 就降低并发甚至暂停一段时间，并且标记这个 case 是 infra 导致的空 patch 需要重跑。」
> 2. 「同时，如果 429 一段时间不出现，就加大并发，直到找到一个最后的并发配置。」
> 3. 「直到找到一个最优（而非最后）的并发配置。总归目标是这组实验尽快成功完结。」

**需求（硬性）**：

**A. 429 回退（降 + 暂停）**：
1. 遇到 429 ⇒ **立即降并发**（减半，最低 1）；若降完仍持续 429，**暂停一段时间**（如 5-10 分钟冷却，期间不升、甚至降到 0 等重试）。
2. 回退要**按模型组独立**——不同模型 key 的 429 是独立的（deepseek 系列最重、doubao 最轻），不能用一个全局状态互相污染。每组（run_tag）一个独立的并发状态文件。

**B. 标记 infra 空 patch 需重跑**：
3. 429 / quota 导致的空 patch，必须标记为 `infra`（非能力），并进**重跑队列**。现有 `_rate_limited` / `_quota_blocked` 标记 + `scan_empty_patches` 已有雏形，但要确保：429 命中的 case 在报告里单列为 infra、且被重跑，🚫 不当成能力失败。

**C. 429 消失 → 加大并发，直到找到【最优】并发**：
4. 连续一段时间无 429（clean 窗口）⇒ **逐步 +1 爬坡**。
5. **「最优」而非「最后」**：不能简单地在「429 就降、不 429 就升」之间震荡停在某个值。要有**主动探测**：稳定在当前并发一段时间后，试探 +1；若 clean 则保持并继续爬，若立刻 429 则**回落并把这个点记为「本时段饱和点」**，锁住不再盲目试探，直到时段/条件变化。目标是找到「再加就 429、减了浪费吞吐」的临界稳定点。
6. 时段自适应：白天（工作时段）key 被同事抢、429 多，上限要保守；夜间/周末可激进。沿用 `adaptive_concurrency.py` 的 work/off 时段框架，但要把「全局单状态」改成「按 run_tag 分状态」。

**D. 目标**：每组实验**尽快成功完结**——不是"省 token"，是"吞吐最大且不翻车"。判据：一组 500 题在最优并发下的墙钟时间最短，且 infra 空 patch（429 污染）占比可控、能全部重跑补齐。

**E. 防伪 / 防误伤**：
- 🚫 不把 429 污染的空 patch 当能力失败写进 Pass@1 结论；必须 infra 单列 + 重跑。
- 🚫 状态文件、429 计数、并发调整历史都要落盘（manifests/ 或 NFS），可追溯，不许"凭感觉"调并发。
- ✅ 允许实现方式自主（爬山探测 / 二分 / 探针），但要能证明「找到的是最优，不是震荡后的偶然值」——即给出「在当前并发下 clean 持续 X 分钟、+1 立刻 429、-1 浪费」的观测记录。

**WAITING: 0（立即执行）**。先设计策略（写进 MEMORY），再改脚本落地，用当前 deepseek-v4-pro 组（1213 正在跑、429 最重）作为验证对象。

---

### 🔴 用户令（2026-12-14 · **次新**）· **并发多组评测框架（已搭好，harness 按注册表看护/启动）**

> **用户原话**：「好的 搭建并发多组评测框架」

**框架已由运维搭好，harness 按以下机制使用（不要另起炉灶）**：

**1. key 存储（已就绪）**：
- `~/.cline/data/settings/model_keys.json`（非 repo，权限 600），含 5 个模型的 key + upstream：
  doubao-seed-2.0-pro-cloud / deepseek-v4-flash / glm-5.2 / kimi-k2.6-cloud / qwen3.8-27b。
- 🚫 key 绝不入 git / 任务书 / MEMORY / 报告。launch 脚本自动从这里按模型名读 key。

**2. 通用 launch 脚本（已就绪）**：
- `run/harness/launch_swebench_6x500_any_model.sh <MODEL> [PORT_BASE] [RUN_TAG]`
- 一套脚本跑「任意模型 × SWE-bench 500 × 6 臂」，参数化端口段 + run_tag + trace 隔离。
- 子命令：`status` / `stop` / `preflight`（后接 PORT_BASE RUN_TAG）。
- 6 臂配置固定：arm0/1 zhulong 无policy low/medium、arm2/3 zhulong-policy low/medium、arm4 cline-patched medium、arm5 qiming。

**3. 端口段规划（多组并发隔离，见 experiment_registry.json）**：
- 9100-9105：deepseek-v4-pro（1213 在跑，跑完释放）
- 9110-9115：qwen3.8-27b
- 9120-9125：kimi-k2.6-cloud
- 9130-9135：glm-5.2
- 9140-9145：deepseek-v4-flash（429 最严重，放最后/错峰）
- 9150-9155：doubao（TerminalBench 2.1）
- 注册表：`run/harness/experiment_registry.json`（单一事实源）。

**4. 待启动的 5 组实验（用户 2026-12-14 已给 key，全部验证 HTTP 200）**：
1. SWE-bench 6×500 + deepseek-v4-flash（端口 9140，run_tag 1214_deepseekv4flash6x500）
2. SWE-bench 6×500 + glm-5.2（端口 9130，1214_glm526x500）
3. SWE-bench 6×500 + kimi-k2.6-cloud（端口 9120，1214_kimik266x500）
4. SWE-bench 6×500 + qwen3.8-27b（端口 9110，1214_qwen3827b6x500）
5. TerminalBench2.1 6×82 + doubao-pro（端口 9150，1214_doubao_tb6x82）—— 评测集不同，需单独 launcher/eval 流程。

**5. 内存约束**：可用内存 441G 偏紧。不建议 5 组同时全开，分 2 批错峰（每批 2-3 组）。deepseek 系列 429 最重，放最后。

**harness 本轮动作**：
1. 先读 `experiment_registry.json` + `launch_swebench_6x500_any_model.sh`，确认理解框架。
2. 当前 deepseek-v4-pro（1213）仍在跑，**不要停它**（等它收口）。
3. TerminalBench 那组需要你先评估现有 `terminalbench/` 目录的评测流程，确认 6×82 怎么接（它不走 SWE-bench 的 run_verified_full.py）。
4. 给用户一个「分批启动建议」+ TerminalBench 组的启动方案，等用户拍板后再实际启动（本轮先不要擅自启动，避免内存/端口冲突）。

**WAITING: 0（立即执行）**。

---

### 🔴🔴 用户令（2026-12-13 · **次高优先 · 立即执行**）· **换模型复跑：SWE-bench Verified 6×500 → DeepSeek-V4-Pro-Cloud**

> **用户原话**：「harness：1.确保前一个实验的数据已经妥善保存。2.开启新实验，仍然是 SWE-bench Verified 6×500，但模型换成 DeepSeek-V4-Pro-Cloud.」

#### 一、先做数据保全核验（未通过不得启动新实验）

```bash
cd /nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness
python3 verify_preserve_1211_doubao6x500.py --write
```

- 判据：输出 `VERDICT=PRESERVED`（缺项会逐条列出 predictions / eval json / summary / HTML / tar.gz / archive manifest / qiming sessions）
- 期望值（MEMORY wake1877 记录）：trace 包 `traces_1211_doubao6x500.tar.gz` ≈133.7MB、sha256 前缀 `f3a52662`；summary json ≈1.10MB；中文 HTML ≈19.7KB
- 缺项 ⇒ **就地补齐**（重跑 `archive_traces_by_runtag.py` / 重跑 `gen_report`），并保证 `run/harness/reports/preservation_1211_doubao6x500.json` 落地且 `verdict=PRESERVED`
- 🚫 **禁止删除/覆盖** `predictions_ablate_*_1211_doubao6x500`、`eval_ablate_*_1211_doubao6x500_*.json`、trace 包；新实验一律用新 `run_tag`
- MEMORY 记一行：「1211_doubao6x500 保全核验 PRESERVED + tar sha256」

#### 二、启动新实验（协议不变，唯一自变量 = 模型）

| 项 | 值 |
|:--|:--|
| 数据集 | SWE-bench Verified **500 题**（`swebench_verified_full/verified_500_ids.txt`） |
| 臂数 | **6 臂**（zhulong policy×thinking 4 + cline-patched + qiming），与 1211 轮完全一致 |
| 模型 | **`deepseek-v4-pro-cloud`**（唯一变量；网关 `http://agi-gateway.cxmt.com/cloud`） |
| run_tag | **`1213_deepseek6x500`**（日期令） |
| 新脚本 | `canary_deepseek_6x500.sh` / `launch_deepseek_6x500.sh` / `eval_deepseek_6x500.sh`（与 doubao 版逐字同构，仅模型/run_tag/key 读取不同） |

**2.0 key 就位（🚫 不入库）**
- 优先读 `~/.cline/data/settings/providers.json` 中 model=`deepseek-v4-pro-cloud`（或任一 `deepseek*`）provider 的 `apiKey`；没有则 `export DEEPSEEK_API_KEY=...`
- 三份脚本会自动读；读不到直接 ABORT。日志/报告/MEMORY 只允许出现「key 长度=N」，🚫 不写 key 明文

**2.1 canary（每臂 1 题，必须过；不过不得放量）**
```bash
bash canary_deepseek_6x500.sh
bash canary_deepseek_6x500.sh status
```
判据（缺一即停）：
1. 6 臂各产出 1 条 prediction（arm5 → `predictions_ablate_arm5_1213_deepseek6x500/`）
2. **身份核验**：arm0-4 的 trace/meta `modelInfo.id` == `deepseek-v4-pro-cloud`；arm5 meta model == `qiming-deepseek-v4-pro-cloud`
3. 🚫 任一臂回退到 doubao / glm / 其他 cloud model ⇒ **整批作废**，先修 providers.json / globalState / gw_proxy
4. policy 臂 audit 有 deny；无 policy 臂 audit=0（沿用旧 canary 判据）

**2.2 preflight + 全量起跑**
```bash
bash launch_deepseek_6x500.sh preflight
bash launch_deepseek_6x500.sh            # 6 臂 × 500
bash launch_deepseek_6x500.sh status
```
- 产物 `run/harness/reports/config_hash_1213_deepseek6x500.json`，其中 `model` 必须是 `deepseek-v4-pro-cloud`、`run_tag` 必须是 `1213_deepseek6x500`；不符视为未绑定，不得出分
- 429：六臂全 0 才可考虑放大并发；出现 429 先记录并观察，不得隐瞒

**2.3 eval + 报告**
```bash
bash eval_deepseek_6x500.sh
```
全 6 份 eval json 齐后自动生成（脚本已按 deepseek 口径参数化）：
- `run/reports/report_harness_6way_deepseek_v4_pro_500_1213_deepseek6x500_zh.html`
- `run/harness/reports/ablation_6way_deepseek_v4_pro_500_1213_deepseek6x500_summary.json`

报告必须沿用 §六 三段披露（分段并发 / eval 超时单列 / 429-quota 单列），并**新增「模型身份核验」节**：每臂抽 ≥3 条 trace 显示 `modelInfo.id=deepseek-v4-pro-cloud`。

#### 三、交付与纪律

- 收口时给：6 臂 Pass@1 / token、timeout 与 quota 单列、trace 归档路径 + sha256 + 大小、报告路径
- 与 1211 doubao 轮只作**跨模型对照**，🚫 不得说成同口径提升；负结果照写
- key 缺失 / 网关不通 / 持续 429 / 模型回退 ⇒ 记 `infra`（铁律2）+ `BLOCKED: <具体项>`，🚫 不伪造分数、🚫 私自降级成本地模型
- 旧实验目录全程只读；新实验全部落 `*_1213_deepseek6x500`

---

> 📦 用户令（2026-12-12 · 方案 A：把 arm2/3/4 的并发回收给 arm0/1/5）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-15」节（原文未改）

---

> 📦 用户令（2026-12-11 · run_tag 带日期 + 10臂→6臂重启）· ✅ 已交付 → 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-17」节。**常驻保留**：① run_tag 必须带日期前缀 `MMDD_<实验名>`；② 评测为 6 臂（zhulong policy×thinking 4 + cline-patched + qiming）。


> 📦 12-11 已交付令原文（trace 核验 22:35 / ETA 22:15 / trace 核验报告 / 抽样核验 trace / trace 隔离 / 检查 policy / 验证 qiming trace / 启动 10×500 / trace 迁 NFS）· ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12（12-11 已交付令原文）」节。
> 📦 12-10 已交付令原文（报 ETA+正确性验证 / 「真真切切已修复」追问 / 周会事故复盘 / policy RCA / 修复 policy+重跑 10×100）· ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-12（12-10 已交付令原文）」节。
> 📦 2026-12-06 ~ 2026-12-05 用户令（冻结100清单 / 缩范围 / 929 question / 9×100数据保存）· ✅ 均已执行 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。

> 📦 历史用户令（2026-11-29 ~ 2026-12-04）· 原文已归档 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-06」节。

> 📦 2026-11-18 ~ 11-20 用户令（harness 解冻 / OOM 灰度重启 / CPU 限制 / 报告重写 / MM 评测停 / MM 容器）· ✅ 均已闭环 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**护栏**：docker eval mem128g/cpu16 · predict ulimit+nice19+OMP≤8 · guard 常开。

> 🧹 **2026-11-15 用户令 · 本任务书已做「去禁令化」清理**：删除限制探索与创造力的禁令，保留全部**防伪底线**（不编造数字、infra≠能力、判据不放宽）。判断标准只有一条：**这条约束是为了「防止说谎」还是「防止尝试」？** 前者保留，后者删除。**默认立场：你有权自主决定排查路径、复现手段与修复方案。**

### 🧭 工作约定（常驻 · 中性表述，替代旧「收尾铁律／体积规程／归档纪律／报告纪律」四段）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 →
   `git add <本线文件>`（**不用 `-A`**，共享副本上别把别线在途改动卷进提交）→ `commit + push` →
   `git status -sb` 应干净、`git log -1` 时间戳 = 本轮。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 为硬上限）；超了就把**已闭合**的段落原文搬进本线
   `ARCHIVE_*.md`、留 1 行指针。**尚未交付的运维令留在正文**，搬完当轮继续把它做完。
3. **报告**：默认不新开文件——维护本线既定的固定报告（原地覆盖）（本线现有：`reports/report_harness_glm53_7way_swebench_tb_zh.html`、`reports/report_harness_cline_special_zh.html`、`run/harness/gen_report_glm53_7way.py`、`run/harness/gen_cline_special.py`）；
   只有**用户点名**或**里程碑**才新增，文件名写里程碑；产物一律落 `reports/`。
   **🔴 `reports/` 只放人读 HTML（2026-11-14 用户令）**：机器逐轮中间产物（`*_<YYYYMMDD>_<HHMM>.json/.log/.txt` 快照、逐题证据、harbor 原始日志）**一律写 `run/harness/terminalbench/manifests/` 与 `traces/`，两处均已 .gitignore**。
   事故复盘：`tb21_cline_quota_rerun_<tag>.json` 曾逐轮写进 `reports/`，随自动提交累积 **27 个 × 1.3k 行**（首犯 `c63912b22` R2391 2026-11-13 19:13），2026-11-14 已 `git rm` 全清。
   提交前自查：`git status --porcelain` 里**不许出现** `reports/` 下的 .json/.log/.txt；`git check-ignore -v <file>` 应命中。
4. **边界**：只写本线文件与目录；跨线需要改动时先在自己的 MEMORY 里记一行，再交给对应线。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。

### 📌 常驻 · 论文观察日报（research 线产出 · 2026-11-07 用户令）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 更新：每日 06:00 / 18:00（本地时区）。每期含「对各线的可执行建议」节，覆盖 pretrain / vision / harness / data / zhulong / designflow。
> 用法：每次唤醒 `git pull` 后先看索引最新一期；若「本线建议」有相关条目 -> 纳入本轮计划，并在心跳注明「来自 research 日报 <日期>」；无相关条目则忽略，不影响既有排期。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

> 📦 §运维令·2026-11-07 15:2x / 10-30 22:2x / 11-19 08:2x / 11-18 10:3x / 11-12~17 / 11-07 08:1x / 11-06 22:4x · ✅ 均已交付 → ARCHIVE_OPERATOR_HARNESS.md 各对应节。

> 📦 历史已闭合指针（10-28 ~ 11-06）→ ARCHIVE。

### 🚀 常驻自检（CPU + 内存）· 源自 2026-11-02 / 10-30 用户令 · 最高优先
- 每次唤醒首事：`ps -eo pid=,ppid=,pcpu=,rss=,args=` 检查本线评测进程。
- **CPU**：单进程 `%cpu>8000%` → kill；整机 CPU busy>80% → kill 最高 CPU 本线进程。容器内用 `sudo kill -9` 或 `docker kill`。
- **内存**：单进程 RSS>50GB → kill -9 整棵失控进程树。特别警惕 `partitions(`、`list(...)`、无界 `pytest`。
- 杀掉后果：eval 题重新 eval，predict 题重新 predict。只清本线，🚫 不碰 S1/vision/data/zhulong。
- 原文见 ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。

### 🛡️ 常驻自检（policy 配置 · 周会红队复核）· 源自 2026-12-10 用户令 · 最高优先
- **出报告 / 周会前 24h**：随机抽 2 臂 × 2 case，人工在 trace（`/tmp/*_policy_*/policy_audit.ndjson` + predict log）里找反例。
- 检查项：①宣称有 policy 的臂 → audit 有 `plugin.ready` + `deny`？②宣称无 policy 的臂 → 无 audit 文件？③同一 case 的 trace 里 tool+decision 与报告一致？
- 找到反例 → 撤回报告，修复后重跑。判定「policy 已生效」唯一证据 = audit 中 `plugin.ready` + deny 计数（🚫 不以 env 存在为据）。
- 起臂/eval 前跑 `bash harness/launch_doubao_10x100.sh preflight`（或 `bash harness/preflight_policy_check.sh`），FAIL 即 ABORT。

> 📦 §运维令·2026-10-28（SWE-bench Verified 全量 500）· ✅ 已完成。
> 📄 **报告格式常驻规程**：所有报告一律用中文 HTML（单文件自包含、无外链/CDN）；🚫 不用 .md/.pdf/纯文本。

> 📦 历史已闭合指针（10-16 ~ 10-24）+ 运维总则（10-18 禁令清理）+ 运维规程（10-06 归档）+ 运维口径（10-05 代理）· ✅ 均已闭合 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-08 23:2x」节。**关键常驻**：① 外网命令须显式带 proxy（P=http://172.19.92.25:13128）；② 装包用 --target 或独立 venv，🚫 不动共享 py310 env。

## 📊 进度快照（每次唤醒必须更新，供远程巡检）

> 固定格式写在 `MEMORY_HARNESS.md` 最顶部，便于运维一条命令读到全局状态。

```
PHASE:        <当前阶段>
已完成:       <阶段清单>
当前动作:     <本次唤醒在做什么>
下一步:       <下次唤醒要做什么>
阻塞:         <无 / 具体阻塞 + 需要运维做什么>
ERROR_COUNT:  <n>
```

⚠️ `WAITING` 只写在 `MEMORY_HARNESS.md` 的顶部单独一行
（`baize_harness_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它来决定睡眠时长）。
绝不要在正文、快照或流水里再出现以 `WAITING:` 开头的行 —— 否则会误触发 30 分钟长睡。

运维巡检方式：外部运维 `git pull` 读 `MEMORY_HARNESS.md` 顶部 + `harness/` 下的报告即可，不需要登录服务器。

---

## 0. 任务概述

目的：横向理解「agent harness」这一类系统 —— 它们的工程实现差异，以及它们在真实软件工程任务上的能力差异。

| 线 | 内容 | 产出 |
|:--|:--|:--|
| H-B | 源码分析（从 cline 开始） | `harness/<name>_SOURCE_ANALYSIS.html`（自包含） |
| H-A | SWE-bench 横评（cline / opencode / deepseek harness 等） | `harness/SWEBENCH_COMPARE.html` + 结果表 |

代码位置：`/nas_train/app.e0031982/harness/`

> 📦 🔍 既有同类研究线（2026-10-02 勘察，已闭合）→ ARCHIVE_OPERATOR_HARNESS.md；`/nas_train/app.e0031982/harness/` 下 9 月线产物作纯输入复用，loop.sh 已停不重启。需要时再读。

---

## 1. H-A —— SWE-bench 横评

### 1.1 🔴 第 0 步（必做，先做）：可行性核查

在跑任何评测之前，逐条查清并报给运维：

| # | 查什么 | 怎么查 |
|:--|:--|:--|
| 1 | `harness/` 下有哪些 harness、各自版本 / 形态（CLI？插件？）| `ls -la` + 各自 `README` / `package.json` / `pyproject.toml` |
| 2 | 每个 harness 怎么启动、接什么模型（是否要 API key、能否接本地模型）| 读文档 + 试 `--help` |
| 3 | 模型可用性：本机能调哪些模型？（DeepSeek API？本地 vLLM？）| 实测一次最小调用 |
| 4 | SWE-bench 数据集：能否取到？取哪个子集？ | ⚠️ **现行口径 = SWE-bench Verified 500 题（不是 Lite 300）**；见 §用户令·2026-11-06 22:4x |
| 5 | 评测容器 / 沙箱：见下方「§1.1-bis 无 Docker 路线」 | `docker info`；不可用就按 §1.1-bis 改道 |
| 6 | 磁盘/时长预估：跑 N 条大概要多久、多少磁盘 | 按单条实测反推 |

🚫 第 0 步没通过之前，不许"假装跑了"或"用其他指标冒充 SWE-bench" —— 如实报告阻塞。

> 📦 §1.1-bis 无 Docker 路线 + 连通性测试 + sb-cli 合规 + 路线优先级 已归档 → run/ARCHIVE_OPERATOR_HARNESS.md；结论：R1 unshare 沙箱路线已选定并实现，2100 条评测已完成，pypi/内网镜像可用，docker 不可用。需要时再读。

### 1.2 评测设计（核查通过后）
