# daily_D 2026-12-11 r2432 — non-Lite D 桩体检 GAP-FIX (2 cases, §4.9 teeth)

## 唤醒首查 (P0 forge-fix)
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 4 条 cases:
  - MuxForceSynthScript-001 (A/digital), PortCatch-001 (A/digital),
    AetherCellInstPatternBuild-001 (C/layout_aether), AutoViaPFAudit-001 (C/layout_virtuoso)
- shard=='D' = 0 → **P0 维持 clear**, 无 forge-fix 动作 (TSV 快照 5 行 12-08 已 r2410-r2418b 修完全 pending 待复审, 以 API 为准).

## 并发协调
- 工作树重度并发: D-shard agent 在 r2438 (MEMORY_D / live_eval_review_nonlite_D.tsv / case_dedup_verdict_D.tsv / discuss/D.md 均 M, daily_D_r2438 untracked). 
- EDA-Flow-Bench: A/C shard forge-fix agents 活动 (AetherCellInstPatternBuild/MuxForceSynthScript ref check.py M).
- 避碰: 本轮选 2 条 non-Lite waveform 桩体检 (WvEyeDiagExtTrigMethodQA / WvDisplaySignalInWv), 与并发 D agent 选料不重叠.
- DEFER: live_eval_review_nonlite_D.tsv 行 tag + MEMORY_D 顶部心跳 (并发 agent 持续占, 避免半成品互踩, 按 r2421 既有 deferral 模式).

## 本轮主产出: 2 条 non-Lite 桩体检 GAP-FIX (§4.9 退化提交回归 teeth)

### Case 1: EDA-Eval-DesignFlow-WvEyeDiagExtTrigMethodQA-001 (waveform, L1, doc-search)
- trace: qiang3xu@hfeg0pgn094 mc22, "waveview eye-diagram external trigger how to set"
- deliverable: wv_method_guide.py (markdown 手册解析器 → 结构化 JSON 操作指南)
- 旧判 (r2431 桩体检): LIVE-NA, 12cond, teeth-confirmed (测了弱 stub: cited_sections 用假 heading → FAIL cond g)
- **本轮发现 GAP**: 构造更强 right-shape-wrong-value stub (regex 解析 B 真实 headings → 通过 cond g; emit 泛型模板 methods/gui+script kinds + param1/val1/desc1 + "license required" + report method/step/parameter + 无 A-token + deterministic) → **PASS 12/12 = FALSE POSITIVE**. r2431 teeth-incomplete (只测了假 heading stub, 没测真 heading+泛型内容 stub).
- **修复 (断言 12→13 只增不减)**: +cond m — B parameters 的 parameter 字段必须 ≥3 个匹配 B 手册 "## ... Parameters Reference / 参数参考表" markdown 表的真实参数名 (Jitter Type/RJ/DJ/TJ/BER Target/Sample Count/Histogram Bins/Bathtub Width/Eye Contour), 证 candidate 真正读 B 参数表而非 emit 泛型模板.
- 验证: REF 13/13 PASS (return True, 9/9 params match); stub FAIL cond m (0/1 match); 3 neg (empty_stub/print_only/core_deleted) ALL FAIL; fixture_norm_gate PASS; SKIP_RUN deploy hook_blocks=0 leak-check OK.
- JSON sync: test field==disk, check_sha 7c4ebfcc→c62e9014, k_check/k_rationale 12→13, test_rationale +㉓, judge_layers[L0,L1] 不变, realbin=0.
- §2.1 LIVE-NA reconfirm (doc-search markdown-parse, 无 EDA 二进制); §7.4 PASS (非 vision, doc-search 手册解析非眼图视觉读数).

### Case 2: EDA-Eval-DesignFlow-WvDisplaySignalInWv-001 (waveform, L1, Tcl-produce)
- trace: shaoyou@hfeg0pkn003 mc80, "将信号 v(vg) 显示在当前波形窗口"
- deliverable: display_signal.tcl (WaveView ACE Tcl proc, sx_* API chain)
- 旧判: LIVE-NA, k_check=None (缺失), r1-stale 未 reconfirm
- **本轮发现 GAP**: right-shape-wrong-value stub (5 sx_* API 全 present+parameterized $signame in find_wave_in_file + NULL handling + v(vg) demo + balanced + no forbidden + no B-signals, BUT wrong order sx_display_wave BEFORE sx_find_wave_in_file + sx_display_wave $wv $signame wrong-arg-threading 原始信号名非 found wave) → **PASS 12/12 = FALSE POSITIVE**. check 只验 API 独立 presence 不验 chain order/arg threading.
- **修复 (断言 12→14 只增不减, k_check None→14)**: +cond m — proc body 内 sx_find_wave_in_file 行索引 < sx_display_wave 行索引 (find→display 正确数据流顺序); +cond n — sx_display_wave 第2参数 != $sig_param (必须是 find 返回的 wave 对象变量如 $wave, 非原始信号名).
- 验证: REF 14/14 PASS (self-test); stub FAIL cond m (find line7 >= display line6); 4 neg (header_only/hardcode_vvg/wrong_api/no_update) ALL FAIL; SKIP_RUN deploy hook_blocks=0 leak-check OK.
- JSON sync: test field==disk, check_sha synced, k_check/k_rationale None→14, test_rationale +⑬⑭, judge_layers[L0,L1] 不变.
- §2.1 LIVE-NA reconfirm (static Tcl source analysis, WaveView 不可沙盒); §7.4 PASS (非 vision, Tcl 脚本生成非波形图视觉读数).

## 守红线
- 断言只增不减 (case1 12→13, case2 12→14), 阈值不放宽, 条件不删.
- 🚫 未改 prompt/assets/hidden/题面/图; 🚫 未碰别 shard 文件; 🚫 未 git add *.jsonl.
- 口径变更 (check.py GAP-FIX) 已登记 live_eval_changes.tsv 2 行.
- EDA-Flow-Bench 改动 (2 check.py + 2 case JSON) 已被 bench-shardD batch commit b077ced80 sweep 入 HEAD 并 push (origin/master 含).

## 心跳 (DEFER 写入 MEMORY_D 顶部, 并发 agent 占用, 下轮 contention 消后补)
- LIVE-NL: D review 50→52/485 (桩体检 reconfirm 2 条, 含 2 GAP-FIX) · REQ=2(done 1, pending WaveCmosAvg45) · OPT=2 · NA=29 · 判分契约-GAP-FIX=2(WvEyeSelect r2423 + FMFreqVsT r2431 + WvEyeDiagExtTrigMethodQA r2432 + WvDisplaySignalInWv r2432 = 4 累计)
- .75 REACH_OK (本轮 L1 静态未实跑, 桩体检纯本地 Python)
