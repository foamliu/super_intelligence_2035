# 深读笔记 — 1795517006936_awbt7 (e0047547 @ hfeg0plg76, mc53, spice_sim)

> r1509 claim → 深读。DEBT:1 未合成（预算耗尽，下一轮合成）。

## trace 概览
- 44 msgs, 2 个用户任务（debug-Q&A / env-config 调查）。
- 用户 e0047547 在 GloryEx PEX 提参环境 + Solido finesim workdir 上做"这个环境到底用了哪些技术文件 / PDK 在哪"的核查。

## Task 1 (msg 0-22): "提参环境用到 gtf 文件了吗"
- 路径 `/home/e0047547/GloryEx/GloryEX_20261030_V0d1_Rev07_TYP`（PEX/寄生参数提取提参环境）。
- agent 工具链：list_allowed_files(FS/GTF, FS/CCI_Flow_for_CUI, FS/CAPTAB) → read_files(gxrc_cci_cmd_V0d1_Rev07, query_cmd, gexRpt/execute_cmd, execute_cmd.set) → search_codebase([gG][tT][fF]) → read_files(gexLog/message.log, gexLog/gex.hfeg0plg77_47537.log, FS/release.note, gexRpt/all_PG_nets.rpt)。
- **结论**：**没有用 GTF**。运行主命令 `gxrc_cci_cmd_V0d1_Rev07` / `execute_cmd.set` 只引用两类技术文件：
  - `CAPTAB  .../FS/CAPTAB/35H_FS_PEX_GloryEX_Encrypted_V0d1_Rev07_TYPICAL.captab`
  - `LAYER_MAPPING_FILE  .../FS/CCI_Flow_for_CUI/..._tran.map`
- 日志 `gex.hfeg0plg77_47537.log` 明确：`Loading tech content from .../CAPTAB/...TYPICAL.captab`。
- `FS/GTF/*.gtf` 只是随发布包交付，运行流程不读取。全目录 search `gtf` 无命中。

## Task 2 (msg 23-37+): "在这个路径下找一下 PDK 的文件夹"
- 路径 `/rundata/lacaa/TV1_FS/simdir/finesim/workdir/e0024852`（Solido finesim workdir）。
- agent 工具链：list_allowed_files(顶层) → read_files(project.setup, project_setup_12.xml) → list+read(SRAM_bitcell_DTCO/pex_hd_CH252_bitcell/run_gxrc.sh, per_device_setup) → read(stimulus_1.sp, models/README_tuning.md) → list(simulation, 3_fullinst) → read(3_fullinst/simulation/config_path.txt) → list(process-model-files)。
- 顶层无直接叫 "PDK" 的目录；候选 `35H_DBCFS_Model_PF_v0d1_Rev05`（工艺/模型包）、`process-model-files`、`models/`。trace 在 msg 37 处仍在继续读 config_path.txt / process-model-files（截断）。

## 可便携子技能（合成方向，下一轮用）
**PEX/提参环境技术文件引用审计器 `pex_techfile_auditor.py`**：
- 输入：一个 PEX 提参环境目录 `<input_dir>`（含 `gxrc_cci_cmd_*` 主命令文件 / `gexRpt/execute_cmd*` / `gexLog/*.log` / `FS/{CAPTAB,GTF,CCI_Flow_for_CUI}/` / `release.note`）。
- 逻辑：
  1. 解析主命令文件 + execute_cmd.set，抽取所有 `CAPTAB` / `LAYER_MAPPING_FILE` / `GTF` / `MODEL_FILE` 等技术文件引用行（key + path）。
  2. 解析运行日志，抽取 `Loading tech content from ...` / `Load ... ` 等实际加载行，识别真正被加载的技术文件类型与路径。
  3. 扫描 `FS/*/` 子目录列出已交付的技术文件（.captab / .gtf / .map / .lib）。
  4. 交叉比对：command_referenced ∩ log_loaded = actually_used；delivered − actually_used = delivered_but_unused；referenced_but_not_loaded = referenced_not_loaded。
  5. 输出结构化 JSON：`{tech_files_referenced:[{key,path}], tech_files_loaded:[{type,path}], delivered_but_unused:[...], referenced_not_loaded:[...], gtf_used:bool, captab_used:bool, layer_map_used:bool, verdict:str}`。
- 判分：隐藏 B 用结构不同的 PEX 环境（不同 Rev/不同 tech 文件名/某类文件缺失/GTF 实际被引用），断言引用解析、日志加载解析、delivered_but_unused 集合、各类 used bool、verdict 文本。硬编码 A（Rev07/CAPTAB-only）在 B 必 FAIL。
- reframe：debug-Q&A → produce(spec-driven PEX 技术文件引用审计器)，reframe_note 已注。

## 真实性溯源
- user=e0047547, host=hfeg0plg76, session_file=1795517006936_awbt7.messages.json, match_count=53, real_task_summary="PEX 提参环境 GTF/CAPTAB 技术文件引用核查 + Solido finesim workdir PDK 目录定位"。
- .75 eda_flow r1509 open_session 秒级，ssh hfeg0plg76 scp/find+cat trace RC=0（注意：该 session 文件名含隐藏字符，exact-path cat/scp 失败，需 find -name '*messages*' -print0 | xargs -0 cat），close_session 待执行。
