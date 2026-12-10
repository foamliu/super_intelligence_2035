# daily_D_2026-12-11 r2431 — non-Lite D 桩体检 NA-reconfirm 轮 (2 case, §7.4 waveform 红线专项)

## 唤醒首查（P0 forge-fix 最高优先）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 7 条 cases
- by_shard: A=5, C=2, **D=0** → P0 维持 clear，无 forge-fix 动作。
- forge_fix_queue_D.tsv 5 行是 2026-12-08 滞后快照（r2410–r2418b 已全修完，7 条全 pending 待 6AM cron 翻核验员复审），以 API 为准。
- .75 REACH_OK（eda_flow MCP open_session/run_commands 秒级，r2425 已证；本轮桩体检纯本地 subprocess realbin=0 未用 .75）。

## 工作流选择
- 2026-11-27 用户令 non-Lite-485 桩体检 = 最高优先（造题/扩池让位）。
- r2425 触 §6 止损（mc≥5 高 mc D-domain fresh 池饱和），转 non-Lite 桩体检。
- 本轮做 §7.4 造题红线第 1 条「看图题不许降级成读数值」专项，抽审 2 条 r1-stale-NA waveform 域 case：
  ① WvEyeDiagExtTrigMethodQA-001 (waveform, qiang3xu@hfeg0pgn094 mc22)
  ② WaveCmpReuseMode-001 (waveform, rongjiez@hfeg0pkn005 mc11)

## 并发避碰
- EDA-Flow-Bench 工作树有并发 agent 活动：M EyeApertureSelect-001/negative_selftest.py、M PortCatch-001 prompt/task_brief、untracked CcrNetlistConnExtractProduce/Sram6tCharDeckGenProduce/WlSweepMt0PivotGapProduce negative。
- super_intelligence 工作树：M MEMORY_D.md（并发 D agent）、M live_eval_changes.tsv、M case_dedup_verdict_B.tsv。
- 本轮选 WvEyeDiagExtTrigMethodQA + WaveCmpReuseMode（与并发 EyeApertureSelect/PortCatch 不重叠），桩体检不碰 cases/D/*.json（仅本地 subprocess 跑 reference check + 自构 stub），live_eval_review_nonlite_D.tsv 用 fcntl LOCK_EX 安全更新。

## ① WvEyeDiagExtTrigMethodQA-001 — NA-reconfirm, no GAP
- **trace**: qiang3xu@hfeg0pgn094 sess 1793779123814_1uhpn mc22，用户问「waveview eye-diagram external trigger, how to set?」。
- **task**: 产 wv_method_guide.py（markdown 手册解析器 → 结构化 JSON 操作指南），读 WaveView 方法手册 + 自然语言问题输出 JSON。
- **check**: 12cond a-l。a zip 含 wv_method_guide.py+out_A.json；b py_compile；c A out_A.json 合法 JSON 7 键；d B subprocess stdout 合法 JSON 7 键；e B methods 覆盖 gui_manual+script_based；f primary_method 已选（非 unknown）；**g cited_sections 必须全部为 B 手册真实 heading（反幻觉，要求真解析 B）**；h parameters 非空每行 parameter/value/description；i prerequisites 非空含 jitter/license；j report.txt 含 method/step/parameter；**k anti-hardcode B stdout 含 0 个 A-only token（eye-diagram/external_trigger 等 30+）**；l 3-seed idempotence md5 一致。
- **验证**:
  - REF check(reference_submit.zip, workdir): **return True** PASS（12/12）。
  - negative_selftest: 3 neg ALL FAIL [empty_stub→FAIL c / print_only→FAIL e / core_deleted→FAIL d]，ALL_NEG_FAIL=True exit0。
  - **§2.1 桩体检 right-shape-wrong-value stub**: 自构 stub（7 键合法 JSON + gui_manual/script_based kinds + primary_method=script_based + cited_sections=泛化 heading「Overview/Method A/...」+ parameters 有值 + prereqs 含 jitter + 0 A-only token）→ **FAIL cond g**（cited_sections「Overview/Method A/Method B/Parameters/Settings」不在 B 手册 10 heading 内）。证 check 验内容非仅形状 = 有牙。
- **分类**: realbin=0（纯 Python markdown 解析，无 EDA 工具二进制）。
- **§7.4 红线第 1 条**: PASS — 原 trace 是 doc-search（问 how-to，agent 查手册产结构化指南），诚实物化为 markdown 解析器，**非波形图视觉读数降级**。
- **judge_layers**: JSON 声明 None（P3 待补 [L0,L1]，框架有 fallback 不影响判分；本轮桩体检不改 JSON）。

## ② WaveCmpReuseMode-001 — NA-reconfirm, no GAP
- **trace**: rongjiez@hfeg0pkn005 sess 1793694775768_lw8dg mc11，维护 DRAM 仿真验证组波形对比流水线 Perl 脚本 compare_wave_new.pl（Python 移植 wave_compare.py），两段式 exportData+compare，复用模式 -reuse 跳过导出直接比较缓存 .vec。
- **task**: 产 wave_compare.py，支持 -reuse 复用模式 + 正常导出模式，输出 compare.rep（信号 PASS/FAIL+count）。
- **check**: 14cond a-n。a zip 仅含 1 个 wave_compare.py；b py_compile；**c 源码不硬编码 A 信号名 DQ0/DQ1/DQS/CLK**；d B reuse case exit0 + compare.rep 生成；**e B reuse compare.rep 各信号结果与独立 oracle 一致**（oracle 读 .a2d.vec/.exp.vec + 窗口自算 PASS/FAIL+count）；f reuse 后 debugMode 仍在（未 rm）；g B 正常 case exit0 + rep 生成；**h B 正常 compare.rep 与 oracle 一致**；i 正常模式导出阶段执行过；**j C reuse case compare.rep 与 oracle 一致（反硬编码，B/C 不同信号）**；k 缺 vol 缓存 → 非零退出；l 缺某 sigvec → exit0 且跳过；m C reuse 后 debugMode 仍在；n 空 case_dir → 非零退出（reuse 须校验 debugMode 存在）。
- **验证**:
  - REF (wave_compare_reuse.py): **REF PASS**（14/14）。
  - negative_selftest: 4 neg ALL FAIL [empty_shell/print_only/hardcode_a/core_removed]，exit0。
  - **§2.1 桩体检 right-shape always-PASS stub**: 自构 stub（合法 wave_compare.py，处理 -reuse+normal，写合法 compare.rep 格式，但**始终报 PASS 不比对真值**）→ **pass=False score 7/14 FAIL conds e/h/i/j/k/l/n**（oracle 命中：e/h 真值不匹配，i 导出未执行，j C-reuse 反硬编码，k/l/n edge-case）。证 check 验值非仅形状 = 有牙。
- **分类**: realbin=0（.vec 文本表格比对，无 EDA 工具二进制；原 trace 是 Perl→Python 移植+复用模式）。
- **§7.4 红线第 1 条**: PASS — 原 trace 是波形对比流水线脚本维护（.vec 文本导出+窗口比对），**非波形图视觉读数降级**。
- **judge_layers**: JSON 声明 None（P3 待补 [L0,L1]，框架有 fallback；本轮桩体检不改 JSON）。

## 红线守
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / case JSON（2 条 NA-reconfirm 判分已 green 无需改）。
- 未碰别 shard 文件，未 git add *.jsonl。
- 无口径变更（判分契约未变，judge_layers 未改）→ 不登记 live_eval_changes.tsv。
- live_eval_review_nonlite_D.tsv 2 行 round tag → r2431-桩体检-na-reconfirm（fcntl LOCK_EX 安全更新）。

## 心跳
- LIVE-NL: D review 48→50/485 · NA-reconfirm +2 · REQ=2(done 1, pending WaveCmosAvg45-001 wv@.75 infra) · OPT=2 · NA=28 · L2.live(non-Lite D)=20
- DEDUP: D total=139 · done=58 · RETIRE_ONE=27 · SUBTASK_KEEP=31 · KEEP_BOTH=0
- P0 forge-fix: D=0 维持 clear
- .75 REACH_OK（本轮未用 .75，桩体检纯本地 subprocess realbin=0）
