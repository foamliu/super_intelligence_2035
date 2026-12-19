# daily_D 2026-12-11 r2441 — non-Lite D 桩体检 + 判分契约 GAP-FIX (SimFailDiagnose-001)

## 唤醒 & P0
- 唤醒首查 `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 4 条 cases (shard A:2 / C:2), `shard=='D'=0` → **P0 维持 clear**, 无 forge-fix 动作。
- TSV 快照 `forge_fix_queue_D.tsv` 5 行为 12-08 旧快照(r2410-r2418b 已修完 7 条全 pending 待 6AM cron 翻核验员复审), 以 API 为准。

## 并发协调
- 工作树重度并发: r2437 DEDUP / r2438 桩体检 GAP-FIX(NetlistSimSubmitProduce) / r2439 DEDUP 已落地 HEAD; 另有 shard A/C 并发 agent 在 EDA-Flow-Bench 仓改 cases/A、reference/C。
- 共享文件 `live_eval_review_nonlite_D.tsv` 被 r2439 并发 rebase 一次回退本线 TSV 编辑(已重写并 `git add` 立即固化防再被覆盖); `live_eval_changes.tsv` 经 fcntl LOCK_EX 安全追加。

## 选料
- non-Lite-485 桩体检(2026-11-27 令最高优先, 造题让位; r2425 已触 §6 止损 mc≥5 fresh 池饱和)。
- 抽 1 条 r1-2026-11-27 未审 D-domain waveform case: **SimFailDiagnose-001**[waveform, FineSim PVT corner sim log/.mt0.csv/.elog 诊断脚本 produce, judge_layers=[L0,L1] k=14]。

## 桩体检 + GAP-FIX (SimFailDiagnose-001)
**trace**: DDR5 DRAM jitter 仿真验证(FineSim transient noise), 4 PVT corner 各有 .sp/.log/.elog/.mt0.csv, 有些 corner CSV 全 error 需自动化诊断。case 抽离线可判分内核=扫描 sim 目录 + 独立 oracle 重算 corner status/tran_progress/csv_error_count/measure_fail/np_flag。

**GAP 发现(判分契约, 同 WvEyeSelect r2423 / NetlistSimSubmitProduce r2438 pattern)**:
- `check()` 用 `record(cid, ok, detail)` 模式收集 14 cond(a-n) 到 `results` 列表, 但**末尾 `return True` 无条件** → 即使多 cond FAIL 仍返回 True。
- 新契约下 `return True` = framework PASS → **右形错值 stub 能 false-positive PASS**。
- 实测: 构造 wrong-value stub(generic 扫 sim_dir 产合法 JSON 结构{total_corners:999, corners:[...status:pass/tran:999999/np:1...]}, 但值全错) → check 记录 FAIL d/f/g/h/i/j/k/l/m 共 9 cond, **却 `return True` → framework 判 PASS = FALSE POSITIVE**。

**修复(只改返回值形状, 不改断言/阈值/条件, 断言 14 只增不减)**:
- 末尾 `return True` → `if all(ok for _, ok, _ in results): return True / return results`(list = framework FAIL)
- `__main__` + `negative_selftest.py` 加 `if results is True` 分支(避免 `sum()` 对 bool 崩溃, 同 WvEyeSelect fix)

**验证(全绿)**:
- REF: `check()` return True (14/14 PASS) ✓
- wrong-value stub: `check()` return list (FAIL cond d/f/g/h/i/j/k/l/m) ✓ GAP closed
- 3 negative(empty/print_only/hardcode_A): ALL FAIL ✓ (negative_selftest green)
- SKIP_RUN=1 deploy: hook_blocks=0, workdir leak 自检通过, attachments 复制 OK ✓
- test field synced: 21266→21797 bytes, sha8=b56d2c96 (disk==JSON) ✓

**realbin / §7.4 / 分类**:
- realbin=0: pure-Python .log/.elog/.mt0.csv 文本解析 + 独立 oracle 重算, 无 live FineSim 二进制(日志为 hidden fixture 静态文本, 诚实离线化)。
- §7.4 红线第 1 条 PASS: 非 vision(文本日志/CSV 解析, 无波形图视觉读数降级)。
- 分类: **LIVE-NA reconfirm**(GAP 属判分契约非 §2.1 三分类; judge_layers[L0,L1] 维持)。

## 守红线
- 未改题面/prompt/assets/hidden; 断言 14 只增不减; 阈值不放宽; 条件不删; 未碰别 shard 文件; 未 git add *.jsonl。
- 口径变更(判分行为: false-positive→correct)已登记 `live_eval_changes.tsv` 一行。
- `live_eval_review_nonlite_D.tsv` 1 行 round tag r1→r2441-桩体检-gapfix + live_verdict LIVE-NA→LIVE-NA(reconfirm)。

## .75
- REACH_OK(本轮纯本地 subprocess 桩体检+本机 check 自验 realbin=0, 未触 .75)。

## 心跳更新
- LIVE-NL: D review 48→49/485 · 判分契约-GAP-FIX +1(SimFailDiagnose r2441)。
