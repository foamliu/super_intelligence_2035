# 深读笔记 — 1795687714746_ovwbf (yh1yang @ hfeg0pkn005, mc48, spice_sim/characterization)

> r1511 claim → 深读 → 合成。317 msgs, 9 个用户任务轮次。

## trace 概览
- 用户 yh1yang 在 hfeg0pkn005 上做 HKMG MOSFET model sigma-shift 系数比值审计。
- 工作目录 /home/yh1yang/workspace/data/corner/，含 readme.md / t.sp / sf.csv / ss.csv / ss08.csv / st.csv。
- model 库路径含 t07/t08 两个目录，model.sp + incFile_V1_HKMG (15MB)。

## 用户意图
用户写了文档声称 3 条结论：① sigmaflag 默认=3 非 2.2；② t07/t08 无差异；③ st 比 ss/sf 更慢，含换算因子（原称 3/2.2）。让 agent 阅读文档、跑仿真验证、再读 model 源码核实第 ③ 条。

## agent 工具链
- read_files(readme.md, t.sp, *.csv) → 文档分析
- run_approved_command(HSPICE V-2023.12-SP1-1 跑 18 个 alter 仿真) → 仿真验证
- editor(probe_model*.sh, summ*.py) → model 源码探测 + 数据汇总
- editor(verify_st*.py) → 系数比值逐项核实
- editor(gen_report2.py) → HTML 报告生成

## 关键发现（msg 276 / 316）
1. **sigmaflag=3.0** 在 `.LIB mos` 的 `.PARAM` 块全局定义，各 corner（MOS_SS/MOS_ST/MOS_SF）只提供 `dxxx` 系数。
2. 所有 `dxxx` 在 subckt 中以 `dxxx*sigmaflag/3` 形式引用。
3. **MOS_SF 的参数与 MOS_SS 逐位完全相同**（dvth0_ntn=0.019424499999999997 等）。
4. **ST/SS 比值 = 3/2.2 ≈ 1.3636**（不是 √2≈1.4142）。`dvth0_ntn`: SS=0.0194245, ST=0.0264894, ST/SS=1.3636。乘 3/2.2 能逐位还原。
5. 仅 DC 参数（dvth0/dvsat/du0 等）遵循此比值；电容参数（dcgsl/dcgdl）无此规律。
6. 仿真层 ratio=1.398（接近 √2），但参数层 ratio=3/2.2（精确）。两者不矛盾：Idsat 非线性导致仿真层偏移。

## 可便携子技能（合成方向）
**MOSFET model sigma-shift 系数比值审计器 `sigma_shift_ratio_auditor.py`**：
- 输入：HSPICE model 文件（`.lib`/`.sp`），含 `.LIB <corner>` 块 + `.PARAM dxxx = value` + `.subckt ntn/ptn` 引用 `dxxx*sigmaflag/3`。
- 逻辑：
  1. 解析 `.LIB <corner> ... .ENDL` 块，提取每个 corner 的 `.PARAM dxxx = value` 对。
  2. 解析 `.subckt ntn`/`.subckt ptn` 块，找出被引用的 `dxxx` 系数集合（used_coefficients）。
  3. 分类 DC 参数（dvth0/dvsat/du0/dk1/dvoff/delta/...）vs 非DC（dcgsl/dcgdl/cgso/cgdo/...）。
  4. 计算单边 corner（ST）与双边 corner（SS）的逐系数比值 ST/SS。
  5. 判断比值模式：3/2.2≈1.3636 / √2≈1.4142 / other。
  6. 统计 DC 参数中比值一致的占比、非DC参数的比值分布。
  7. 输出 JSON：corners_parsed / coefficients{corner:{dxxx:val}} / used_coefficients / dc_classification / ratios{dxxx:{ST_SS:val}} / ratio_match / dc_consistent_ratio_count / verdict。
- 判分：hidden B 用结构不同的 model（不同 corner 名 FF/FT/FS、不同系数集、不同比值 √2），断言 corner 解析、系数提取、比值计算、DC 分类、比值模式识别、used 集合。硬编码 A（SS/ST/3-2.2）在 B 必 FAIL。
- reframe：characterization analysis → produce(spec-driven model sigma-shift 系数比值审计器)，reframe_note 已注。

## 真实性溯源
- user=yh1yang, host=hfeg0pkn005, session_file=1795687714746_ovwbf.messages.json, match_count=48, real_task_summary="HKMG MOSFET model sigma-shift 系数比值审计：验证单边 corner(ST) 与双边 corner(SS) 的 dxxx 系数比值是否为 3/2.2，区分 DC/非DC 参数"。
- .75 eda_flow r1511 open_session 秒级，ssh hfeg0pkn005 cat trace RC=0（317 msgs / 657KB），close_session 待执行。
