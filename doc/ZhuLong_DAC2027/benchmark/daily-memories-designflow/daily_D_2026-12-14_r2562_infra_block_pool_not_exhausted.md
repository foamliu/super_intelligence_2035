# daily D r2562 — 2026-12-14 (infra-block 心跳轮 + 池口径纠错)

## P0 forge-fix
- `GET http://10.251.36.15:8890/api/fixing` HTTP 200 返 2 条全 shard A
  (Lpddr6CbrForcePreemDiagnoseQA-001 / PreinstPlAnnotDiscoverQA-001, 02:16-02:18 新打回)。
  shard D=0 **P0 维持 clear**（以 API 为准）。

## .75 infra-block r101（4× 实测确认，铁律 2 记 infra，非能力结论）
本轮亲测 eda_flow MCP：
1. `open_session(task_id=reach, eval_id=reach)` → 135s 返 `error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
2. `open_session(task_id=reach2, eval_id=reach2)` 重试 → 133s 同样 600s timeout @ :8670
3. `run_code(lang=pyAether, host=aether, probe=true)` 最小 print 探针 → 132s 同样 `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/run_code`
4. （§2 连通性自测 EDASession 通道同果，见 MEMORY 历史）

⇒ 整个 EDA sandbox 后端 `10.129.32.75:8670` wedge（open_session + run_code 双路径全堵），自 r2462 起持续。**非 ssh 22 端口问题、非 DNS、非认证**——是 :8670 HTTP 后端无响应。按铁律 2：记 infra，本轮降级跳过 .75 依赖工作，下轮重试，🚫 不写成能力结论。

## 池口径纠错（重要，修正 stale 叙事）
MEMORY r2534 旧称「D-pure FRESH 池枯竭」——**口径错误**，本轮复核：
- `trace_ledger.py --shard D stats`: `covered=867 / target=35345 (mc>=10)`，**剩余可做 ≈ 33135**，快照 sessions=78597。
- 即 mc≥10 候选池 **并未枯竭**，而是 **因 .75 infra-block 不可达**（summary.tsv 在 .75 上，scan/scp 全靠 :8670）。
- 这是关键区分：池枯竭（能力/数据结论）≠ 池不可达（infra）。按铁律 2 必须记为后者。

## D deepread 积压复核（验证 MEMORY r2496「D 无可合成积压」准确）
- `trace_deepreads/` 共 709 份；D-domain 关键词命中 458 份。
- 抽样 `0vaaz_fsdb_delay_measure.md`（deniss@hfhds201, mc105, DDR6TOP FSDB rden→ysaen delay）：
  ledger `claim` REFUSED — 该 session 早已 status=case，case_id=`EDA-Eval-DesignFlow-FsdbDelayMeasureProduce-001`（D 造于 2026-12-01 commit a4dde9a7f，后 r1588 被 shard B cross-shard reclaim，现居 `cases/B/`）。
- ⇒ 458 D-domain deepread 实际已基本合成完毕（现存 D case 846 条 + 跨 shard reclaim 若干）。MEMORY r2496「D 无可合成积压」**准确**。
- deepread 多为 ~55 行摘要（非全文 raw data），仅 1 份 >300 行（SdcUnitPsFix，A 域 PT-shell）。无 .75 则无法取真实输入文件，🚫 不以合成数据冒充真实 attachment（违 §1 红线 1/2）。

## 本轮产出
- 无新 case（.75 infra-block 4× 确认 + D deepread 积压已耗尽 + 无 .75 不可取真实 trace 输入）。
- 无 D 代码变更（check.py / cases 零改，纯只读复核 + 心跳）。
- 纠正 MEMORY 池口径（stale「池枯竭」→ 准确「池不可达·infra」）。

## 下轮
- 重试 .75（open_session + run_code）；解封则恢复 scan summary.tsv → claim → deepread → 合成新 case 主线。
- 全 D 工作线维持 CLOSED：DEDUP / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 / LIVE-NL 570/570(仅 WaveCmosAvg45-001 待.75 waveview) / AUDIT-SELF。
