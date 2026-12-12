# SdcUnitPsFix-001 L2.live 升级设计稿（forge-fix prep，待 .75 恢复后实施+验证）

> 状态：**DESIGN DRAFT（offline prep）** — .75 eda_flow MCP sandbox backend（port 8670）连续 9 轮 timeout（r2232-r2237），pt_shell 真跑不可行，铁律 2 infra 降级。本稿为 .75 恢复后快速实施的设计预案，**未落 check.py / 未推 forge**（live conds 必须真跑验证后才能推）。

## 核验员 revise_comment（2026-12-11 06:01）
「改造这个 case：造一个极小 netlist + 用 Au22 lib，把 L2.live 从 shim tclsh 换成真 pt_shell STA（判分比对 WNS / create_clock period）」

## 现状（r2237 HEAD）
- L2.live = tclsh-shim：`_check_live_impl` 把候选产出的 out_B.sdc 通过 JUDGE shim（no-op SDC 命令 + get_* 返回 ""）经 .75 Cadence IC617 tclsh 8.4.9 `source`，**只验 Tcl 语法**（缺闭括号/引号/大括号不平衡），不验时序。
- 核验员指出：shim tclsh 只抓语法错，不抓「SDC 语义错」（如 period 单位虽对但 WNS 算错）。要求换真 pt_shell STA 比对 WNS / create_clock period。

## 改造设计（待 .75 恢复后实施）

### 1. 极小 netlist（judge 侧 fixture，judge 自己造，不进 SUT 沙箱）
- 一个 ~10 行的纯组合 + 1 级 reg 的 Verilog：`clk_i` 输入 → DFF → 一级组合逻辑 → output。
- 目的：给 pt_shell 一个能 link 的 design，让 SDC 真正驱动 STA 产生 WNS。
- 命名：`mini_dut.v`（judge 侧，放在 reference/<cid>/ 下或 inline 到 check.py）。

### 2. Au22 liberty（.75 上现取）
- Au22 = 内网 22nm 工艺 lib。.75 恢复后先 `find /proj /apps /pdk -name '*.lib' -path '*au22*' 2>/dev/null | head` 定位（或问核验员确切路径）。
- judge 上传 mini_dut.v + Au22 lib + 候选 out_B.sdc 到 .75 session workdir。

### 3. pt_shell STA flow（替换 _check_live_impl 的 tclsh-shim 段）
```
pt_shell <<'PT'
set search_path [list <lib_dir>]
set link_library [list * au22_typical.lib]
read_verilog mini_dut.v
current_design mini_dut
link
# 候选产出的 out_B.sdc（候选 sdc_unit_ps_fix.py 跑隐藏 B 后的产物）
read_sdc out_B.sdc
# 抓 create_clock period（验候选单位换算对不对）
set cks [all_clocks]
foreach ck $cks { puts "CLOCK [get_attribute $ck name] PERIOD [get_attribute $ck period]" }
# 抓 WNS
report_timing -max_paths 1 -nworst 1 -nosplit
PT
```
- judge 解析 pt_shell stdout：(a) create_clock period == 期望 ps 值（B=1500）；(b) WNS 为有限值（非 garbage，如非 -2198 那种单位错导致的 ~2000ps 违例）。

### 4. 新 live conds（替换现有 m-p，断言只增不减：现有 n/o 守卫保留为 sub-check）
- (n) pt_shell link design + read_sdc rc0（SDC 真 loaded，非仅 source）
- (o) create_clock period == 1500 ps（B 侧，候选 ns→ps 换算对）
- (p) WNS 在合理区间（非单位错导致 ~-1498ps garbage；ps 单位修复后 WNS 应接近 0 或正）
- (q) anti-hardcode：LIVE-ONLY C（ref_clk/2.0ns）→ period 2000 ps + WNS 合理
- 保留旧 (m) env-skip；旧 (n)o 的 tclsh-shim 语法守卫可作 sub-check 保留（只增不减）。
- k_check / k_rationale 相应更新（≥18）。

### 5. 验证（.75 恢复后必做，未过不推 forge）
- REF（reference_submit.zip）→ check_live PASS（pt_shell rc0 + period 1500 + WNS 合理）
- live_neg（drop trailing ]）→ FAIL（read_sdc 报语法错或 WNS garbage）
- §4.9 trio（empty/print_only/core_deleted）→ 全 FAIL
- negative_selftest 全 FAIL
- SKIP_RUN=1 框架部署 leak 自检

### 6. 风险
- Au22 lib 路径未知，.75 恢复后可能需换 lib（如 tyndlib / other 22nm）。lib 名变化不影响 flow 结构。
- pt_shell 在 .75 的确切路径/版本待确认（r2232 前 MEMORY 记 hspice/finesim 在 PATH，pt_shell 未实测过）。
- 极小 netlist 的 WNS 对 SDC period 单位是否足够敏感？需 .75 实测标定 oracle 值（ps 单位修复后 WNS≈？，未修复时 WNS≈-1498？）。

## 下轮动作（.75 恢复后）
1. `open_session` + `which pt_shell` + 定位 Au22 lib
2. 造 mini_dut.v + 实测 pt_shell flow + 标定 WNS oracle
3. 重写 `_check_live_impl` + 更新 case JSON test 字段 + test_sha8 + k_check/k_rationale + test_rationale
4. 自验全过 → POST /api/cases/EDA-Eval-DesignFlow-SdcUnitPsFix-001/fix
5. 登记 live_eval_changes.tsv + MEMORY
