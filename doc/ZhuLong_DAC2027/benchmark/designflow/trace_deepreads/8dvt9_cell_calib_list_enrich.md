# Deepread: 8dvt9 — cell calibration list enrichment (port descriptions + cell functions)

- session: 1793499972483_8dvt9.messages.json
- user: wellesc @ hfeg0pkn004 (shared NFS home, accessible via .75 /home/wellesc/.cline_cli/data/sessions/<sid>/ subdir)
- mc=37, domain=schematic_netlist (netlist:55; lvs:235; drc:6; cmos:6; transistor:2; synopsys:1)
- trace: 587KB / 88 msgs (active .messages.json; no archive)
- tools: 55 netlist tool calls (read_files/run_approved_command/editor/list_allowed_files)
- ledger: claimed r1704 (D shard, schematic_netlist)

## Real task (用户真实意图)

用户有一个 stdcell 自动测试平台项目 `StdCellAutoTB_V3/TB_Tmp/`，其中 `需校准cell清单.md`
只包含 32 族的**汇总表**（族名/kind/数量/已跑/PASS/FAIL/需校准原因），缺少每族的端口
说明和 cell 功能细节。

**U1（核心交付请求）**：「需校准 cell 清单 补充详细的端口说明和cell功能」
→ 在 `需校准cell清单.md` 中补充每族的端口表和功能描述。

**U2（约束）**：「需校准 cell 清单 你只需要改这个文件」
→ 只修改 `需校准cell清单.md` 一个文件，不碰其它文件。

## Agent 的解决路径

1. 探索 `formal_test/` 和 `StdCellAutoTB_V3/TB_Tmp/` 目录结构
2. 发现 `tb_family/tb_<fam>.sv` 头部注释（由 `_portdoc.py` 生成）含结构化端口表
3. 编写 `build_calib2.py`：从 32 个 `tb_<fam>.sv` 头部注释解析：
   - **cell 功能**（族级 RefModel 行为模型，如 `Q <= D @ posedge Ck; RN=0 时 Q=0`）
   - **RefModel 行为式**（复位/置位极性、优先级、时钟采样）
   - **时序/复位说明**
   - **端口数量统计**（输入/输出/双向数据/电源阱偏置/合计）
   - **端口表**（端口名、方向、位宽、功能）
4. 生成 `需校准cell清单_new.md`（原汇总表 + 新增「## 各族详细端口与功能」）
5. `apply_calib.py` 覆盖到目标文件

## 32 族清单

dlyg2 / buf / passgt / ffrq / mx2 / rsnand23 / latrq / ffsq / mxi2 / latq / latsq /
rsnor23 / dlybias / dlyrc / dlybiasn / dlynrc / inven / rsnand22 / invhiz / rsnor22 /
ffrsq / latrsq / mxi3 / mxi4 / mx4 / ffq / mx3 / ffr / ffsrq / rsnand33 / rsnor33 / xnord2

## Deliverable 结构

`需校准cell清单.md` 最终内容：
1. **原汇总表**（保留不动）：32 行，列 = 族/kind/数量/已跑/PASS/FAIL/需校准原因
2. **## 各族详细端口与功能**（新增）：每族一个小节，含：
   - cell 功能描述
   - RefModel 行为式
   - 时序/复位说明
   - 端口数量统计（input/output/bidir/power-bias/total）
   - 端口表（port/direction/width/function）

## Reframe 方案（r1705 合成计划）

**spec-JSON 驱动纯 Python cell_calib_enrich.py(spec.json→enriched.md+report.json)**

LIVE-NA judge [L0,L1]，剥离 testbench/xrun/formality 层，纯结构化文本提取判分。

**spec.json 结构**：
- `summary_table`: 原始汇总表文本（32 族，markdown 表格）
- `families`: {族名: {tb_header: testbench 头部注释文本}} 32 个族的 header
- `output_filename`: 输出文件名

**solve.py 核心**：
- R1 解析 tb_header 提取 port_table（正则匹配 `| port | dir | width | func |` 表格行）
- R2 提取 RefModel 行为式（`// RefModel:` 或 `// Function:` 注释行）
- R3 提取时序/复位说明（`// Timing:` 或 `// Reset:` 注释行）
- R4 端口计数（按 direction 分类：input/output/inout/bias）
- R5 保留原汇总表一字不改
- R6 新增「## 各族详细端口与功能」小节，32 族全覆盖
- R7 report.json {valid/families_covered/port_tables_extracted/refmodel_extracted/counts/checksum}

**15 conds a-o**（独立 gold 正则+dict 累积，不同参考 split+lambda）

**A visible spec_A**：8 族子集（dlyg2/buf/ffrq/mx2/inven/rsnor22/ffq/xnord2）
**hidden-B spec_B**：8 族 token-不相交（passgt/latrq/ffsq/mxi2/latsq/dlybias/invhiz/mxi3）
**5 neg**（empty→无 report / print_only→markdown 无端口表 / core_deleted→只保留汇总表 /
 wrong_parse→端口方向全 input / hardcode_a→B 产 A 族名）全 FAIL 5-distinct

**test_rationale**：15 条断言：① 原汇总表保留 ② 32/8 族全覆盖 ③ 每族端口表行数≥2 ④ 端口方向
匹配 header ⑤ RefModel 提取 ⑥ 时序说明提取 ⑦ 端口计数一致 ⑧ report.json 结构 ⑨ …

## .75 可达性
- eda_flow MCP open/run 秒级 REACH_OK
- wellesc session 文件通过 `/home/wellesc/.cline_cli/data/sessions/<sid>/<sid>.messages.json`
  子目录路径可读（.cline/data 是 symlink → .cline_cli/data，sessions 下每个 session 是子目录）
- **重要发现**：trace 文件访问须用 `.cline_cli/data/sessions/<sid>/` 子目录路径，
  非 `.cline/data/sessions/<sid>.messages.json` 平铺路径（symlink+子目录结构导致旧路径 stat ENOENT）
