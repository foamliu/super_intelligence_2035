# r2524 (2026-12-13) — §4.4 anti-hardcode REVIEW 收口 LvlShftSizing-001 (contract-return-botch)

## 唤醒首查
- P0 forge-fix: `GET /api/fixing` 返 1 条 shard A (SdcUnitPsFix-001), **shard D=0 P0 维持 clear**.
- .75 可达性: `eda_flow` MCP `open_session` + `list_files` 均 600s timeout → **infra-block r63** (铁律2, 非能力结论).
- r2425 §6 止损维持 (trace deepread 需 scp .75 + 真跑候选需 .75).

## 本轮主产出: §4.4 anti-hardcode REVIEW 1 条收口 LvlShftSizing-001

**根因** (r2522/r2523 同款 contract-return-botch):
- `check()` 用 `step()` 累积 `ok`/`det`, 6 处 early-return `return ok, det` (tuple), 但末尾 `return True` (bool, 忽略 ok).
- 框架 `_pass(r)`: `True`→PASS, tuple→FAIL. 故 early-return (失败路径) → FAIL (正确); 末尾 `return True` → **PASS regardless of ok**.
- **§4.9 anti-hardcode hole**: 提交通过 ①-③ (unzip/compile/JSON) 但内容断言 ④-⑬ 全 FAIL 的候选, 仍到达 `return True` → 框架判 PASS.
- `__main__` `passed, details = check(...)` 无法 unpack `True` → TypeError → rc=1 → negative_selftest 报 MISMATCH (oracle "FAIL").

**修复** (r2522 `_result` helper 同款, 断言/阈值/条件零改):
- 新增 `_result(ok, det)` → `{'pass': bool(ok), 'asserts': det, 'detail': ' ; '.join(det)}`.
- 6 处 `return ok, det` → `return _result(ok, det)`.
- 末尾 `return True` → `return _result(ok, det)`.
- `__main__` `passed, details = check(...)` → `res = check(...); passed = res.get('pass'); details = res.get('asserts', [])`.

**全绿验证**:
- py_compile OK.
- negative_selftest: oracle PASS + 3 neg (01_hardcoded_wrong_model / 02_missing_yaml / 03_no_bump_hardcoded_soa) ALL FAIL → RESULT: ALL OK (rc=0).
- §4.9 hole 闭合: `fake_wrong_content` (通过 ①-③, 内容 ④-⑬ 全错) → `{pass: False}` + 10 FAIL asserts (旧 `return True` 会判 PASS); `fake_empty` (deleted-core) → `{pass: False}`.
- contract 直查: oracle → `{pass: True}`, fakes → `{pass: False}`.
- test 字段同步: case JSON test == reference/check.py byte-identical (sha eda88557, len 12164).
- SKIP_RUN=1 deploy clean (workdir leak 自检通过, hook 部署, 无 Python 错误; verdict=FAIL 因 cline 未产出 submit.zip = 预期).

**红线守卫**: 断言/阈值/条件零改 (13 条 ①-⑬ 全保留), 未改 prompt/assets/hidden, 未碰别 shard, 未 git add *.jsonl.

## 其它 REVIEW (deferred, 需深查)
- ProfCellReco-001: ref `cell_reco_ref.py` 的 argparse 拒绝 check 调用的 `--profile --outdir` (ref/check CLI mismatch, 非 quick-fix).
- UlvtDelvtoReducer-001: ref `reduce_vth.py` 输出 != gold_B/gold_C (ref/gold mismatch, 非 quick-fix).
- 2 REVIEW-BROKENREF + 17 REVIEW-INFRA (audit 脚本路径截断 false-positive 居多): 后续轮次.

## 全 D 工作线
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0 (开放 REVIEW 22→**21**) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75).
- 📦 体积: TASK=42KB (只读超红线不可改) / MEMORY=~31KB (达标).

## 提交
- EDA-Flow-Bench master: cases/D/EDA-Eval-DesignFlow-LvlShftSizing-001.json (test synced) + reference/.../check.py.
- super_intelligence main: MEMORY_DESIGNFLOW_D.md + anti_hardcode_audit_all.tsv + live_eval_changes.tsv + daily_D_2026-12-13_r2524.
