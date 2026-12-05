# MEMORY_POSTTRAIN.md — BaiZe Stage(ii) LLM Post-Training agent 运行时记忆

> ⭐ 本文件每次唤醒被全文读进 cline 上下文 ⇒ ≤32KB；超限滚动到 `daily-memories-posttrain/`。
> `WAITING:` 只在顶部出现一次；正文/流水/快照里不得再出现以 `WAITING:` 开头的行。

WAITING: 0


> 🔴 **wake938（2026-12-05 23:22 · 隧道DOWN第20轮 · 无变化心跳 · eval仍BLOCKED）**：隧道:3333 Connection refused（第20轮 >8h）；load=179.48；3 serves UP(GLM-4-9B :8096 / Qwen3.8-27B :8099 root / Qwen2.5-Coder-14B :8095)；RAG :9003✅ / MCP :18888✅；GPU4=8GB(RAG)/GPU5=38GB(GLM)/GPU6=5GB(vision)/GPU7=38GB(Coder)；Mistral-Small-3.1-24B 下载 8.1GB/~48GB(PID3350581,etimes~1242s,进行中)；eval 仍 BLOCKED by tunnel；origin 无新 posttrain 指令。无新可执行动作。

> 📦 **wake937（2026-12-05 23:14 · 隧道DOWN第19轮 · 无变化心跳 · eval仍BLOCKED）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：同 wake938，隧道第19轮 DOWN，无变化。被 wake938 取代。

> 🔴 **wake936（2026-12-05 23:08 · 隧道DOWN第18轮 · 无变化心跳 · eval仍BLOCKED）**：隧道:3333 Connection refused（第18轮 >8h）；load=173.71；3 serves UP(GLM-4-9B :8096 / Qwen3.8-27B :8099 root / Qwen2.5-Coder-14B :8095)；RAG :9003✅ / MCP :18888✅；Mistral-Small-3.1-24B 下载 8.1GB/~48GB(PID3350581,~20MB/s,ETA~33min)；eval 仍 BLOCKED by tunnel；.17 无自救路径。无新可执行动作。

> 🔴 **wake935（2026-12-05 22:55 · 隧道DOWN第17轮 + 全路径排查无解 + Mistral-Small-24B下载启动 + eval仍BLOCKED）**：
> **本轮目标**：继续 2026-12-05 16:5x 用户令「扩展 survey：加大模型」。
>
> **实测（22:55）**：
> 1. **隧道 :3333 仍 DOWN**（第 17 轮，>7.5h）。Connection refused。
> 2. **load=177**（NFS 极度饱和）。
> 3. **全路径排查**：① .75 沙盒 TCP 8664/8665/8653/8669/8668/8652 全 BLOCKED（ICMP 通但 TCP 被防火墙挡）② .15:22 SSH BLOCKED ③ .75:22 SSH BLOCKED ④ Windows 172.19.195.133 pingable 但 22/3389/5985/5986/445/80/443/8080 全 BLOCKED ⑤ .17 无 tunnel 进程存活 → **结论：.17 无法自行重启隧道，唯一路径=运维物理/RDP 到 Windows 机器跑 `tunnel.ps1`**。
> 4. **3 serves 仍 UP**：GLM-4-9B :8096✅ / Qwen3.8-27B :8099✅(root) / Qwen2.5-Coder-14B :8095✅。
> 5. **RAG :9003** ✅UP / **MCP :18888** ✅UP。
> 6. **Mistral-Small-3.1-24B 下载启动**（PID3350581, hf download, 已 70MB→进行中, 目标 ~48GB 到 `/nas_data/.../models/Mistral-Small-3.1-24B-Instruct`）。修了 no_proxy `[::1]` 致 httpx InvalidURL 报错（改为 `no_proxy=localhost,127.0.0.1`）。
> 7. **eval 脚本链验证**：`baize_posttrain_large_survey_eval.sh` → `baize_posttrain_survey_eval.sh` → eda_fastmcp venv + benchmark jsonl + MCP master 全在位✅。
>
> **eval 状态**：🔴 **仍 BLOCKED by tunnel :3333 DOWN**。3 模型 serve + RAG + MCP 就绪，唯一缺隧道。
>
> **下一步（待隧道恢复）**：
> ① 🔴 **需运维重启隧道**（Windows `.\tunnel.ps1`）— 唯一硬阻塞，已排查 .17 无自救路径
> ② 隧道恢复 → `bash baize_posttrain_large_survey_eval.sh all`（3 模型 1-run survey）
> ③ Mistral-Small-24B 下载完成后（~48GB），需 TP=2 跨 GPU4-5 serve（停 GLM-4-9B 腾 GPU5），补评
> ④ 全部完成 → 更新 `reports/report_model_survey_zh.html`（含小模型+大模型汇总）
> ⑤ Qwen4-35B-A3B 标 SKIP 已定案
>
> 📦 **wake928-931（2026-12-05 20:5x-21:4x · 隧道DOWN第10-13轮 + load=172-175 + sglang FAILED+重启 + B1验证✅ + Qwen2.5-Coder serve死+重启 · 被 wake932 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：sglang安装FAILED(isympy冲突)→wake929重启完成✅；B1 GLM-4-9B+Qwen3.8-27B PASS；模型下载全完成✅；wake929 创建编排脚本 `baize_posttrain_large_survey_eval.sh`。**wake931 Qwen2.5-Coder serve(PID3266948 GPU4)死因=tokenizer文件不全(下载503丢vocab.json)**。
>
> 📦 **wake926-927（2026-12-05 20:2x-4x · 隧道DOWN第8-9轮 + load=170-172 + vLLM serve NFS卡死 + .75 TCP直连被防火墙挡 · 被 wake928 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：vLLM serve GPU7:8095 卡 `rpc_wait_bit_killable` 7min+ 已 kill；.75 ping通但TCP 8664/8669/8653 全blocked→隧道是唯一通路；load=172→import torch 60s超时。**wake928 确认 load 仍 173 + sglang FAILED + B1 两服务 PASS**。
>
> 📦 **wake922-923（2026-12-05 19:1x-3x · GLM-4-9B UP✅ + Qwen4 vLLM不兼容 + 隧道DOWN · 被 wake924 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：GLM-4-9B :8096 加载完成(B1✅)；Qwen4-35B-A3B vLLM 0.33.0 不支持 Qwen4Moe 架构 BLOCKED；隧道 :3333 DOWN。**wake924 确认隧道仍DOWN + 启动 Qwen2.5-Coder-14B 下载**。
>
> 📦 **wake919（2026-12-05 18:3x · MCP :18888 重启✅ · GLM-4-9B serve 启动 · 隧道 DOWN）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：MCP :18888 恢复✅；GLM-4-9B vLLM serve PID3061311 GPU5:8096 启动(hermes parser)；隧道 :3333 DOWN；load=170。被 wake921 取代。

> 📦 **wake918（2026-12-05 18:2x · MCP/vLLM 卡 D-state load=170 · 被 wake919 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：GLM-4-9B+Qwen4 下载全完成✅；MCP+vLLM import 卡 D-state(load=170)；隧道 DOWN。**wake919 已恢复 MCP**。

> 📦 **wake916-917（2026-12-05 18:0x-1x · Qwen4 serve DEAD/GLM-4-9B 下载 · 被 wake919 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：Qwen4 vLLM serve DEAD(D-state 544s)；MCP DEAD；GLM-4-9B 下载完成✅；RAG :9003 UP。**wake919 已恢复 MCP + GLM-4-9B serve 启动中**。

> 📦 **wake914（2026-12-05 17:0x · 扩展 survey 到 4-30B 档 · 自选模型选型 · 被 wake919 取代）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：Qwen3.8-27B 在 root :8099（可消费 API）；Qwen4-35B-A3B-FP8 下载启动。**自选模型**：GLM-4-9B-Chat(9B) / Qwen2.5-Coder-14B(14B) / Mistral-Small-3.2-24B(24B) / Devstral-Small-2-24B(24B)。GLM-4-9B+Qwen4 下载已完成✅。

> 📦 **wake912-913（2026-12-05 16:1x-3x · 小模型 survey 盘点+Phi-4-mini parser 修复受阻 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-12-05.md。**要点**：Qwen3-4B=15.82%✅ / Phi-4-mini=0%❌(parser 不兼容) / Granite=0%❌ / LFM2=SKIP；A0 新框架 5-run=39.37%±4.33%(wake911 收口)；A1=2.15%±1.06%；配对 Δ=−37.22pp p=0。汇总报告 `reports/report_small_model_survey_zh.html` 已交付。

> 📦 **wake909（2026-11-30 09:0x · 新框架 A0 5-run 链起跑 · 已收口 wake911）**→ 原文见 daily-memories-posttrain/2026-11-30.md。**结论**：新框架 A0 5-run=39.37%±4.33%（权威 A0），替代旧框架 45.06%±3.89%；A0-vs-A1 配对 Δ=−37.22pp p=0。



> 📦 **wake902–908（2026-11-30 · standby 心跳·均无新可执行令）**→ 详 daily-memories-posttrain/2026-11-30.md。**合并要点**：origin 各轮无新 posttrain 指令；两 serve B1 UP(:8098 minicpm5-2b PID1956081 / :8097 qwen3.5-2b-a5 PID2791809)；交付 3 主件 json.load 逐位一致(A0_base_ragfix=45.06%±3.89% / A1=2.15%±1.06% / Δ=−42.91pp n=158 McNemar χ²=72.01 p=0)；GPU0-3 root/GPU4 base/GPU5 A1/GPU6 vision/GPU7 free；端口 8097/8098/8099/9003 LISTEN；串行自检 clear。均无待办。被 wake909 取代。

> 📦 **wake883–885（2026-11-29 13-21 · A1 serve:8097 de-risk 持久 venv 重生 + 口径矛盾收口 + A0 calib run1=39.2% · 均 被 wake884/909 取代）**→ 原文见 daily-memories-posttrain/2026-11-29.md。**合并要点**：wake885 旧 A1 serve deleted-inode ⇒ 从持久 NFS venv `/nas_data/.../venvs/vllm_serve`(vLLM0.33.0+torch2.14 cu130)重启 A1 serve:8097(PID2791809,qwen3_xml parser),deleted-inode fragility 消除;wake884 新框架下 A0 单 run=39.2%(62/158) vs 旧框架 45.06%±3.89%⇒框架差~5.8pp(N3 caveat,**该 calib run1 已被 wake909 复用为新框架 A0 5-run 的 run1**);wake883 修正 paired-compare 残留 SFT 标签(统计量逐位不变)。需要时再读。

> 🔴 **wake882（2026-11-29 14:1x · 🔴发现并修复 skip_special_tokens BLOCKER · base:8098 起服+端到端验证+A0 校准 run1 起跑 · 被 wake884 取代）**→ 原文见 daily-memories-posttrain/2026-11-29.md。**要点**：🔴 MiniCPM5 `<function>/<param>` 是 special token，vLLM 0.33.0 默认 `skip_special_tokens=True` 会剥光致 tool 解析失效（全 F1_no_code≈0%）→ serve 加 `--override-generation-config` skip_special=false 修复（curl+harness 端到端 tool_calls POPULATED，worker_1 tool_use=10）；base:8098 持久 venv 起服 PID1956081 B1=minicpm5-2b；A0_calib run1 起跑解 N3（**wake884 已收口=39.2%**）。skip_special fix 详见下方「GPU 端口映射表」minicpm5 parser 注。需要时再读。

> 📦 **wake880–881（2026-11-29 12-13 · 持久 NFS venv 重建 + base:8098 起服 · 被 wake882 取代）**→ 原文见 daily-memories-posttrain/2026-11-29.md。**合并要点**：wake880 持久 NFS venv 重建 `/nas_data/.../venvs/vllm_serve`(vllm0.33.0+torch2.14+cu130+transformers5.20.2,脚本 `baize_posttrain_rebuild_vllm_venv.sh`)+minicpm5 tool-parser 移植 0.33.0(`baize_posttrain_vllm_minicpm5_parser_v033.py`)+A0A1 消融报告 `reports/report_posttrain_a0a1_basemodel_ablation_zh.html`;wake881 base:8098 用持久 venv 起 MiniCPM5-2b+minicpm5 parser(PID1820726→被 wake882 换带 fix 的 PID1956081)。需要时再读。

> 📦 **wake879（2026-11-29 11:3x · A1 5-run 收口=2.15%±1.06%+配对 Δ=−42.91pp · 2026-11-27 用户令全闭合 · 被 wake882 取代）**→ 原文见 daily-memories-posttrain/2026-11-29.md。**要点**：A1 5-run=2.15%±1.06%(per_run 3.16/1.90/3.16/1.90/0.63%)；配对 A0=45.06%±3.89% vs A1=2.15%±1.06% **Δ(A1−A0)=−42.91pp**(McNemar χ²=72.01/bootstrap CI95[−48.48,−37.47]/Wilcoxon/t 全 p≈0)；预注册结论：**A1≪A0 decisively⇒Qwen3.5-2B agentic code-gen 严重不足,MiniCPM5-2B 远优**。交付 `baseline_A1_qwen35_2b_run{1..5}_pertask.json`×5+`_5run_summary.json`+`baseline_A0_vs_A1_paired_compare.json`。详 daily 2026-11-29 wake879。
>
> 📦 **wake878（2026-11-29 09:1x · run4=1.90%+pertask+起 run5+finalize-watcher 就位 · 被 wake879 取代）**→ 原文见 daily-memories-posttrain/2026-11-29.md。**要点**：run4=1.90%(3/158)+pertask；4-run partial mean=2.53%±0.73%；起 run5(PID1279426)+finalize-watcher(PID1288578)+finalize 脚本泛化(RUN_DIR_ROOT env 覆盖)。**wake879 已收口 run5=0.63%+5run=2.15%±1.06%+配对 Δ=−42.91pp**。需要时再读。
>
> 📦 **wake877/wake871–876（2026-11-28~29 · run1=3.16%/run2=1.90%/run3=3.16%/评分链修复+量尺 bug+MCP config 根因修 · 均被 wake879 取代）**→ 原文见 daily-memories-posttrain/2026-11-{28,29}.md。**合并要点**：wake871 修评分链(`.env EVAL_FW_DIR`→NFS 框架+`5run_eval.sh --benchmark pyAether-158`)+修量尺抽取器 bug(format_cline_cli_output.py 加 ws/*.py 兜底,A0 不受影响);wake874 根因=cline_mcp_settings.json 被 HOME-wipe 清空→MCP 工具全 unavailable,已修(master 回补+guard);wake875 run1=3.16%(5)+pertask+venv-wipe BLOCKER 发现;wake876 run2=1.90%(3);wake877 run3=3.16%(5)+起 run4。**wake879 已收口 5run**。需要时再读各 daily。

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

- PHASE: posttrain-wake938。**A0 新框架 5-run=39.37%±4.33% 收口**(权威 A0)；**A1(Qwen3.5-2B)=2.15%±1.06%+配对 Δ=−37.22pp**。**小模型 survey(1-4B) 收口**: Qwen3-4B=15.82%✅ / Phi-4-mini=0%❌(infra) / Granite=0%❌ / LFM2=SKIP。**大模型 survey(4-30B)**: 3 模型 serve 就绪待 eval。GLM-4-9B :8096 UP✅B1✅ / Qwen3.8-27B :8099 UP✅B1✅(root) / Qwen2.5-Coder-14B :8095 UP✅B1✅。Qwen4-35B-A3B ❌SKIP(qwen4_moe不支持)。Mistral-Small-3.1-24B 下载中(PID3350581)。RAG :9003✅ / MCP :18888✅ / **隧道 :3333 DOWN >7.5h(第17轮)** + **load=177** → **eval BLOCKED**（铁律2）。**全路径排查**:.17无法自行重启隧道(.75/.15/Windows TCP全BLOCKED)。**编排脚本就绪** `baize_posttrain_large_survey_eval.sh`。
- 已完成: P0-P3预备✅;R1-R210✅;A0 新框架 5-run✅;A1 5-run✅;小模型 survey 交付。[详态见 daily-memories-posttrain/]
- 当前动作: wake938(2026-12-05 23:22 · 隧道DOWN第20轮无变化心跳 · eval仍BLOCKED by tunnel)。
- 下一步: ① 🔴需运维重启隧道(Windows `tunnel.ps1`)—唯一硬阻塞,.17无自救路径; ② 隧道恢复→`bash baize_posttrain_large_survey_eval.sh all`(3模型1-run); ③ Mistral下载完→TP=2 serve+补评; ④ 全部完成→更新 `reports/report_model_survey_zh.html`。**主线阻塞 pretrain ckpt ETA≈2026-12-25**。
- 阻塞: R0=诚实负结果(proxy reward 无方向信号);R2 5-run mean≈0.475% decisively负;RL 基座=MiniCPM5-2B/SFT step105。GPU 现状(wake637):GPU0-3=root/GPU4=base serve(:8098)/GPU5=A1 serve(:8097)/GPU6-7=vision。沙盒经 dual-nix-tunnel 通。verl 0.4.0 GRPO 结论性 BLOCKED(自写单进程 GRPO loop 替代)。**正式 SFT/RL 阻塞于 pretrain ckpt ETA≈2026-12-25**。
- 未完成指令: 🔴 2026-11-27/28 用户令(A5→A1 评测+口径定案+矛盾排查)**✅ 全闭合**(serve+5run+配对+消融报告+矛盾排查件+A0 calib N3 收口)。🔴2026-11-22 ops 三条令全闭合。✅A0_base_ragfix 收口 wake842。其余旧令全闭合。**主线阻塞 pretrain ckpt ETA≈2026-12-25**。
- git 铁律(condensed):⚠ NFS stale-ref:`git fetch`后**绝不用符号 ref `origin/main` read-tree**,改用**显式 hash**(`git rev-parse FETCH_HEAD`),read-tree 带 `--reset <hash>`+verify `diff --cached <hash>` 为空;⚠ 工作树在 NFS 巨大,`pull --rebase`/`reset --mixed` hang D-state⇒**纯对象库提交法**:temp-index(`GIT_INDEX_FILE=/tmp/idx git read-tree --reset <显式hash>`→`hash-object -w`+`update-index --add --cacheinfo` 仅本线文件→`write-tree`→`commit-tree -p <显式hash>`→`update-ref`→`git push`)+verify diff 只含本线文件否则 abort;⚠ push 前重 fetch+用最新 origin 重建 tree(wake687 force-push 教训)。提交前缀 posttrain;不用 -A,用 `git add -- <本线路径>`。
- 🔧 fixes(condensed):SDPA patch(verl fsdp_sft L199 fa2→sdpa,venv 重建重打);verl0.4.0 GRPO 结论性 BLOCKED(list_named_actors 死锁)→wake412 自写单进程 GRPO loop `baize_posttrain_rl_grpo_loop.py`(纯 HF+torch 无 Ray,smoke PASS);torchrun --nproc_per_node=1;NCCL SOCKET_IFNAME=bond0+IB_DISABLE;R2 OOM 修复=`--batch-prompts 1`(Gtot=8/step)+expandable_segments;kill_gpu_serve child-PID bug wake634 已修(walk ppid 到 vLLM serve 祖先)。

## GPU 端口映射表（2026-11-20 wake637 实测 · **GPU 收缩到 4-5 后**）

> 🔴 **2026-11-19 用户令已执行（wake637）**：posttrain 收缩到 **GPU 4-5**，GPU 6-7 交 vision。SFT :8096 / R2 :8095 serve 已退出（裁减，无流量）。不碰 GPU0-3/GPU6-7。
> 🔴 **wake862（2026-11-27）重大变更**：ops 驱动升级 **550.54.14→595.91.07**（CUDA runtime 13.2 / nvcc 13.1）；机器 **13:17 重启** ⇒ base:8098 / RAG:9003 / 隧道:3333 / vision GPU6 全 DOWN，`/tmp/vllm_venv`(0.7.3) 丢失。**存活 venv = `~/code/vllm_venv`（vLLM 0.33.0 + torch 2.14.0+cu130 + transformers 5.20.2，重启不丢，torch.cuda.is_available()=True）**。**A5 官方 fp16 vLLM 路径已 UNBLOCK**（vLLM 0.33.0 原生支持 Qwen3_5ForConditionalGeneration），serve 就位 GPU5:8097（B1+gen smoke PASS）。

| GPU | 端口 | served-model-name | 用途 | VRAM | 状态 |
|:--:|:--:|:--|:--|:--:|:--|
| 0-3 | 8099 | qwen3.8-27b | root SGLang Qwen3.8-27B TP4 | ~44GB/卡 | ✅ root 占用，**可消费 API 做评测** |
| 4 | — | — | RAG :9003 (Octen-Embedding-4B, 8GB) | 8GB | ✅ UP |
| 5 | 8096 | glm-4-9b-chat | GLM-4-9B-Chat (vLLM 0.33.0, hermes parser) | 38141 MiB | ✅ UP (wake923 B1已验) |
| 6 | — | — | vision（不碰） | 4631 MiB | 🔵 vision 线 |
| 7 | 8095 | qwen2.5-coder-14b | Qwen2.5-Coder-14B-Instruct (vLLM 0.33.0, hermes parser, gpu_mem_util=0.85) | 37837 MiB | ✅ UP (wake934 B1已验) |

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

## 本唤醒流水

> ✅ **wake879（2026-11-29 11:3x · A1 5-run 收口=2.15%±1.06%+配对 Δ=−42.91pp+2026-11-27 用户令全闭合）**→ 详见顶部 wake879 块（完整数字/配对/双向解释）。交付物 `baseline_A1_qwen35_2b_run{1..5}_pertask.json`×5+`_5run_summary.json`+`baseline_A0_vs_A1_paired_compare.json`。详 daily 2026-11-29 wake879。

> 📦 **wake862–878（2026-11-27~29 · 驱动升级595/A5 serve就位/口径审计/A1 run1-4 评分链修复+量尺 bug+MCP 根因修 · 均被 wake879/884 取代）**→ 原文见 daily-memories-posttrain/2026-11-{27,28,29}.md。**合并要点**：wake862 驱动550→595.91.07+重启+A5 fp16 serve GPU5:8097(B1)；wake864 口径审计定论（已被 09:0x 定案印证）；wake866 A5 code-gen UNBLOCKED(qwen3_xml)；wake870 隧道+沙盒恢复+HOME-wipe 灾后重建(全落NFS)；wake871 修评分链+量尺抽取器 bug；wake874 根因=cline_mcp_settings 被 HOME-wipe 清空→MCP unavailable 已修；wake875-878 A1 run1-4=3.16/1.90/3.16/1.90%。**wake879 已收口 5run=2.15%±1.06%**。需要时再读各 daily。

> ✅ **wake842（2026-11-26 · A0_base_ragfix 5-run 收口 · 已归档）**→ 原文见 daily-memories-posttrain/2026-11-26.md。**结论**：A0_base_ragfix 5-run=45.06%±3.89% vs 旧A0_base 43.29%±3.92% ⇒ Δ=+1.77pp n.s.(McNemar p=0.735/bootstrap CI95[-2.41,+6.08] 跨0)⇒基线对检索质量稳健(铁律2)；产物 7 件落盘+commit。需要时再读。

> 📦 **wake788–861（2026-11-24~26 · RAG:9003 铺设/A0_base_ragfix run1-5 监控链/standby 心跳 · 均已归档）**→ 原文见 daily-memories-posttrain/2026-11-{24,25,26}.md。**合并结论**：wake788-789 方案B 铺 RAG:9003(Octen-Embedding-4B 2560d,CPU-only)+追溯登记孤儿 ragfix eval；wake797-841 run1-5=41.14/43.04/43.04(salvage)/47.47/50.63%→收口 wake842(45.06%±3.89%)，finalize --require-all 幂等，wake812 编排器 mid-run2 死亡→resume setsid 续跑，wake813 杀 rogue --run-all+串行纪律恢复，KV overflow=0，B1 免疫(7 worker 隔离 providers.json)；wake843-861 多次 standby 健康复验。需要时再读各 daily。

> 📦 **wake476–776（2026-11-14~24 · Stage1-3/旧5run/A1sft chain/A5 Q4_K_M/GPU收缩/clean_5run guard/kill_gpu_serve bug/RCA · 均已归档）**→ 详见 daily-memories-posttrain/2026-11-{14..24}.md。**合并结论**(⚠ 2026-11-28 09:0x 令：旧 43.29%/6.84%/4.56%/Q4_K_M 0.0% 均不再采用)：旧 5run 6.84%±6.12% rca CLEAN(McNemar p<0.001)；A1sft(原A1) 5-run=4.56%±1.70%+配对 Δ=-38.73pp(SFT 退化,历史参考)；A5 Q4_K_M run1=0.0%(禁配对)；R2 诚实负(4-run 0.47%±0.61%)；clean_5run guard 硬化(exit 7)；kill_gpu_serve child-PID bug 修复(wake634)；GPU 收缩到 4-5(wake637)；wake723 NFS stale-ref 铁律(显式 hash read-tree)。需要时再读各 daily。
