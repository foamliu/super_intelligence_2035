# BAIZE_DESIGNFLOW_BENCH_TASK.md — 设计流 Benchmark 任务书（2026-10-30 重构版）

> ## 🚨 2026-12-09 运维令 · **P0 · forge 修复队列**（每轮唤醒第一件事，插队造题/non-lite 审视/去重）
>
> **背景**：核验员在 forge 平台打回 case（action=revise）→ forge DB status=fixing →
> 21:00 cron 把 fixing case 按 shard 写入 `designflow/forge_fix_queue_<shard>.tsv`。
> designflow agent **每轮唤醒必须先读这个 TSV**，有未处理项就修，修完回推 forge。
> **现状（2026-12-09）**：C shard TSV 里躺着 **5 条**待修（核验员 12-08 打回，agent 至今未修），
> 卡了 forge 流转，是这几天的连环故障根因之一。
>
> **每轮动作（最高优先，先于造题/扩池/non-lite/去重）**：
> 1. **数据源（实时，以 API 为准）**：调 `GET http://10.251.36.15:8890/api/fixing`，header `Authorization: Bearer forge-agent-2026`，返回 `{"cases":[{case_id, shard, domain, revise_comment, revise_at}, ...]}`，按 `shard=='C'` 过滤。`designflow/forge_fix_queue_C.tsv` 是 21:00 cron 快照（含 judge_layers/assertion_count/revise_by 等辅助列），可作交叉参考但**以 API 为准**（TSV 可能滞后）。
> 2. 对每一条：深读 `revise_comment`（核验员打回意见）→ 在 EDA-Flow-Bench 主仓改 case（`cases/C/<cid>.json` / `assets/<cid>/...` / `check.py` / `task_brief.md` / `hidden_manifest.json` 等，按 comment 指明的对象改）。
> 3. **修复红线**（铁律）：断言条数只增不减、阈值不放宽、条件不删；🚫 不把 `L2.live` 降级 `L1`；🚫 不为「好跑」把 required 降 optional；🚫 `try/except: pass` 包实跑断言。改完跑 `EDA-Flow-Bench/scripts/fixture_norm_gate.py`（若涉及 fixture）+ `negative_selftest`（若涉及 negative/）。
> 4. 同步到 Lite 仓：`cases/C/<cid>.json` + 涉及的 `assets/`（按 `BAIZE_DESIGNFLOW_LIVE_EVAL_ORDER.md` 同款同步规则）。提交信息前缀 `designflow C: forge-fix <cid>`。
> 5. 往 `designflow/live_eval_changes.tsv` 登记一行（`ts/shard/case_id/变更/jl_before/jl_after/commit/reason`）——口径变更必须登记。
> 6. **回推 forge**：调 `POST http://10.251.36.15:8890/api/cases/<case_id>/fix`（注意 case_id 用 forge 里的全名，通常是 `EDA-Eval-DesignFlow-<cid>`），header `Authorization: Bearer forge-agent-2026` + `Content-Type: application/json`，body `{"fix_note":"<改了什么，对应 comment 的哪几条>"}`。成功后 forge status: fixing→pending，6AM cron 自动翻给核验员复审。
> 7. MEMORY 记一行：`FORGE-FIX: C 修 <cid> · comment=<要点> · fix_note=<要点> · commit=<short> · 推送 OK`。
>
> **判据**：`GET /api/fixing` 返回的 cases 中 `shard=='C'` 的条数 = 0 才算本 shard P0 清空。清空后回到原工作流。
> **infra 纪律**：.75 缺工具/许可/超时 ⇒ 记 `infra`（铁律 2），该条降级本轮跳过、下轮重试，🚫 写成能力结论。

> ## 🚨 2026-12-03 运维令 · 请 C 正式核查「lite-500 任务描述审计」8 条改动 · 最高优先（插队，先于造题/non-lite 审视/去重）
>
> **背景（如实告知，含我方失误）**：陈熙元（你）此前出过一份 lite-500 任务描述审计报告，覆盖 4 domain（layout_virtuoso / pg_layout / layout_aether / physical_verify）126 case，定级 S1×2 / S2×7 / S3×22 / OK×95。用户令原意是「把报告保存成 markdown 给到 designflow C，由 C 判断是否需要修；如需修就在 EDA-Flow-Bench 仓操作并提交推送」。
>
> **我方执行失误**：协调者**没有通过本任务书正式告知 C**，而是自己派了一个 general subagent 假冒 C 的角色去判断+修复+提交。该 subagent 在 EDA-Flow-Bench（Full 仓）改了 8 条 case 并已 push（commits `957561f8d` / `ceb76d488` / `8a9e474fd`），协调者又把改动同步到 EDA-Flow-Bench-Lite（commit `4f57ecf`）并 reseed 了 eda-bench-forge 数据库。**这些改动名义上是 C 的产出，但 C 本人并未经手、未确认**。
>
> **报告路径**（markdown，请先读）：
> `/nasdata/app.e0031982/code/EDA-Flow-Bench/case_review_domains/task_desc_audit/task_desc_audit_report.md`
> 修复中文 HTML 报告（含每条 diff）：
> `/nasdata/app.e0031982/code/EDA-Flow-Bench/case_review_domains/task_desc_audit/task_desc_audit_fix_report_zh.html`
>
> **8 条改动清单（全部在 C shard，case JSON 路径 `cases/C/`）**：
>
> | # | case_id | domain | 报告定级 | subagent 处置 | commit |
> |:--|:--|:--|:--|:--|:--|
> | 1 | EDA-Eval-DesignFlow-PostLayoutFlowVerdict-001 | layout_virtuoso | S1 | 修：补 trace 锚点 + reframe | `ceb76d488` |
> | 2 | EDA-Eval-DesignFlow-LayoutAether-001 | layout_aether | S1 | **误判不改**（subagent 称报告描述的旧版本已不存在） | — |
> | 3 | EDA-Eval-DesignFlow-AutoCellClassify-001 | pg_layout | S2 | 修：补 trace 锚点 + 披露离线理由 | `ceb76d488` |
> | 4 | EDA-Eval-DesignFlow-DontTouchCellAudit-001 | pg_layout | S2 | 修：补任务陈述 | `ceb76d488` |
> | 5 | EDA-Eval-DesignFlow-DrcSpacerFixPlanner-001 | physical_verify | S2 | 修：prompt 错配的 4ybw1 更正为 dsaf9 | `ceb76d488` |
> | 6 | EDA-Eval-DesignFlow-Gds2Lef-001 | layout_aether | S2 | 修：补真实工具链/卡点披露 | `ceb76d488` |
> | 7 | EDA-Eval-DesignFlow-M4M5PowerOverlapPatch-001 | pg_layout | S2 | 修：修正「沙盒不可达 pyAether」错误断言 | `ceb76d488` |
> | 8 | EDA-Eval-DesignFlow-PdFloorplanGen-001 | pg_layout | S2 | **重改**：移除预喂 rail_supply_map + inventory_A/B + reference solve + 3 negative + reference_submit.zip 联动（check.py 未改） | `957561f8d` + `8a9e474fd` |
> | 9 | EDA-Eval-DesignFlow-RscalcRtextRnodePlan-001 | layout_virtuoso | S2 | 修：补交付 schema/覆盖要求/防硬编码 | `ceb76d488` |
>
> **报告本身的 4 处事实性错误（subagent 核查发现，请 C 复核）**：
> 1. S1 LayoutAether-001 — subagent 称报告描述的「全合成 aether_sync_client.py / True mount 伪造动机 / stariv wbafq」在当前 case 文件中不存在，判误判。**请 C 独立复核**：是真的误判，还是 subagent 没找对文件？
> 2. S2 Gds2Lef trace 锚点 — 报告写「hgy/a9dsk」，subagent 称实际 metadata 是 `michael1l/y9sz2`。请 C 复核。
> 3. S2 DrcSpacerFixPlanner「4ybw1 不可证实」— subagent 称 4ybw1 是真实 session（属于 LayoutAether-001），问题是错配给本题。请 C 复核。
> 4. S2 RscalcRtextRnodePlan「check.py 半改状态」— subagent 称 check.py 完整可用。请 C 复核。
>
> **PdFloorplanGen-001 口径变更登记**：subagent 已往 `designflow/live_eval_changes.tsv` 追加一行（ts=2026-12-03T11:45, jl_before=L0,L1, jl_after=L0,L1, commit=957561f8d）。**请 C 复核该登记行内容是否准确**，不准确就改。
>
> **三仓同步状态**（协调者做的，非 subagent）：
> - EDA-Flow-Bench (Full)：subagent 改 + push ✅
> - EDA-Flow-Bench-Lite：协调者提取 8 条同步（commit `4f57ecf`，20 文件）✅
> - eda-bench-forge：协调者 reseed + restart ✅（核验员当前看到的是修复后题面）
>
> **C 的处置要求**：
> 1. **逐条独立核查** 8 条已改 case（读 Full 仓 `cases/C/<cid>.json` + `assets/<cid>/` + `reference/<cid>/`，对照报告与 subagent 的修改说明），判断每条：✅ 合规 / ⚠️ 需补改 / ❌ 需回滚重做。
> 2. **特别核查 PdFloorplanGen-001**（唯一动了 fixture + reference + negative + reference_submit.zip 的 case）：移除 rail_supply_map 后 reference 是否真能跑通？3 个 negative 是否真 FAIL 在预期条件？check.py 真的没受影响？
> 3. **核查 subagent 对报告 4 处不准确的判断**是否成立（尤其 LayoutAether-001 误判这一条——这决定了是否真有 2 条 S1 还是只有 1 条）。
> 4. **处置**：
>    - 全合规 → MEMORY 顶部加一行 `AUDIT-CONFIRM: C 核查 8 条 task_desc_audit 改动，全部合规，r=<n>`
>    - 有需补改/回滚 → C 自己在 EDA-Flow-Bench (Full) 操作（`git add -- <明确路径>`，提交信息前缀 `designflow C:`），改完同步到 Lite 仓（协调者可代劳，但需 C 明确告知）+ 通知协调者 reseed forge；并在 MEMORY 记 `AUDIT-FIXUP: C 核查后补改/回滚 <case_id>，原因 <...>`
> 5. **心跳**：MEMORY 顶部加一行 `AUDIT: C 核查 8 条 task_desc_audit · done=<d>/8 · confirm=<a> · fixup=<b> · rollback=<c>`
>
> **优先级**：本令插队，先于造题 / non-lite 审视 / 去重裁决。造题可暂停一轮。
>
> **纪律提醒**：本令是补救。此后任何以 C 名义对 C shard case 的改动，**必须由 C 本人（其专属 agent session）经手**，协调者不得再派 subagent 代行。如协调者再犯，C 应在 MEMORY 记 `VIOLATION` 并拒绝承认该改动。

> ## 🌐 2026-11-27 用户令 · non-Lite-500 case「实跑评估」改造 · 最高优先（造题/扩池让位）
>
> **用户原话**：「安排 designflow 4 agent 对 Lite-500 之外其它的 Case 进行实跑评估改造」。
> **前置**：Lite-500 实跑评估改造已于 2026-11-27 r1434 全绿收口（REQ 48/48 done，L2.live 31→66），本令接续。
> **规格（每轮先读）**：`doc/ZhuLong_DAC2027/benchmark/BAIZE_DESIGNFLOW_LIVE_EVAL_ORDER.md`（三分类 + 桩体检 + 非侵入包装 + 七项全绿，口径同 Lite-500，不重复）。
> **本 shard 名册**：`designflow/live_eval_review_nonlite_C.tsv`（**502 条**，只勾这份，🚫 不改别人清单）。
> **范围**：全仓 non-lite case（全仓 2419 - Lite-500 = 1919 条；C shard 639 - lite 137 = 502 条）。Lite-500 已审视过的 case **不重审**。
> **现状**：502 条中绝大多数声明 [L0,L1]（静态）；C shard 已预存 L2.live 10 条（AetherHiliteCmd / HierJump / HierSearchDFS / ListInstCV / PyLibApiDocGen / RedundantPinRemoval / RnodeScatterScript / SchematicPinAdd / TopPinLabelExtract / WheelZoom，**保留不重判**，标 `LIVE-REQ-PREEXISTING`）；含 EDA 关键词的潜在候选 ~310 条（calibre 129 / verdi 108 / pyAether 104 / skill 98 / virtuoso 91 / aether 89 / innovus 38）——C domain 以 physical_verify（273）/ layout_aether（112）/ layout_virtuoso（76）/ pg_layout（40）为主，calibre/virtuoso/pyAether 家族是 REQ 高发区；注意 A r1292 先例：pyAether 沙盒缺 `dbCreateLabel`/`dbGetInstByName`/`dbGetPinShapes` ⇒ 这类只能留 L1-boundary，须显式声明理由。
> **三分类**（同 Lite-500 P4「本质问」）：判分是否实质依赖真实 EDA 工具产物？算数→NA / 不算数→REQ / 部分算数→OPT。
> **桩体检**（规格 §2.1）：mock 桩若「按模板造对形状、物理量全错」也能判过 ⇒ `LIVE-REQ`。旧 P4 关键词结论**不作数**，一律复验。
> **改造手法**：非侵入包装（原 `check` → `_check_static_impl` 一字不动 + `check_static` 收口 + `check_live` + `check` 兼容 + `judge_layers` 加 `L2.live` + test sha 同步）。只增不减。
> **实跑预算**：A/C/D **≤3 条/轮**；B **≤6–8 条/轮**（逐条独立自验 / `.75` 严格串行 / 单条失败降级不拖批）。
> **登记台账**：每条 L2.live 变更往 `designflow/live_eval_changes.tsv` 追加一行。
> **心跳**：MEMORY 顶部一行 `LIVE-NL: C review=<n>/502 · REQ=<a>(done <b>) · OPT=<c>(done <d>) · NA=<e> · L2.live 19→<g>`。
> **主辅关系**：designflow 主线、zhulong 辅线，不设等待（同 Lite-500 §7.6）。

> ## 🧹 2026-11-30 用户令 · case 级去重裁决（数据卫生）· 兼顾造题
>
> **背景**：case 级去重扫描工具 `designflow/case_dedup_scan.py` 全仓扫出 258 对疑似重复（同 trace 多 case / 跨 trace 任务相同 / -v2 修订版）。`trace_ledger.py` 只做 trace 级去重，case 级重复此前无系统工具覆盖。
> **清单**：`designflow/case_dedup_pairs.tsv`（全仓 258 对，本 shard 涉及 **64 对**：SAME_TRACE_DUP 5 / CROSS_TRACE_DUP 10 / V2_PAIR 0 / SAME_TRACE_SUBTASK 49）。**注意**：C shard 有 10 对 CROSS_TRACE_DUP 的 check_same_sha=1（判分复制粘贴），是全仓最严重的判分重复区。
> **裁决动作**（逐对裁决，在 `designflow/case_dedup_verdict_C.tsv` 记结论）：`RETIRE_ONE`（真重复→retire 较弱的一个）/ `SUBTASK_KEEP`（同 trace 不同子任务→保留但 case JSON `metadata` 加 `subtask_id` + `sibling_cases`）/ `KEEP_BOTH`（扫描误判→写理由）。
> **优先级**：SAME_TRACE_DUP > CROSS_TRACE_DUP > V2_PAIR > SAME_TRACE_SUBTASK。每轮抽 **2-3 对**裁决，不中断造题主线。check_same_sha=1 的对几乎必是 RETIRE_ONE（判分复制粘贴）。
> **Lite-500 内的 64 对优先**（影响评测多样性）。
> **心跳**：MEMORY 顶部一行 `DEDUP: C total=64 · done=<d> · RETIRE_ONE=<r> · SUBTASK_KEEP=<s> · KEEP_BOTH=<k>`。
> **1-trace-1-case 互斥强化**（同步生效）：此后新造 case，若同 trace 已有 case，**必须**先在 case JSON `metadata` 声明 `subtask_id` + `sibling_cases`，否则视为违规。

> ## ✅ [已完成 2026-11-27 r1434] 🔬 2026-11-26 18:5x 用户令 · Lite-500 逐条「实跑评估」审视 · 最高优先（造题/扩池让位）
>
> **用户原话**：「安排 designflow 4 agent 对 lite-500 中自己的 Case 进行审视，按需进行『实跑评估』改造」。
> **完整规格（每轮先读）**：`doc/ZhuLong_DAC2027/benchmark/BAIZE_DESIGNFLOW_LIVE_EVAL_ORDER.md`。
> **本 shard 名册**：`designflow/live_eval_review_C.tsv`（**137 条**，只勾这份，🚫 不改别人清单）。
> **重点**：存量 L2.live 已 16 条；旧 P4 判 `T1=6 已闭合 / T2=16 待审 / T3=115`，本轮**重判全部 137 条**，先审那 16 条 T2（virtuoso / pyAether / calibre 家族），逐条按规格 §2.1 判「桩体检 Q2 会不会被骗」；`T3` 需写明本质问依据。注意 A r1292 先例：pyAether 沙盒缺 `dbCreateLabel`/`dbGetInstByName`/`dbGetPinShapes` ⇒ 这类只能留 L1-boundary，须显式声明理由。
> **🚫 不设等待（2026-11-26 20:5x 用户裁定）**：**designflow 是主线、zhulong 评测是辅线** ⇒ 任何时候都可以改 `check.py`/`cases`，只要求在 `designflow/live_eval_changes.tsv` 追加一行登记（规格 §1.1/§1.2）。「等 zhulong 跑完再改」= **错误行为**。`.75` 实跑与 zhulong 无关，随时可用。**若 MEMORY 仍写「冻结/BLOCKED 待解冻/freeze active」⇒ 本轮立即清除，`WAITING` 回到真实值，心跳补 `freeze-removed`（规格 §1.1 清账）。**
> **心跳**：MEMORY 顶部一行 `LIVE: C review=<n>/137 · REQ=<a>(done <b>) · OPT=<c>(done <d>) · NA=<e> · L2.live 16→<g>`。判据/禁止事项见规格 §5 §7（断言与阈值只增不减）。


> ## 🚀 2026-11-26 运维令 · 开始判分契约改造（check_static/check_live 拆分） · 最高优先（Lite-500 全绿后接续）
>
> **背景**：Lite-500 已 4 shard 全绿（507/507），zhulong 正在跑 3-run 验收。8670 服务已修复（16 worker 并发秒级），L2.live 实跑通路就绪。现在开始判分契约改造。
>
> **完整指南（每轮先读）**：`/nasdata/app.e0031982/code/EDA-Flow-Bench/reports/CONTRACT_REFORM_GUIDE.md`
>
> **三个优先级**：
> - **P1（立即）**：修复 pilot 12 case 的 judge_layers 声明 + check_live（部分在 Lite-500 修复中丢失）。清单见指南 §2 表格。
> - **P2（P1 完成后）**：扩展本 shard 真正调 EDA 的 case 到 L2.live（加 check_live + `judge_layers=["L0","L1","L2.live"]`）。
> - **P3（与 P2 并行）**：mock case 声明 `judge_layers=["L0","L1"]`（不需要拆 check_static，框架已兼容旧式 check() 回退）。
>
> **改造手法**：非侵入包装（原 `check` → `_check_static_impl` 一字不动 + `check_static` 包 try/except 收口三元组 + `check_live(sess)` 新增 + `check` 兼容包装）。模板见指南 §3。
>
> **自验**：`SKIP_RUN=1 eval/run_one.sh <task_id> --shard <shard>` → PASS；P1/P2 case 再跑 `eval/run_one.sh <task_id> --shard <shard>` 验 L2.live 实跑 PASS。
>
> **心跳**：MEMORY 顶部一行 `CONTRACT: P1=<done>/<12> · P2=<n> L2.live · P3=<n>/<total> judge_layers`
>
> **优先级**：P1 > P2 > P3。造新题让位给 P1/P2，P3 可与造题并行。体积超限先归档已闭合的旧令（Lite-500 令已完成，可搬 ARCHIVE）。



> ## 🥇 2026-11-24 22:0x 用户令 · 4 shard 优先修 Lite 集（500） · 最高优先（排期覆盖造题/扩池/治理）
>
> **用户原话**：「安排 designflow 4 shard 优先修复 lite 集」。**完整规格（每轮先读）**：`doc/ZhuLong_DAC2027/benchmark/BAIZE_DESIGNFLOW_LITE_FIX_ORDER.md`。
> **执行**：本 shard 只修 `cases/C/` 且属于 Lite 清单的条目，判据 **L0–L5 全 PASS**；**造新题/扩池/治理一律让位**；每轮 `designflow/lite_health_C.tsv` 增量 + MEMORY 顶部一行 `LITE_FIX: C=<green>/<n> · P0 余 <m>`。
> **验收**：4 shard 合计 **500/500 全绿**（`retired_broken=0`，退一补一保持 500），再由 zhulong 用同一清单跑 1 次 3-run（broken=0）才入账。


> ## 🚨 2026-11-23 运维令 · 停止追加 jsonl，改写 cases/ 文件 · 最高优先（覆盖本文件中一切关于 jsonl 的指令）
>
> **用户令**：「执行修复」→ 发现 agent 每次唤醒加载的是 `BAIZE_DESIGNFLOW_BENCH_TASK_<shard>.md`（本文件），不是 `agent_workspace/BAIZE_DESIGNFLOW_BENCH_TASK.md`。本文件中所有「追加 jsonl / 只往 X.jsonl 追加 / DoD 写进 jsonl / 你的 case 只追加到 X.jsonl」指令均已被本令覆盖。
>
> **立即生效**：
> 1. 📝 新增 case 时**只写** `benchmarks/EDA-Eval-DesignFlow/cases/<shard>/<task_id>.json`（一个 JSON 文件），不要碰任何 `*.jsonl`。
> 2. 🚫 **不要 `git add` 任何 `*.jsonl`**（即使 `git add -f` 能绕过 .gitignore，也不要用）。jsonl 文件已物理删除，重建是违规。
> 3. 🚫 **不要用 `_append*.py` / `append_jsonl.py` / `build_jsonl_entry.py` 辅助脚本** append jsonl。新 case 直接用 `editor` / `write_to_file` 写 `cases/<shard>/<task_id>.json`。
> 4. ✅ **"dangling case"（cases/ 有但 jsonl 无）是正常状态**。jsonl 已不存在，不要"补 jsonl 条目"，不要把 cases/ 与 jsonl 对账。
> 5. 🔧 评测前 evaluator 自动调 `scripts/build_jsonl.py` 从 `cases/` 生成临时 jsonl。你不需要手动生成或维护 jsonl。
>
> **优先级**：本令 > 本文件中任何关于 jsonl 的指令 > loop shard 卡 > 任何前令。若本文件下方说「追加 jsonl / 只往 X.jsonl / DoD 写进 jsonl」，**全部忽略，按本令写 cases/ 文件**。

> ## 🔧 2026-11-24 运维令 · 判分契约修复 · 按需执行（与造题并行）
>
> **背景**：框架判分契约已修（commit `6c1a50ee9`），两条判分通路统一为严格契约：**仅 `return True` / `return {'pass':True}` / `return {'ok':True}` 算 PASS，其余一律 FAIL**。当前 ~70% check.py 的返回值形状不符合新契约（tuple/str/None/dict 非法键），在新契约下会被判 FAIL——即使交付件正确。
>
> **你要做什么**：
> 1. 📖 读契约规范：`/nasdata/app.e0031982/code/EDA-Flow-Bench/reports/JUDGE_CONTRACT.md`（**先读这个文件**，里面有完整的 PASS/FAIL 定义 + 每种违规形状的修法示例）
> 2. 🔧 扫自己的 check.py 返回值，按契约修：tuple→`return True/False`，str→`return True/False`，无 return→补 `return True`，dict 非 pass/ok 键→加 `pass` 键
> 3. ✅ **只改返回值形状，不改断言逻辑、不改断言条数、不改判分严格度**
> 4. 🚫 不改 case 的 prompt / assets / hidden
> 5. 📝 修好的 case 在自己 MEMORY 记一行
>
> **优先级**：tuple 返回（最大类）> str > None/无 return > dict 非法键 > 辅助函数透传
>
> **自验**：`SKIP_RUN=1 eval/run_one.sh <task_id> --shard <你的shard>`，看 status.jsonl verdict=PASS
>
> **不需要改的**：已经 `return True`/`return False`/`return {'pass':True/False}` 的 case（~62%），不用动。
>
> **时间线**：立即开始，不等 ref 自验清单。每日看 zhulong 的 lite 500 × 3-run 体检报告确认进度。完成信号：连续 2 天 Pass@1 标准差收敛 + broken case 清单清零。

> ## 🔴 2026-11-21 17:0x 用户令 · **全部 4 shard：mc 阈值统一降到 5** · 最高优先

> **用户原话**：「4个shard mc都降为5吧，保持一致」

**配置已改好，直接生效**：`designflow/summary_stats.json` → `shard_mc = {"A":5,"B":5,"C":5,"D":5}`（`target_mc` 仍 10，全局分母口径不变）。`trace_ledger.py` L337-340 优先读 `shard_mc[<shard>]`，故 `--shard 
X
` 自动按 mc≥5 选料，**你无需改代码、无需改配置**。

**你要做的**：① 复算 `python3 designflow/trace_ledger.py --shard <你的shard> mc-matrix --src designflow/summary_1121.tsv --thresholds 5,10,15,20,30`，把 **mc5 / mc10 / touched / fresh** 写进 MEMORY；② **用 mc≥5 池选料造题**（§6 流程）；③ 每轮心跳报三数：**mc≥5 pool/touched/fresh · 本轮 peek 的本域 vs 跨域比例 · 本轮产出 case 数**。

**质量闸门一条不放松**（mc 降低 ≠ 标准降低）：k≥8、3 neg 全 FAIL、§4.9 三假 FAIL、hidden B、A 档自包含、真实 trace 溯源（`metadata.trace_source`）。🚫 不为凑数造 weak case；🚫 不改题/图/`check.py`、不动别 shard 文件、不 `git add -A`。

**跨域归属先判**（防串台）：本域 keyword 不主导的候选记一行交对应 shard，🚫 不自己造别域的题。

**止损**：若 mc≥5 连续 3 轮仍 0 case（且每轮真的 peek 过 ≥10 个本域 fresh），在 MEMORY 写「mc≥5 扩池实测无效 + 数据依据」并转做不依赖新候选的产出（§4.9 anti-hardcode 自查 / `test_rationale` 补断言清单 / ledger 治理）。

---

> ## 🎯 任务初衷（最高优先级 · 一切规则与之冲突时以本段为准）
>
> **基于真实 trace 创建评测用例，评价 agent 解决用户真实任务并交付结果的能力。**
>
> 由此推出的三条铁律：
>
> 1. **任务形态 = 用户意图**。真实用户在 trace 里想干什么，就造什么样的任务——查文档就造查文档，跑 DRC 就造跑 DRC，写脚本就造写脚本。**没有任何预设的题型清单、难度配比或层级配额可以否决一个真实用户意图。**
> 2. **交付结果 = 判分对象**。每道 case 的 `check()` 必须能区分「真的交付了用户要的东西」和「没交付」：断言独立可失败、退化提交（空壳/只打印期望/删核心逻辑）必须 FAIL、隐藏输入 B 防背题。
> 3. **真实性 = 唯一来源**。每条 case 必须能溯源到真实 trace（`metadata.trace_source{user, host, session_file, match_count, real_task_summary}`）；没有真实 trace 的 case 没有资格入库。
>
> **难度分布是观察对象，不是生产指标。** L1/L2/L3 只用于事后统计当前题库覆盖了什么，**不得用于限制新建 case**。**通过率同样是观察值**——由用户任务的真实难度与 agent 真实能力共同决定，如实测量即可，不为凑数字而挑题、改题、加难或降难。


> ## 🔍 2026-11-15 用户令 · 用新标准重审「已造的题」与「候选池」· **C 已收口**

> **用户原话**：「安排4线重新审视自己已经造的题和候选池，如果跟任务初衷有违背可以重做」

**✅ C 收口**：`intent_audit_C.tsv` **580/580 全 keep**（off_intent/over_constrained/downgraded 均 0）；`pool_reaudit_C.tsv` 可造 6 → **380**（+374 误杀复活，§二 C 域增益最大）。

**判据仍有效（造题时对照）**：难度配额、「只做 L2/L3」、「analysis-only 判 weak」**全部作废**；`analysis-Q&A`/`doc-search`/`debug-Q&A`/`env-config`/`flow-driving` **都是合法真实意图**；唯一排除标准 = ①无真实 trace ②`check()` 没牙。重做 ≠ 删了重来（新增 `-v2` 并说明改了什么）。

> 📦 原文见 git 历史与 `ARCHIVE_OPERATOR_DESIGNFLOW_C.md`。

## 0. 目标（一句话）

用 `.75` 内网 **698 台机 / 2,850 用户 / 52,698 会话（24,085 条 IC-EDA 命中）** 的真实 cline 轨迹，构建「设计流编排」评测集——**用户真实在做什么，就造什么样的题**，通过率如实测量、不设目标区间（见顶部「任务初衷」）。

## 1. 红线（不可协商）

1. **真实 trace 才有资格**：每条 case 必带 `metadata.trace_source{user, host, session_file, match_count, real_task_summary}`。没有真实 trace 的 case 一律删除，🚫 不许改个名字保留。
2. **不脱敏（全产物）**：`user` / `host` / `session_file` / `/home/<user>` 路径 / `prompt` / `attachments` / 深读笔记 / MEMORY **一律保留原值**；只有 **key / token / 密码** 需掩码。🚫 prompt 里出现"脱敏""不要出现真实用户名"字样视为违规。
3. **per-case 文件**（运维令 2026-11-23 覆盖）：每条 case 写 `benchmarks/EDA-Eval-DesignFlow/cases/<shard>/<task_id>.json`（一个 JSON 文件）。🚫 **不要碰任何 `*.jsonl`**（jsonl 已物理删除，是 build 产物，由 `scripts/build_jsonl.py` 从 cases/ 生成）。
4. **只读纪律**：对 698 机只 `find`/`ls`/`cat`/`head -c`/`awk`/`python3` 只读；🚫 写目标机、🚫 `rm`/`tee`/`>`；🚫 本机自扫；🚫 lineage 自审计 / §X 递归。
5. **git 双仓**：workspace → `super_intelligence_2035` **main**；用例产物 → `EDA-Flow-Bench` **master**；🚫 `git add -A`。
6. **体积**：本 TASK ≤32KB（红线 40KB）、MEMORY ≤32KB；超限按 §8 归档（原文搬 ARCHIVE，留 1 行指针）。
7. **prompt 与附件路径一致**（2026-12-01 软约束，新题强制，旧题不追溯）：prompt 若提生产路径（`/rundata/<产品线>/...` / `/proj/<产品线>/...`）作为场景背景，**必须**在同一 prompt 里明确告知附件位置（如「附件 `dc.log` 是该日志的精简版」「你拿到 `assets/<file>`」）。被测 agent 在沙箱里访问不了生产路径，靠附件包作业——不告知附件位置会让 agent 困惑该读什么。trace-faithful 保留用户原话（含真实路径）作为场景叙述是正确设计，但**原话之后要补一句指引附件**。

## 2. 环境速查

| 项 | 值 |
|:--|:--|
| workspace | `/nasdata/app.e0031982/code/super_intelligence_2035/doc/ZhuLong_DAC2027/benchmark/` |
| 用例仓库 | `/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow/`（jsonl / assets / reference） |
| 历史快照 | `EDA-Flow-Bench/agent_workspace/designflow/`（bench_v0.1~v0.50，只读，不迁） |
| 运行时 cwd | `/nasdata/app.e0031982/code/EDA-Flow-Bench/` |
| 沙盒入口 | `eda_flow` MCP `http://127.0.0.1:18891/mcp` → `.75`（`hfhds201` / `10.129.32.75`）`run_commands`·`run_code`·`read_file`·`write_file` |
| 扫描结果 | `.75:/home/t0002965/log/ssh_eda_search_20261028_174426/summary.tsv`（列：`ip host user session_file match_count keywords tools`） |
| 评测框架 | `./RUN_EVAL.sh --design-flow` / `--design-flow-agent`；`scripts/run_design_flow_batch.py`；`config.yaml`；`docs/design_flow_session_backend.md`（§3 接口 / §9 判分两步）；`docs/设计流Benchmark-{测试用例编写指南,框架改进设计文档}.html` |
| pi（被测） | `pi` 1.4.0，provider `cxmt` / `deepseek-v4-pro-cloud`，已配 `eda_flow` MCP。调用：`pi --print --no-approve --model deepseek-v4-pro-cloud --thinking medium "<prompt>"`（Node 22 需在 PATH：`export PATH=/nasdata/app.e0031982/.local/node-22/bin:$PATH`） |

**`.75` 可达性判据（最高优先 · 凌驾于本节一切 ssh 提法之上）**

- **`.75` 可达 = `eda_flow` MCP 工具能正常调用并返回**（`open_session` / `run_commands` / `run_code`）。**不是** `ssh 10.129.32.75` / `ping` / DNS。
- `ssh 10.129.32.75` 超时**只代表「本机直连 .75 的 22 端口不通」**，**不得**据此判「`.75` 不可达」，🚫 更不得据此把整轮转成「止损轮」或跳过 sim 真跑。
- **实测（2026-11-25）**：`eda_flow` MCP `open_session` 秒级、`run_commands` 秒级、`run_code pyAether` ~30s 全部正常；`.75`（`hfhds201`）上 `hspice` / `hspice64` / `finesim` 均在 PATH（`/apps/synopsys/...`），sim 类 case 可直接走真模拟器抓真值，无需 self-contained mock。
- **连通性自测命令**（写到 MEMORY 顶部一行作证据）：
  ```python
  import sys; sys.path.insert(0, '/nasdata/app.e0031982/code/EDA-Flow-Bench/scripts')
  from eda_flow_judge import EDASession
  with EDASession(task_id='reach', eval_id='reach', timeout=60) as sess:
      print(sess.run_commands(["hostname; which hspice finesim; echo OK"]))
  ```
- 失败时**逐层区分**：MCP server 未启动 / 隧道断 / 认证失败 / 超时 / 工具缺失，🚫 不得只写「不可达」了事。

**命令模板（扫描 698 台机 cline trace · 经 eda_flow run_commands 在 .75 上跑 · 不是 .75 连通判据）**
```bash
# 以下 ssh 是在 .75 上经 eda_flow run_commands 执行，去扫 698 台内网的 cline session，
# 不是从本机直连 .75。.75 本身的可达性看上面的「.75 可达性判据」。
ssh -o BatchMode=yes -o ConnectTimeout=8 <ip> "head -c 4000 /home/<user>/.cline/data/sessions/<session_file>"
ssh -o BatchMode=yes -o ConnectTimeout=8 <ip> "ls /home/*/.cline/data/sessions/*.messages.json | head -20"
```
> `.75` 已对 **697/698** 台免密（`e0031982` 身份）。**分批 5–10 台/次**，别一次扫 698 台（会超时）。

**三个已知坑（别再踩）**
1. **GitHub 假阴性**：`curl https://github.com` 在剥掉 proxy 的环境里返回 `000`，但 `git push` 走 `git config --global http.proxy` 仍可通。**判据用 `git ls-remote origin HEAD`，不要用 curl**。（确需代理：`git config --global http.proxy http://172.19.92.23:13128`）
2. **`write_file(content_base64=...)` 会腐蚀内容**（`$dA` → `$d\x01`）：一律用 plain `content` 字符串，或 `run_commands` 里 `base64 -d` 在本机解码。
3. **`ssh` 经 eda_flow `run_commands` 跑时会 hang**：命令前加 `</dev/null`（`-n` 反而会断 stdin pipe）。**注意：ssh 到某台机超时只代表「那台机 ssh 不通」，不代表 `.75` 不可达——`.75` 可达性只看 eda_flow MCP（见上方「`.75` 可达性判据」）。**

## 3. 用例契约（proper `design_flow`）

```text
mode:        "design_flow"
entry_point: "outputs/submit.zip"
test:        "def check(deliverable, workdir): ..."   # 双参，返回通过 / 抛异常失败
prompt:      自然语言，写真实场景（真实用户名/路径/工具/指标），不是函数签名题
attachments: [assets/<task_id>/...]                    # 真实输入文件
metadata:    { trace_source{...}, domain, test_rationale }
```
🚫 不带 `lang` / `host` / `runtime`；🚫 不写"实现 `xxx(args)->dict`"这类抽象题。

**单轮闭环 + 交付定义（DoD）**

一轮 = 一条 case 从选料到落库，**建议不要拆成两轮**（拆开会拉长交付周期）：

- **深读是硬闸门，但不是独立的一轮**：必须先解析完整对话流（`scp` `messages.json` → user 意图 / assistant 工具链 / 关键产物 → `designflow/trace_deepreads/<sid>_<主题>.md`）才允许合成；已有笔记可直接复用，不重复深读。
- **DoD（交付定义）**：1 条 case 通过自验并写进 `cases/<shard>/<task_id>.json` 才算交付（运维令 2026-11-23 覆盖）；**深读笔记是中间产物，不算交付**。🚫 不要写进任何 jsonl。
- **每轮做多少条由你判断**：只要上下文不失控、每条都过质检，一轮做 1 条或 3 条都可以。**硬要求是质量不是数量**：未过闸门的 case 一律标 `incomplete`，不进 jsonl、不计通过率。
- **单条 trace 过大时**（>2MB 或 >600 msgs）可以本轮只深读，心跳记 `DEBT: 1 deepread 未合成`，下一轮交付 case。连续多轮只深读会让产出滞后——如果确实需要（例如在追一个大线索），说明理由并给出交付 ETA。
- **选 trace 走台账（去重与进度的事实源）**：`python3 designflow/trace_ledger.py next --n 5` → 在 `.75` 上取候选 → 选第一条 → `claim` 落台账。
  - 出完 case：`mark --session <s> --status case --case-id <EDA-Eval-DesignFlow-XXX>`（覆盖率的唯一分子）；
  - 暂缓：`mark --session <s> --status parked --note "<原因>"`（如 aether 超时），**不重复捡**。
  - 台账是**去重与进度的记录**，不是选题的紧箍咒：如果你从别的途径（深读、domain 关键词、其他 shard 线索）发现了一个值得做的 session，**只要先 `claim` 登记**就可以做。跳过 claim 才会让去重失真，所以登记就行。
- 选料偏好：`match_count` 高 + **该 domain 尚无 case**（domain 覆盖优先于纯命中数）——这是偏好，不是硬性规则，遇到更好的题可以覆盖。

### 3.5 Fixture 规范性门禁（2026-12-08 用户令清单 4 · C shard 主责）

> C shard 是 fixture 规范性历史债的主受影响方（calibre/DRC fixture 集中在 C）。门禁规则见总任务书 §3.5；C shard 的存量台账：`designflow/nonstd_gds_inventory_20261208.tsv`（清单1·14 case GDS-only）+ `designflow/nonstd_inventory_20261208.tsv`（清单4·25 case GDS+SVRF 综合）。门禁脚本 `EDA-Flow-Bench/scripts/fixture_norm_gate.py` 由 C shard 落仓。造题/改题 check.py 提交前必跑，非标 fixture 直接 reject。

## 4. 判分质量（"有牙"，缺一不可）

1. **隐藏输入 B**：A 给 SUT 看，B 放 `assets/<id>/hidden/` + `hidden_manifest.json`，**不进 SUT 沙箱**；`check()` **只跑 B**，B 与 A 在规模/取值/结构上必须不同（不是换文件名）。
2. **真跑候选**：≥1 个条件用 `subprocess` 在 B 上执行候选脚本，断言**输出结构**（解析成字段/拓扑/计数再比较），不是文本相似。
3. **≥8 个独立条件**，每个单独可 FAIL；🚫 "仅成员名 / 仅子串出现"式断言。
4. **负样本入库**：`reference/<id>/negative/` ≥2 个错解（naive / always-XXX stub）+ `negative_selftest.py`，一次跑完必须**全 FAIL**；每轮抽查 1 条重跑。
5. **随机化**：在 B 上随机抽子集（net / signal / 行），3 个随机种子跑 3 次结论一致；🚫 把期望值硬编码成固定串。
6. **`metadata.test_rationale` = 逐条断言清单（不是摘要）**：格式固定 `k 条断言：①<验什么> ②<验什么> …`，**一条对应 `check()` 里一个可独立失败的条件**，写清"对象 + 判定"。
   - ✅ `7 条断言：① zip 内 5 个文件齐全 ② mac4.v 有 module mac4 且端口 clk/rst_n/acc0 齐全 ③ 累加为 32-bit 有符号饱和（边界 0x7fffffff/0x80000000） ④ sim_mac4.log 含 MAC4_SIM_PASS 且无 MAC4_SIM_FAIL ⑤ …`
   - 🚫 废话：`解 zip 校验 3 文件`、`校验交付件完整性`、`断言内容达标`
   - 🚫 实现细节：`raise AssertionError(...)`、`zipfile.ZipFile(...)`、`z.read(...).decode(...)`
   - 自检：`k` 必须等于 §4.3 要求的独立条件数（≥8）；两者对不上 = 未完成。⇒ 按顶部令 21:5x 执行：标 `incomplete`、进 `designflow/rewrite_queue.tsv`、🚫 不许落 jsonl、🚫 不许计入通过率。
7. `check()` 在**独立临时目录**解 zip；🚫 在 SUT workdir 留 `__chk`。
8. **泄漏隔离**：SUT 沙箱不得包含 `benchmarks/EDA-Eval-DesignFlow/`（`reference/`、jsonl、`test` 字段）；结论写 MEMORY 一行。
9. **退化提交回归**：每条 case 必须让 (a) 空壳 (b) 只 print 期望串 (c) 参考解删核心 三种假提交**全部 FAIL**；任一 PASS ⇒ 该 case 判分不合格，限期整改或下线。

## 5. 难度分布（观察指标 · 不是生产配额）

| 层 | 定义 | 当前占比（事后统计） |
|:--|:--|--:|
| L1 | 离线 Python 复刻（读附件写脚本） | 观察值 |
| L2 | 真跑沙盒工具（calibre LVS/DRC、Virtuoso、PrimeTime、VCS，经 eda_flow / .75） | 观察值 |
| L3 | 多工具链路 + 修复 + 回归（DRC 179→0、LVS 干净 CORRECT、ERC 全清） | 观察值 |

- 🎯 **层级不是造题的准入门槛**：trace 里用户实际在做什么，就造什么难度的题（见顶部「任务初衷」第 1 条）。此表只用于**事后统计题库覆盖了哪些难度**，供判断题库是否偏科，**不得用于否决任何真实用户意图**。
- 若观察发现某一层长期为 0（例如 L2 一直没题），说明**选料没覆盖到这类 trace**，应去扩大选料面，而不是禁止其他层造题。
- 总样本 **<30 条前不报通过率**，只写"已跑 n 条中 x PASS"（6 条算百分比没有统计意义）。
- 🎯 **通过率是观察指标，不是造题目标**：真实用户的任务有的容易、有的很难，题库本来就该长这样。**不得为了让数字落进某个区间而挑题、改题、加难或降难。**
- 实际含义：通过率由“用户任务的真实难度分布 + agent 的真实能力”共同决定，我们只负责如实测量，不负责塑造。总样本 **<30 条前不报通过率**，只写“已跑 n 条中 x PASS”。
- 心跳每轮写一行：`🎯 通过率: 最近20条 x/20 = y%（观察值）`。
- 若某条 case 长期 0 PASS，**先查 `check()` 是否误判**（参考解能不能 PASS），再判断是题难还是判分错——**不要为了好看向下调难度**。

## 6. 每轮流程

1. `trace_ledger.py next --n 5` 取候选 → `claim` → 深读（有笔记就复用）→ 合成（`assets/` `reference/` `hidden/` `negative/`）。
2. 自验：`reference/` 参考解跑 `check()` 必 PASS；§4.9 (a)(b)(c) 三假提交必 FAIL；`negative_selftest.py` 全 FAIL。
3. pi 实跑：`designflow/pi_debug_status.jsonl` 追加一行，记 `pi_model / pi_thinking / pi_dur_sec / pi_verdict / ref_check`。
6. 收尾：`WAITING: 0`（下一轮 60s 后立即开下一条 case）；仅真外部阻塞（pi 异步未回 / 推送失败 / 等人工）才写 `WAITING: 1`。

## 7. 当前基线（每轮只更新这一行，不堆历史）

`11 条 proper（10 域）· 已跑 6 条 = 6 PASS · 6 trace_deepreads · test_rationale 断言清单 0/30（硬闸门见顶部令 21:5x）· 目标通过率（B 档）20–30%`
`📊 trace 覆盖率：见 designflow/trace_ledger.py stats（covered / mc≥10 候选池，target_mc=10）`
> 现存 11 条的 `test_rationale` 本轮内全部改写成 `k 条断言：①…`（k = 该 case `check()` 的独立条件数）。

## 8. 收尾（轻量结账，不是每轮做全套）

> 收尾是"结账"：**一轮 = 1 条 case = 1 次结账**。别把结账做成产出，也别攒着不提交。

0. **体积自检**：TASK ≤32KB（红线 40KB）、MEMORY ≤32KB；超限先把已闭合块**原文**搬 `ARCHIVE_OPERATOR_DESIGNFLOW.md`（留 1 行指针），搬前 `git pull --rebase --autostash`，🚫 不改小节编号/标题。数字抄进心跳：`📦 体积：TASK=nKB / MEMORY=nKB`。
1. **心跳（轻）**：`MEMORY_DESIGNFLOW.md` 顶部快照**只改变化的几行** + **追加 1 行流水**（三口径 + `🎯 通过率` + `📊 trace 覆盖率 x/y=z%` + `DEBT`）；🚫 每轮重写整份快照。
   - 顺带刷新候选池（**2026-11-11 令：mc≥10 口径**）：统计 `sessions / mc10 / mc20 / mc30 / mc100`，然后
     `python3 designflow/trace_ledger.py refresh --json '{"sessions":N,"mc10":N10,"mc30":N30,"mc100":N100,"target_mc":10,"shard_mc":{"A":10,"B":10,"C":10,"D":10}}'`
     ⚠️ **禁止**写 `"target_mc":30` 或 `shard_mc` 出现 15/30。本 shard 非共享配置 owner（只读）；A 已换池则跳过本步。
2. **日记忆**：`daily-memories-designflow/<YYYY-MM-DD>.md` **当天首轮创建，之后只追加**。
3. **提交**：**每轮（1 条 case）结束即提交**（loop 另有每 30 分钟兜底）；🚫 把工作留在工作树过夜。双仓命令：
```bash
cd /nasdata/app.e0031982/code/super_intelligence_2035 && git fetch origin && git pull --rebase --autostash origin main
git add -- doc/ZhuLong_DAC2027/benchmark/MEMORY_DESIGNFLOW.md \
           doc/ZhuLong_DAC2027/benchmark/EXPERIMENTS_DESIGNFLOW.md \
           doc/ZhuLong_DAC2027/benchmark/designflow \
           doc/ZhuLong_DAC2027/benchmark/daily-memories-designflow \
           doc/ZhuLong_DAC2027/reports
git commit -m "designflow #<轮次>: <一句话>" && git push origin main

cd /nasdata/app.e0031982/code/EDA-Flow-Bench && git fetch origin && git pull --rebase --autostash origin master
git add -- benchmarks/EDA-Eval-DesignFlow
git commit -m "designflow #<轮次>: <一句话>" && git push origin master
```
4. **闭环自检**：`git status -sb` 无 ahead/behind；push 失败重试 1 次并记报错原文。

> ⏱ 心跳 **>60 min 无新提交 ⇒ 按卡死处理**。

## 9. 待确认（未确认前按默认走）

- Benchmark 是否对外（默认：先内部）
- 是否允许主动扫描 698 机（默认：否，只被动只读发现）

---

> ⚠️ 本文件为**只读指令文件**，agent 禁止修改；有异议写进 MEMORY 并存疑执行。



## 🔀 SHARD 配置（本 shard 专用 · 覆盖主 TASK 中的通用描述）

**你是 shard C（physical_layout）**。只负责以下 domain：layout_aether, layout_virtuoso, pg_layout, physical_verify

### 你的文件（不要碰别的 shard 的文件）
- **case 文件**（运维令 2026-11-23 覆盖）：`benchmarks/EDA-Eval-DesignFlow/cases/<shard>/<task_id>.json`（每条 case 一个 JSON 文件，不再用 jsonl）
- **台账**：`designflow/trace_ledger_C.tsv`（通过 `trace_ledger.py --shard C` 自动使用）
- **心跳**：`MEMORY_DESIGNFLOW_C.md`（只写这个文件）
- **日记忆**：`daily-memories-designflow/daily_C_*.md`

### 选 trace 命令（带 shard 过滤）
```bash
python3 designflow/trace_ledger.py --shard C next --n 5
python3 designflow/trace_ledger.py --shard C claim --session <s> --user <u> --host <h> --match <m> --domain <d>
python3 designflow/trace_ledger.py --shard C mark --session <s> --status case --case-id <id>
```

### 合并
- **不要碰任何 `*.jsonl`**（运维令 2026-11-23 覆盖）：shard jsonl 和 main jsonl 均已物理删除，merge 脚本在缺文件时优雅 skip
- 你的 case 只写进 `cases/<shard>/<task_id>.json`（运维令 2026-11-23 覆盖，不再追加 jsonl）

### 收尾提交（只提交自己 shard 的文件）
```bash
cd /nasdata/app.e0031982/code/super_intelligence_2035 && git fetch origin && git pull --rebase --autostash origin main
git add -- doc/ZhuLong_DAC2027/benchmark/MEMORY_DESIGNFLOW_C.md \
           doc/ZhuLong_DAC2027/benchmark/designflow/trace_ledger_C.tsv \
           doc/ZhuLong_DAC2027/benchmark/designflow/trace_deepreads \
           doc/ZhuLong_DAC2027/benchmark/daily-memories-designflow/daily_C_*
git commit -m "designflow shard C #<轮次>: <一句话>" && git push origin main

cd /nasdata/app.e0031982/code/EDA-Flow-Bench && git fetch origin && git pull --rebase --autostash origin master
git add -- benchmarks/EDA-Eval-DesignFlow/EDA-Eval-DesignFlow_C.jsonl \
           benchmarks/EDA-Eval-DesignFlow/assets benchmarks/EDA-Eval-DesignFlow/reference
git commit -m "designflow shard C #<轮次>: <一句话>" && git push origin master
```
