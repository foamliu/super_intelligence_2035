# Deepread: tuh6e — DDR6 PowerFill Aging sim-matrix 进度报告

**Trace**: `1795228912016_tuh6e` · user `devonma` · host `hfhds201`(=.75 本机) · mc104 · 55 msgs / 469KB
**Domain**: spice_sim (FineSim/PrimeSim aging 仿真矩阵)
**Session path**: `/home/devonma/.cline/data/sessions/1795228912016_tuh6e/`

## 用户意图（msg0 原话精简）
devonma 给出一个 DDR6TOP PowerFill V0d9 Rev02 t01 COMPRESS Aging 仿真矩阵的目录清单，按四类组织：
- 一、Pre（Pre-Stress）：`COMPRESS_Aging_Pre` + ODT 的 `COMPRESS_Aging_ODT_Pre`
- 二、Normal 10yr：step1（Aging_10yr_step1_bls/brs/blv + 3650hr_bls）+ step2（Aging001_step2_10yr_bls/brs/blv + ODT_Aging001_step2_10yr_bls）
- 三、RDBI-HLTOL-1008hr：step1（HLTOL_RDBI_1008hr/42hr/blv_step1）+ step2（RDBI_1008hr_bls/blv + 42hr + ODT_RDBI + HTOL_1008hr/42hr/blvrv rerun + LTOL 同 + ODT_HTOL/LTOL rerun）
- 四、THB 1008hr：step1（THB_1008hr_step1 + blvrv）+ step2（THB_1008hr_step2 + blvrv + ODT_THB）

每条标注「Only For CRG」/「Only For PostStress009(mBist)」/「Only For PostStress010(ODT)」/「(rerun)」/「(Running)」。最后一句：「帮忙生成对应的进度报告」。

## assistant 工具链
list_allowed_files 扫各 run dir → read_files 读 si.out / finesim.elog / compare.rep / odt_timing_summary.rep → msg54 出 markdown 进度报告，按 类×step 表格列出每个 run 的状态（Done / Running / Queued / Running(rerun)）+ 细节。

## 关键状态文件格式（从 trace tool_result 提取）
1. **si.out** — PrimeSim 头（`Version X-2025.06-SP2-2` / `Copyright` / `Hostname/Username/PID` / `**** Environment Variables`）。完成标记 `Total simulation time` / `**** Job completed`。
2. **finesim.elog** — 进度行：`#9  90.1ns (15.5 %) at Sat 11 14 00:33:20 2026 (-> 20:01 sec) (total time: 14.24 hr | time left: 9:53 min )` + CPU/Memory Report（`Current Memory Usage is ...MB, Peak Memory Usage is ...MB`）。% = 仿真完成度。
3. **compare.rep** — `Compare Result Summary` 块：`Compared signals:` / `Matched:` / `Mismatched:` / `Total Error Count: 93` / `Total run time: 5.7m` + 每信号 `Signal Name: xx / Shift Time / Compare Result: Matched|Mismatched / Error Count`。
4. **odt_timing_summary.rep** — 每行 `<primesim dir path> PASS|FAIL`，每角一行。

## 状态判定逻辑（assistant 实际所用）
- **Done**：si.out 有完成标记（step2 还看 compare.rep 存在）；ODT Pre 看 odt_timing_summary 全角 FAIL 也算「Done（结果 FAIL）」
- **Running**：无完成标记但 elog 有进度行（抽末行 % + elapsed hr）
- **Queued**：step2 等待 eageba aging model，dir 仅有占位
- **(rerun)**：dir 名带 `_2` 后缀 / 有 `ddd`/`sss` 临时标记

## reframe（便携化）
整体非便携：依赖活体 /rundata 项目树 + PrimeSim/FineSim + 百 GB 仿真 + e0031982 无 devonma 项目读权限。
**便携内核 = Aging-sim matrix progress report producer**：给 (A) manifest（run 列表：category/stress/step/bank/poststress_target/rerun + run_dir 名）+ (B) per-run evidence 目录（si.out / finesim.elog / compare.rep / odt_timing_summary.rep / marker 按需）→ 产出结构化 JSON report：
- 每 run：status(done|running|failed|not_started) + completion_pct + elapsed_hr + corners + compare{matched/mismatched/total_error_count} + odt_summary{corners_total/pass/fail}
- summary（total/done/running/failed/not_started）+ by_category 聚合

SUT 写 `aging_progress.py`（纯标准库，读 `<manifest> <evidence_dir>` → report.json）。

## 与已有 case 区分
- r1670 FineSimMt0CornerReportProduce：.mt0 多角 delay 报告解析（内核=角×code delay 表）
- r1663 FsdbReportWriterProduce：FSDB 分析报告写完整文件
- r1643 MatrixrunAgingNr2SplitProduce（characterization）：aging matrix run split（已归档，内核=aging deck 拆分生成）
- 本 case：sim-matrix **进度状态聚合**（内核=多类多步多 bank run 的状态分类 + evidence 解析 + 聚合），与上述内核不同。

## 附件设计
- A：manifest_A.json（~10 run，跨 pre/aging/rdbi/htol/ltol/thb/odt × step1/step2 × bls/brs/blv/blvrv）+ evidence_A/<run_id>/{si.out,finesim.elog,compare.rep,odt_timing_summary.rep} + format_spec.md
- hidden B：manifest_B.json（~8 run，不同类目组合/不同值）+ evidence_B/ + hidden_manifest.json
