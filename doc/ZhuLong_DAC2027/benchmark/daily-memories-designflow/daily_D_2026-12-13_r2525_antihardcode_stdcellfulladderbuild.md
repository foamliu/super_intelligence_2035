# r2525 (2026-12-13) — §4.4 anti-hardcode REVIEW 收口 StdcellFullAdderBuild-001

## P0 forge-fix
GET /api/fixing 返 1 条 shard A(SdcUnitPsFix-001), shard D=0 → P0 维持 clear。

## .75 可达性
eda_flow MCP open_session(task_id=reach, eval_id=reach) → timeout(600s) @10.129.32.75:8670。
infra-block r64（r63 连续）。按铁律 2 记 infra，§6 止损维持不造题（deep-read 新 trace 需 .75 ssh 698 机）。

## 本轮主产出：§4.4 REVIEW 1 条收口 StdcellFullAdderBuild-001

### 背景
anti_hardcode_audit_all.tsv 中 StdcellFullAdderBuild-001 标 REVIEW-INFRA：
`batch-selftest rc=1 SELFTEST-INFRA | FileNotFoundError: '/nasdata/app.e0031982/c...'`

### 根因
直接跑 `negative/negative_selftest.py`（绕过 batch 分类器）→ line 91:
`FileNotFoundError: .../reference/EDA-Eval-DesignFlow-StdcellFullAdderBuild-001/solution_build_adder.py`

negative_selftest 用 reference solution 构造 fake_core_deleted（gut synthesis body），
但 solution_build_adder.py 不存在。

git log 追溯：
```
cab283d86 chore: rm 334 case-build temp scripts in benchmarks/ (-1.5M, -234 files)
9fc828586 designflow shard B bench-shardB 2026-11-10 02:22:39
```
→ cleanup commit cab283d86 误删了 solution_build_adder.py（283L，本属 reference 解，非 temp script）。

### 修复
从 git history 恢复：
`git show cab283d86^:.../solution_build_adder.py > .../solution_build_adder.py`（283L 完整恢复）。

### 验证
1. `python3 negative/negative_selftest.py` →
   - neg_empty.py: FAIL (good) — c: B missing netlist.cdl or verify.json
   - neg_hardcode_a.py: FAIL (good) — e: B .SUBCKT ports 不匹配（A 加器端口 vs B 减器端口）
   - neg_wrong_logic.py: FAIL (good) — d: B verify result=FAIL
   - fake_empty_zip: FAIL (good) — a: build_adder.py not found
   - fake_print_expected: FAIL (good) — k: A uses cells not in A library（hardcode B 的 G-class 单元 → A 库无）
   - fake_core_deleted: FAIL (good) — c: B run exit=1（synthesis gutted → 异常）
   - NEG_RC=0, RC=0 ✓
2. ref solution check()=True PASS（独立重模拟 B 真值表 8 行全匹配 + A 反硬编码交叉 + 3-seed 确定性）✓

### 结论
非 anti-hardcode hole（check.py 有独立 CDL parser+simulator + A/B 交叉验证 + 3-seed）。
REVIEW-INFRA 纯因 cleanup commit 误删 reference solution 文件。
audit TSV 行更新：REVIEW-INFRA → RESOLVED-r2525，print_only/core_deleted/hardcode_a = FAIL/FAIL/FAIL。

### 顺带探查其余 REVIEW-INFRA（本轮未修，留待后续轮）
直接跑 selftest 看 4 条，根因各异（非批量修）：
- CompressNetlist-001: check.py 找 hidden_manifest.json 路径错（hidden_dir 解析问题）
- MeasTrtfSkewGen-001: negative_selftest.py 在顶层非 negative/ 子目录（batch 脚本找 ref/negative_selftest.py 但文件在 ref/negative/ 下？需核）
- SpfRccShieldDiff-001: selftest 硬编码 reference/SpfRccShieldDiff-001/hidden/inputs_B（缺 EDA-Eval-DesignFlow- 前缀）
- VscForceInsert-001: negative/naive_append_end.py 缺失（可能也被 cab283d86 误删）

## 全 D 工作线
DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0(开放 REVIEW 21→20) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570(仅 WaveCmosAvg45-001 待.75)

## 提交
- EDA-Flow-Bench master: 恢复 solution_build_adder.py + audit TSV(在 super_intelligence_2035 仓)
- super_intelligence_2035 main: MEMORY_D + daily + anti_hardcode_audit_all.tsv
