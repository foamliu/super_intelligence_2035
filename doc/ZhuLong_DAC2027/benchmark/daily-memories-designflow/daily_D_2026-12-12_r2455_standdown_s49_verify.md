# daily_D_2026-12-12_r2455.md — §4.9 anti-hardcode GAP-fix 独立交叉验证 stand-down 轮

## 背景
唤醒首查 GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 5 条 cases
全 shard A(1)/C(4)（SdcUnitPsFix A / Gds2Lef C / LayoutNonUniformScale C / PGAssemblyLVS C /
ScmosCrossProbeCsvGen C），**shard=='D'=0 → P0 维持 clear**，无 forge-fix 动作。

并发重度：r2453（DEDUP verdict 纠正）+ r2454（non-Lite 桩体检+§4.3 GAP-FIX
ShiftIntervalReport）两 concurrent agent 活跃，cases/D + shared TSV（nonlite/verdict_D）
+ MEMORY_D 均被占。r2425 §6 止损 mc≥5 fresh 池饱和不造题。

## 本轮选料：§4.9 anti-hardcode GAP-fix 独立交叉验证（read-only stand-down）
按 r2447 stand-down 避碰模式，不写任何 cases/*.json / check.py / shared TSV。
从 `designflow/anti_hardcode_gap_queue_D.tsv` 选 2 条 **REAL HOLE**（非 selftest-infra-only）
RESOLVED 案例，独立验证 fix 是否真正闭合 hole：

### ① EDA-Eval-DesignFlow-SimAccelCellReco-001（GAP-FAKEPASS dead-code hole）
- **原 hole**：`check()` wrapper 创建 tmpdir 但从未调用 `_check_inner()`（dead code）→
  无条件 `return True` → 任何合法 zip PASS（16 conds a-p 全被跳过）。
- **fix 验证**：
  - `check()` L97 现调用 `_check_inner(deliverable, workdir, tmp)` ✓ hole 闭合
  - `_check_inner()` 每个失败条件经 `_fail(msg)` raise AssertionError ✓ 独立可失败
  - `check()` catch AssertionError → `{"pass": False, "detail": msg, "first_fail": label}` ✓ 严格契约
  - 成功路径 → `{"pass": True, ...}` ✓
  - `finally: shutil.rmtree(tmp, ignore_errors=True)` ✓ 无 tempfile 泄漏
  - `__main__` dict-aware `res.get("pass")` ✓
- **negative_selftest 实跑**：
  ```
  REF PASS: True
    naive_empty_shell.py: FAIL first_fail=d OK
    naive_print_expected.py: FAIL first_fail=p OK
    naive_core_deleted.py: FAIL first_fail=f OK
    naive_always_off.py: FAIL first_fail=g OK
  NEG_RC=4 (negatives failing: 4/4)
  ALL CHECKS PASSED
  ```
- **结论**：SOUND — dead-code hole 真正闭合，4 neg 全 FAIL 且 first_fail distinct（d/p/f/g），
  证 16 conds 独立有牙。anti-hardcode cond(p) A-run 验 A≠B（top_cell/total/crc_enabled 三维）。

### ② EDA-Eval-DesignFlow-PvtPwrWinAvg-001（HOLE WrTimeSame list-variant）
- **原 hole**：`check()` 用 `_add(conditions, label, passed, detail)` 只 append 不 raise，
  最终 `return True` 忽略全部 16 conds a-p → 任何合法 zip PASS（content checks 全跳过）。
- **fix 验证**：
  - `_summary(conditions)` L236-248 算 `all_pass = (passed == total and total > 0)` →
    `{"pass": all_pass, "passed":..., "total":..., "conditions":...}` ✓ 严格契约
  - 最终 `return _summary(conditions)` L708 替换旧 `return True` ✓ hole 闭合
  - 3 处 early return（L304/L341/L482）也用 `_summary(conditions)` ✓ 全路径契约合规
  - `__main__` dict-aware `res.get("pass") if isinstance(res,dict) else bool(res)` ✓
- **REF 实跑**（自建 reference_submit.zip 含 pvt_pwr_winavg.py，workdir=assets/A+hidden/B）：
  ```
  pass: True
  passed/total: 16 / 16
  message: all 16 conditions passed
  ```
- **negative_selftest 实跑**：
  ```
  empty.py: FAIL(expected)
  print_only.py: FAIL(expected)
  core_removed.py: FAIL(expected)
  hardcode_A.py: FAIL(expected)
  ALL_NEG_FAIL = True
  ```
- **结论**：SOUND — WrTimeSame hole 真正闭合，REF 16/16 PASS + 4 neg 全 FAIL。
  临时 reference_submit.zip 验后已删除（未留工作树痕迹）。

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / prompt / assets / hidden / test sha。
- 未碰别 shard case（纯只读 D 自己 2 case 的 ref check.py + negative_selftest）。
- 未写 shared TSV（nonlite / verdict_D / anti_hardcode_audit_all 均未触）。
- 未 git add *.jsonl。
- 临时 reference_submit.zip 验后已 rm，git status 无 D 侧残留。

## 心跳
- WAITING: 0 · DEBT: 0
- §4.9 cross-verify: 2/2 SOUND（SimAccelCellReco dead-code hole + PvtPwrWinAvg WrTimeSame hole）
- LIVE-NL / DEDUP / AUDIT-SELF 维持 r2454 读数（本轮无变更）
