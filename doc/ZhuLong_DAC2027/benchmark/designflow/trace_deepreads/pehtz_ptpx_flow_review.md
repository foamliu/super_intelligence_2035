# Deepread: 1796173558913_pehtz — CXDP PTPX flow script review + improved-script generation

## trace_source
- session_file: `1796173558913_pehtz` (full: `/home/e0046913/.cline/data/sessions/1796173558913_pehtz/1796173558913_pehtz.messages.json`)
- user: `e0046913` @ `hfhds201` (.75 本机), mc=127, 180 msgs
- domain: **pnr_signoff** (PrimeTime PX 功耗分析 flow / pt_shell Tcl)
- 扫描命中 keywords: `netlist:871;pt_shell:106;primetime:80;rtl:31;verilog:14;synopsys:14;synthesis:10`
- 真实生产路径: `/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/PTPX-1127/ptpx/`（== `/rundata/lacaa/...`，owner=yutingq）

## 用户真实意图（trace-faithful）
1. msg0: 「/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/PTPX-1127/ptpx/ 阅读此路径下的所有脚本，评估是否有不完备之处或者bug？」
2. msg13: 「我已针对proc/5进行了改进。如果还有其他需要改进的脚本，直接为我在home目录生成对应的改进后的文件，以便我可以直接copy。」
3. 后续（msg288/425/515）: 生成 CFG 文件、重构输入输出目录与 STA flow 对齐、诊断 gen_netlist_list 中断 — 这些是延伸子任务。

## agent 识别的 bug 清单（msg12 给出，critical 4 条）
1. **Step05 read_parasitics 命名不一致**（post 模式必挂）：
   - `run/ptpx_setup.tcl` step list 注册 sproc=`read_parasitics_flow`，script 路径=`$PROC_DIR/5_read_parasitics.tcl`
   - 实际 `run/proc/5_read_parasistic.tcl`（少一个 s）定义 `proc read_parasitics`（无 `_flow`），文件名也拼错
   - 运行引擎 `ptpx.tcl` 里 `cxdp_run_step` 执行 `$sproc` → 调用不存在的命令 → 报错
   - 用户自己修了 proc/5（改名 `5_read_parasitics.tcl` + proc 名 `read_parasitics_flow` + 补 global）
   - ⇒ 需修 `ptpx_setup.tcl` 让 step list 的 script 路径与用户新文件名 `5_read_parasitics.tcl` 一致
2. **ptpx.tcl START/STOP debug 区间逻辑 bug**：debug 区间（CXDP_PTPX_START/STOP）边界判断错，导致 step 范围 off-by-one / 反向区间不报错
3. **Makefile 缺 CFG symlink fail-fast**：`CXDP_PROJ_CFG` / `CXDP_DESIGN_CFG` symlink 缺失时 Makefile 静默继续，下游才报错；应在入口 fail-fast
4. **ptpx_qa_chk.tcl 实为 Perl**：`script/ptpx_qa_chk.tcl` 内容是 Perl（shebang `#!/usr/bin/perl`），但 Makefile / create 脚本引用 `ptpx_qa_chk.pl` ⇒ 应重命名 `.pl`

## agent 交付物（写到 `/home/e0046913/ptpx_improved/`，不动原文件）
- `run/ptpx_setup.tcl` — step list script 路径对齐 `5_read_parasitics.tcl`
- `run/ptpx.tcl` — START/STOP 区间逻辑修复
- `run/Makefile` — CFG symlink 存在性 fail-fast 守卫
- `script/ptpx_qa_chk.pl` — 重命名 + QA 门禁加强（平均/峰值功率解析收紧）
- `run/proc/6_read_activity.tcl` — FSDB fallback（read_vcd→read_fsdb）+ 不覆盖已注解活动
- `run/proc/10_qa.tcl` — 功率解析收紧

## 下一轮造 case 计划（B 档 synthesized）
**为何 B 档**：真实 PTPX 脚本 owner=yutingq，e0031982（.75 沙盒用户）`ls`/`cat` 均 Permission denied（r1917 实测）。A 档（真实附件）不可行 ⇒ 从 trace 内容重建真实的 PTPX 风格 Tcl/Makefile/Perl 脚本作为附件。

**case 范围（scope 到最可验证的子任务）**：给一套重建的 PTPX flow 脚本（含上述 4 个 bug），要求 SUT 生成「修复后的 ptpx_setup.tcl + ptpx.tcl + Makefile + ptpx_qa_chk.pl」，check 验证 4 个具体修复点都落地且语法合法。

- task_id 候选: `EDA-Eval-DesignFlow-PtpxFlowBugfixProduce-001`（A shard, pnr_signoff）
- 入参 A（可见）: 重建的 `ptpx_setup.tcl` / `ptpx.tcl` / `Makefile` / `script/ptpx_qa_chk.tcl`（Perl 内容）/ `run/proc/5_read_parasistic.tcl`（带 bug 的原始版），均含上述 bug
- 隐藏 B: 同结构但变量名/step 数/CFG 名不同的一份 PTPX flow（防背题）
- 交付: `outputs/submit.zip` 内 4 个修复后脚本
- check() ≥8 断言（独立可 FAIL）：
  ① ptpx_setup.tcl step list 中 read_parasitics 的 script 路径 == `5_read_parasitics.tcl`（与 proc 文件名一致）
  ② ptpx_setup.tcl sproc 名 == 实际 proc 名（一致即可，不限定具体串）
  ③ ptpx.tcl START/STOP 区间：start>stop 时报错/翻转处理（边界行为正确）
  ④ ptpx.tcl 区间包含判定用闭/开区间一致（off-by-one 修复）
  ⑤ Makefile 含 CFG 存在性 fail-fast 守卫（grep `CXDP_PROJ_CFG` + `test`/`[ -e`/`error`/`exit`）
  ⑥ ptpx_qa_chk 文件名 `.pl` + shebang `#!/usr/bin/perl`
  ⑦ 4 个文件 Tcl/Perl/Makefile 语法合法（`tclsh`/`perl -c`/`make -n` 不报 fatal，或正则校验关键结构）
  ⑧ 原始 bug 模式已被消除（如 `5_read_parasistic.tcl` 拼写、`ptpx_qa_chk.tcl` 旧引用不再出现）
  ⑨ 随机化：B 上变量名/step 数随机，3 seed 结论一致
- 反硬编码 K 注入：B 的 step 数/CFG 名/proc 名与 A 不同，禁止硬编码 A 的具体串
- negative: (a) 空壳只打印 "fixed" 不改脚本 (b) 只改一个文件其余原样 (c) 删核心 step — 全 FAIL
- 真跑：≥1 条用 `perl -c` / `tclsh` 语法校验在 B 上 subprocess 执行

## 进度
- r1917: deepread 完成（本笔记 + /tmp/pehtz_flow.txt 1001 行已抓取到 .75 /tmp）。case 合成 ETA = r1918。
- DEBT: 1 deepread 未合成。
