# daily_D_2026-12-13 r2483 — contract reform P1: 6 null-judge_layers cases + test field sync

## 唤醒首查 (P0 forge-fix)
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 返 1 条 shard A (SdcUnitPsFix-001, revise 12-11 06:01).
- shard=='D' == 0 → **P0 维持 clear**, 无 forge-fix 动作.

## .75 可达性
- `eda_flow.list_files("/")` → timeout 600s @ 8670 sandbox. 第 **20** 轮连续 (r2460-r2483 第1-19轮).
- 铁律2 记 infra, 非能力结论. 造题需 .75 scp messages.json deepread 不可行; non-lite 3 realbin 待办 (FifoStructNetlistGen-001/WaveCmosAvg45-001 LIVE-REQ + SpTestbenchParamFix-001 LIVE-OPT) 不可行 → 降级下轮重试.
- r2425 §6 止损维持 (mc≥5 fresh 池饱和不造题).

## 本轮主产出: contract reform P1 — 6 null-judge_layers case 修复 + test field sync

### 发现
judge_layers 全量审计 (r2482 后) 显示 D shard active case top-level jl 分布: L1=738 / L1,L2.live=94 / L0,L1=5 / L0,L1,L2.live=1 / **null=6**. 本轮处理 6 条 null.

6 条 null case 体检发现两类问题:
1. **4 条 placeholder test field** (DqCompDisFlagSkipProduce / L30ToL40NetlistRewriteProduce / MatrixRunLinkSelectProduce / StimHierPinRenameProduce):
   - case JSON `test` 字段 = `'def check(deliverable, workdir): ...'` (36 字符 placeholder, Python Ellipsis)
   - `test_sha256` = '' (空)
   - 但 `reference/<id>/check.py` 有真实判分逻辑 (12960-17043 字符, def check(deliverable, workdir), subprocess on hidden B, anti-hardcode B-vs-A 文档, return True)
   - assets/ + reference/negative/ + negative_selftest.py 齐全
   - git log 显示 r2188/r2192 等 commit message "全green新case" 但 test 字段从未同步 (sync bug)
   - eval 框架用 `reference/<id>/check.py` (run_one.sh:186,389 cp 到 judge dir), 不读 JSON test 字段 → eval 功能正常, 但 test 字段不一致违反约定 (good case: test==check.py, test_sha256=sha256(test))
2. **2 条 real-body test** (DlycellTbGenProduce / XrunNetlistWarnAnalyzeProduce):
   - test 字段 == reference/check.py (exact match, 14727/13380 字符)
   - DlycellTbGenProduce test_sha256=None (未计算); XrunNetlistWarnAnalyzeProduce test_sha256 已正确 (2747236c)
   - 仅缺 judge_layers

### 判据 (reliable, r2482 教训)
- `def check_live` 字符串 + `sess.run_commands` → L2.live
- 否则 mock (offline Python + subprocess on hidden B, 无真 EDA binary) → `[L1]` (CONTRACT_REFORM_GUIDE §P3)
- 6 条全无 check_live / sess.run_commands → 全 mock → `judge_layers=["L1"]`

### 修复 (metadata-only, 6 case)
对每条:
1. sync `test` 字段 ← `reference/<id>/check.py` content (4 条 placeholder 36c→12-17kc; 2 条已 sync 不变)
2. compute `test_sha256` = sha256(test).hexdigest() (4 条空→算; DlycellTbGenProduce 空→算; XrunNetlistWarnAnalyze 已正确不变)
3. set `judge_layers=["L1"]` top-level + `metadata.judge_layers=["L1"]` (匹配 709 metadata-only + 71 top-level + 58 both 的混合约定, both 最安全)

### 验证 (§5 全绿)
1. **test==check.py exact match**: 6/6 True (python 字节级比对)
2. **test_sha256 correct**: 6/6 True (sha256(test)==test_sha256)
3. **judge_layers correct**: 6/6 [L1] top-level + metadata
4. **jl 分布**: null 6→0 (L1: 738→744 / L1,L2.live: 94 / L0,L1: 5 / L0,L1,L2.live: 1)
5. **build_jsonl --check**: PASS (D: 812 case, 无新警告)
6. **negative_selftest** (DqCompDisFlagSkipProduce): 3 neg (empty/print_only/hardcode_a) 全 FAIL expected, exit 0 — check.py 完整性确认
7. **SKIP_RUN=1 deploy** (DqCompDisFlagSkipProduce): workdir leak 自检通过, hook_blocks=0 (无 forbidden 文件泄漏)
8. **live_eval_changes.tsv**: +6 行 fcntl LOCK_EX 登记

### 守红线
- ✅ 仅改 6 case JSON (test 字段 sync from 现有 check.py + judge_layers + test_sha256) = metadata-only
- ✅ 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / test field 逻辑
- ✅ 未碰别 shard (只读 build_jsonl 全仓 --check)
- ✅ 未 git add *.jsonl
- ✅ 断言只增不减 (test 字段是现有 check.py 的精确副本, 逻辑零变更)
- ✅ judge_layers 新增 (null→[L1]), 非降级 (这些是 mock case, [L1] 正确; 无 L2.live→L1 降级)

## 心跳
- WAITING: 0 · DEBT: 0
- CONTRACT: P1=+6 null-jl fixed (6→0) · 全量审计 done · 699缺失+104[L1] 仍待逐批 (concurrent agent 已批量补, 当前仅 null 0)
- LIVE-NL: D review=570/570 · REQ=8(done 6+19 upgraded) · OPT=1 · NA=541 · L2.live 7→23 (3 realbin 待办 .75 blocked)
- DEDUP: D total=139 · done=139 · CLOSED
- AUDIT-SELF: D 128/128 收口
