# daily_D 2026-12-11 r2429 — non-Lite D 桩体检 NA-reconfirm (waveform §7.4 专项, 3 条)

## 唤醒首查 P0 (forge-fix)
`GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 10 条 cases
全 shard A(8)/C(2)，**shard D=0** → P0 维持 clear。无 forge-fix 动作。

## 并发协调
唤醒时工作树有并发 shard-D agent 未提交改动：
- `MEMORY_DESIGNFLOW_D.md` (M, 含 r2427/r2428 流水)
- `designflow/live_eval_review_nonlite_D.tsv` (M, 全文件逐行重写)
- `designflow/case_dedup_verdict_B.tsv` / `forge_fix_queue_C.tsv` / `forge_fix_queue_D.tsv` / `discuss/D.md` (M)
- untracked: `designflow/reports/nonlite_D_stubaudit_r2427_na_reconfirm.md` / `trace_deepreads/23lav_*.md`

并发 r2427 agent 已做 CellPrefixExtract-001 + CapPropsCalc-001 桩体检（TSV 已标 r2425-桩体检-na-reconfirm），
r2428 agent 做 6hdyk WvMarkerShortcut RETIRE_ONE。共享 TSV+MEMORY 处于 active 编辑态。
**按 r2421 precedent：本轮不抢共享 TSV/MEMORY，3 条桩体检证据落本 daily，TSV row tag 推迟至 contention 消散。**
本轮 3 条目标 case 与并发 r2427/r2428 完全不重叠（waveform manual-parse 家族，并发做的是 hspice/aether 假阳性+DEDUP）。

## 桩体检范围
2026-11-27 用户令 non-Lite-485 最高优先 · shard D · §7.4 红线 waveform 专项
抽审 3 条 r1-2026-11-27 stale-NA waveform 域 case（manual/script text-parse 家族，非 vision）。

---

## ① EDA-Eval-DesignFlow-WvEyeDiagExtTrigMethodQA-001

- **domain**: waveform · **judge_layers**: L0,L1 · **k_check**: 12 (cond a-l)
- **trace**: shaoyou@hfeg0plg49 mc? · 真实意图=WaveView 眼图外触发测量方法 Q&A，
  候选 `wv_method_guide.py` 读 markdown 手册 + 自然语言问题 → 结构化 method-guide JSON
  (primary_method/cited_sections/parameters/prerequisites/methods[]/overall/question)。
- **realbin=0**：check 7 处 subprocess 全用 `[sys.executable, cand_path, "--manual", b_manual, "--question", b_question]`
  跑 SUT 自身 python 工具 on HIDDEN B 手册。grep 'wv' 命中仅 docstring + `wv_jitter_measurement_method_B.md`
  文件名（手册主题文本），无 wv 二进制 exec。
- **有牙**：`_fail(cond_id, msg)` → `raise AssertionError(f"[{cond_id}] {msg}")`（42 处 _fail 调用），
  `_ok` 仅返回字符串记录。check 末尾 `return True`（new 判分契约 PASS）。非 record-then-return-True GAP。
- **REF**：staged workdir（hidden B 文件拷至 tmp 根）→ `check.py reference_submit.zip <tmp>` → **True (PASS)** rc=0。
  注：check 直连 `workdir/wv_jitter_measurement_method_B.md`（非 glob hidden/），手动跑需 stage B 至 workdir 根。
- **negative_selftest**：3 neg (empty_stub/print_only/core_deleted) **全 FAIL**，ALL_NEG_FAIL=True。
  distinct fail labels: empty→[c] missing keys, print_only→[e] B methods empty, core_deleted→[d] B stdout missing keys。
- **§7.4 自查**：非看图题（markdown 手册文本解析产 JSON guide），无降级风险。无 image_required。
- **裁定**：**LIVE-NA reconfirm**。诚实离线化（手册文本结构化提取，无真实 EDA 工具 I/O）。无 GAP。

## ② EDA-Eval-DesignFlow-WvSignalDisplayGuideQA-001

- **domain**: waveform · **judge_layers**: L0,L1 · **k_check**: 15 (cond a-p, _cond 模式)
- **trace**: shaoyou@hfeg0plg49 mc? · 真实意图=WaveView 信号显示/线格式 how-to Q&A
  （"将 v(input_0) 显示到窗口" + "用 sx_display 更好" + "加粗显示"），
  候选 `wv_signal_display_guide.py` 读手册+问题 → 结构化 op-guide JSON。
- **realbin=0**：check 1 处 subprocess `[sys.executable, tool_path, manual, question, out_path]`
  跑 SUT 工具 on HIDDEN B/B2/B3 手册（3 场景：layout trace/GUI trace/no-trace-API）。
  grep 'wv'/'ncl' 命中仅手册主题文本，无二进制 exec。
- **有牙**：`_cond(label, ok, msg)` → `if not ok: raise AssertionError("%s: %s" % (label, msg))`。
  check 末尾 `return True`。B-path 用 `_find_hidden(workdir, name)` glob `**/hidden/%s`（能从 assets dir 找到 B）。
- **REF**：`check.py reference_submit.zip <asset_dir>` → **True (PASS)**（new 契约）。
- **negative_selftest**：3 neg (neg1_hardcoded_A/neg2_stub/neg3_print_only) **全 FAIL as expected**，
  distinct fail labels: neg1→[d] B primary_command=sx_display≠sx_set_line_width,
  neg2→[c] B output missing format_options, neg3→[c] run on B failed。
- **⚠ minor finding（selftest stale，非 check GAP）**：selftest `r == "PASS"` 比较 stale，
  check 实返 `True`（new 判分契约），致 selftest 误报 `SELFTEST BROKEN`。
  REF 实际 PASS（True），3 neg 实际全 FAIL——check.py 判分正确，仅 selftest 比较串需更新
  (`r == "PASS"` → `r is True or r == "PASS"`)。**非口径变更，非断言改动**，记此处供后续 cleanup 轮修 selftest。
- **§7.4 自查**：非看图题（手册文本解析产 op-guide JSON），无降级风险。无 image_required。
- **裁定**：**LIVE-NA reconfirm**。诚实离线化。无判分 GAP（selftest stale 是 infra 噪声非 GAP）。

## ③ EDA-Eval-DesignFlow-WaveCmpScriptAnalysisQA-001

- **domain**: schematic_netlist · **judge_layers**: L0,L1 · **k_check**: 12 (cond a-l)
- **trace**: yanxvwei@? mc? · 真实意图=WaveformCompare 双脚本 bash analyzer 分析，
  候选 `candidate.py` 产 analysis.json (scripts_summary/workflow/issues_found/job_submit_caveat/
  cited_identifiers/scheduler/symlink_targets/arg_pattern)。
- **realbin=0**：check 1 处 subprocess `[sys.executable, script_path, asset_dir]` 跑 SUT 脚本。
  grep 'finesim' 命中仅场景叙述文本（WaveformCompare Perl 脚本语境），无 finesim 二进制 exec。
- **有牙**：check 末尾 `return True`，中间 `raise AssertionError("(x) ...")` 各 cond 失败即抛。
- **REF**：`check.py reference_submit.zip <asset_dir>` → **True (PASS)** rc=0。
- **negative_selftest**：5 neg (fake_empty/fake_core_deleted/fake_hardcode_a/fake_naive_no_issues/fake_print_only)
  **全 FAIL-OK=True**，NEG_RC=0。distinct fail labels: empty→[b] missing keys,
  core_deleted→[f] issues_found<3, hardcode_a→[g] hardcoded_path 不 cite B path,
  naive→[f] issues_found<3, print_only→[d] scripts_summary<2。
- **§7.4 自查**：非看图题（脚本文本分析产 JSON report），无降级风险。无 image_required。
- **裁定**：**LIVE-NA reconfirm**。诚实离线化（脚本文本结构化分析，无真实 EDA 工具 I/O）。无 GAP。

---

## 汇总
- **3/3 NA-reconfirm · 桩体检无 GAP · 诚实离线化 · §7.4 红线无违规（全非 vision）**
- review 进度：46→49/485（3 条 waveform manual-parse 家族 NA-reconfirm；TSV tag 推迟至 contention 消散）
- **未改 check.py / case JSON / assets / hidden / 断言 / 阈值 / 条件 / prompt**（红线守）
- **未碰别 shard 文件**
- **无口径变更**，不登记 live_eval_changes.tsv
- **未 git add *.jsonl**
- minor finding: WvSignalDisplayGuideQA-001 negative_selftest.py 比较串 stale（`r=="PASS"` vs check 实返 `True`），
  误报 SELFTEST BROKEN；REF 实 PASS / 3 neg 实 FAIL——非判分 GAP，供后续 selftest-cleanup 轮修。
- TSV row tag（3 行 round→r2429-桩体检-na-reconfirm）推迟：并发 agent 持 live_eval_review_nonlite_D.tsv
  全文件 active 编辑态（r2427/r2428 未提交），本轮不抢共享 TSV 防互踩半成品（r2421 precedent）。
  本 daily 完整记录验证证据（realbin/有牙/REF/3-5 neg/§7.4），TSV tag 下轮 contention 消后补。

## .75 可达性
本轮纯本机 python 桩体检（realbin=0 无需沙盒），未触 .75。MEMORY 顶部 .75 REACH_OK 维持。

## 守红线
- 断言/阈值/条件只增不减 ✓（本轮无改动）
- 未降级 L2.live→L1 ✓
- 未把 required 降 optional ✓
- 无 try/except:pass 包实跑断言 ✓
- 未碰别 shard 文件 ✓
- 未 git add *.jsonl ✓
