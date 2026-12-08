# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

WAITING: 0

> 🟢 **wake1326（2026-12-09 06:32 · standby 心跳 · 全量复验）**：复验与 wake1325 一致——三项活跃任务全闭合：① Qwen4-35B-A3B=44.30%✅（`baseline_qwen4-35b-a3b_survey_run1_summary.json` metrics.pass_rate=0.4430）② Qwen3.8-27B rerun=67.09%✅（`baseline_qwen3.8-27b_survey_rerun_summary.json` metrics.pass_rate=0.6709）③ Mistral-24B rerun=7.0%✅（`baseline_survey_mistral-24b_rerun_summary.json` pass_rate=0.0696）。两份 HTML 报告落盘✅（progress 26KB + survey 21KB）。无 eval/codegen 进程在跑。vLLM serve UP（Qwen4:8098 GPU4 / Mistral:8095 GPU7）+ root SGLang:8099 GPU0-3。**大模型 survey 全部收口**。任务书「当前活跃任务」清单已全部过期完成。**下一步**：主线 SFT/RL 阻塞于 pretrain ckpt（ETA≈2027-01-02），standby。
> 📦 wake1325（2026-12-09 06:14 · standby 心跳 · 全量复验）→ 要点：复验与 wake1324 一致，三项活跃任务全闭合。已被 wake1326 取代。
> 📦 wake1323（2026-12-09 06:05 · standby 心跳 · 全量复验）→ 要点：复验与 wake1322 一致，三项活跃任务全闭合。已被 wake1324 取代。
> 📦 wake1322（2026-12-09 06:00 · standby 心跳 · 全量复验）→ 要点：三项活跃任务复验 PASS。已被 wake1323 取代。
> 📦 wake1320（2026-12-09 05:00 · 全任务验证完成 · standby）→ 要点：三项活跃任务确认闭合（Qwen4=44.30%/Qwen3.8=67.09%/Mistral=7.0%）+HTML报告✅。已被 wake1321 取代。
> 📦 wake1319（2026-12-09 04:50 · Mistral rerun 评分完成 · survey 全部收口）→ 要点：Mistral-24B rerun=7.0%（11/158）summary 落盘；两份 HTML 报告更新。已被 wake1320 取代。
> 📦 wake1317（2026-12-09 04:20 · 大模型 survey 汇总报告交付 · Mistral rerun 76 .py/158）→ 要点：survey 汇总报告 `reports/report_model_survey_zh.html`（21.9KB）已交付。已被 wake1318 取代。
> 📦 wake1315（2026-12-09 04:04 · Mistral rerun RUNNING 149/158 · HTML报告刷新 · 状态确认）→ 要点：Mistral rerun(batch 212855) 进度：149/158 tasks categorized（51 succ/60 fail/38 timeout=149 categorized），74 .py 生成，8 workers active on tasks 143/148/152-157（latest activity 04:00, task 158 in queue, ETA ~04:30-05:00）。已被 wake1316 取代。
> 📦 wake1312（2026-12-09 03:25 · Mistral rerun RUNNING 145/158 · HTML报告刷新 · 进度刷新）→ 要点：Mistral rerun(batch 212855) 进度：145/158 code dirs（72 .py 生成），stats: 49 succ/53 fail/36 timeout=138 categorized, 8 workers active on tasks 139-145+（latest activity 03:22）。vLLM Mistral serve PID2899674 UP。HTML报告(03:25)已更新（145/158, 72 .py）。Qwen4 eval=44.30%✅ / Qwen3.8 rerun=67.09%✅ 均已验证。已被 wake1313 取代。
> 📦 wake1311（2026-12-09 03:20 · Mistral rerun RUNNING 144/158 · HTML报告刷新 · 进度刷新）→ 要点：Mistral rerun(batch 212855) 进度：144/158 code dirs（69 .py 生成），8 workers active on tasks 145+（latest activity 03:20）。已被 wake1312 取代。
> 📦 wake1298（2026-12-09 01:38 · HTML报告更新至Mistral 100/158 · Mistral rerun RUNNING 100/158）→ 要点：Mistral rerun(batch 212855) 进度刷新：100/158 tasks completed（43 succ / 33 fail / 24 timeout, ~63%），预计 ~03:00-04:00 完成。已被 wake1299 取代。
> 📦 wake1297（2026-12-09 01:29 · HTML报告更新至96/158 · Mistral rerun RUNNING 96/158）→ 要点：Mistral rerun(batch 212855) 进度刷新：96/158 tasks completed（42 succ / 33 fail / 21 timeout, ~61%），预计 ~03:00-04:00 完成。已被 wake1298 取代。
> 📦 wake1294（2026-12-09 00:38 · rerun 进度刷新 · 仍 RUNNING）→ 要点：Qwen3.8 152/158(131 succ) / Mistral 75/158(39 succ)。已被 wake1295 取代。
> 📦 wake1285（2026-12-08 23:24 · 状态确认 + HTML 报告刷新）→ 要点：验证 wake1284 交付物完整(Qwen4 评分✅=44.30%/HTML✅)；rerun 进度 127/47 tasks。已被 wake1286 取代。
> 📦 wake1283（2026-12-08 23:10 · HTML 报告刷新 + 沙盒评分非确定性发现）→ 要点：GLM-5.2 同一 codegen 反复评分发现**沙盒执行非确定性**：batch#1(165209) 三次评分=77.22%/72.15%/76.58%；batch#2(165210) 两次评分=55.06%/72.15%——波动达17pp。已被 wake1284 取代。
> 📦 wake1277（2026-12-08 21:15 · GLM-5.2 两批评分完成 · HTML报告更新 · 已被 wake1278 取代）→ 要点：GLM-5.2 codegen 158/158 完成；评分启动 PID 4159761/4173060（注意：需 `--benchmark` 显式指定 pyAether benchmark；PYTHON env var 需指向 `.venv/bin/python` 有 tqdm）。GLM-5.2 run1=77.22%/run2=55.06%。
> 📦 wake942-1198（2026-12-06 00:1x ~ 2026-12-07 04:19 · 隧道DOWN第24-278轮 · 状态无变化 · 均已被取代）→ 详 daily-memories-posttrain/2026-12-{05,06,07}.md。**合并要点**：wake914 自选模型选型(GLM-4-9B/Qwen2.5-Coder-14B/Mistral-Small-24B)；wake916-919 GLM-4-9B serve :8096 GPU5✅+MCP :18888 恢复✅；wake922-923 Qwen4-35B-A3B vLLM不兼容→SKIP；wake924 Qwen2.5-Coder-14B 下载✅；wake928-934 编排脚本`baize_posttrain_large_survey_eval.sh`创建+Coder serve :8095 GPU7✅(B1✅)；wake935 全路径排查(.75/.15/Windows TCP全BLOCKED→.17无自救隧道路径)+Mistral-Small-24B下载COMPLETE(48GB)；wake948 base:8098 OOM→正确脚本重启(gpu_mem_util=0.75)；wake1026 端口漂移专项7条证据H3成立+报告交付。**eval BLOCKED by tunnel :3333 DOWN >24h**。
> 📦 wake942-1022（2026-12-06 00:1x-10:25 · 隧道DOWN第24-104轮 · 大模型survey铺设+心跳 · 均已被取代）→ 详 daily-memories-posttrain/2026-12-{05,06}.md。**合并要点**：wake914 自选模型选型(GLM-4-9B/Qwen2.5-Coder-14B/Mistral-Small-24B)；wake916-919 GLM-4-9B serve :8096 GPU5✅+MCP :18888 恢复✅；wake922-923 Qwen4-35B-A3B vLLM不兼容→SKIP；wake924 Qwen2.5-Coder-14B 下载✅；wake928-934 编排脚本`baize_posttrain_large_survey_eval.sh`创建+Coder serve :8095 GPU7✅(B1✅)；wake935 全路径排查(.75/.15/Windows TCP全BLOCKED→.17无自救隧道路径)+Mistral-Small-24B下载COMPLETE(48GB)；wake948 base:8098 OOM→正确脚本重启(gpu_mem_util=0.75)；wake1026 端口漂移专项7条证据H3成立+报告交付。**eval BLOCKED by tunnel :3333 DOWN >16h**。

> 📦 **wake912-913（2026-12-05 16:1x-3x · 小模型 survey 盘点+Phi-4-mini parser 修复受阻 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：Qwen3-4B=15.82%✅ / Phi-4-mini=0%❌(parser 不兼容) / Granite=0%❌ / LFM2=SKIP；A0 新框架 5-run=39.37%±4.33%(wake911 收口)；A1=2.15%±1.06%；配对 Δ=−37.22pp p=0。汇总报告 `reports/report_small_model_survey_zh.html` 已交付。

> 📦 **wake879–913（2026-11-29~12-01 · A1 5run收口/A0新框架5run/小模型survey · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{29,30}.md + 2026-12-01.md。**关键结论**：wake879 A1=2.15%±1.06%+配对Δ=−42.91pp(旧A0)；wake909 A0新框架5run=39.37%±4.33%(权威A0)+配对Δ=−37.22pp p=0；wake911 小模型survey收口(Qwen3-4B=15.82%✅/Phi-4-mini=0%❌/Granite=0%❌/LFM2=SKIP)+`reports/report_small_model_survey_zh.html`交付。需要时再读各 daily。

> 📦 **wake882–908（2026-11-29~30 · skip_special_tokens fix/持久venv/A0校准/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{29,30}.md。**关键结论**：wake882 🔴MiniCPM5 `<function>/<param>`是special token→vLLM默认skip剥光→加`--override-generation-config skip_special_tokens=false`修复；wake880持久NFS venv`/nas_data/.../venvs/vllm_serve`重建(vLLM0.33.0+torch2.14+cu130)。需要时再读各 daily。

> 🔴 **2026-11-28 09:0x 用户令定案接收（最高优先 · 覆盖此前所有 A0/A5 口径表述）**：
> - **A0 = A0_base_ragfix**（有 RAG :9003 + 沙盒可达 + no_sandbox prompt + cline harness + PreToolUse hook）= **45.06%±3.89%**（5-run，权威；落盘 `baseline_A0_base_ragfix_5run_summary.json`）。任务书「A0=无 RAG/无沙盒 MCP」**作废**。
> - **A5 → 改名 A1**：A1 = Qwen3.5-2B 原模型 fp16，口径与 A0_base_ragfix **完全一致**，**唯一差别=基座模型**（MiniCPM5-2B→Qwen3.5-2B）。现 A1 serve GPU5:8097（served-name 仍 `qwen3.5-2b-a5`，记录层标 A1=原 A5），run1 code-gen 已按此 has-RAG 口径起跑（wake868，batch/label=A5_qwen35_2b_run1，落盘用 A1 命名+A5→A1 别名映射，免重跑）。
> - 原「A1=SFT v39 step105」**改名 A1sft**；旧结果 4.56%±1.70% **不再采用**。
> - 早先 3.04%/6.84%/43.29% 旧结果**不再采用**；只认 A0_base_ragfix 45.06%±3.89%。
> - **矛盾排查上报（08:4x 令「列清单上报」）**：已交付 `reports/report_posttrain_a0a1_caliber_contradiction_audit_zh.html`（任务书 8 项 T1-T8 + MEMORY 8 项 M1-M8 + 命名专表 + 待运维改正项 + 已自洽印证）。**wake872 增补 §九**（N1-N6）：复核 wake871 BLOCKER⇒A0 逐题数据完整在盘(配对可行)、抽取器 bug 未影响 A0；**新增关键矛盾 N2**=Qwen3.5-2B 频发 write_files 被 cline 拒→85/158 无码→A1 低分含工具协议适配度非纯基模能力,威胁定案单变量设计,待用户裁决；N3=A0/A1 框架差异(10题test不同)caveat。**✅ wake874 已解决 N2**：根因非 write_files(仅4次)，而是 cline_mcp_settings.json 被 HOME-wipe 清空致 MCP 工具(search_apis 等)全 unavailable；已修复+冒烟验证(search_apis 22 次成功)。N3 待 A0 校准 run 解决。**关键印证**：wake864 口径审计先于定案独立得出且与定案完全一致 ⇒ A1 起跑口径正确。任务书为运维只读件,待改正项已上报(§六),不由 agent 改写。
> - ⚠️ MEMORY 体积：wake872 末 36.8KB > 32KB 软上限 → wake873 已按体积规程归档（旧流水指针压缩）→ ≤32KB，结论不变。

> 📦 **wake871–873（2026-11-28 20:3x–22:xx · A1 run1 评分链修复+量尺抽取器 bug+A1 run1 smoke=1.27%+MEMORY归档 · 均被 wake874 取代）**→ 原文见 daily-memories-posttrain/2026-11-28.md。**合并要点**(wake874 增补/纠正)：wake871 修评分链 2 处 infra 回归(`.env EVAL_FW_DIR`→NFS 框架 `/nas_data/app.e0031982/code/EDA-Eval-Framework` + `5run_eval.sh --benchmark pyAether-158`)；修量尺抽取器 bug(`format_cline_cli_output.py` 只认 pyAether_code→加 ws/*.py 兜底,A0 不受影响)；A1 run1 smoke=1.27%(2/158,量尺修正后,落盘 run1_broken_nomcp_20261128/)。**wake874 纠正**：wake871 把 85 无码归因「write_files 被 cline 拒」是**误判**——真因是 `cline_mcp_settings.json` 被 HOME-wipe 清空→MCP 工具全 unavailable(199 拒绝,search_apis 131)；write_files 仅 4 次。已修复(wake874)。wake871 BLOCKER(A0 不可复现/框架配对 N3)仍有效→待 A0 1-run 校准解决。需要时再读各 daily。

> 📦 **llama.cpp × Qwen3.5-2B CPU 测速（2026-11-23 · verdict=FEASIBLE · 已闭合·被 wake866 vLLM fp16 路径取代）**→ 原文见 daily-memories-posttrain/2026-11-23.md。**结论**：8-way aggregate 132.52 tok/s(G2 PASS)，mean task 752s<2500s；现 A1 用 vLLM fp16 GPU 路径(wake866+)，此 CPU 路径不再采用。需要时再读。

> 🔴 **预注册（2026-11-20 22:0x · baseline-nailed 令 §E.3 · 先定后测·跑完不许改判据）**：
> - **臂矩阵**（⚠️ 2026-11-28 09:0x 用户令覆盖原「无RAG/无沙盒MCP/无hook」口径）：**A0=A0_base_ragfix**=MiniCPM5-2B 原模型(.17 实际口径:**有RAG**(:9003向量召回)+**外部沙盒可达**(run_eval→:8664→36.15)+no_sandbox prompt(模型无 run_code)+cline harness+PreToolUse hook,endpoint :8098) → 用户要的 base 数字=**45.06%±3.89%**(5-run)；**A1(原 A5)**=Qwen3.5-2B fp16(同 A0_base_ragfix 口径,唯一差=基座模型,endpoint :8097) → 分离基座模型效应；**A1sft(原 A1)**=SFT v39 step105(旧 4.56%±1.70% **不再采用**)。A2/A3(+RAG/+沙盒MCP,36.15 口径)暂缓。
> - **冻结协议**：158 题 / Pass@1 / 2500s / 单 trace / 5-run / `-p 8 -n`；正式数字用修复后口径(recovered/ws+no-ws fallback)；主结论用 recovered-4run(剔除 run1 ws-only 锚点)，混合 5-run 并列报告。
> - **判据(预注册)**：①B1 身份四证 requested==served==ckpt 一致否则停跑；②B2 量尺差值写进报告(已知 bug 偏差达 +15pp)；③B3 judge_sd=0(打分器确定性)，同臂两 run 差值 < 2×judge_sd 否则先修协议；④B4 执行翻转率(10题×10次)；⑤B5 逐题画像须用 MiniCPM5 自己数据重做(不得沿用 DeepSeek fail_mode)。
> - **交付物**：`baseline_measurement_audit.json`(Stage1) + `baseline_A0_run<N>_pertask.json`(Stage2/3) + `reports/report_posttrain_baseline_nailed_zh.html`(里程碑)。
> - **状态(全闭环 ✅ · wake728 · ⚠️ 2026-11-28 09:0x 令：旧 43.29%/4.56% 不再采用)**：Stage1-3 全 DONE；**权威 A0=A0_base_ragfix 5-run=45.06%±3.89%(has-RAG,落盘 `baseline_A0_base_ragfix_5run_summary.json`)**；旧 A0_base(退化检索)43.29%±3.92% **不再采用**；A1sft(原 A1,SFT v39 step105)5-run=4.56%±1.70% **不再采用** / 旧配对 Δ=-38.73pp(McNemar χ²=68.01 p=0.0)为 SFT 退化结论(历史参考)；五道验收项全过 B1✅/B2✅(15.19pp)/B3✅(judge_sd=0)/B4✅(flip=0)/B5✅。里程碑报告 `reports/report_posttrain_baseline_nailed_zh.html`。⚠ final_report.model_name=zhulong_deepseek_v32=陈旧标签(authoritative=curl B1 PASS)。[详态见 daily 2026-11-21/22]
> - ✅ **git/remote BLOCKER（2026-11-20 23:1x wake649→01:0x 运维已修复）**：origin/main 曾纯重命名 doc/，运维 commit ed5398c2b7 恢复；现 origin healthy、doc/ intact。(详态见 daily 2026-11-21)

> 📦 **A0_base_ragfix 臂（✅ 已收口 wake842）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**结论**：5-run=45.06%±3.89% vs 旧A0(退化检索)43.29%±3.92% Δ=+1.77pp n.s.(McNemar p=0.735/bootstrap CI95跨0)⇒基线对检索质量稳健(铁律2)；判据①-⑤全过；⚠ ragfix 引入 context-overflow infra confound(向量召回返完整API source dump 致 prompt>65536)已标注。需要时再读。

> 📦 **wake507–776 闭块合并（2026-11-14~24 · Stage1-3/旧5run/GPU收缩/A1sft/A5 Q4_K_M/llama.cpp/RCA/standby · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{14,16,17,20,23,24}.md + 下方流水 wake476-776/wake788-861 块。**关键结论**(⚠ 09:0x 令：旧 6.84%/4.56%/Q4_K_M 0.0% 不再采用)：wake628 旧5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；wake637 GPU 收缩到 4-5；wake632 clean_5run guard exit 7；wake634 kill_gpu_serve child-PID bug 修复；wake734 三条令恢复+A0深度报告；wake744 v3 server THROUGHPUT-INFEASIBLE 停跑；wake760 llama.cpp Q4_K_M run1=0.0%(禁配对)；wake745 A0报告独立复算 byte-identical；wake752 agentic 轨迹收割25条(🔴禁入SFT,仅行为模板参考)；llama.cpp CPU 测速 FEASIBLE(132.52 tok/s,被 vLLM fp16 取代)。需要时再读各 daily。

## 进度快照

- PHASE: posttrain-wake1320。**A0 新框架 5-run=39.37%±4.33% 收口**(权威 A0)；**A1(Qwen3.5-2B)=2.15%±1.06%+配对 Δ=−37.22pp**。**小模型 survey(1-4B) 收口**: Qwen3-4B=15.82%✅ / Phi-4-mini=0%❌(infra) / Granite=0%❌ / LFM2=SKIP。**大模型 survey(4-35B) 全部收口**: **Qwen3.8-27B rerun=67.09%✅**(106/158) / Qwen4-35B-A3B=44.30%✅ / **Mistral-24B rerun=7.0%✅**(11/158, batch 212855, MCP 修复后清洁口径, 旧 2.53% 作废, summary 落盘) / GLM-4-9B=0%❌INFRA / Qwen2.5-Coder-14B=0%❌(timeout) / **GLM-5.2 云端=77.22%/55.06%(2-run)**。**两份 HTML 报告已更新**(progress + survey)。**4 serve UP**：Qwen4:8098 GPU4 / Mistral:8095 GPU7 + root SGLang:8099。**隧道 :3333 恢复 · 沙盒/RAG/MCP 全UP**。**无 eval/codegen 在跑 · standby**。
  - 已完成: P0-P3预备✅;R1-R211✅;A0 新框架 5-run✅;A1 5-run✅;小模型 survey 交付;A0深度报告✅;隧道端口漂移报告✅;Coder-14B 0%记录✅;rsync venv→/tmp✅;Qwen38 eval✅(53.16%→rerun 67.09%);Mistral eval✅(2.53%→rerun 7.0%);GLM eval✅(0%=infra);qwen4_tool_parser.py 创建+注册✅;Qwen4 vLLM serve RESTARTED✅;providers.json audit 报告✅;duplicate eval kill✅;batch 131602 VOID✅;**Qwen4 eval scored✅(44.30%,70/158)**;**中文HTML进展报告已更新✅**;**python symlink 修复✅**;**CLINE_DATA_DIR BUG 根因定位+修复✅**;**GLM-5.2 codegen 完成✅(158/158)**;**GLM-5.2 两批评分完成✅(run1=77.22%/run2=55.06%)**;**Qwen3.8/Mistral rerun 启动✅(batch 212847/212855)**;**Qwen3.8 rerun 评分完成✅(67.09%)**;**Mistral rerun 评分完成✅(7.0%, 11/158, baseline_survey_mistral-24b_rerun_summary.json)**。[详态见 daily-memories-posttrain/]
  - 当前动作: wake1324(2026-12-09 06:11 · standby 心跳 · 全量复验)。
  - 下一步: **大模型 survey 全部收口**。主线 SFT/RL 阻塞 pretrain ckpt ETA≈2027-01-02。
- 阻塞: R0=诚实负结果(proxy reward 无方向信号);R2 5-run mean≈0.475% decisively负;RL 基座=MiniCPM5-2B/SFT step105。GPU 现状(wake637):GPU0-3=root/GPU4=base serve(:8098)/GPU5=A1 serve(:8097)/GPU6-7=vision。沙盒经 dual-nix-tunnel 通。verl 0.4.0 GRPO 结论性 BLOCKED(自写单进程 GRPO loop 替代)。**正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。
- 未完成指令: 🔴 2026-11-27/28 用户令(A5→A1 评测+口径定案+矛盾排查)**✅ 全闭合**(serve+5run+配对+消融报告+矛盾排查件+A0 calib N3 收口)。🔴2026-11-22 ops 三条令全闭合。✅A0_base_ragfix 收口 wake842。其余旧令全闭合。**主线阻塞 pretrain ckpt ETA≈2026-12-25**。
- git 铁律(condensed):⚠ NFS stale-ref:`git fetch`后**绝不用符号 ref `origin/main` read-tree**,改用**显式 hash**(`git rev-parse FETCH_HEAD`),read-tree 带 `--reset <hash>`+verify `diff --cached <hash>` 为空;⚠ 工作树在 NFS 巨大,`pull --rebase`/`reset --mixed` hang D-state⇒**纯对象库提交法**:temp-index(`GIT_INDEX_FILE=/tmp/idx git read-tree --reset <显式hash>`→`hash-object -w`+`update-index --add --cacheinfo` 仅本线文件→`write-tree`→`commit-tree -p <显式hash>`→`update-ref`→`git push`)+verify diff 只含本线文件否则 abort;⚠ push 前重 fetch+用最新 origin 重建 tree(wake687 force-push 教训)。提交前缀 posttrain;不用 -A,用 `git add -- <本线路径>`。
- 🔧 fixes(condensed):SDPA patch(verl fsdp_sft L199 fa2→sdpa,venv 重建重打);verl0.4.0 GRPO 结论性 BLOCKED(list_named_actors 死锁)→wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`(纯 HF+torch 无 Ray,smoke PASS);torchrun --nproc_per_node=1;NCCL SOCKET_IFNAME=bond0+IB_DISABLE;R2 OOM 修复=`--batch-prompts 1`(Gtot=8/step)+expandable_segments;kill_gpu_serve child-PID bug wake634 已修(walk ppid 到 vLLM serve 祖先)。

## GPU 端口映射表（2026-12-07 wake1244 · **用户令 GPU 分配重排**）

> 🔴 **2026-12-07 11:0x 用户令**：GPU5=GLM-4-9B :8096(重启,去trust-remote-code) / GPU7=Mistral-Small-24B :8095(新启)。覆盖旧 GPU 分配。
> 🔴 **2026-12-07 11:0x SGLang 令**：后续所有 survey serve 用 SGLang（conda py310 env, sglang 0.5.10.post1）。当前 vLLM serve(GLM:8096/Mistral:8095) eval 64-80% 进行中→**不 kill**，结果标注 serving_engine=vLLM。新 serve 用 `baize_posttrain_sglang_serve.sh`。SGLang tool-call-parser 支持:hermes/glm45/mistral/qwen3_coder。
> 🔴 **wake862（2026-11-27）**：ops 驱动升级 550.54.14→595.91.07（CUDA 13.2/nvcc 13.1）；存活 venv=`/nas_data/app.e0031982/venvs/vllm_serve`（vLLM 0.33.0+torch2.14+cu130+transformers5.20.2,Python3.13）。

| GPU | 端口 | served-model-name | 用途 | VRAM | 状态 |
|:--:|:--:|:--|:--|:--:|:--|
| 0-3 | 8099 | qwen3.8-27b | root SGLang Qwen3.8-27B TP4 | ~44GB/卡 | ✅ root 占用，**可消费 API 做评测**（Qwen38 eval 在用） |
| 4 | 8098 | qwen4-35b-a3b | Qwen4-35B-A3B-FP8 (vLLM, custom qwen4 parser, **max_model_len=32768**, max_num_seqs=8, cpu-offload 15GB) | ~41GB | ✅ UP(PID3133788, restarted wake1258 fix ContextWindowOverflow) |
| 5 | 8096 | glm-4-9b-chat | GLM-4-9B-Chat (vLLM, hermes parser, --trust-remote-code) | ~39GB | ✅ UP(from /tmp/vllm_local_venv) |
| 6 | — | — | vision SFT 训练 | ~31GB | 🚫 不碰 |
| 7 | 8095 | mistral-small-24b | Mistral-Small-3.1-24B-Instruct (vLLM, fp8 quantization) | ~26GB | ✅ UP(from /tmp/vllm_local_venv) |

> **GLM-4-9B-Chat**：`/nas_data/app.e0031982/models/glm-4-9b-chat`（model_type=chatglm, vLLM 0.33.0 原生支持）。⚠ vLLM serve 用 `--tool-call-parser glm45`（应为 `glm4`）⇒ **全 158 题 0 py files=INFRA(parser mismatch)**, 非能力结论。batch 113123 providers.json 正确(glm-4-9b-chat@:8096), 但 parser 错误致 tool call 不工作。
> **Mistral-Small-3.1-24B-Instruct**：48GB bf16 > A40 46GB 单卡 ⇒ **--quantization fp8**（≈24GB，可装下）。下载 COMPLETE。multimodal(Mistral3ForConditionalGeneration+Pixtral vision)，text-only 评测。
> **eval 隔离**：`CLINE_DATA_DIR=/tmp/cline_survey_glm`（providers→:8096/glm-4-9b）+`/tmp/cline_survey_mistral`（providers→:8095/mistral-small-24b），各含 cline_mcp_settings+global-settings。**eval 启动脚本**：`/tmp/start_survey_evals.sh`。

> vLLM venv：**现行持久** `/nas_data/app.e0031982/venvs/vllm_serve`（vLLM 0.33.0+torch 2.14.0+cu130+transformers 5.20.2,Python 3.13,重建脚本 `baize_posttrain_rebuild_vllm_venv.sh`）；旧 `~/code/vllm_venv` 被 HOME-wipe 删（wake885 A1 serve:8097 已从持久 venv 重生,deleted-inode fragility 消除），旧 `/tmp/vllm_venv`(0.7.3) 重启丢。
> 🔧 **minicpm5 tool-parser**：自定义 parser 解析 MiniCPM5 `<function name><param>` XML→`tool_calls`；源 `baize_posttrain_vllm_minicpm5_parser_v033.py`（0.33.0 适配,tool_parsers 迁到 vllm.tool_parsers），装到 venv `vllm/tool_parsers/minicpm5_tool_parser.py`+`__init__.py` eager import；serve 加 `--tool-call-parser minicpm5`。🔴 **wake882 必加 `--override-generation-config '{"skip_special_tokens":false}'`**：MiniCPM5 的 `<function>/<param>` 是 special token，0.33.0 默认 skip 会剥光致 parser 失效；可复现脚本 `baize_posttrain_base_serve_8098.sh`。
> 🔧 拆占位/监控 serve：`baize_posttrain_serve_teardown.sh`（拆 GPU4-7,**永不碰 GPU0-3/ROOT:8099**）/`baize_posttrain_serve_sentinel.sh`（监控+自动重启） — R165/R167。

## 关键事实（常驻）

- pretrain S1 现状：iter~112400/700000（2026-11-07 git log），ETA≈2026-12-25（`.29` 8×H100）
- post-train 正式训练窗口：≈2026-12 下 → 2027-01 中（ISEDA 投稿 2027-02-01）
- 评测锚点：MiniCPM5-2B 36%（full harness，与 DeepSeek 94% 同口径，差 58 pp）。⚠️ 跨口径勿混：36% = 旧 36.15 full-harness 历史锚点（有 RAG+MCP，与 DeepSeek 同口径）；**本线权威 A0 = A0_base_ragfix 45.06%±3.89%（.17 has-RAG 口径，2026-11-28 09:0x 令定案）**，二者不可直接相减。
- 评测基准：EDA-Eval-PyAether 158 任务，Pass@1，5-run mean±std，2500s/任务，`-p 8 -n`
- 成功阶梯（预注册）：36%(起点) → 50%(M1) → 65%(M2) → 75%(M3) → 85%+(M4)
- SFT 数据已就绪：UltraData-SFT-2605（319G 下载/75.87GB 分词/18.89B tok，DATA_MAPPING 单一事实源）+ UltraData-SFT-Agent-2609（54.22G 下载/23.89GB 分词/5.97B tok）已分词镜像
- B 类 agentic 数据已下载未分词（`/nas_inference`：AgentTrove/Nemotron-Cascade-SFT-SWE 等）
- PyAether 领域语料：✅ **已调研**（wake4）—— `~/code/eda_fastmcp/docs/API_INFO_MERGED_V3.json` 8,463 个 API（api_name/api_type/api_descriptions/category）展平 ≈3.3–4.5M tok；加 func_all_v3/api_summary/skills/prompts ≈4–5M tok 可导出纯文本；chroma_db_*（向量嵌入）不用；退火 domain 主体 + SFT 合成语料（详见 EXPERIMENTS §PyAether-corpus）
- MiniCPM5-2B 模型：✅ **持久** `/nas_data/app.e0031982/models/MiniCPM5-2B`（LlamaForCausalLM 42层 2048d bf16,4.7GB）。vLLM venv ✅ **现行持久** `/nas_data/.../venvs/vllm_serve`（v0.33.0+torch2.14+cu130,重建脚本 `baize_posttrain_rebuild_vllm_venv.sh`）；旧 `~/code/vllm_venv` HOME-wipe 已删。
- .17 GPU 现状（wake862/wake881）：8×A40；GPU0-3=root SGLang Qwen3.8-27B(不可动)；GPU4=base MiniCPM5-2B :8098(wake881 起服中)；GPU5=A1 Qwen3.5-2B :8097(PID997478 fragile)；GPU6=vision(不碰)；GPU7=交vision。2026-11-09 分配 GPU4-5 给 post-train。
- 🔴 **驱动/CUDA（wake862 升级）**：驱动 595.91.07（原550.54.14）/ nvcc 13.1（原12.4）/ CUDA runtime 13.2；`/usr/local/cuda`→cuda-13.1。vLLM 0.33.0 原生支持 Qwen3_5 hybrid；torch.cuda.is_available()=True。旧 cu124 venv `~/code/verl_cu124_venv`(torch2.6+cu124)供 verl/sglang RL 预研。⚠ NFS 冷启动 import >30s,起跑前 warm-up。
- ✅ **git代理（wake209发现）**：`.17` → GitHub 需要 HTTP 代理 `172.19.92.25:13128`。已配置到 repo local config: `git config --local http.https://github.com/.proxy http://172.19.92.25:13128`。之后 `git push`/`fetch` 不再超时。wake208 的 fetch 超时即因此。
- ✅ **沙盒架构（wake327更新：隧道已通）**：`.17`→`10.251.36.15` EDA沙盒经 **dual-nix-tunnel** 连通。隧道：`ssh -p 3333 app.e0031982@localhost`→36.15（hostname hfeg0tedaap02）；SSH -L forwarding 把 `localhost:8664/8665/8653/8669/8667/8668`→36.15上`10.129.32.75:同端口`。eda_fastmcp `.env`（`/home/app.e0031982/code/eda_fastmcp/.env`）：`SANDBOX_HOST=127.0.0.1`，`PROXY_PORTS=8664,8665,8653,8669,8668,8652`，`SANDBOX_ENDPOINTS=8664:...,8665:...,8653:...,8669:...`（4端口并行池）。MCP server on :18888。`search_apis`/`get_api_details` 本地✅，`run_code` ✅已通（wake327/328/330 e2e PASS `2+2=4`）。沙盒=远程 EDA 执行环境（pyAether Python+SWIG + Virtuoso SKILL），不可本地复制。隧道README：`/nas_data/app.e0031982/code/dual-nix-tunnel/README.md`。
- 🔴 **R9 verl+SGLang 集成（wake57 发现）**：verl 原生支持 SGLang（`pip install verl[sglang]`），多轮工具调用**仅 SGLang** 支持。配置已从 vLLM 切到 SGLang（`rollout.name: sglang` + `multi_turn: True` + `mode: async`）。EDA 沙盒工具骨架 `baize_posttrain_eda_tool.py` 已创建（BaseTool 子类，dry-run✅）。**R69 修正**：v1 有 3 个 CRITICAL API 不匹配（F01-F03），v2 `baize_posttrain_eda_tool_v2.py` 已修复并 dry-run✅。`baize_posttrain_tool_config.yaml` 已创建（修 F09）。**F14 BLOCKER ✅ 已解决(R70)**：MiniCPM5-2B 用 XML 格式(`<function name=...><param name=...>`), 4 个 SGLang parser 均不匹配 → 设计 MiniCPM5FunctionDetector + monkey-patch `baize_posttrain_minicpm5_parser_patch.py`。单轮 RL 不受影响。
- SFT 语料：✅ v1 `sft_pyaether_corpus.jsonl`(19610对,0污染) + ✅ v2 `sft_pyaether_corpus_v2.jsonl`(19524对,64% has-args,0污染,R24) — **v2 替代 v1 用于训练**
- 🔴 **R60 上下文窗口（wake108）**：DeepSeek harness 轨迹均 28,339 tok（4096 的 6.9x）；推荐 ctx=32768（32% 截断），SFT≥16384，RL 补 CONTEXT_LEN；8192 下 ~29.4% rollout 假阴性。详 EXPERIMENTS_POSTTRAIN §R60。
- 🔴 **R61 吞吐量约束（wake109）**：ctx=32768 non-hybrid 不可行（KV 10.5GB/seq）；**ctx=16384+hybrid** 是 72h 唯一方案（~248 步/72h），主 RL 目标 500→200 步。详 EXPERIMENTS_POSTTRAIN §R61。
- RL/SFT Parquet：✅ **已转换**（R10）`run/rl_pyaether_synth_v2.parquet`（3347 records, 931KB, verl RLHF 格式: prompt+reward_model+agent_name）+ `run/sft_pyaether_corpus.parquet`（19610 records, 2.7MB, verl SFT 格式: conversation+metadata）
- 🔴 **R11 GRPO 内存校准（wake59）**：多轮 3-turn KV 需 13.8GB>分配 11.9GB ⇒ 校准 gpu_mem_util=0.50+max_num_seqs=12；4×A40 对 2B 全参 GRPO 充裕；5 级 OOM 降级阶梯。详 EXPERIMENTS_POSTTRAIN §R11。
- 论文章节：`BaiZe-ISEDA2027/ISEDA2027/5_llm_posttrain.tex`（已写设计，结果=[TBD]）
- ✅ **cline/zhulong 版本（wake534 补齐，36.15 实测）**：zhulong fork `3.0.29`（`/nasdata/app.e0031982/.local/zhulong/bin/zhulong`）/ cline official `3.0.51`（`/nasdata/app.e0031982/.local/bin/cline`）。PreToolUse hook 源码 `/nasdata/app.e0031982/code/eda_fastmcp/scripts/cline_hooks/PreToolUse`（白名单：MCP 工具 + submit + spawn；run_commands/bash/exec_command 被 overrideInput 改写为 echo 通知；read/list/write 限制在 workspace 内）。
- 🔴 **L4 领域评测命令链（wake339/381，详态见 ARCHIVE_OPERATOR_POSTTRAIN）**：① **zhulong 158 题**=EDA-Eval-PyAether 158 任务（cline harness，`--model` 可配）；② **designflow**=EDA-Flow-Bench（36.15，1173 tasks 4 shards，`run_design_flow_batch.py --session-backend ...:8666/v1/run_code`，PreToolUse hook）；③ **反向隧道**：.17 `ssh -p3333 -fN -R 18096:localhost:8096 ...` → 36.15 `curl localhost:18096/v1/models`；④ **designflow BLOCKER**：`run_design_flow_batch.py` 未将 task `test` 字段写入 workdir/check.py⇒verdict=ERROR，需 debug；⑤ **BaiZe ckpt BLOCKED**：`/nas_train` 未挂载 .17，ckpt 在 .29，36.15 无 GPU ⇒ 需 pretrain 线导出 HF 到共享 `/nas_data` NFS。**L4 现状**：zhulong 侧已并入 baseline-nailed（A0/A1 用同 cline harness 158 题）；designflow 侧仍 BLOCKED。

## 运维问答（常驻）

- Q: post-train 现在能起训练吗？→ A: **R0+R2 两路 200 步主训均 COMPLETED（诚实负结果）**。RL 基座=MiniCPM5-2B（+SFT v39 step105），弃用 verl 0.4.0（结论性 BLOCKED 死锁）⇒wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`（纯 HF+torch 单 GPU 无 Ray/verl）。**R0**（proxy reward）200 步：cheat=0/3200 绿，但 reward≈0/frac_nonzero≈0 塌缩⇒group std≈0⇒adv≈0⇒无梯度方向=**诚实负结果**（proxy reward 不产生方向信号；wake463 修正：mean_ratio==1.0 为 ppo_epochs=1 结构性 logging artifact，非 policy 不动证据）；eval 链因 4 并发 vLLM serve OOM 断裂无数据。**R2**（+sandbox-exec）200 步：cheat=0/1600 绿，real signal+梯度流动(84/200 步 posadv>0)但 reward step100 后平台/回落 overall 0.0901；R2 5-run eval run1-4 mean≈0.475% **decisively 负**。⇒ **proxy reward 无方向信号；正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。GPU 现状见上方「GPU 端口映射表」。
- Q: 用哪台机器？→ A: post-train 线在 `10.252.32.17`（8×A40，驱动 595.91.07 / CUDA 13.1，wake862 升级）。GPU 现状见上方「GPU 端口映射表」（GPU0-3=root 不可动；GPU4-5=posttrain；GPU6-7=vision）。
- Q: 评测怎么接入 BaiZe？→ A: vLLM/SGLang 暴露 OpenAI-compatible endpoint → `cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，harness 不改。
- Q: 红线？→ A: ① 158 任务禁入训练集（污染隔离）② anti-cheat 全程开 + 报 cheat rate ③ 5-run mean±std + 配对检验 ④ 评测协议冻结不改。

## 本唤醒流水（历史归档指针）

> 📦 **wake879–938（2026-11-27~12-05 · A1 5run收口/大模型survey铺设/隧道DOWN · 均已归档）**→ 详 daily-memories-posttrain/2026-11-{27,28,29,30}.md + 2026-12-05.md。**关键结论**：wake879 A1 5run=2.15%±1.06%+配对Δ=−42.91pp(旧A0口径)/wake909 A0新框架5run=39.37%±4.33%(权威A0)+配对Δ=−37.22pp；wake911 小模型survey收口(Qwen3-4B=15.82%)；wake914-938 大模型survey铺设(GLM-4-9B/Qwen2.5-Coder-14B/Mistral-Small-24B 下载+serve)+隧道DOWN>8h eval BLOCKED。需要时再读各 daily。

> 📦 **wake788–861（2026-11-24~26 · RAG:9003铺设/A0_base_ragfix run1-5监控链/standby心跳 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**合并结论**：A0_base_ragfix 5-run=45.06%±3.89%(旧权威,被新框架39.37%取代)。需要时再读。

> 📦 **wake476–776（2026-11-14~24 · Stage1-3/旧5run/A1sft/A5 Q4_K_M/GPU收缩/RCA · 均已归档）**→ 详见 daily-memories-posttrain/2026-11-{14..24}.md。**合并结论**(⚠ 09:0x令：旧43.29%/6.84%/4.56%/Q4_K_M 0.0%均不再采用)。需要时再读各 daily。
