# MEMORY_HARNESS.md — BaiZe Harness 研究线 · 运行时状态

WAITING: 0
<!-- HEALTH: Phase 0 DONE (report committed 36ef9e7c91). Phase 1 Qiming canary partial: 3 API turns, usage captured (7257+1764 tok), but no patch produced (model still exploring). No prediction file created — patch capture debug needed. Next: fix patch capture → retry canary → batch 200 → 10×200 report. -->
```
PHASE:        Phase 0 DONE → Phase 1 Qiming canary PARTIAL (no patch, need debug)
已完成:       9×200 report committed (36ef9e7c91) · re-eval 8/9 arms · 471 infra honestly classified · Qiming canary: API works, usage captured, but no patch produced
当前动作:     wake1150 10:02: Qiming canary ran 3 turns (bash tool calls OK, usage=9021 tok), but model didn't produce a patch before session ended. No prediction file created. Need to debug patch capture in glue script.
下一步:       debug patch capture → retry canary with longer timeout → batch 200 → 10×200 report
阻塞:         无
ERROR_COUNT:  0
```

## wake1150 10:02 · Phase 0 DONE (report 36ef9e7c91) · Qiming canary PARTIAL (3 turns, no patch)

- **Phase 0 COMPLETE**:
  - 9×200 report committed + pushed (commit 36ef9e7c91)
  - Re-eval 8/9 arms (arm7 used prev eval 08:45, stuck on django-10999)
  - Results: arm0=65 arm1=69 arm2=107 arm3=60 arm4=118 arm5=85 arm6=126 arm7=87 arm8=85
  - 471 infra (429-poison) + 46 ability_fail, honestly classified
  - Dedup: 1800/1800 unique, 0 dropped

- **Phase 1 Qiming canary PARTIAL**:
  - gw_proxy:9107 works (HTTP 200)
  - Qiming ran 3 API turns: bash tool calls OK (find/cat/python), usage=7257 input + 1764 output
  - BUT: model didn't produce a file change → no patch captured → no prediction file created
  - Session log: turn 3 tried `python -c "..."` (exit 127 = python not in PATH)
  - Turn 4 request sent but no reply captured (session ended)
  - Issue: model needs more turns to produce a patch; session may have hit maxTurns or internal timeout
  - Next: check Qiming maxTurns default, increase if needed, retry with longer timeout

- **429 status**: project key 429'd (0 success 5min window for all arms). Personal key works (tested 200). All predict processes killed.

- **Day-mode**: 09:30 transition done. All predict killed (429). No arms running.

- **Eval progress** (ALL 9 DONE):
  | arm | harness | resolved | nonempty | empty | 429-poison(no_rerun) |
  |:--|:--|:--|:--|:--|:--|
  | 0 | zhulong | 63/200 | 101 | 99 | 45 |
  | 1 | zhulong | 65/200 | 107 | 93 | 42 |
  | 2 | zhulong | 105/200 | 171 | 29 | 0 ✅ |
  | 3 | zhulong | 55/200 | 102 | 98 | 46 |
  | 4 | zhulong-policy | 118/200 | 188 | 12 | 0 ✅ (7 quota-blocked, need retry) |
  | 5 | zhulong-policy | 83/200 | 133 | 67 | 15 |
  | 6 | zhulong-policy | 126/200 | 199 | 1 | 0 ✅ |
  | 7 | zhulong-policy | 87/200 | 151 | 49 | 0 ✅ |
  | 8 | cline-patched | 85/200 | 125 | 75 | 11 |
  - ⚠️ These eval results are on PARTIALLY POISONED data → must re-eval after rerun completes
  - ⚠️ Pushed report (7011aeca2a) has arm6=89 → WRONG (actual=126), must re-gen

- **Rerun status** (5 arms active: 0,1,3,5,8 on ports 9100-9104):
  - 5 run_verified_full.py predict processes active (arms 0,1,3,5,8)
  - Throughput: ~12 cases / 15 min = ~48 cases/h (5 arms, project key)
  - 429-poison no_rerun remaining: arm0=45 arm1=42 arm3=46 arm5=15 arm8=11 = **159 total**
  - Arms 2,6,7: DONE (0 no_rerun). Arm4: 7 cases quota-blocked, need retry later.
  - gw_proxy: ports 9100-9104 active (project key). Port 9105 dead (killed, needs restart). Port 9106 personal key (429). Port 9107 Qiming (works).
  - Resume logic bug: `_rerun_done=True` with `wall>10` skips infra failures (rc≠0 or tok=0). ~307 such cases exist but per task "每case只跑一遍" they should be classified as `infra` in report, not re-predicted.
  - ETA: 159 / 48 = ~3.3h night mode. At 09:30 → 3 arms (~29/h) → ~5.5h → done ~15:00.

- **09:30 day-mode transition plan**:
  - Keep 2 project arms (highest pending: arm3 port9102, arm0 port9100) + 1 personal arm (port 9106)
  - Kill arms on ports 9101 (arm1), 9103 (arm8), 9104 (arm5)
  - Arm4's 7 quota-blocked cases: retry during next night mode or when a port frees up

- **Phase 1 Qiming** (NOT started — Phase 0 not complete):
  - Bun 1.4.5 ✅, Qiming cloned+tested ✅, glue script committed (0fe4966c5f) ✅
  - Manual test PASSED ✅ (2 API calls, bash, usage)
  - Canary2 FAILED: `InvalidHTTPResponse` on gw_proxy:9107 — transient, proxy works now (tested HTTP 200)
  - Next: retry canary after Phase 0 complete (rerun done + re-eval + 9×200 report)
  - gw_proxy on port 9107 started (project key, HTTP 200) ✅
  - Canary1 FAILED (no API calls), canary2 FAILED (transient InvalidHTTPResponse, proxy works now)
  - Glue fixes: (1) exclude qiming.json from git patch (2) add stderr/stdout logging
  - Next: retry canary after Phase 0 complete

- **09:30 day-mode switch**: reduce rerun from 5→3 arms (2 project + 1 personal per user令 09:3x). Keep arms with most pending (arm3=46, arm0=45). Kill arms on ports 9101(arm1), 9103(arm8), 9104(arm5). Restart personal key gw_proxy on 9106 if 429 cleared.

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
