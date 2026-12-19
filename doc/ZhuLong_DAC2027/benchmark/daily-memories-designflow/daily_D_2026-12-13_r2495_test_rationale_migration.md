# daily D 2026-12-13 r2495 — DEBT 14 test_rationale 迁移 + 释体积

## 唤醒首查 P0
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 1 条 case, shard A (SdcUnitPsFix-001)
- shard==D == 0 → P0 维持 clear, 无 forge-fix 动作
- forge_fix_queue_D.tsv (02:40 cron 快照) 列 5 D case，但 API 权威返 0 = r2448 已修回推
- 抽查 DecoderLogicNetlistProduce-001：static L292-293 + live L584-585 finally 均有 `shutil.rmtree(tmp, ignore_errors=True)` ✓ + negative/live_neg_hardcode_b.py 在 ✓ → r2448 修复实存

## .75 infra-block 第 35 轮
- eda_flow open_session(task_id=reach-d-r2495) error_log="timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
- 连续 r2460-r2495，铁律 2 记 infra（非能力结论）
- 造题/non-lite realbin 不可行 → 降级下轮重试
- r2425 §6 止损维持不造题（新 case 深读需 .75 ssh 698 机取 messages.json，无 .75 无法启动）

## 本轮主产出：DEBT 收口（纯本地，不依赖 .75）
- r2494 DEBT = 14 top-level-only test_rationale 待迁移 metadata
- 验证框架不消费 test_rationale 判分：grep scripts/ eval/ 仅 build/merge 脚本引用，非判分通路 → 迁移安全
- 迁移脚本：14 case 逐条 `d['test_rationale']` → `d['metadata']['test_rationale']` + del top-level

### 14 case
AvgIsubCompareProduce / BsubSweepRunGenProduce / FineSimCornerPowerStatProduce / FuseMcSimBatchGenProduce / HierAliasBatchProbeGen / InstHierPathTraceProduce / LefAnalogPinSeqProduce / NanoRamCaseBatchGenProduce / ParamSweepTreeGenProduce / PteRowAddrRemapProduce / WvExportDataProduce / WvLauncherFixProduce / WvSupHoldMeasGen / WvToggleCountProduce

### 验证
1. 14 case 逐条 test 字段 sha256 迁移前后 unchanged（4769003c9e05 / 9c342db4e003 / 1c09051ad81e 等 14 全 True）
2. 全 D 重扫：top_only 14→0 / meta_only 828→842 / neither=0 / invalid=0
3. 49 sha_mismatch = 预存 cosmetic（r2493 已确认框架 run_one.sh 不读 test_sha256，非本轮引入）
4. negative_selftest 抽查 FineSimCornerPowerStatProduce-001：REF PASS + 4neg (core_deleted/empty/hardcode_a/naive) FAIL，teeth 全保留（check.py 未触）

## 守红线
- 仅 14 case JSON metadata 字段位置迁移，未改 check.py/断言/阈值/条件/prompt/assets/hidden/test_sha256
- 未碰别 shard，未 git add *.jsonl
- test_rationale 不影响判分故未登 live_eval_changes.tsv（同 r2494 DlycellTbGenProduce 先例）

## 释体积
- MEMORY_D 38844 bytes (>32KB 红线) → 32569 bytes (<32KB)
- 归档 r2493/r2492c verbose 流水原文到 ARCHIVE_OPERATOR_DESIGNFLOW_D.md「归档批次 r2495-释体积」留指针
- r2494 summary 压缩为 r2495 summary

## 全 D 工作线维持
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(696) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570（仅 WaveCmosAvg45-001 待 .75）
