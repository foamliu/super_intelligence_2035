# daily_D 2026-12-13 r2490 — 修复 2 条 broken case 缺 reference/check.py + D 全量 check.py 存在性审计

## 唤醒首查（P0）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 `shard=A` (`SdcUnitPsFix-001`)，**shard D=0** → P0 维持 clear，无 forge-fix 动作。
- `forge_fix_queue_D.tsv` 5 条为 12-08 stale 快照（r2448 已修回推，r2489 已逐条复核修复实存）。

## .75 连通性自测
- `eda_flow.open_session(task_id='reachD', eval_id='reachD')` → `error_log: timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session`
- 第 30 轮连续 infra-block（r2460-r2490），铁律 2 记 infra（非能力结论）。
- 影响：造题需 .75 `scp messages.json` 做 deepread 不可行；non-lite realbin（WaveCmosAvg45-001 待 .75 wv 真二进制）不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题。

## 本轮主产出：D 全量 reference/check.py 存在性审计 + 修复 2 条 broken case

### 动机
框架 `run_one.sh:195` 直读 `reference/$TASK_ID/check.py`（:398 cp 到 judge dir），缺失则 `exit 2 "check.py missing"` = broken case。 prior rounds 修了 test_sha256 / judge_layers 声明，但未做过「reference/check.py 是否真存在」的全量审计。本轮补这个洞。

### 审计方法
- 扫 827 active D case（排除 17 retired）。
- 用 `run_one.sh:94-104` 同款前缀 fallback 找 `reference/<cid>/check.py`：
  1. `reference/<cid>/check.py`
  2. `reference/EDA-Eval-DesignFlow-<cid>/check.py`（若 cid 不带前缀）
  3. `reference/<cid 去前缀>/check.py`（若 cid 带前缀）
- 初扫（不带 fallback）报 140 missing = **假阳性**（前缀不匹配）。带 fallback 后 **仅 2 条真缺**。

### 2 条 broken case

#### 1. EDA-Eval-DesignFlow-MosTypeLengthStatProduce-001（analog_context, L1, non-lite）
- trace_source: user=liuyong, host=hfeg0plg106, session=1796196725442_artce.messages.json, mc=38（CMOS 设计 mos.csv 统计 mosType×Length 用量）
- reference/ 目录完全不存在（无 check.py / negative / reference_submit）
- case JSON 有完整 `test` 字段（10720B, `def check`, `#!/usr/bin/env python3`）
- **修复**：从 test 字段重建 `reference/EDA-Eval-DesignFlow-MosTypeLengthStatProduce-001/check.py`
- **验证**：
  - py_compile OK
  - 构造 ref `count_mos.py`（schema: `mosType,total_count,unique_length_count,lengths`，按 total 降序，lengths 按 nanometer 升序）
  - 端到端跑 `check(submit.zip, workdir)` → `(True, 'all 20 assertions passed')` 20 断言(a-t)全 PASS ✓
- check.py 设计亮点：inline `B_SPEC` 造 hidden B（mos_B.csv，与 A 不同 mosType 集 + B-only token `ptk_demoB` + A-only token `ntk_demoA` anti-hardcode guard），独立 oracle，determinism 2-rerun md5 一致 → 判分有牙，hidden B 合规（§4.1）

#### 2. EDA-Eval-DesignFlow-SpfSwapPostSim-001（schematic_netlist, L1, non-lite）
- reference/ 目录存在（含 `build_post_sim.py` + `negative_selftest.py` + `__pycache__`）但 **无 check.py**
- case JSON 有完整 `test` 字段（7576B, `def check`）
- **修复**：从 test 字段重建 `reference/EDA-Eval-DesignFlow-SpfSwapPostSim-001/check.py`
- **验证**：
  - py_compile OK
  - 跑 `negative_selftest.py` → `REF: PASS (returned True)` + 3 fakes（print_only/core_deleted/hardcode_a）全 FAIL，EXIT=0 ✓

## 旁证：test field / test_sha256 是 dead metadata（非判分问题）
- `run_one.sh:195` 直读 `reference/$TASK_ID/check.py`；`:398` cp 到 judge dir；`:538` 读 `metadata.judge_layers`
- `build_jsonl.py` 不读 `test` / `test_sha256`
- `grep -rn "test_sha" eval/run_one.sh` → 空（框架不用 test_sha256）
- `grep -rn "judge_layers" scripts/ eval/` → 仅 `run_one.sh:538` 读 `metadata.judge_layers`，无读 top-level
- 故全 D 分布（82 case JSON `test`≠check.py / 46 test_sha256 mismatch / 594 test_sha256 null）均为 dead metadata，不影响评测
- metadata.judge_layers 全 canonical：733 `[L1]` + 94 `[L1,L2.live]`，0 非规范
- top-level judge_layers 3 条 stale mismatch（dead-field cosmetic，留待不动）：
  - ChanLeftSkewMeasGenProduce-001: top=[L1] ≠ meta=[L1,L2.live]
  - Fo3InvChainTbGenProduce-001: top=[L0,L1,L2.live] ≠ meta=[L1,L2.live]
  - SmBisecMarginCalc-001: top=[L1,L2.live] ≠ meta=[L1]（r2488 判 real 但保守保持 meta=[L1] 留 P2，动 top 恐误触该信号）

## 守红线
- 仅**新建** 2 个 `reference/<cid>/check.py` 文件，内容 = case JSON 已有 `test` 字段逐字复制（零修改）
- 未改 check.py 逻辑 / 断言 / 阈值 / 条件 / prompt / assets / hidden / case JSON / metadata.judge_layers
- 未碰别 shard 文件，未 `git add *.jsonl`
- live_eval_changes.tsv 登记 2 行

## 全 D 工作线状态
- P0 forge-fix：D=0 clear
- DEDUP：CLOSED
- AUDIT-SELF：CLOSED（128/128）
- anti-hardcode：GAP=0（696 audited）
- CONTRACT：P1 done，P3 76 done/755（679 sync_top_only cosmetic 留待）
- LIVE-NL：review=570/570 · REQ=8 · OPT=1 · NA=541 · L2.live 7→23；仅 WaveCmosAvg45-001 待 .75 wv realbin
- **broken-case：2 fixed（MosTypeLengthStatProduce / SpfSwapPostSim，均 check.py 缺失→重建）**
- 📦 体积：MEMORY≈30KB（达标）
