# 深读笔记 · ihwon (1792746286581_ihwon)

## trace 元数据
- session: `1792746286581_ihwon` (29 msgs, 393KB)
- user: wellesc @ hfeg0plg17
- mc: 60 (schematic_netlist; keywords: netlist/verilog/lvs/schematic/cmos/analog)
- 台账状态: claimed (2026-12-02), 本轮深读未合成 → DEBT: 1

## 用户意图（trace-faithful）
- 原话: 「请帮我写一份，这个项目verilog lib的周报，更新了哪些」+「完成了吗」
- 真实意图: 为 `verilog_lib_trans_v1` 项目写一份本周更新周报（该项目把 schematic 网表里 simlib 不存在的 cell 自动转换成 `simlib_base.sv` 物理单元，调 LLM glm-5.0 一次性整段转换）。
- 助手流程: 项目不是 git 仓库 → 用 `find -printf` 按文件修改时间推断本周更新 → 读新增核心模块(logic_check/output_validator/xrun_check 等) → 产出 markdown 周报（新增校验模块 + 用途 + 关键函数 + 管线改进主题）。
- domain: schematic_netlist（verilog lib 转换 = 网表操作）。合法真实意图（doc/report 类，§任务初衷第1条）。

## 项目文件实况（2026-12-06 fetch 自 hfeg0plg17:/home/wellesc/verilog_lib_trans_v1）
项目跨多周有文件更新 → 天然支持「同项目不同周」hidden B 设计（结构不同，非换文件名）。

### Week A 候选（2026-10-22 ~ 2026-10-23）— 可见输入
| mtime_epoch | mtime_iso | path | size | docstring/首行 |
|---|---|---|---|---|
| 1792670321 | 2026-10-22 19:58 | converter/config.yaml | - | `# Netlist cell-converter agent configuration` |
| 1792722700 | 2026-10-23 10:31 | converter/tests/test_xrun_check.py | 7343 | `xrun 编译检查（L1/L2 + 修复回路）单测...` |
| 1792745358 | 2026-10-23 16:49 | converter/tests/test_output_validator.py | 6233 | `output_validator 网声明去重 + 重复声明检查 单测...` |
| 1792747071 | 2026-10-23 17:17 | converter/src/netlist_parser.py | 7412 | `netlist 解析：提取每个被例化的 cell 实例（起始行号/cell名/实例名/端口连接/多行原文）...` |
| 1792747725 | 2026-10-23 17:28 | converter/outputs/result_map_20261023_172746_27dd.txt | 9308 | `# Netlist cell conversion report (按 module 组织...)` |

### Week B 候选（2026-10-27 ~ 2026-10-29）— hidden B（结构不同：不同文件、不同主题=formality/timingarc/subset）
| mtime_epoch | mtime_iso | path | size | docstring/首行 |
|---|---|---|---|---|
| 1793065298 | 2026-10-27 09:41 | _report_stats.py | 2276 | `临时统计脚本：为项目分析报告提取关键数据（只读，不修改任何文件）。` |
| 1793100765 | 2026-10-27 19:32 | converter/src/formality_check.py | 27725 | `Formality LEC（逻辑等价性检查）：原始网表(golden) vs 重写后网表...` |
| 1793173753 | 2026-10-28 15:49 | update_timingarc.py | 13155 | `# File Name: update_timingarc.py` (timing arc 更新脚本) |
| 1793252407 | 2026-10-29 13:40 | converter/split_sv.py | 2329 | `Split simlib_drcoa_digital.sv into chunks of at most 6330 lines.` |
| 1793252507 | 2026-10-29 13:41 | converter/list_cells.py | 1089 | `Extract all cell (module) names from simlib_drcoa_digital.sv and save to file.` |
| 1793252992 | 2026-10-29 13:49 | converter/_extract_subset.py | 7209 | `Extract minimal stdcell subset by functional category.` |

### 重新 fetch 命令（下轮直接跑，~5s）
```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 hfeg0plg17 </dev/null "cd /home/wellesc/verilog_lib_trans_v1 && tar czf /tmp/ihwon_files.tgz converter/src/netlist_parser.py converter/tests/test_output_validator.py converter/tests/test_xrun_check.py converter/config.yaml converter/outputs/result_map_20261023_172746_27dd.txt converter/src/formality_check.py update_timingarc.py _report_stats.py converter/list_cells.py converter/split_sv.py converter/_extract_subset.py"
```

## case 设计（ready-to-execute，下轮 ~15min 交付）

**task_id**: `EDA-Eval-DesignFlow-VlogLibWeeklyReportProduce-001`
**domain**: schematic_netlist  **难度层**: L1（离线 Python，无真实 EDA 二进制；trace 本身未跑 EDA 工具，只读项目文件）
**trace**: ihwon (wellesc@hfeg0plg17, mc60)

### reframe（忠实保留意图 + 可判分化）
用户要"本周更新周报"。reframe: 写脚本 `weekly_report.py <project_dir> <week_start> <week_end> <out.json>`，扫描 project_dir（解包后的真实项目子树，mtimes 保留），按 mtime 过滤本周文件，读 .py 模块 docstring + 按路径分类(module/test/config/report/script)，输出结构化 JSON 周报。候选必须真走 os.walk+stat+解析（不是硬编码），hidden B=不同周的不同文件集 → 击败 A 硬编码。

### deliverable JSON 字段
```
{
  "week_start": "...", "week_end": "...",
  "updated_files": [{"path","category","size","purpose"(docstring/首行注释)}],
  "category_counts": {"module":N,"test":N,"config":N,"report":N,"script":N},
  "total_updated": N,
  "theme_summary": "<按 category_counts 主导类生成的主题句>"
}
```

### assets/hidden 设计（结构不同）
- **A** (assets/<id>/project_A.tar.gz): week 2026-10-22~10-23 的 5 文件（mtimes 保留），prompt 里告知附件是项目快照
- **B** (hidden/project_B.tar.gz): week 2026-10-27~10-29 的 6 文件（formality/timingarc/split/list/extract_subset/_report_stats）—— 不同文件、不同主题、不同计数 → 击败 A 硬编码
- B 与 A 文件集完全不相交（A=test+netlist_parser+config+result_map；B=formality+timingarc+split+list+extract+stats）

### check.py 断言（k≥10，每条独立可 FAIL）
1. py_compile 通过
2. anti-hardcode: 候选脚本含 A 独有路径/token（netlist_parser/test_output_validator/config.yaml/result_map_27dd）→ FAIL
3. B 解包 + 候选跑 B exit0 + 产出 out.json
4. JSON 合法 + 6 顶层键齐全(week_start/week_end/updated_files/category_counts/total_updated/theme_summary)
5. total_updated == 6（B 的 6 文件）
6. updated_files 路径集 == B 的 6 真实路径（无多余无遗漏，击败幻觉/死记 A）
7. category_counts: module=2(formality_check/_extract_subset... 注: _extract_subset 在 converter/ 下按路径判 script 或 module；gold 须明确定义分类规则) / test=0 / config=0 / report=0 / script=4（_report_stats/update_timingarc/split_sv/list_cells）—— 下轮定稿时按 gold 分类规则精确算
8. 每条 updated_files 的 purpose 非空且 == B 对应文件 docstring/首行注释（击败空 purpose）
9. theme_summary 含主导 category 关键词（script/formality/timing）
10. 跨输入 A 守卫: 候选跑 A exit0 + total_updated==5 + A 路径集正确（击败 B-only 硬编码）
11. 退化提交全 FAIL（negative_selftest: print_only/empty_shell/core_deleted/hardcode_a）

### 分类规则（gold 须明确，避免歧义）
- `converter/src/*.py` → module
- `converter/tests/*.py` → test
- `converter/config.yaml` → config
- `converter/outputs/*.txt` → report
- 顶层 `*.py`（_report_stats.py/update_timingarc.py）→ script
- `converter/*.py`（list_cells/split_sv/_extract_subset）→ script
（下轮定稿时按此规则重算 B 的 category_counts 精确值）

### negatives
- `print_only.py`: 直接 print 期望 JSON 串（B 的 ground truth）→ 断言 2/6/10 FAIL
- `empty_shell.py`: 只写 out.json={} → 断言 4/5/6 FAIL
- `hardcode_a.py`: 硬编码 A 的 5 文件输出 → 断言 5/6 FAIL（B 是 6 文件不同路径）
- `core_deleted.py`: walk 但不读 docstring/不分类，purpose 全空 → 断言 8 FAIL

### 自验
- gold 跑 A → 5 文件 / 跑 B → 6 文件，purpose 正确
- negative_selftest: gold PASS + 4 neg 全 FAIL
- SKIP_RUN=1 run_one.sh: workdir 无泄漏，attachments 部署 project_A.tar.gz

## 为何本轮未合成
- 本轮预算 ~40min；ihwon 深读 + fetch + 设计完成后余 ~11min，不足以干净完成 gold+check+negatives+自验+JSON+commit。
- 选择写完整深读笔记（含 fetch 命令 + 文件元数据 + case 设计 + 断言清单）→ 下轮 ~15min 即可交付。
- DEBT: 1（ihwon deepread 未合成）。台账保持 claimed，下轮直接合成。

## 下轮 ETA
下轮 r2270: 按 case 设计执行 → 交付 VlogLibWeeklyReportProduce-001（~15min），DEBT 1→0。
