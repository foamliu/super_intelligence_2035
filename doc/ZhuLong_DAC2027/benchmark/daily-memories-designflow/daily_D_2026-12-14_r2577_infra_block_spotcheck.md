# daily_D r2577 · 2026-12-14 · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（每轮第一件事）
- `GET http://10.251.36.15:8890/api/fixing` HTTP 200 → `cases=[1 条: EDA-Eval-DesignFlow-VirtuosoToolLocator-001 (shard A)]`
- shard D = 0 → P0 维持 clear（自 r2449 起持续）
- 无 D 待修，无需回推 forge

## .75 可达性（铁律 2）
- `eda_flow open_session({task_id:"r2577_reach"})` → 135627ms 返回 `error_log: "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"`
- 结论：.75 infra-block **r116**（EDA sandbox 后端 wedge，自 r2462 起持续，铁律 2 记 infra，非能力结论）
- 影响：无法 fetch messages.json → 2 条 claimed(mpxww/a3ff8) 无 deepread 笔记，本轮无法合成新 case
- 池口径维持 r2562 纠正：stats 实测 `covered=867 / target=35345, 剩余可做≈33135`，mc≥10 池并未枯竭，因 infra-block 不可达

## 本轮产出：§4.4 offline spot-check StdcellRerunCollect-001（schematic_netlist）
- 随机抽中 `cases/D/EDA-Eval-DesignFlow-StdcellRerunCollect-001.json`
- domain=schematic_netlist（D shard ✓），judge_layers=[L1]（static，可离线跑），trace_source 真实（user=e0039602 / host=hfeg0plg103 / session=1793605193788_j26fe / mc=460）

### negative_selftest 结果
```
neg_empty.py: FAIL (expected) — c: 未产出 collected_errors.txt
neg_hardcode_a.py: FAIL (expected) — d: collected_errors.txt 缺 B cell: ['nand2CSx1', ...]
neg_no_skip_nodut.py: FAIL (expected) — e: cell nand2CSx1 注释头缺字段 族
NEG_SELFTEST OK: all negatives FAIL as expected
```
- 3 neg 全 FAIL distinct{c/d/e}（3-distinct first-fail）+ gold PASS（check.py __main__ SELFTEST PASS: True）

### check.py 审计
- CONDITIONS 列表 14 条（a-n），每条对应一个 `_fail`，独立可 FAIL
- test_rationale 声明 `14 条断言` 含 14 个 ① 标记 → k=14 对齐 ✓
- anti-hardcode（m: A-run cross-check，跑 A 出 collected cell 名与 B 完全不同）有效
- randomization（n: 3-seed 随机行序稳定）有效
- §4.9 三假（empty/hardcode_a/no_skip_nodut）全挡

### metadata GAP 修复（只增不减）
- 修复前：metadata 顶层 `k_check=None / k_rationale=None`（GAP，未声明断言数）
- 修复后：`k_check=14 / k_rationale=14`（对齐 test_rationale k=14 + check.py 14 conds a-n）
- check.py / fixture / prompt 零改；metadata-only
- inline `test` 字段 == reference/check.py（11647 字节一致，无 drift）
- SKIP_RUN=1 deploy 验证：jsonl built（812 D cases）、PreToolUse hook deployed、workdir clean（无 check.py/reference/hidden leak）、attachments copied ✓

## 登记
- `designflow/live_eval_changes.tsv` 追加一行（commit 95c7a77e9）
- EDA-Flow-Bench commit 95c7a77e9（pushed master）

## 全 D 工作线状态（维持）
- DEDUP: CLOSED
- anti-hardcode: GAP=0（696，REVIEW 0 open）
- CONTRACT: P1+P2+P3 done
- LIVE-NL: 570/570（仅 WaveCmosAvg45-001 待 .75 waveview，infra-block）
- AUDIT-SELF: 121/121（3 S2 全 resolved）

## 体积
- TASK=42KB（只读）/ MEMORY≈31.4KB 达标

## 结论
infra-block r116 持续，新 case 合成不可行（需 .75 fetch messages.json）。本轮做 offline §4.4 spot-check + metadata sync，产出 1 条 metadata-fix（StdcellRerunCollect-001 k_check/k_rationale 14）。下轮 .75 恢复后继续合成 claimed sessions。
