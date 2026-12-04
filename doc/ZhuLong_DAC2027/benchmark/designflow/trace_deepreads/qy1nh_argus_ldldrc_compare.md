# trace_deepread — qy1nh (Argus LDL-DRC Calibre→Argus 对比流)

- **session**: `1796028563886_qy1nh` · user `lenali` @ `hfeg0pgn142` · mc553 · 824 msgs / 1.7MB
- **domain**: physical_verify (Calibre/Argus PERC LDL-DRC + RDB + flashlvl)
- **选取**: freshpool_C_20261204_newscan.tsv，C-dominant（calibre:1969/drc:1250/lvs:1044/.gds:620，verilog=0），truly-fresh。

## 用户真实意图
drvqa 项目下用 `argus-ldldrc` skill 把 Calibre 版 native LDL-DRC refdeck 转成 Argus 版（svrf2pvrs 转 pvrs + 手工翻译 ldl+topo），建运行目录，跑 argus_perc 的 dump 与 -ldl 两趟，从 `arg_drc.rdb` 列每个 check 的 Flat/Result；验证模式再跑 Calibre 版（outputTempData=YES）+ flashlvl 逐层比对，输出「逐 check 多报/少报 + 逐层差异 + 分割差异」HTML 报告。

## 关键产物与真实数值
- 两侧各 **55 个 check**，结论 **40 一致 / 13 分割差异 / 2 需关注**。
- 2 个需关注 check（真实值）：
  - `ESDPAD_S_036_00` layer 9：argus 188/215 vs calibre 179/197，flashlvl 18 处差异。
  - `MARK_nPERC_PASSG` layer 35：argus 3/12 vs calibre 2/10，flashlvl 1 处差异。
  - flashlvl 总差异数 19，其余层 0。
- argus savegds 层号映射（两侧一致）：9=err_ESDPAD_S_036_00, 35=MARK_nPERC_PASSG, 47=MARK_nPERC_CLAMP_MOS, 48=PERC_nMARK_CLAMP_CAP, 49=MARK_nPERC_CLAMP_CAP, 50=PERC_nMARK_CLAMP_RES, 51=MARK_nPERC_CLAMP_RES。
- 耗时：argus dump 7s(cpu5) / ldl 45m52s=2752s(cpu 36m36s=2196s)；calibre dump 8s(cpu4) / ldl 2h32m=9118s(cpu 4h46m=17166s)。
- **真实 bug**：`perc_report.py` 的 `parse_timing()` 用硬编码 `runperc.log`/`runperc_console.log`/`pv_ldl_*.log` 找 calibre ldl 日志，但 calibre 在 pv 队列跑时日志名是 `runperc_pv.log`（队列名拼进文件名），不在列表 → 报告里 calibre ldl 耗时显示 `-`，合计失真。修复：补 `runperc_*.log` 通配。

## 交付
- 真实交付物：`.75:/rundata/drvqa/V0/ver/perc_argus/drvqa_cmos_top/Channel_20261117/perc_compare.html` + `perc_compare.json`（Permission denied，沙盒不可达）。
- 本 case 取离线可判分子任务：**Argus vs Calibre LDL-DRC 对比报告生成器**（perc_report.py），输入合并结果目录（RDB 文本导出 + 日志 + flashlvl + layer map），输出 perc_compare.json + html。L1，纯标准库。

## 合成的 case
**EDA-Eval-DesignFlow-ArgusLdlDrcCompareReport-001**（physical_verify L1，k14）。
- A=真实数值精简（55 check，40/13/2，ESDPAD 188/215 vs 179/197 flashlvl 18，MARK_nPERC_PASSG 3/12 vs 2/10 flashlvl 1，timing 2752/9118，runperc_pv.log 坑点）。
- B=合成（55 check，38/15/2，ESDPAD 207/233 vs 196/214 flashlvl 22，MARK_nPERC_PASSG 5/14 vs 3/11 flashlvl 2，timing 2900/8800，runperc_pv.log 坑点），A≠B 反硬编。
- 自验全绿：reference PASS + negative_selftest RC0（empty_shell→[c]A-only token leaked / print_expected→JSONDecodeError / core_deleted→[l]calibre ldl wall None 即 runperc_*.log 通配被删）；eval/run_one.sh SKIP_RUN 框架加载 OK + workdir leak 自检通过（§4.8）；framework judge path check(submit.zip,'.')=True。
- trace_source=lenali/hfeg0pgn142/1796028563886_qy1nh.messages.json/mc553，ledger mark case，covered 711→712。
