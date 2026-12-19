# daily_D_2026-12-11_r2437_bsm_na_reconfirm.md

## 轮次：r2437 · shard D · non-Lite 桩体检 NA-reconfirm（单条）

### P0 forge-fix 复核（每轮首查）
- `GET http://10.251.36.15:8890/api/fixing`（Bearer forge-agent-2026）返 9 条 cases，
  byShard = {A:7, C:2}，**shard=='D' = 0** → P0 D 维持 clear（无 forge-fix 动作）。
- TSV 快照 `forge_fix_queue_D.tsv` 5 行为 12-08 21:00 cron 滞后快照，r2410 起已修完 7 条全 pending 待复审；**以 API 为准**，D=0。

### 并发协调（重要）
- 唤醒时工作树重度并发：super_intelligence 仓 MEMORY_D / nonlite TSV / verdict_D 均被并发 shard-D agent 占用（M 态）。
- 并发 agent 已推进至 r2436，round 号 r2430–r2435 均已被占用。
- **BsmFailAnalyzer-001 在当前 nonlite TSV（HEAD + working tree）中均不存在**（并发 rebase 重写 TSV 致该行缺失；本会话首查时该行曾存在于 line 26 标 r1-2026-11-27，rebase 后消失）。
- 按 r2421 先例（并发占共享 TSV 时不抢、daily 完整记录证据），本轮 **不修改共享 nonlite TSV 与 MEMORY_D**，仅落本 daily 文件。共享文件登记待 contention 消散后补。

### 桩体检对象
- **case_id**: EDA-Eval-DesignFlow-BsmFailAnalyzer-001
- **domain**: schematic_netlist（D shard）
- **judge_layers**: [L0, L1]（case JSON 未显式声明 judge_layers，TSV 旧行标 L0,L1）
- **trace_source**: zoeyr @ hfeg0pkn001, sess 1794534243942_7ulec, mc25, SRAM Sense Margin 二分法仿真失败分析
- **deliverable**: bsm_analyzer.py（解析 PrimeSim bisection .log/.mt0 文本，判 pass/fail+failure_mode，产 JSON report）
- **k_check**: 16 条断言 a–p

### 桩体检证据

#### 1. REF 自验（reference/bsm_analyzer.py + check.py __main__）
```
16/16 passed  ALL PASS — reference solution verified
[a..p] 全 PASS（a zip 含 .py / b py_compile / c 无 A 硬编码值 / d B exit0 /
 e B status=fail / f B failure_mode=both_boundaries_fail / g B lower maxvout≈0.51234 /
 h B upper maxvout≈0.0015072 / i B iter_count==0 / j C exit0 / k C status=pass /
 l C iter_count>0 / m C lower status=success / n B≠C maxvout / o 缺 mt0 非零退出 / p C temp==-40.0）
```

#### 2. negative_selftest（reference/negative/）
```
neg1_hardcoded.py    FAIL-OK (7/16, fails c/g/h/k/l/m/n/o/p)
neg2_no_log_parse.py FAIL-OK (14/16, fails l/m)
neg3_no_errhandling.py FAIL-OK (15/16, fails k)
All negatives correctly fail.
```

#### 3. §4.9 三假（自构，/tmp/bsm_audit/）
| 假提交 | 结果 | FAIL 条件 |
|---|---|---|
| empty_stub | FAIL (5/16) | e/f/g/h/i/k/l/m/n/o/p |
| print_only（硬编码期望 JSON，不读输入） | FAIL (10/16) | k/l/m/n/o/p |
| core_deleted（shell 保留，analyze() 掏空） | FAIL (7/16) | e/f/g/h/k/l/m/n/p |
**三假 ALL FAIL ✓**

#### 4. §2.1 桩体检核心：right-shape-wrong-value stub（关键）
- 构造 `right_shape_wrong_value.py`：产出**完整正确 JSON schema**（status/failure_mode/
  lower_boundary{vtarget,maxvout,status}/upper_boundary{...}/iteration_count/temperature），
  证明其理解形状；但 maxvout 填**错值 0.999/0.888**，iteration_count=len(rows)（错方法）。
- 结果：**FAIL (12/16)**，FAIL 条件 = **g/h/i/n**
  - g: B lower maxvout≈0.51234（0.999 不命中）
  - h: B upper maxvout≈0.0015072（0.888 不命中）
  - i: B iter_count==0（len(rows)=2 不命中）
  - n: anti-hardcode B≠C maxvout（B=C=0.999 不命中）
- **结论：check 验值非仅验形，有牙 ✓ → 非 LIVE-REQ gap**

### 判据结论：LIVE-NA reconfirm（与 r1 旧判一致，无 GAP）
- **判分不实质依赖真实 EDA 工具产物**：check 跑候选 py 解析 .log/.mt0 **文本 fixture**，
  独立 value-assert（maxvout/temperature/iter_count/status/failure_mode），无 PrimeSim 二进制调用，realbin=0。
- **诚实离线化**：PrimeSim bisection 日志/测量文件为文本，解析+判定纯计算，L1 honest 物化（live PrimeSim 不可沙盒）。
- **§2.1 桩体检**：right-shape-wrong-value stub FAIL g/h/i/n → check 有牙，非 LIVE-REQ。
- **§4.9 三假**：empty/print_only/core_deleted ALL FAIL。
- **anti-hardcode**：cond-c（源码不含 A 硬编码值 6.9918/2.8066/98.0 等）+ cond-n（B 与 C lower_boundary.maxvout 差异>0.01）+ check 只在 hidden B/C 跑（A 不进 check）。
- **§7.4 红线第 1 条**：PASS（非 vision 任务，.log/.mt0 文本解析，无看图降级）。

### 红线守
- 未改 check.py / 断言 / 阈值 / 条件 / 题面 / assets / hidden / case JSON。
- 未碰别 shard 文件。
- 未 git add 任何 *.jsonl。
- 无口径变更（NA-reconfirm 维持 LIVE-NA），按规格不需登记 live_eval_changes.tsv。
- .75 本轮未触（桩体检纯本地 subprocess，realbin=0 无需沙盒）。

### 待办（contention 消散后补）
- [ ] BsmFailAnalyzer-001 行补回 nonlite TSV（并标 r2437-桩体检-na-reconfirm）——当前并发 rebase 致该行缺失。
- [ ] MEMORY_D 加 r2437 流水行 + LIVE-NL review 计数 +1。

### 心跳快照（本会话观测值）
- P0 D = 0（API 实测）✓
- nonlite TSV: 571 行，r1-still 371，reviewed 199（TSV-grounded，含并发 agent 标记）
- BsmFailAnalyzer-001 = LIVE-NA reconfirm no GAP（本轮新增 1 条审毕，待入账 TSV）
- .75 REACH_OK（本轮未用，桩体检纯本地）
