# trace_deepread: 1789892576813_fksfh (wellesc @ hfeg0pkn004, waveform)

- session: `1789892576813_fksfh.messages.json`, 170 msgs (94 user / 76 assistant), 1.44MB, agent=lead
- match_count: 181 (kw density: waveview:786;netlist:121;synopsys:67;analog:46;hspice:12;pyaether:5;virtuoso:2;spectre:1)
- D-pure: netlist+waveview+analog dominant，drc/verilog/rtl/lvs/pex ≈ 0；scan summary_20261130_041358，mc100-232 段 FRESH（不在任一 shard ledger）

## 用户意图（原话）
- U#0 (act mode): 「WaveView 用户指南中有一个完整的 'Comparing and Checking Waveforms' 章节（第 98-123 页），包含一个内置的 Waveform Compare Utility，其参数（v_abstol、v_reltol、i_abstol、i_reltol、t_tol、a2d_threshold、show_diff、match_type、pattern_check、envelope/bounds/monotonicity checks）与 V3 手写的 waveform_comparator.py 直接对应。此外 ACE 参考文档中还有 sx_gmeas_diff 和 sx_gmeas_ydiff。我来阅读这些章节的正文以确认语法。」
- U#18 (act mode): 「V4 项目目录应该都只依赖于本项目目录，需要的文件和仿真目录都 copy 过来」
- U#19 (act mode): 提供 WaveView 官方文档目录 `/home/junxu/Agents/custom_design_skill/skills/wv-cli/references/waveview_doc`

主线：把 AutoDebug V3 手写波形比较器（`existing_code/waveform_comparator.py` / `src/divergence/`）替换为 WaveView 内置 Compare Utility，构建 V4。

## agent 工具链
1. `list_allowed_files` 探 V3/V4 目录树 → V3 有 src/tools/existing_code/config/simdata(符号链接→V1)。
2. `read_files` 读 V3 `existing_code/waveform_comparator.py`、`config/auto_debug_config.yaml`、`src/divergence/__init__.py`/`schema.py` → 摸清手写比较器参数（t_persist/t_edge/v_abstol/v_reltol/vol_sim/voh_sim/step）。
3. `RAG_MCP_Server__search_apis` 搜 `sx_gmeas_diff` → RAG 无结果。
4. `skills` 调 `waveview-fsdb-reader` skill 问 Compare Utility 语法。
5. `read_files` 读 `wv_ug.md` 目录→多点插值定位页码（UG L2413≈p.72, L5418≈p.162 → ~33 行/页）→ 读 p.98-123「Comparing and Checking Waveforms」正文 + `wv_ace.md` p.116/p.149。
6. `run_approved_command`(profile=run_python/run_shell/hello_world) 测试动态执行 → 全部执行锁定的冒烟脚本，filePath 被忽略 → 改用 editor 直接写代码。
7. `editor` 写 `src/wvcompare.py`（WvCompareEngine：控制文件生成/bsub 执行/报告解析/四分类）+ `migrate_v3_to_v4.py`（幂等迁移：复制代码+simdata、对驱动 S3/S4 整段替换）+ `README_V4.md`。
8. 冒烟脚本意外跑通真实 `wv -compare`（`test_wv_compare/`，两种信号名格式 EXIT=0）→ `read_files` 读真实报告 `rep_v.txt`/`rep_plain.txt` 据此重写解析器。

## 关键发现（WaveView 官方文档 + 实测确认）

### 批量比较命令
- `wv -compare rule_file [output_file] [-x session_file]`（批量，适合自动化）。
- `sx_gmeas_diff` / `sx_gmeas_ydiff` 是 GUI 图形测量命令（需 line_obj，返回 None），**不适合**批量流程。

### 控制文件（rule/check 两段式）参数映射
| V3 手写比较器 | WaveView Compare Utility |
|---|---|
| `t_persist=50p`（违例持续门限） | `t_tol 50p`（毛刺过滤） |
| `t_edge=1000p`（边沿时移容差） | `x_absmgn 1000p`（x 轴容差裕量） |
| `v_abstol=50m`/`v_reltol=0.05` | `v_abstol 50m`/`v_reltol 0.05`（公式 `MAX(ABS(abstol), reltol*ABS(master_v))` 一致） |
| vol_sim/voh_sim 迟滞逻辑化 | `a2d_threshold lo hi`（可选 `use_a2d_always`） |
| fscript `step 10p` 提取 | `step 10p` + `time_range` |
| — | `batchsize 1`（FSDB 必须）、`show_diff`/`show_maxmin`/`match_type`/`report_type`/`xval_precision` |

### 实测报告格式（Custom WaveView ADV T-2022.06-SP1，rep_v.txt 真实 B0 案例双 corner FSDB）
```
; # Custom WaveView ADV Waveform Compare T-2022.06-SP1 build Aug 20,  RHEL64 v5.7
; # Date: 16:55:46 on Sun Sep 20 2026
[COMPARE] ======== waveform compare check ========
[COMPARE] rule name 'v_check'
[COMPARE] master file '<FF corner fsdb>'
[COMPARE] check range [8.3e-07 8.4e-07] step = 1e-11
[COMPARE] display difference in percentage
[COMPARE] display maximum and minimum differences in percentage
[COMPARE] batchsize = 1
[COMPARE] tolerance V[abs:0.05 rel:0.05] I[abs:1e-09 rel:0.01]
[COMPARE] time tolerance = 5e-11
[COMPARE] target file  0 : '<SS corner fsdb>'

  # comparing signal 'v(xi_channel.xi_chansc0.xi_dqsc0.dqrdl<0>)'

  x-axis      master          0|v(...)  diff
  8.3462E-07   80.58159m        2.43095m  -96.98%
  ...（仅列违例点）
  # Total violation number: 270
  # Max difference:3351.93%, Min: 29.12%, Mean:679.15%

  # comparing signal '...'          → # no difference found (通过)
  # comparing signal '...'          → # cannot find signal '...' in master/target file (缺失)

[COMPARE] ========= waveform compare check done =========
# Total checked node number: 1
# Total violation node number: 1
# Not match node number: 0
# Elapsed Time: 0:0:16 (h:m:s)
```

### 判决规则（关键）
- **退出码恒为 0**，pass/fail 必须从报告正文解析。
- `# Total violation number: N`（N≥1）+ 违例行 → `DIFFERENT`（首违例点 x = t_div）。
- `# no difference found` → `EQUIVALENT`。
- `# cannot find signal '...' in master/target file` + `<report>.mismatch` → `NO_DATA`。
- 全局 `# Total checked node number` / `# Total violation node number` / `# Not match node number` / `# Elapsed Time`。
- `v(hierarchy.net)` 信号格式直接可用（EXIT=0）。

## agent 结论（A 集忠实值）
- V4 主引擎 `src/wv_compare.py`（驱动 import）二值判决；备选 `src/wvcompare.py`（strict/loose 双规则 → GRAY 灰区）+ 冒烟 CLI。
- 迁移脚本 `migrate_v3_to_v4.py` 加固：simdata 符号链接→真实拷贝（防穿透写回 V1）、代码复制只补缺失（防覆盖并行会话改的 config）、patch 存在即跳过（防覆盖已建好的 v4_debug_b0.py）。
- 剩余一步：simdata 真实拷贝需手动跑（run_python 配置锁定，无法执行任意命令）。

## 合成（reframe 为 L1-offline 纯 stdlib）
- 任务：写 `wv_compare_parse.py`，命令行接收 `.rep` 报告路径，按 schema 输出 JSON。
- reframe 点：把「报告正文 → 结构化判决」抽离成纯文本解析，不依赖 WaveView/FSDB/bsub。
- A（可见）：`report_A.rep`（5 信号：2 DIFFERENT / 2 EQUIVALENT / 1 NO_DATA）+ `task_brief.md`（报告文法 + JSON schema + 工程后缀解码 + 判决规则）。
- B（hidden）：B_primary（4 信号，名/数/容差/check_range 全不同）/ B_edge（单违例 + 全通过）/ B_empty（0 信号但 header/footer 全）/ B_anti（3 全 DIFFERENT，名与 A 不相交）。
- 防硬编码：B 信号名/路径/数值与 A 结构不相交；A_NEEDLES 含 5 个 A 信号名 + PerBnk 路径。
- 参考解 `wv_compare_parse_gold.py`：正则锚点解析 [COMPARE] 头/信号块/违例行/汇总 + 工程后缀解码（f/p/n/u/m/k/K/M/G）。
