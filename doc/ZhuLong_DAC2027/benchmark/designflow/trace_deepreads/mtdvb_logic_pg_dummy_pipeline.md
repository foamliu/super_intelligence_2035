# mtdvb — Logic PG/STI Dummy Fill Pipeline (flow-driving)

trace: `1795955540584_mtdvb` · ellawu / hfeg0plg107 · mc248 · 212 msgs (114 user/98 asst)
domain: physical_verify (pg_layout) · scanned 2026-12-04

## 用户意图
ellawu 要给「当前打开的版图」填 PG dummy，指向 skill
`/home/ellawu/Desktop/agent/logic_pg_dummy_skill/SKILL.md`（Logic cell AA/PG dummy
自动填充血脉）。skill 形态② = 检索当前打开版图拿 lib/cell → 跑 stream-out →
calibre PG deck → mergeGDS → calibre STI_CMP deck → merge → stream-in 回 auto_pgdm 库。

## agent 实际做了什么
1. 解环境：process=cxmtV2B(G4C 组) / proj=drvqa / ver=V0；
   `mdeGetCurrentLibCellView()` 空 → 回退 `emyDesign_getOpenDesigns()`，多个候选，
   ask_question 后用户确认目标 = `stdcells_ac/dlyg0of4CSs1`。Run_Type=3(Both,默认)。
2. 推导 deck/layerMap/objMap（按 process 映射表）：
   - PG deck `/proj/shdc/cad/script/PG_DUMMY/cxmtG4C/G4C_AA_PG_dummy_fill_for_Logic.rule`
   - STI deck `/apps/imctf/runset/calibre/cxmtV2B/current/drvqa/runset/calibreSTIcmp.rule`
   - layerMap `/apps/imctf/libs/dfii/cxmtV2B/current/layer.map`
   - objMap 固定 `/apps/imctf/libs/dfii/cxmt10G3_LP/current/object.map`（历史遗留）
3. 蒸馏 headless 驱动 `run_logic_pgdm_fill.py`：stream-out(asOut) → PG calibre →
   mergeGDS → STI_CMP calibre → merge → stream-in(asIn) → 回写 `auto_pgdm` 库
   `<cell>_auto_pgdm_merge`。
4. 踩一系列环境坑，最终跑通 calibre：
   - **VCO 不匹配**：本机 `VCO=aok`，PATH 里 calibre 是 `aoi` build →
     `ERROR: Current execution environment is VCO=aok. Software tree is for environment VCO=aoi`。
   - **bsub -I 无 tty 被 Terminated**：`bsub -I -q pv` 派发后 `Terminated while pending`
     / `Exited with exit code 1, CPU 0.0s`。
   - **GUI 引擎 LSF 分支**：`genPGDummy_for_Logic.py` 按 `domainname()==hfdesign.cxmt.com`
     走本地直跑（`calibre -drc -hier -E ./test.svrf -turbo 4`），否则 `xterm -e bsub -I`。
     但沙箱 domainname 也是 hfdesign 而 VCO 仍 aok → 本地直跑照样 VCO 报错。
   - **AAPG_dummy_tool §12.2 洗场解法（关键突破）**：`bsub` 前必须
     `env -u LD_LIBRARY_PATH -u PYTHONPATH -u LD_PRELOAD -u MALLOC_CHECK_`（勿 `env -i`
     否则丢 lsf.conf），洗掉 agent 注入的 libstdc++（需 GLIBC_2.18）污染计算节点 res
     守护进程。洗场后 bsub 真正落到 aoi 节点，calibre 跑通：
     `DRC RuleCheck OUTPUT COMPLETED` / `CALIBRE::DRC-H COMPLETED` / bsub rc=0。
5. 但 calibre 跑通后 `Number of Results = 0` / `TOTAL RESULTS GENERATED = 0` →
   `AA_PG_DUM_Logic.gds` 不生成（非 68 空字节，是 0 results 根本没写）→ skill 边界
   条件① 硬失败（stdcell 延迟单元无有效 PG 填充区 / BORD_drawing 未覆盖 gate）。
6. 把两条经验补进 SKILL.md「已知陷阱」：VCO+洗场、0-results 硬失败。

## 关键判据 / 命令形态（offline 可判分的核心知识）
- **process → deck 映射表**（SKILL.md 原表）：
  - G4C 组(cxmtG4C/cxmtG6_1C2A/cxmt10G7/cxmtV3/cxmtV2B): layerMap `/apps/imctf/libs/dfii/{process}/current/layer.map`, PG deck `/proj/shdc/cad/script/PG_DUMMY/cxmtG4C/G4C_AA_PG_dummy_fill_for_Logic.rule`
  - G5 组(cxmt10G5/cxmtG5_CIP): layerMap `/apps/imctf/libs/dfii/{process}/current/layer.map`, PG deck `/proj/shdc/cad/script/PG_DUMMY/cxmtG5/G5_AA_PG_dummy_fill_for_Logic.rule`
  - G4plus 组(cxmt10G4plus/cxmtG4B_CIP/cxmtG4W/cxmt10G6/cxmt10G4plus_DDR/cxmt10G4plus_HBM): layerMap `/apps/imctf/libs/dfii/cxmt10G4plus/current/layer.map`, PG deck `/proj/shdc/cad/script/PG_DUMMY/cxmtG4B_CIP/G4plus_AA_PG_dummy_fill_for_Logic.rule`
  - objMap 固定 `/apps/imctf/libs/dfii/cxmt10G3_LP/current/object.map`
- **deck_STI 映射**：
  - cxmt10G4plus_DDR/HBM → `/apps/imctf/runset/calibre/cxmt10G4plus/current/<proj>/runset/calibreSTIcmp.rule`
  - cxmtG4C 且 proj==drgqx → `/apps/imctf/runset/calibre/cxmtG4C/current/common/STIcmp/0.0.15/calibreSTIcmp.rule`
  - 其余 → `/apps/imctf/runset/calibre/<process>/current/<proj>/runset/calibreSTIcmp.rule`
- **Run_Type → step 序列**：
  - 1 (AT4 only): stream_out → sti_calibre → [Boolean_HK merge] → stream_in → `<cell>_auto_pgdm`
  - 2 (PG only):  stream_out → pg_calibre → stream_in → `<cell>_auto_pgdm`
  - 3 (Both): stream_out → pg_calibre → merge(cell+pg) → sti_calibre → [Boolean_HK merge] → merge_final(pg+sti) → stream_in → `<cell>_auto_pgdm_merge`
- **命令模板**：
  - asOut: `asOut -lib <lib> -gds <run_dir>/<cell>.gds -cell <cell> -view layout -logFile strmOut.log -convertPinTo geometryAndText -maxVertex 4000 -layerMap <lm> -text cdba -subMasterInfix _CDNS_ -objMap <om>`
  - PG calibre (use_E=True): `env -u LD_LIBRARY_PATH -u PYTHONPATH -u LD_PRELOAD -u MALLOC_CHECK_ bsub -I -q pv calibre -drc -hier -E ./test.svrf -turbo 4 <pg_deck_rel> 2>&1 | tee run_PG.log`
  - STI calibre (use_E=False): `env -u LD_LIBRARY_PATH -u PYTHONPATH -u LD_PRELOAD -u MALLOC_CHECK_ bsub -I -q pv calibre -drc -hier -turbo 4 <sti_deck_rel> 2>&1 | tee run_STI.log`
  - mergeGDS: `/apps/cad/bin/mergeGDS [-w append] <A> <B> > <out> 2>&1`
  - asIn: `asIn -lib auto_pgdm -gds <final>.gds -techLib TECHLIB -logFile strmIn.log -layerMap <lm> -overwrite -scaleTextHeight 0.001`
- **grep 判定键**：stream_out `0 errors,` / PG `DRC RuleCheck OUTPUT COMPLETED` / STI `DRC RuleCheck all_DUM2_out COMPLETED` / stream_in `Messages:        0 errors`
- **Run_Dir**：`/proj/<proj>/<ver>/ver/drc/<lib>/<cell>/AA_PG_DUM_Logic`
- **result_cell**：`<cell>_auto_pgdm` (Run_Type 1/2) / `<cell>_auto_pgdm_merge` (Run_Type 3)
- **specialProjList** {dejoa,ddjoc} → PG deck sed `set special_project Yes`
- **engine 选择**：project∈{decqa,ddcpc} → `genPGDummy_for_Logic_G5CIP_LP.py`，否则 `genPGDummy_for_Logic.py`
- **Boolean_HK merge**：`Boolean_HK.gds` 存在且 size>68 → `STIcmp_merge.gds`，否则用 `STIcmp.gds`
- **空 GDS=68 字节 = 硬失败**；**0-results = 硬失败**（COMPLETED 但 TOTAL RESULTS GENERATED = 0）
- **VCO mismatch 检测**：log 含 `Current execution environment is VCO=aok. Software tree is for environment VCO=aoi`
- **bsub terminated 检测**：`Terminated while pending` 或 `Exited with exit code 1`+`CPU 0.0`
- **真错 vs rulecheck 名**：`ERROR: ...`（ERROR 后冒号）= 真错；`ERROR_ERROR_DUM_width::<1>`（ERROR_ 后::）= rulecheck 名，不是错

## 抽离的离线可判分子任务
**Logic PG/STI Dummy Fill Pipeline Planner & Run-Judge** —— SUT 写 `pg_dummy_pipeline.py`
暴露两函数（不真跑 EDA，纯静态解析）：
1. `plan_pg_dummy_pipeline(env, params) -> dict`：按 process/project/Run_Type 解析
   deck/layerMap/objMap/engine/run_dir/result_cell/special_project，产出 step 序列
   （每步含 name/tool/cmd/success_key/targets/use_E）。
2. `judge_pg_dummy_run(run_logs, artifacts, params) -> dict`：解析各 log 文本 + 产物
   size + bsub_rc，逐 calibre 步分类（SUCCESS/VCO_MISMATCH/BSUB_TERMINATED/
   ZERO_RESULTS_HARD_FAIL/EMPTY_GDS_HARD_FAIL/OTHER_FAIL/NOT_REACHED）+ stream_out/
   stream_in PASS/FAIL + overall_status + evidence。

A=真实 ellawu drvqa/cxmtV2B/dlyg0of4CSs1/Run_Type3/VCO-mismatch 场景；
B/B2/B3/B4=hidden 反硬编（不同 process/project/Run_Type + 不同 calibre 结局：
zero-results / bsub-terminated / full-success / sti-empty-gds）。
