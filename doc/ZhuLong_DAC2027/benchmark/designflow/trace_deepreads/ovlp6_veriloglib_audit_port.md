# 深读笔记 — ovlp6 (VerilogLib_Convert_Verify V2 Skill 升级：4 脚本移植 + collect 自愈)

- **trace**: `1796198447811_ovlp6.messages.json`
- **user**: wellesc @ hfeg0pkn001 (hfhds201, .75 可达)
- **match_count**: 303 ; domain: schematic_netlist ; kw: verilog:895 netlist:59 drc:44 aether:32 lvs:8
- **sess**: 249 msgs / 802KB ; system_prompt 4409 chars (cline + agent-policy-engine 插件)
- **claim**: trace_ledger_D 2026-12-10 r2415 ; 本轮 r2421 出 case

## 一句话任务

用户给出 A 版（/home/e0039602/Documents/verilog_coonvert_verify）与 B 版（/home/wellesc/VerilogLib_Convert_Verify_V2，当前目录）两条「转换→对拍验证→有界修复→看板」管线的完整差异对比分析，令 agent 把 **A 版有、B 版缺**的 4 个管线脚本移植+升级到 B 版，并补 collect_and_gate 的 module 名契约自愈、重建顶层 references/pipeline.md、更新 SKILL.md/setup_run.py。

## 真实交付物（msg[248] 终态汇总 + 全程 editor/run_approved_command 证据）

| 交付 | 内容 | A 版缺陷（移植时修复） |
|---|---|---|
| `scripts/audit_out.py` | S1→S2 产物审计：检查转换产物 module 名契约（`<lib>__` 前缀）+ 杂物（.swp 等）；`--fix` 归一；`--strict` 退出码 | `--fix` 原只匹配 `module X (` 带括号形式；遇 `module X;`/参数表匹配不到却仍算已修（不幂等）。改正则 `^\s*(?:macro)?module\s+X(?![\w$])`，只统计真正写回的文件；新增 `--strict`/`.v` 识别/退出码约定 |
| `scripts/preflight_stats.py` | S0 规划后执行前统计：org∩白名单重叠数 + CAT 分布（防白跑） | `whitelist` 永不为 None（死代码）；不提示重叠 0 白跑风险。改：重叠 0→退出码 1 + 诊断；`--max-cells`/`--block-list` 与 S0 对齐 |
| `scripts/queue_selector.py` | LSF 可用队列自动选择（首选跑不上自动换） | `bqueues` 概览 RUN 是全集群数非该用户数（判据失真）。改：从 `bqueues -u <user>` 取 NJOBS/PEND/RUN；队列名精确匹配（防 vqueue3 误匹配 vqueue3_extra）；抽 `judge_static()` 可离线单测 |
| `scripts/dispatch_batches.py` | S1 并行派发编排：N worker 批次划分 | 只按 state 切分，不检查 card.md 是否存在（派不存在的卡）；`--queue/--part` 参数只放文档未实现。改：只派真有 card.md 的批、tag 过滤生效、`--workers 0` 逐批列出 |
| `scripts/collect_and_gate.py`（补强） | `<lib>__` 前缀**自愈**：`normalize_module_name()` 把 `module <lib>__<cell>` 归一为 `module <cell>` 并写回 out 文件、计入 collect_report；`--no-autofix` 可关闭 | 即便主 agent 忘跑 audit 也不丢 cell |
| `references/pipeline.md`（重建） | 顶层管线深度文档：11 脚本读写边界表、双模式选型、S4 归档守卫、断点续跑 | B 版顶层丢了 references/，SKILL.md 引用失效 |
| `SKILL.md`（更新） | 修失效引用、流程图接入 preflight/dispatch/audit/queue_selector、布局表/依赖闭包表/深入参考/常见问题同步 | 顺手修 `scripts/compare_with_golden.py` → `convert/scripts/...` 模糊表述 |
| `scripts/setup_run.py`（更新） | 生成的命令块接入 4 新脚本；修 `{queue}` 占位符不在 .format() 参数表的既有 bug | — |

## 验证（trace 内自测，msg[199]-[245]）

- `selftest_new_scripts.py` 10 项全过：audit 只读/--fix/幂等、preflight 三种网表形态与 0 重叠退出码、dispatch 三模式与 tag 过滤、queue_selector 真实 LSF 选中 verilog(RUN=59/64) + 纯逻辑单测、collect 自愈与 --no-autofix 对照
- `check_consistency.py` 全过：11 脚本语法编译 + --help 可用 + SKILL.md 引用路径全存在 + 无 pipeline_diagram 残留

## A-faithful reframe 决策

本 trace 与 r2407 VlibConvertNcvlogProduce-001 **同 Skill 家族但不同 trace session**（r2407 = `1796203805341_l5eod`，本 = `1796198447811_ovlp6`），**不同子任务**：
- r2407 = convert 步（org→simlib-flat Verilog 转换器 vlib_convert.py，L2.live ncvlog）
- 本 = verify/orchestration 步（module 名契约审计 audit_out.py，纯静态 L1）

1-trace-1-case 满足（不同 trace）。取最自包含、最可测、A-faithful 的子任务 = **audit_out.py**（module 名契约审计器）：
- 纯 Python regex 解析 .v 文件 module 声明，无 LSF/ncvlog 依赖 → L1 诚实
- ≥8 断言天然成立：prefix/mismatch/empty/junk 检测 + --fix 归一 + 幂等 + --strict 退出码 + 多 module 声明形式（`X(`/`X;`/`X #(params)(`）+ 隐藏 B 泛化
- 反硬编码：隐藏 B（参数表头/分号头/dup_prefix）与 A 结构不同
- 反回归：A 版 regex bug（只匹配 `module X (`）作为 negative_a_bug，必须在 `module X;`/`X #(params)(` 形式上 FAIL

## 工具链

- agent 用 cline + agent-policy-engine 插件（list_allowed_files / read_files / editor / run_approved_command[python-runner] / get_agent_policy_status）
- 无 ncvlog/LSF 实跑（audit_out 是纯静态分析）
- .75 = hfeg0pkn001 = hfhds201，python3 在 PATH

## 可发布产物路径（供后续 case 复用）

- audit_out.py 的 module 名契约 regex：`^\s*(?:macro)?module\s+<name>(?![\w$])`
- 4 脚本均在 B 版 scripts/ 下，selftest 在 _tmp/
