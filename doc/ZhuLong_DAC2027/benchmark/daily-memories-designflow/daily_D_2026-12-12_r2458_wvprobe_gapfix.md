# r2458 流水 — non-Lite D 桩体检 §7.4 waveform 专项 2 条 (WvDisplaySignalInWv + WvProbeReuseGuideQA)

**日期**: 2026-12-12
**唤醒首查**: GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 4 条 cases 全 shard A(1)/C(3), shard=='D'=0 → P0 维持 clear, 无 forge-fix 动作.

**并发协调**: 工作树重度并发 (r2457 DEDUP, r2456 Net2Fsdb, r2455 standdown). cases/D/WvDisplaySignalInWv-001 已被并发 agent 修 (condition o 已存在). 本轮选 WvDisplaySignalInWv + WvProbeReuseGuideQA 两 waveform 域 r1-stale-NA 桩体检.

## ① WvDisplaySignalInWv-001 — NA-reconfirm, GAP-FIX 已被并发 agent 完成

- **trace**: shaoyou@hfeg0pkn003 mc80, WaveView ACE Tcl display_signal.tcl proc
- **judge_layers**: [L1], k_check=15 (并发 agent 已从 14→15 加 condition o)
- **check**: 15cond(a-o) 静态 Tcl 源码分析 — API chain 5 个 sx_* 调用 + 顺序 + 参数穿透 + 反硬编码 B-signal
- **桩体检**: 自构 right-shape-wrong-value stub (set wave "FAKE_STUB_WAVE", sx_find_wave_in_file 返回值丢弃, sx_display_wave $wv $wave 假对象)
  - **并发 agent 已修**: condition (o) data-flow link — `set <wavevar> [sx_find_wave_in_file ...]` 的 wavevar 必须 == sx_display_wave 2nd arg
  - stub FAIL at (o): "proc body must capture the sx_find_wave_in_file result into a variable"
  - REF 15/15 PASS, 4 neg ALL FAIL (header_only/hardcode_vvg/wrong_api/no_update), fake_selftest ALL FAIL
- **§7.4**: non-vision (Tcl 脚本生成, 非看图降级) PASS
- **realbin=0**: 静态文本分析无 EDA 工具二进制 (L1 honest: eval 机无 live WaveView 沙盒)
- **结论**: NA-reconfirm, GAP-FIX 已由并发 agent 完成. case JSON k=15/test sha d69e7e22 synced.
- **本轮无改动** (并发 agent 已修)

## ② WvProbeReuseGuideQA-001 — GAP-FIX (本轮主产出)

- **trace**: xiaoyu1d@hfeahpc501 mc40, WaveView probe-signal reuse how-to Q&A, manual-grounded structured-guide tool
- **judge_layers**: [L1], k_check: 16→17
- **check**: 原 16cond(a-p) 在 3 个 hidden B/B2/B3 上跑候选工具, 验 primary_command/data-grounding/anti-hardcode/3-seed determinism
- **桩体检发现 GAP**: 自构 keyword-matcher stub (读问题关键词映射到命令, 完全不读手册)
  - B question "保存会话" → sx_save_session, B2 "导出" → sx_export_data, B3 "通配符" → sx_signal
  - stub **PASS 16/16 FALSE POSITIVE** — 产出正确值但靠问题关键词硬编码, 未解析手册
  - task intent 明确「不能把答案写死」, 但 check 未验工具是否真读手册
- **修复**: 加 condition (q) blank-manual dependency test:
  - 用空白 .md 跑 question_B, assert primary_command != sx_save_session
  - 真解析手册的工具 (ref) 空白手册→primary_command='' (空, 依赖手册)
  - keyword stub 空白手册→primary_command='sx_save_session' (无视手册, 关键词匹配)
  - stub FAIL at (q)
  - 断言 16→17 只增不减, 阈值不放宽, 条件不删
- **附带修**: __main__ block `check()==\"PASS\"` bug (check 返回 True 非 str "PASS") → `is True or == {pass:True}/{ok:True}`
- **验证**:
  - REF 17/17 PASS (check() direct True + __main__ "PASS")
  - 3 neg ALL FAIL (neg1_empty_shell/neg2_print_expected/neg3_delete_core)
  - keyword stub FAIL at (q)
  - SKIP_RUN=1 deploy clean (workdir leak 自检通过, hook_blocks=0)
- **§7.4**: non-vision (manual-grounded Q&A 产 JSON, 非看图降级) PASS
- **realbin=0**: 纯 Python 手册解析无 EDA 工具二进制
- **case JSON**: k_check 16→17, test_rationale 16→17 (加⑰manual-dependency), test field sha 68731c73 synced
- **judge_layers**: [L1] 不变
- **live_eval_changes.tsv**: 登记 1 行 (口径变更: 加 condition q)

## 守红线
- 断言只增不减 (16→17), 阈值不放宽, 条件不删
- 未改 prompt/assets/hidden
- 未碰别 shard 文件
- 未 git add *.jsonl
- .75 本轮未触 (桩体检纯本地 subprocess + 静态分析)

## 交付
- WvDisplaySignalInWv-001: NA-reconfirm (GAP-FIX 已被并发 agent 完成, 本轮验证确认)
- WvProbeReuseGuideQA-001: GAP-FIX (condition q + __main__ bug fix, EDA-Flow-Bench 已被并发 agent commit)
- review 59→61/485
- 判分契约-GAP-FIX: 6→7 (WvProbeReuseGuideQA r2458)
