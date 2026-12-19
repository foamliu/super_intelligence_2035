# nknc2 — Aether 网表抽取流程审计 · trace 深读

- **session**: `1796020974364_nknc2.messages.json` (sijialv@hfeg0pkn004, drvqa 组)
- **size**: 541KB, 47 msgs (27 user / 20 assist), post-scan fresh (Dec 1, 不在 11/30 summary.tsv)
- **mc**: ~5364 (A-domain 关键词广义计数; trace 真实命中级高)
- **域**: eda_other（网表抽取工具流程审计；shard A digital/verification/eda_other）

## 用户意图（trace-faithful）

U#0 原话：
> /rundata/drvqa/V0/simdir/verilog/lhtian/verilog.ddr5.drvqa.netlist在这个目录下
> 我通过bsub -I -q cvps    ./bin/vsim_aether -m -n --sdf --merge &这个指令来抽取
> 网表，帮我分析抽取网表的这个过程，包括调用的文件链条，相关的配置，使用的工具，
> 整体的流程等

即：**分析 vsim_aether 网表抽取流程**（文件链 / 配置 / 工具 / 整体流程）。

## agent 工具链与结论

agent(deepseek-v4) `list_allowed_files` + `read_files` + `search_codebase` + `skills(aether-tool-qa)` 读：
- `bin/vsim_aether`（1906 行 Perl 驱动，Aether 网表抽取 + Xcelium 仿真一体化）
- `config/`：`verilog.rc` / `verilog.rc_merge` / `form.rc` / `emy.env` / `emy_sdf.env` / `lib.defs`
- `netlist/V0_WOWTOP_1C2A_2026Oct30.171858/`（verilog.rc + emy.env + emy.log + pt_dir）
- `sdf/` / `libs/` / `libsdb_gsa/`

关键结论：
1. `vsim_aether` 自己不导出网表，只做编排（取模板→建 run 目录→拼配置→调外部工具→轮询→后处理）。
2. **真正导出器 = `emy2netlist`**（华大九天 Aether 命令行 Verilog 网表导出器，等价 GUI `File->Export->Netlist`，`-libdef lib.defs -t verilog -o -top -rc`）。
3. `-m/--merge` → `if($musr){ cp config/verilog.rc_merge verilog.rc; simrc_modification(...) }`，否则用默认 `verilog.rc`。两 config 唯一实质差异 = `emp-short-cell-list` 取值；`simrc_modification` 向其注入 `TECHLIB/switch_NORMAL`（或 `switch_TSV`，由 `--merge_normal/--merge_tsv` 决定）。
4. `-n/--netlist` → `if($nusr){}` 触发网表抽取逻辑（399~770 行）。
5. `--sdf` → `if($sdfusr){ fork; ncsdfc; pt_shell }` 并行抽 SDF。
6. `lib.defs`：`DEFINE drvqa_top /proj/drvqa/V0/libs/drvqa_top`（OA/Aether 库定义文件，逻辑名→物理路径）。

U#24 问 "merge 在干啥"；U#28 问 "逐段解读 vsim_aether"；U#30 问 "最终调用啥工具"；U#41 问 "lib.defs 目录怎么配"。

## 为何 B 档 synthesized

真实 `/rundata/drvqa/...`、`/proj/drvqa/...` 在评测沙箱不可达；`bin/vsim_aether` 1906 行 Perl 无法逐字复现（含内部包依赖 / OA 库 / CustomSim 二进制）。故按真实 bundle 层级与配置语义合成 faithful 精简复刻。

## case 化

- **task_id**: `EDA-Eval-DesignFlow-NetlistExtractFlowAuditProduce-001`
- **意图**: 对一个 vsim_aether 式网表抽取 bundle 做结构化流程审计 → CLI `netlist_extract_flow_audit.py <bundle_root>` 输出 19 键 JSON。
- **A 集**（SUT 可见 `netlist_bundle/`）：WOWTOP_1C2A + `--merge_normal`/`switch_NORMAL` + `drvqa_top` → `/proj/drvqa/V0/libs/drvqa_top`，运行目录 `V0_WOWTOP_1C2A_2026Oct30.171858`。
- **B 集**（隐藏，永不进 SUT）：DDR5_DRVCORE_2C4A + `--merge_tsv`/`switch_TSV` + `drvqa_core` → `/proj/drvqa/V0/libs/drvqa_core`，运行目录 `V0_DDR5_DRVCORE_2C4A_2026Nov28.093012`，驱动多 2 行注释（行数不同）。
- **check.py**：数据驱动（独立解析隐藏 B 计算期望）+ 反硬编码随机化闸门（注入 K=3..7 条额外 `DEFINE` + K 个额外 config 文件，必须 `lib_defs_mappings`/`config_files` 条目数==基线+K 且内容正确 + `top_cell`/`simrc_injection` 不漂移）。19 断言。4 negative（empty/noop_print/hardcode_a/delete_core）全 FAIL。
- **去重核对**: 与 EmyNetlistPostproc-001（emy2verilog 输出后处理排版对齐）意图不同（本 case 是流程审计，非输出后处理）；与 SimBundleComplexityAuditProduce-001（vsim 仿真 bundle 复杂度审计）域/焦点不同（本 case 是网表抽取 bundle + emy2netlist + lib.defs + merge/sdf 语义）。

## 自验

- `negative_selftest.py`: reference PASS · 4 negative 全 FAIL · ALL GOOD: True。
- §4.9 三假提交: empty/noop_print/delete_core 全 FAIL ✓；hardcode_a FAIL（top_cell/switch/lib_defs 与 B 不符 + 反硬编码闸门）✓。
- SKIP_RUN=1 eval: 框架部署 OK（attachments copied: netlist_bundle/task_brief.md，hidden 未部署到 SUT，workdir 无 check.py/reference/hidden 泄漏），verdict=FAIL（cline 未跑，预期）。
