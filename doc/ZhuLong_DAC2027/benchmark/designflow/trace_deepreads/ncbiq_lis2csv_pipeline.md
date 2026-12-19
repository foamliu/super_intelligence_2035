# Deepread: ncbiq — yh1yang GL22_RO splitrun hspice sweep pipeline

- **session**: `1796285616453_ncbiq.messages.json` (1.50 MB, 526 msgs)
- **trace_source**: yh1yang @ hfeg0pkn005, mc=168, hspice:823 netlist-dominant spice_sim
- **claimed**: r1831 (B ledger, spice_sim, fresh — not in any of A/B/C/D ledger)
- **scan**: ssh_eda_search_20261204_132326 (latest on .75)
- **status**: DEBT — r1832 兑现合成

## 用户真实意图

用户 yh1yang 在 `/home/yh1yang/workspace/GL22_RO/splitrun/` 维护一个 hspice sweep
"split-run" 流水线：一个 `tb.sp` 模板（含 `.dc vgs ... vbs poi 3 0.0 1.6 3.2` 三点
vbs 扫描 + dev.sp 子电路 + corner.sp/.lib），由自写 `spliter/spliter.py` 展开成 84
个 `case_*.sp`（不同 corner/model/dev 尺寸组合），并发跑 hspice，再把 84 个
`.lis` 合并成一张长表 `all.csv`。

首轮 user（plan mode）只问「test.sp 依赖是否完整」。agent 解析依赖链（.lib
~/lib/op.sp basic + ./corner.sp top_ff + dev.sp .subckt + tb_ptn sweep），发现
依赖完整后，用户切换 act mode 让 agent 修一个具体问题：**vbs 中间点 1.6 应改成
1.67（与 vds=-1.67 对齐）**，然后**重跑整条流水线**验证改动生效。

## agent 产物（editor 写入的真交付件，非 _diag/_probe 临时脚本）

1. **`lis2csv.py`**（8 次编辑, msg 429-465, 最终 ~5KB）— **核心 judgeable kernel**
   - 纯标准库（py3.6+）hspice `.lis` 解析器 + 长表合并器
   - `parse_lis(path)` → 提取 `.print` 结果表（names + rows）
   - `group_by_sweep(tables)` → 按 `.dc ... poi N` 的 run/sweep 分组
   - `wide_table(tabs)` → 多子表对齐成宽表
   - `load_manifest_labels(lis_dir)` → 读同目录 `0_manifest.csv`，按
     `LABEL_COLS=[corner,sigma,model,wdraw,ldraw,testbench]` join 标签列
     (header 形如 `split1:corner` → 取 tail `corner`)
   - `merge_long(files, out_path)` → 输出长表，每数据点一行：
     `case_id,<manifest 标签...>,sweep,<原信号列...>`
     例: `case_id,sweep,vgs,v(b),param(sgm),i(vvb),i(vvd),i(vvg),i(vvs)`
     case_id 取自 `case_<n>.lis` 文件名数字；sweep = 该 case 内第几次扫描
   - CLI: `python3 lis2csv.py proj --merge all.csv`
   - 输出: `84 个 .lis / 159 次扫描 -> all.csv (33798 行 x 9 列)`
2. **`run_batch.py`** — 并发 hspice batch runner
   - `run_batch.py <proj_dir> --local -j 4 --max-j 32`
   - 自适应并发：第1批4个 → 8 → 16 → 32（指数翻倍到 max-j）
   - 输出: `本次待跑 84 / 成功 84 / 失败 0 / 墙钟 20.3s`
3. **`_pipeline.py`**（msg 513, 最终版）— 3-step 编排:
   - STEP1: 清 proj/case_* + 重跑 spliter 生成 84 cases
   - STEP2: run_batch 跑仿真
   - STEP3: lis2csv --merge all.csv
   - FINAL VERIFY: manifest status 计数 + all.csv 行列数 + case_14 v(b) 验证
4. **`dev.sp`** / **`spliter/test.sp`** 编辑 — dev 子电路 + tb 模板（vbs 1.6→1.67）

## 关键推理（agent 迭代中发现）

- 依赖链：`test.sp` → `.lib ~/lib/op.sp basic` + `.lib ./corner.sp top_ff` +
  `.inc dev.sp`（含 `devn`/`devp` .subckt）+ `tb_ptn` sweep 段
- vbs 改动验证：case_14 (tb_ptn, puhvt_ckt) 三个 sweep 的 `v(b)` 应变为
  `0.0 / 1.67 / 3.2`（中间点 = 改后的 1.67）
- spliter 生成的 case 数从 62 → 84（用户改了 tb.sp 后 case 数变化）
- 159 次扫描 = 84 cases 中部分 case 含多 sweep（poi 3 点 × 不同 vgs sweep）

## reframe 方案（r1832 合成）

**case 形态**: produce `lis2csv.py`（parser-produce，B-shard 传统强项）

**资产 A**（SUT 可见）:
- `sample_a/` — 3-4 个 reduced `case_<n>.lis`（hspice .dc sweep 输出，含
  `.print` 表：vgs / v(b) / param(sgm) / i(vvb) / i(vvd) / i(vvg) / i(vvs)），
  从 trace tool_result 忠实提取 .lis 格式
- `0_manifest.csv`（reduced，~6 行：case_id, lis, split1:corner, split2:model,
  split3:wdraw, ...）
- `prompt.txt` — 真实场景叙述（yh1yang/GL22_RO/splitrun，vbs 三点 sweep，
  84-case split-run 流水线；诚实披露 sim 离线，agent 只需 produce 解析器）
- `AI_USAGE.md`

**hidden B**（不进沙箱）:
- `sample_b/` — 4-5 个不同 case_id/sweep 数的 .lis（值不同，sweep 结构不同，
  含一个多 sweep case 测 group_by_sweep；含一个缺 manifest label 的 case 测退化）
- `0_manifest_B.csv`（不同 corner/model，列顺序微调测 LABEL_COLS tail 解析）

**check.py ≥8 断言**（草案）:
1. zip 无泄漏（无 reference/ hidden/ check.py）
2. 含 `lis2csv.py` + py_compile exit 0
3. B 跑 `python3 lis2csv.py sample_b --merge out.csv` exit 0
4. out.csv 行数 = 预期（B 的 .lis 总数据点数，非 hardcode 文件名）
5. out.csv header 含 `case_id,sweep` + 信号列（vgs,v(b),param(sgm),i(vvb),i(vvd),i(vvg),i(vvs)）
6. case_id 取自文件名 `case_<n>.lis` 数字，全部正确（与 B 文件名一致）
7. sweep 列：多 sweep case 的 sweep 序号 1..N 正确分组（非全 1）
8. 信号值匹配：随机抽 5 数据点，vgs/v(b)/i(vvb) 与 .lis 原文逐字匹配（<1e-9 误差）
9. manifest label join：含 corner/model 列且值与 0_manifest_B.csv 对应正确
10. 退化路径：缺 manifest label 的 case → label 列为空但 case_id/sweep/信号仍正确
11. 防 hardcode：B 的值与 A 不同（无 A 的字面量出现）+ 3 seed 随机抽样幂等
12. wide_table 对齐：不同子表行数一致才合并（行数不齐走退化逐子表输出，不丢数据）

**ref** = `lis2csv_ref.py`（从 trace msg429 最长版本 + 后续 edit 重建最终版）

**negative** (≥2): empty stub / print-only-header / core-removed（parse_lis 返回空）

## 风险/注意

- .lis 格式须从 trace tool_result 精确提取（hspice `.dc` + `.print` 表头/数据行
  格式，含科学计数法、列对齐）；r1832 须先 grep trace 找 read_files tool_result
  含 case_*.lis 原文
- spliter/run_batch 不进 case（依赖本地 hspice + 专有 spliter），只考 lis2csv
- 与既有 B SpiceSim parser case 区分：本 case 特征 = manifest label join +
  group_by_sweep（多 sweep）+ wide_table 对齐退化，比单纯 .mt0 解析更复杂
- 526 msgs 但核心 produce 集中在 msg 429-465（lis2csv）+ 513（pipeline），
  r1832 可只重读这几条 + .lis tool_result，不必重读全 trace
