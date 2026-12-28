# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态
> 🎯 **12-29 05:1x · 巡检（无新令）：ds arm8(pi) eval 收口（10-way 第四臂）Pass@1 = 79.2%（396/500, infra=0）**。glm arm8(pi) eval 继续（03:56 起，~1h15m，docker sympy-19040 活）。**10-way 已收口 4 臂**：ds arm7 opencode 76.4% / glm arm7 opencode 72.8% / flash arm8 pi 67.0% / **ds arm8 pi 79.2%**。pred 计数（各/500）：arm7 ds501✅/glm501✅/flash501(resume收尾)/kimi432 · arm8 ds501✅/glm501✅/kimi450/flash501✅ · arm9 ds475/glm485/kimi449/flash377。predict 父 7 健康 + glm arm8 eval 父(133637)健康；0 孤儿 find//pytest/runaway；opencode 1.19.6✅；gw_proxy 9170-9181 LISTEN；mem avail 169G；inbox 无新令（RUN373/374=12-27 旧 relay 诊断，非本线令）。ERROR=0。WAITING=1（eval+predict 异步）。
> 📦 12-29 例行巡检 ×~24（无新令；arm8 glm 停摆 498/500→resume 1599669 重跑 2 sphinx 题；arm8 ds pi / arm7 flash opencode 两 resume 稳步推进 491→496 / 490；逐轮清孤儿 find//pytest 树 + 核活 find/=pi/opencode 工具调用勿杀）→ 原文见 daily-memories-harness/2026-12-29.md
> 🎯 **12-29 01:2x · 里程碑：arm8 ds(pi) 首轮收口（500/500 → 411 real/31 ability/59 infra，59 全白天 429）→ 删 59 + resume 1139684；arm7 flash 32 infra 重 resume 1320076（flash 上游夜间恢复 HTTP 200）**。→ 细节见 daily-memories-harness/2026-12-29.md
> 🎯 **12-29 00:0x · flash arm8=pi eval 收口（10-way 第三臂）· Pass@1 = 67.0%（335/500, infra=0）**。**10-way 已收口 3 臂**：ds arm7 opencode 76.4% / glm arm7 opencode 72.8% / flash arm8 pi 67.0%。
> 🎯 **12-28 20:1x · 里程碑：qwen arm6 en 收口（第6/6路）+ ds arm7 opencode eval 收口（10-way 第二臂 76.4%）→ 双交付**：① qwen arm6 en **79.4%（397/500）** vs arm5 zh 56.0%，Δ+23.4pp 救回率 71.8% McNemar p=0.0 ⇒ 语言 qwen 组也显著（**语言普适性 6/6：SWE 五组全显著、TB 组不显著**）；qwen 7-way 报告 `report_harness_7way_qwen3_8_27b_500_1214_qwen3827b6x500_zh.html`。② ds arm7 opencode 76.4%（382/500）。
> 🎯 **12-28 16:2x · Policy token 开销根因分析报告已交付**：`run/reports/report_harness_policy_token_rca_zh.html`。核心：token 增长 99%+ 来自 input context 累积膨胀（非 output 长篇）；决定因素是 deny 恢复速度（Flash 5.7s vs Qwen 116.5s）；机制假设修正为「input token 累积」。生成器 `run/harness/gen_policy_token_rca.py`。
> 🎯 **12-28 07:05 · glm arm7=opencode eval 收口（10-way 首臂）· Pass@1 = 72.8%（364/500, infra=0）**。glm 组跨臂：arm4 cline 73.0% / arm6 qiming-en 71.4% / arm7 opencode 72.8% / arm5 qiming-zh 45.6% ⇒ opencode 与 cline/qiming-en 同档、显著高于 qiming-zh。
> 📦 12-28 例行巡检 ×~100（无新令；10-way arm7/8/9 稳步 + flash arm8 pi resume→resume2→resume3 收口 + 逐轮清孤儿 find/ 树与 runtests.py runaway）→ 原文见 daily-memories-harness/2026-12-28.md
> 🎯 **12-27 13:0x · 10-way 扩 3 臂（arm7=opencode/arm8=pi/arm9=codex）canary ✅ + 4 组全量已起（用户令①）**：三臂 canary 全过、模型身份=deepseek-v4-pro-cloud。关键修复：codex 0.172.0 在 node v12 下静默退出 → `CodexDriver` 改用 bun 跑 codex.js + `-c base_url`。脚本 `launch_swebench_arm789_any_model.sh` / `eval_swebench_arm789_any_model.sh` / `gen_report_10way.py` / `canary_arm789_any_model.sh`。
> 🎯 **12-27 12:2x · arm4(cline) RCA 已交付（用户令②）**：`reports/report_harness_cline_deepseekv4pro_arm4_rca_zh.html`。结论：①模型身份=deepseek-v4-pro-cloud（无回退）；②94 空 patch 全 tt>0、0 infra；③54/94=1800s 超时截断；④40/94 非超时无 patch。根因=cline(`--thinking low`)+deepseek 强推理 → 多轮长思考+高频工具调用（api_calls 42,485 全臂最高）→ 1800s 不足。60.4% 真实但被超时系统性压低。建议重跑 54 条超时题。
> 🎯 **12-27 07:4x · 语言普适性 7-way 报告 5/5 交付**（arm6 qiming-en vs arm5 qiming-zh）：deepseek +9.0pp · kimi +33.6pp · glm +25.8pp · flash +30.2pp 全显著；TB doubao +2.6pp 不显著。qwen 待补第 6 路。生成器 `gen_report_7way.py` + `gen_report_tb_7way.py`。
> 📦 **归档指针（2026-12-27）**：12-26 git 防覆盖/自纠 ×3、12-24/12-21 git 自纠、RSI-Infra-Bench、qiming 三组 RCA、qiming trace RCA、qiming 语言消融(60题)、arm6 500×5 启动、单路 eval 工具链、matplotlib 排障、flash infra 口径纠偏 → ARCHIVE_OPERATOR_HARNESS.md「归档 2026-12-27」节。
> 🔴 **用户令（当前两条，原文见 BAIZE_HARNESS_TASK.md 顶部；曾两次被 auto-commit 回滚，已恢复，防再覆盖注记在案）**：① **10-way 扩 3 臂**（arm7=opencode/arm8=pi/arm9=codex，SWE 4 组 → `gen_report_10way.py` → 4 份 `run/reports/report_harness_10way_<model>_500_<run_tag>_zh.html`）——**进行中，已收口 3 臂**；② **deepseek arm4(cline) RCA** —— **已交付**。
> 🔴 **用户令 · 2026-12-23 · arm6 六路独立收口（哪路先完成就自行 eval/报告）** —— ✅ 已 6/6 全交付。已落盘任务书顶部。
> 🔴 **12-24 10:0x · 事故修复 · `code/Qiming` 被用户移到 `harness/Qiming`**：`run_qiming_predict.py` 硬编码路径 → 五路全断。修法：symlink + 候选列表 fallback。损伤（空 patch 无 usage）已存 `manifests/resume_infra_*.txt`，收口后 resume 补齐。
> 🔴 **用户令 · 2026-12-22 · 新增 arm6 = qiming + 英文（500×5 组 + TB 89 题共 6 路）** —— ✅ 6/6 交付。唯一自变量=system prompt 语言（`--lang en`，逐字等价翻译 commit 08a3ec3）。判据=arm6 vs arm5 逐组 McNemar。
> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**：relay 4104252 ppid=1 健康在跑（单实例）。✅
> 📦 2026-12-20 仓库级事故 ×2（`19c7245f8d`/`336a56c85e` 误删全树 24k 文件）· ✅ 闭环、`run/harness/` 3451 文件已回 git。
WAITING: 1
ETA: 10-way 收口顺序：arm8 ds(pi) ✅ 79.2% + arm8 glm(pi) eval 中（03:56 起）→ 收口后 `gen_report_10way.py`（ds 差 arm9、glm 差 arm9）；arm7 flash(500，resume 1320076 中) → 收口后扫空 patch → eval；其余 arm7 kimi(432)/arm8 kimi(450)/arm9 四组(ds475/glm485/kimi449/flash377) 白天 429/quota 重、收口时 resume infra。各 Pass@1 详见 run/reports/*.html + summary JSON。
```
PHASE:        Phase 10 · 五组并发 ✅ 5/5 + qiming 语言消融 ✅ + arm6=qiming 英文 ✅ 6/6 + 🔴🔴 **10-way 扩 3 臂（进行中，已收口 4 臂：ds arm7 76.4% · glm arm7 72.8% · flash arm8 pi 67.0% · ds arm8 pi 79.2%；glm arm8(pi) eval 中）** + 🔴 qwen arm6 ✅ 79.4% + 🔴 RSI 硬阻塞 BLOCKED(H200≥130GiB)
                 当前动作:   12-29 05:1x · ds arm8(pi) eval 收口 79.2%；glm arm8(pi) eval 继续（03:56 起，docker 活）；arm7 flash(opencode) resume 1320076 收尾中；arm9 四组/arm7 kimi/arm8 kimi predict 稳步（白天 429 常发）。
                 下一步:   ① glm arm8(pi) eval 收口。② arm7 flash resume 收口 → 扫空 patch → eval。③ arm9 四组 + arm7/8 kimi 白天 429 重、收口时 resume infra。④ 每组全部 arm0-9 收口后 `gen_report_10way.py` 出对应模型 10-way HTML（目前无模型齐 10 臂）。⑤ 每轮巡检顺手清孤儿 find//pytest（仅杀 ppid=1 孤儿）。
                 阻塞:        ① RSI-Infra-Bench 硬阻塞=无 H200 级(≥130GiB) GPU。② codex arm9 白天 429/quota 重(自适应回退已生效，infra 空 patch 待 resume)。③ flash 上游白天易 ConnectionReset（夜间已恢复）。
    ERROR_COUNT:  0
```
> 📦 wake1483~wake1596 心跳原文（~110 条空闲巡检）+ 已闭合历史段（trace 核验 6 臂 / ETA / 6 臂重启 / run_tag 日期前缀）→ ARCHIVE_OPERATOR_HARNESS.md + daily-memories-harness/*.md
