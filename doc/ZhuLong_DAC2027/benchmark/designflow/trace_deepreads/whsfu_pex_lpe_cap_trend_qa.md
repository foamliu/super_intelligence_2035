# Deep-read: 1795771614865_whsfu — PEX/LPE cap-trend QA tool

- **session**: `1795771614865_whsfu` (sierraw @ hfeg0plg76, mc=195, N=260 msgs)
- **domain**: physical_verify (PEX / LPE post-extraction QA)
- **derived case**: `EDA-Eval-DesignFlow-PexLpeCapTrendQa-001` (shard C, produce-task)

## Real task (verbatim user inputs, distilled)

1. **U0**: 查看代码中跨温度跨 corner 的电容为什么有 warning
   `/proj/lacaa/TV1_FS_Virtuoso/workdir/sierraw/lpe_trend/LPE/QA`
2. **U1**: 按理论 corner 决定 C 的变化趋势，与温度几乎无关；这条检查是为了
   检查电容是否遵循 cbest < typical < cmin(cworst)
3. **U2**: 报告要清晰明了，为什么这一条不是 pass
4. **U3**: 更新代码，怎样运行才能画图出报告
5. **U4**: 我需要的是极简 QA 报告，帮我修正 …/LPE/QA 目录下的代码
6. **U5**: 同温跨 corner 电容 cbest<typical<cworst | WARN 为什么会有 warning 修复
7. **U6**: 跨 corner 跨温度电容 cbest<typical<cworst | WARN 不应该有违例（电容完全由 corner 决定）
8. **U8**: 跑这一个 .py 文件就可以生成报告吗
9. **U9**: copy 过来的文件执行 .py 没有生成报告
10. **U11**: 在工作路径更新代码，我自己执行
11. **U12**: check3 第一张图右表为空
12. **U13**: check0 第一张图右表为空
13. **U14**: 根据实际运行的文件确定合适的表图数量
14. **U15**: 要求动态调整
15. **U16**: 更新工作路径代码

## What the agent did (tool tally, 260 msgs)

- `editor` ×~90 (mostly editing `qa_pex_min.py` — the minimal PEX QA report tool)
- `read_files` ×~30, `run_approved_command` ×~25 (run the tool, inspect output)
- `list_allowed_files` ×~8 (probe LPE/QA dirs)

Base tool: `lpe_trend.py` (full PEX trend+QA analyzer). Agent distilled it into
`qa_pex_min.py` — a **minimal** QA tool doing only the 4 user-requested checks.
Iterative fixes: warning misjudgement (cap temp-invariance), empty right-side
tables in check0/check3 (no data when group had single cell), dynamic table/figure
count driven by actual (lib×VT) groups in the data, deploy to work path.

## Deliverable structure (final qa_pex_min.py, ~1000 lines, numpy+matplotlib)

- **parse DSPF 1.3**: `*|NET <pF>` (→fF), `C<id> <n1> <n2> <F>` (→fF), `R<id>`
  wire-R when both nodes share base name; captab device caps folded into *|NET.
- **scan**: corner dir regex `^(dev)_(lib)_(vt)_(cbest_ccbest|cworst_ccworst|typical)_(temp)$`,
  8-dir ladder = {cbest,cworst}×{m40c,0c,125c} ∪ typical×{25c,85c}.
- **check0**: per (lib,VT) cell-set consistency across all corner×temp dirs +
  empty-netlist cell consistency (HARD).
- **check1**: same-temp cross-corner cap ladder cbest<typical<cworst, three layers
  (cell total-cap / net *|NET / cap-element summary); typical temps paired to
  nearest cbest/cworst temp.
- **check2**: different-corner cross-temp cap ladder, all 21 temp combos, to rule
  out temp-mismatch interference on check1.
- **check3**: same-corner cross-temp wire-R non-decreasing (Cu interconnect +TC);
  via/cross-net R excluded (TC≈0 / node ownership unstable); ΣR not usable.
- **output**: `qa_summary.md` (中文报告 + check summary table + 动态 detail table
  per actual lib×VT groups + 总结论) + `results/*.csv` 明细 + 终端 CONCLUSION/OVERALL.
- **CLI**: `qa_pex_min.py [-i LPE_DIR] [-o QA_DIR] [--jobs N] [--tol-order ...]`
- **self-copy**: code copied into output dir for reproducibility.

## Case synthesis decision

- **Reframe**: pure-stdlib produce-task (no numpy/matplotlib — sandbox has no
  guaranteed numpy).  SUT writes `qa_pex_min.py` from a precise spec; check.py
  runs it on hidden `lpe_B` (deliberate violations) + visible `lpe_A` (clean).
- **4 checks simplified to pure-stdlib, mock-DSPF-checkable**:
  - c0 cell-set consistency (per lib×vt across corner×temp dirs)
  - c1 cross-corner cap ladder cbest<typical<cworst (cell total-cap = Σ*|NET pF)
  - c2 cap temperature-invariance (per cell×corner, cap identical across temps)
  - c3 cross-temp wire-R non-decreasing (per cell×corner, R non-decreasing with temp)
- **mock data**: 1 group BASE_SVT, 8 corner×temp dirs, 2 cells each.
  - A (visible, `lpe_A.zip`): invA1+nandA2, all 4 checks PASS → OVERALL:PASS
  - B (hidden, `lpe_B/`): bufB1(clean) + xorB2(violations):
    - xorB2 cap ladder broken: cbest=5.0 > typical=4.0 → check1 FAIL
    - xorB2 cworst wire-R decreases: 0c=11Ω → 125c=8Ω → check3 FAIL
    - check0/check2 still PASS → OVERALL:FAIL
- **12 assertions** (c1..c12): zip/py_compile/produce-report/OVERALL-line/
  B-FAIL/xorB2-check1-FAIL/xorB2-check3-FAIL/csv-detail/check0-PASS/
  A-PASS/anti-hardcode-cell-name-leak/determinism.
- **4 negatives** (distinct first-fail): empty_stub(c3), print_only(c6),
  hardcode_a(c5), no_csv(c8).
- **judge path**: check.py `_assets_dir()` reads `hidden/lpe_B` + `lpe_A.zip`
  via the run_one.sh judge symlink tree (lpe_A shipped as zip because the judge
  A-attachment copy is file-only).

## Notes / parked

- Prior session `1794964207896_jx42b` (sierraw, hfeg0pkn001, mc=654) was parked
  as "B-domain borderline" — same user/task family, different session. whsfu is
  a distinct, richer session (report-gen + dynamic table count iterations) and
  PEX/LPE QA is physical_verify (C-domain, pexivirtuoso keyword). No existing
  case overlaps (verified: no `*LpeCapTrend*` / `*PexQa*` case in cases/C/).
- pyAether live execution unavailable (MCP 8652 down) — case is static/mock-
  checked, no live Aether dependency, consistent with C-shard produce-case pattern.
