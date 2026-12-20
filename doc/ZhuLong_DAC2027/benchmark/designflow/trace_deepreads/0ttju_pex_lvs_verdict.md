# 深读笔记 · 1795744959561_0ttju (shanliny / hfeg0plg107, mc=541, physical_verify)

> trace 源：`/home/shanliny/.cline/data/sessions/1795744959561_0ttju/1795744959561_0ttju.messages.json` (1.4MB, 651 msgs)
> 已 scp 到 .75 workdir `designflowC_r1554-cand_shardC-cand_0/0ttju.messages.json`
> claim: 2026-11-29 r1554 · domain=physical_verify · status=deepread (DEBT, 下轮合成)

## 用户真实意图
shanliny 的 PEX 批处理脚本 `pex.py`（位于 `/proj/train/V0_NCG_HF_Aether/workdir/shanliny/funchk_trainning_for_shanlin/tool/pex_batch/`）出问题：
> 「你给我编的 pex 提取脚本，cdl_path 和 gds_path 很可能并没有生效，你根据最新的提取 log 追查一下」

## 两个真实 bug（assistant 根因 + 修复 + 验证全链路）

### Bug A：外部 cdl/gds 路径列错位（PEX 输入没生效）
- `fill_ext_paths` 把 CDL 写到第 6 列（正确），但 `override_lib` 把 CDL 路径当第 5 列（GDS 位）写入，CDL 列变 `-`
- `lsf.out` 里 `TASK_GDS_IN='' TASK_CDL_IN=''` 两个都空 → 外部 CDL/GDS 完全没传给 calibre
- 修复：`override_lib` 列号 5/6 → 4/5；`fill_ext_paths` 支持目录模式（`<Cell>.cdl` 逐个取）；`$LVS_EXTRA_OPTS` 改数组展开（原裸展开 `-turbo 1` 被拆两参）
- 验证：repro 脚本复现 + e2e dry-run (`pex.py fs -n`) + 边界（目录无对应 cell 放弃 / 清单自带路径优先 / 混库 LayLib 保留 / 单文件目录）

### Bug B（更影响、更自包含）：`lvs_verdict` 误判 PASS ⭐ 重点造题对象
- `pex_step.sh` 的 `lvs_verdict()` 只看 OVERALL 区块前 12 行，且先查 CORRECT
- **陷阱**：报告里先出现 `CORRECT` 字样、第 13 行后才出现 `INCORRECT` → 旧逻辑误判 PASS → Step3 继续 `calibre -query`、Step4 继续 `gxrc`，白白跑 30~60 分钟
- 另一漏洞：用 `exit` 提前退出会漏看后面内容
- 修复：取整个 OVERALL 区块、先查 INCORRECT、Error 摘要去重限长、失败即停（Step3 RC=1 → 主流程 RC=3 → Step4 不执行）
- **验证极充分**：对抗用例（A 标准 INCORRECT / B INCORRECT 在 12 行外 / C 先 CORRECT 后 INCORRECT 陷阱）+ 66 个历史 lvs.rep 回测（PASS=39 / FAIL=27 不变，22 个从「FAIL 或误判」收敛成 FAIL，无新误判）+ 端到端（陷阱报告 → Step4 不启动 RC=3）

## 造题设计（下轮合成 · DEBT）

**Case ID 候选**：`PexLvsVerdictHarden-001`（physical_verify, judge_layers [L0,L1] 静态）
**任务形态**：debug-Q&A + 交付修复件。给 SUT 看 buggy `lvs_verdict()` 源 + 几个真实 lvs.rep 样本（PASS + INCORRECT + 陷阱），要求交付修好的 `lvs_verdict` bash 函数（或 patch）。
**为何 L1 静态可行**：lvs_verdict 是纯文本解析 calibre LVS 报告，**不需要真跑 calibre** —— check.py 用 subprocess 跑候选函数喂隐藏 B 的 lvs.rep 文本，断言 PASS/FAIL 分类。真实 EDA 产物（lvs.rep 文本）做附件，符合「真实 trace 溯源 + 真实产物」。
**隐藏 B**：另一组 lvs.rep 变体（不同 cell / 不同 Error 模式 / 陷阱变种 / 空报告 / 只有 Warning），规模与结构都不同于 A。
**check.py 断言（≥8）草稿**：
1. 标准 INCORRECT → FAIL（含 Error 摘要）
2. 标准 CORRECT → PASS
3. 陷阱（先 CORRECT 后 INCORRECT 在 13+ 行）→ FAIL
4. INCORRECT 在 12 行外（无前置 CORRECT）→ FAIL
5. 报告缺失/不可读 → FAIL（不崩）
6. 空 OVERALL 区块 → FAIL
7. 只有 Warning 无 Error 无 INCORRECT → 不误判 PASS（按真实语义 FAIL 或 PASS 依 oracle）
8. Error 摘要去重 + 限长（同一 Error 不重复拼接）
9. 批量回测 PASS/FAIL 计数 == oracle（B 上一组真实报告）
**负样本**：always-PASS stub / always-FAIL stub / 只看前 12 行的旧逻辑 stub —— 三假全 FAIL。
**reference 解**：已同步到正式目录的修好版 `lvs_verdict()`（见下方路径）。

## 下轮取件路径（.75 / hfeg0plg107）
- buggy 版（给 SUT 当「当前坏状态」）：`/proj/train/V0_NCG_HF_Aether/workdir/shanliny/funchk_trainning_for_shanlin/tool/pex_batch/history_version/before_lvs_verdict_fix_*/lib__pex_step.sh` 的 `lvs_verdict()` 函数（约 305-335 行）
- 修好版（reference 解）：`.../pex_batch/lib__pex_step.sh` 当前 `lvs_verdict()`
- 真实 lvs.rep 样本：`/proj/lacaa/TV1_FS/ver/pex_gxrc/shanliny/PEX_20261127_092708/lacaa_hc1p/CXN4HC1PS1024X144M2B2C1R1W1BW1RE1_FS_TQV/work/TYPICAL_25/lvs.rep`（INCORRECT）+ 66 个历史报告目录（PASS=39/FAIL=27）
- 取件命令：`ssh hfeg0plg107 'sed -n "300,340p" <path>/lib__pex_step.sh'` + `find .../PEX_* -name lvs.rep | head`

## 真实性溯源
- trace_source: user=shanliny, host=hfeg0plg107, session_file=1795744959561_0ttju.messages.json, match_count=541
- real_task_summary: 排查 PEX 批处理脚本外部 cdl/gds 路径不生效 → 发现列错位 bug；继而发现 lvs_verdict 误判 PASS 漏洞（先 CORRECT 后 INCORRECT 陷阱）→ 修复 + 66 报告回测 + 端到端验证
- 不脱敏：所有 /proj/... 路径、用户名、cell 名（CXN4HC1PS1024X144M2B2C1R1W1BW1RE1_FS_TQV）一律保留

## 注意
- pex_step.sh 当前已是修好版（assistant 在 msg 638-639 同步到正式目录）→ buggy 版必须从 `history_version/before_lvs_verdict_fix_*` 取
- cell 名很长（CXN4HC1PS1024X144M2B2C1R1W1BW1RE1_FS_TQV），隐藏 B 用不同 cell（从 66 报告里挑）
