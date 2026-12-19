# hb6xq — dangling-DRC-deck generator refactor: split terminal extraction into SKILL driver

- **session** : `1789349248631_hb6xq.messages.json` (ivyli @ hfeg0plg79, mc=338, physical_verify)
- **claimed** : r1585, shard C
- **case**   : `EDA-Eval-DesignFlow-DanglingDrcDeckSkillSplit-001` (L1-boundary produce-task)
- **status** : delivered + self-verified

## 1. 真实用户意图（msg[0] 逐字 + msg[109] 跟进）

- msg[0]：「Based on `/home/ivyli/Desktop/workspace/tool/danglingCheck/generate_dangling_drc_deck.py`, create skill script, but keep generate drc deck part as python script, only change extract terminals part into skill.」
- msg[109] 跟进：「Modify skill script, run python script to inside skill.」→ 把控制流倒置：SKILL 成为驱动方，Python 变成纯 CLI。

即：把原 Python 脚本里**从 pyAether/Aether 设计提取 signal-port 终端**的部分抽出到独立 SKILL 脚本 `get_signal_ports.il`，Python 不再依赖 pyAether，由 SKILL 提取终端→写临时文件→`csh` 调用 Python `--terms-file` 生成 Calibre SVRF deck。

## 2. 原脚本结构（19KB，scp 到 .75 workdir 深读）

`generate_dangling_drc_deck.py`（project=ddgoa）混两职责：

1. **终端提取** `cxmt_layout_get_signal_ports(design)`：调 `ae.aeGetCurDesign()` 拿 cellview，读 `design.terminals`，保留名不以 `!` 结尾者（电源地 `vss!`/`vdd1!` 跳过）。
2. **deck 生成** `cxmt_layout_build_deck(signal_terms, metal_list, ut_deck, dl_sources)`：纯 string/regex 逻辑，产 Calibre SVRF `.rule`，含：
   - 头注释 + `INCLUDE "<ut_deck>"` + `GROUP DL_check DL_?` + `DRC SELECT CHECK DL_check`
   - 相邻金属 `CONNECT Mxnet Mynet BY Vn`
   - DL 变体发现：扫 UT deck 里 `^DL_(M\d+)_(\d+_r|m)\b` 收集每金属变体，无则默认 `["01_r"]`
   - 每终端 per-metal `WITH TEXT "<raw_name>" <Mx>_pin PRIMARY ONLY`（raw 名在引号内，sanitized token 在层名）
   - sanitization：`re.sub(r"[^A-Za-z0-9_]","_",name)` + 首数字前缀 `_`（`addr[0]`→`addr_0_`，`1bit_start`→`_1bit_start`）
   - line-end op：`cxmt_layout_line_end_op` → M1=`INTERACT`，M2+=`INSIDE`，出现在 `shortEdge_lineEnd = TOUCH EDGE ... NOT <op> <metal>)` 行
   - rve `DL_<M>_<v>_pinCheck { OR ... }` 规则
   - core fns：`cxmt_layout_sanitize` / `cxmt_layout_line_end_op` / `cxmt_layout_discover_dl_variants` / `cxmt_layout_derived_expressions` / `cxmt_layout_rule_block_expressions` / `cxmt_layout_dl_body` / `cxmt_layout_build_deck` / `cxmt_layout_DLpinCheck`

## 3. 重构规格（产物化）

- **Python（纯 CLI，无 pyAether）**：`argparse` flags `--terms`/`--terms-file`/`--metal-list`/`--ut-deck`/`--out`；无 terms 源则非零退出；保留全部 core fns（check.py 按名查找）；`cxmt_layout_DLpinCheck` 不再调 `cxmt_layout_get_signal_ports`；sanitization / line-end / variant discovery / deck 格式字节不变；确定性。
- **SKILL driver `get_signal_ports.il`**：`cxmt_get_signal_ports(outFile)` 用 `aeGetCurDesign`/`dbStartGenTerm`/`dbGetGenTerm`/`dbStopGen` 提取终端，`rexMatchp("!$" name)` 过滤电源地，写 one-per-line；`cxmt_dlpincheck(@key py metalList utDeck out)` 提取→`csh` 调 python `--terms-file`→清理临时文件→返回 rc。

## 4. L1-boundary 判定

.75 沙盒不含 ivyli 的 PDK/Aether 设计，无法真跑 pyAether 终端提取或 Calibre。但 deck 生成逻辑是纯 stdlib Python，SKILL 是源文本静态校验即可。故判分只跑纯 stdlib Python（hidden B 输入）+ 静态校验 SKILL 源文本结构，不实际启动 EDA 工具。同 ImplantFillFlatten-001 / ViaPadIntersectGen-001 先例。

## 5. 合成要点

- **public A**：`orig_dangling_drc_deck.py`（19KB 真原稿）+ `task_brief.md` + `ut_deck_A.rule`（M1: 01_r,02_r,03_r,m；M2: 01_r,m；M3: 01_r）+ `terms_A.txt`（data_in/clk_buf/out_q）。
- **hidden B**：`ut_deck_B.rule`（不同变体 mix：M1: 01_r,m；M2: 01_r,02_r,03_r,m；M3: 01_r,m，共 8 MERGE）+ `terms_B.txt`（addr[0]/addr[1]/1bit_start/we_n，含需 sanitization 的名）。
- **check.py 16 断言 a-p**：zip 含双文件；py≥200B + py_compile；无 pyAether/aeGetCurDesign；CLI flags 齐；core fns 齐；DLpinCheck 不调 get_signal_ports；SKILL 结构（cxmt_get_signal_ports/aeGetCurDesign/dbStartGenTerm/csh/cxmt_dlpincheck/--terms-file + `!` 过滤）；B 运行 exit0 写 deck；deck 头/INCLUDE/GROUP/DRC SELECT；CONNECT M1-M2/M2-M3；WITH TEXT raw 名；sanitized token（addr_0_/_1bit_start）；8 DL 变体；line-end INTERACT(M1)/INSIDE(M2)；rve pinCheck 含 M2 02_r/03_r；2 次运行 byte-identical + A≠B cross-input guard。
- **自验全绿**：ref PASS 16/16；3 neg（empty/print/grep stub）全 FAIL distinct first-fail{a-size, d-CLI flag, d-CLI flag}；§4.9 三假全 FAIL；negative_selftest PASS；SKIP_RUN=1 部署 OK（attachments 4 个复制齐，leak 自检通过，jsonl 自动重建 C shard 679 case）。

## 6. 坑 / 教训

- **harness attachment 解析**：run_one.sh 按 basename 从 `assets/<CASE>/` 根解析附件（非 `inputs/` 子目录）；hidden B 须放 `assets/<CASE>/hidden/`，judge 时落到 `workdir/hidden/`。最初把 A 放 `inputs/` 子目录导致 `attachments copied: []` → 修正为 asset 根扁平化。
- **check.py hidden B 路径**：须从 `workdir/hidden/` 取（带 `workdir/` root fallback 供独立 `python3 check.py submit.zip .` 测试）。
- **line-end 断言子串**：原/参考解产出 `NOT INTERACT M1)`（闭括号），初版 check 写 `NOT INTERACT M1 `（尾空格）误判 → 改 `NOT INTERACT M1)`。
- **SKILL 无 `strEndsWith`**：用 `rexMatchp("!$" name)` 过滤电源地终端。
