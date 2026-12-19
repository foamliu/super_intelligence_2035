# daily_D_2026-12-14_r2527_antihardcode_selftest_infra_2cases

## 轮次 r2527 · shard D · 2026-12-14

### P0 forge-fix
- GET /api/fixing 返 1 条 shard A(SdcUnitPsFix-001), shard D=0, P0 维持 clear.

### .75 可达性
- eda_flow open_session 实测 132s→timeout 600s @10.129.32.75:8670, infra-block r66.
- 按铁律 2 记 infra, .75-dependent 工作(造题实跑/WaveCmosAvg45-001)降级本轮跳过.
- 🚫 不写成能力结论.

### 主产出: §4.4 REVIEW-INFRA 2 条收口(均 selftest-infra, 非 anti-hardcode hole)

#### 1. CompressNetlist-001 (k=14, REVIEW-INFRA → RESOLVED-r2527)
- **根因**: negative_selftest.py 直接 `from check import check` + `check(zip_p, BUILD)` 传 reference dir 作 workdir, 但 check.py 期望 `workdir/hidden/` 含 hidden_manifest.json+config_B.json+netlist_dirs_B.json+run_compress_template_B.sh → FileNotFoundError.
- **修复**: 重写 negative_selftest 采用 ProfCellReco 模式:
  - `HERE/neg_dir/ref_dir` 路径解析, ASSETS_HIDDEN = bench_root/assets/<id>/hidden/
  - `_stage_workdir()` 用 `shutil.copytree` 把 assets hidden/ 复制到 temp workdir/hidden/
  - `_run_check()` 用 subprocess 调 `check.py <zip> <workdir>`
  - 5 fakes 重设计, 每个 fail at distinct condition:
    - fake_empty → [c] (无输出)
    - fake_print_fixed_A → [d] (硬编码 A 名, wrong matched)
    - fake_core_deleted → [e] (模板 verbatim, 无 Netlist= rewrite, correct match 让 [d] pass)
    - naive_no_preserve (替换旧 naive_no_toggle) → [g] (删 cp/chmod 非 Netlist 行)
    - naive_no_skill (替换旧 naive_no_fuzzy) → [h] (破 skill 无 procedure/fuzzy/csh)
  - 删除旧 naive_no_toggle.py / naive_no_fuzzy.py (前者读不存在的 cfg["shell_template"] 崩溃, 后者 matched=partial fail [d] 非 [l])
- **验证**: REF PASS 14/14 + 5 negs 全 FAIL (distinct labels c,d,e,g,h) + §4.9 trio (empty/print_fixed_A/core_deleted) 全 FAIL + anti-cheese 5>=3. check.py 零改 (assert-based, return True only at end, 契约合规).
- **并发**: concurrent agent f682e90c4 (2026-12-14 00:27:25) 已提交同款修复, 本轮 write 内容与 HEAD 完全一致(git diff 空), 本轮工作=独立验证确认.

#### 2. SpfRccShieldDiff-001 (k=13, REVIEW-INFRA → RESOLVED-r2527)
- **根因**: negative_selftest.py `setup_workdir()` 硬编码 `bsrc = bench_root/reference/"SpfRccShieldDiff-001"/hidden/inputs_B` — 缺 `EDA-Eval-DesignFlow-` 前缀 → FileNotFoundError. 实际 hidden 在 `reference/EDA-Eval-DesignFlow-SpfRccShieldDiff-001/hidden/inputs_B`.
- **修复**: bsrc 改为从 selftest 位置本地派生: `ref_dir = os.path.dirname(neg_dir)`, `bsrc = os.path.join(ref_dir, "hidden", "inputs_B")` — 无硬编码 case 名, 抗重命名.
- **验证**: REF PASS 13/13 + 3 negs (empty_shell/print_only/hardcode_a) 全 FAIL + 3 §4.9 fakes (empty_zip/print_stub/core_deleted) 全 FAIL. check.py 零改 (assert+raise, return True only if 13/13 pass, 契约合规; _bdir tries workdir/hidden/inputs_B → workdir/B → workdir/inputs_B).

### 两 case 契约/同步确认
- CompressNetlist: test field == check.py (sha cd674d0c), judge_layers=None (static L1), test_rationale 14 条.
- SpfRccShieldDiff: test field == check.py (sha 29a69626), judge_layers=None (static L1).
- 两 case 改动仅限 reference/<id>/negative/ (judge-side, 不进 SUT 沙箱), 无泄漏风险.

### audit TSV
- 2 行 REVIEW-INFRA → RESOLVED-r2527 (含完整根因+复现命令).
- D 开放 REVIEW: 19 → 17.

### 全 D 工作线状态
- DEDUP CLOSED / AUDIT-SELF CLOSED / anti-hardcode GAP=0 (开放 REVIEW 17) / CONTRACT P1+P2+P3 done / LIVE-NL review=570/570 (仅 WaveCmosAvg45-001 待 .75).
- 📦 体积: TASK=42KB(只读)/MEMORY=31KB(达标).
