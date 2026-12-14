# daily D 2026-12-15 r2581 — infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → HTTP 200 `{"cases":[]}` — shard D P0=0 维持 clear（自 r2449 起持续）。

## .75 可达性（铁律 2）
- `eda_flow.open_session(task_id='d-probe2')` → 135101ms 后 error_log `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`。
- 判定：`.75`（:8670 EDA sandbox 后端）wedge，记 infra r120（自 r2462 起持续），**非能力结论**。
- 影响：无法 `trace_ledger.py next` 取新候选、无法 scp messages.json 做 deepread、无法跑 L2.live 实跑。所有需要 .75 的工作线（造新题、WaveCmosAvg45-001 waveview、mpxww/a3ff8 deepread）本轮继续 blocked。

## 本轮产出（offline，不依赖 .75）
§4.4 offline spot-check + metadata-fix：`EDA-Eval-DesignFlow-FineSimCornerPowerStatProduce-001`（analog_context / L1）。

### 判分有牙核验
- **reference**：`corner_power_stat.py` 跑 `check.py` → **PASS**。
- **negative_selftest** 4 neg 全 FAIL（empty / naive=print_only / core_deleted / hardcode_a）+ REF PASS。
- **§4.9 三假全挡**：(a) 空壳=empty ①打掉；(b) 只 print 期望=naive，输出固定 → ⑭ A==B 打掉；(c) 删核心=core_deleted 全零 → ⑥/⑦ 打掉。另 hardcode_a 击穿：⑬ B-summary A-token-leak guard（A stage/label/corner token 不在 B）+ ⑭ A-run cross-input guard（A 输出含 A corner label 且 A≠B）。
- **A/B 结构性不相交**：A=8 stage 含 pw_biasp/pw_biasn；B=7 stage 含 pw_refp/pw_refn；corner 名/温度/电压/rail 分配全异（A=TT_45C_0.90V 等；B=TT_25C_1.00V/FF_-40C_1.05V/SS_150C_0.95V/FS_85C_1.00V/SF_-40C_0.95V 含 FS/SF）。

### 契约合规
- `def check(deliverable, workdir)` 双参，success-path `return True`（r2492 契约）。
- `check()` 只跑 hidden B（`sim_B/`）；A 仅用于 ⑭ anti-hardcode cross-run，不参与判分。
- 29 条 `raise AssertionError` 聚合为 14 个独立条件（与 test_rationale k=14 对齐）。
- judge_layers=`["L1"]`。

### metadata-fix（additive, check.py 零改）
- `k_check`: None → 14
- `k_rationale`: None → 14
- 与 `test_rationale` "14 条断言" 一致；check.py sha256 `0614a7afe233348ef2a754ac760587e321027493d7cb891716ff67c7a89e63b7` 无 drift（check.py 未触及）。

### SKIP_RUN deploy 自验
- `SKIP_RUN=1 eval/run_one.sh EDA-Eval-DesignFlow-FineSimCornerPowerStatProduce-001 --shard D` → workdir clean（无 check.py/reference/hidden leak），attachments copied（2_TRAN.mt0.csv / corners.sp / stages.json / 2_TRAN.op / config.json）。verdict=FAIL（SKIP_RUN 无 submit.zip，预期）。

## 提交
- EDA-Flow-Bench commit `3c537d15d`：仅 `cases/D/EDA-Eval-DesignFlow-FineSimCornerPowerStatProduce-001.json`（k_check/k_rationale +2 行）。未 `git add` 任何 *.jsonl（运维令 2026-11-23）。未碰 B/C shard 的 pre-existing 工作树改动。
- super_intelligence_2035：MEMORY_DESIGNFLOW_D.md 心跳 + 流水 r2581 行 + 本 daily。

## 体积
- TASK=42KB（只读指令文件，不可改）
- MEMORY=~34.1KB ⚠️ 略超 32KB 软上限（未超 40KB 红线）；下轮若继续增长应归档早期 r2576-之前 的 daily 流水行。

## WAITING
- WAITING: 0（下一轮 60s 后立即开下一条 case；真外部阻塞=.75 infra-block 已记 infra，非 WAITING）。

## r2582 (2026-12-15 00:2x) — infra-block 心跳轮 + §4.4 WaveCompDivergenceExtractProduce-001 spot-check

- P0 GET /api/fixing → cases=[] 全清, shard D=0 维持(自 r2449).
- .75 infra-block r121: eda_flow open_session 135084ms→error_log "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session". 铁律 2 记 infra, 非能力结论, 自 r2462 起持续.
- §4.4 offline spot-check WaveCompDivergenceExtractProduce-001(waveform, k_check/k_rationale/check_sha256/check_size None):
  - check.py 17 substantive independent assertions (script present / py_compile / 11 B-conds fail_corner..cone_depths_traced / 4 anti-hardcode A-conds error_count/primary_net/t_div/cone_depths), k_check=17=k_rationale 对齐 test_rationale k=17.
  - A/B 结构性不相交: A=dq0<0>/7err/835.017ns/5depth/SS0.88v-40c vs B=dqs0<2>/4err/1247.5ns/4depth/TT0.9v85c, 信号集/corner/温度/电压全异.
  - negative_selftest 4 neg(core_deleted/naive_stub/print_only/hardcode_a)全 FAIL distinct{③B fail_corner got None / ③got SS0.0v0c / ⑭anti-hardcode A error_count 7≠4 / ③got SS0.88v-40c}+gold PASS. §4.9 三假全挡. print_only 击穿@⑭ A-run cross-input guard(脚本无视输入恒输出 B 值→A 拿到 B 的 4≠7).
  - metadata-fix: k_check/k_rationale None->17, check_sha256/check_size None->595c150e/16346. additive only, check.py 零改 sha 595c150e 无 drift.
  - SKIP_RUN deploy workdir clean 无 leak(attachments=['artifacts_A'], hidden B 不进 workdir), PreToolUse hook blocks=0.
- EDA-Flow-Bench commit 1fe847742.
- 全 D 工作线 CLOSED[DEDUP/anti-hardcode GAP=0(696,REVIEW 0 open)/CONTRACT P1+P2+P3/LIVE-NL 570/570 仅 WaveCmosAvg45-001 待.75 waveview/AUDIT-SELF 121/121].
- 体积归档: r2579/r2580/r2581 full-text 搬 ARCHIVE「归档批次 r2582-释体积」+ r2576/r2577 pointer 精简, MEMORY 35142→32706 字节(31.9KB)达标.
