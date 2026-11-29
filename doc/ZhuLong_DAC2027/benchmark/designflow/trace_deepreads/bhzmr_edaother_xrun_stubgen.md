# deepread — bhzmr (wellesc @ hfeg0pkn004, mc385, eda_other)

session: `/home/wellesc/.cline/data/sessions/1792650210446_bhzmr/1792650210446_bhzmr.messages.json`
trace: 1.27MB / 306 msgs (163 user / 143 assistant) + 957KB archive (289 msgs)
date: 2026-10-22 ~ 2026-10-25 (msgs mtime Nov 25 13:28)
project: `/home/wellesc/verilog_lib_trans_v1/converter/` — netlist→Verilog converter 重构

## 用户意图（trace-faithful）

用户 wellesc 按高优先级重构计划（P0 安全 → P1 速度/成功率 → P2 打磨）落地 `converter/` 批量重构。
U0 = 延续笔记（Context summary）描述已完成模块 + 当前紧急问题（token 占位符 401 bug）。
真实工作弧（本 session）：
- **E3 token 占位符修复**（idx 2 editor）：config.yaml 里 `${CONV_AGENT_TOKEN}` 字面量被当真 token 发送 → 401。修为 config < env 优先级 + `${...}` 一律不当真 token + 空则 exit(1) 提示。
- **xrun_check.py 新建**（idx 44 editor, 7816 chars）：L1 语法(-compile) + L2 链接(-elaborate) 三级检查 + 依赖闭包 stub 生成 + 错误解析 + 修复 prompt。这是本 session 主交付。
- **parallel_worker.py / run.py / config.yaml**：批量并行 + checkpoint/resume + 优雅退出 + xrun 接线到修复回路。
- **断点续跑**（U304/305 "我现在要断点继续跑"）：--resume 只跳 ok/ok-mechanical。

工具：editor×86 / run_approved_command×39 / read_files×17。重度文件编辑 + 真命令（bsub/xrun 探测）。

## xrun_check.py 核心（本 case 抽取对象，完整源码在 trace idx 44）

三级检查回路：
```
LLM 输出 (完整 module)
  → L0 output_validator（配平/围栏/JSON 残留, <1ms）
  → L1 xrun -compile（xmvlog 阶段, 抓语法错）
  → L2 xrun -elaborate -top <module>（抓未解析引用/端口不匹配）
  → [XRUN-OK] / [REPAIRED r=N] / [XRUN-FAIL]
```

**`build_stubs(converted_text, simlib_path, scratch, ...)`** — 依赖闭包 stub 生成器：
- 解析 converted module 的实例化（`netlist_parser.extract_instances` → [{cell, ports:{...}}]）
- `known = simlib_lookup.known_modules(simlib_path) | extra_known`
- `missing = sorted({cell for inst if cell not in known and cell not in _SKIP_KEYWORDS})`
- 对每个 missing cell，收集所有例化点的端口并集 → 生成 inout stub（`celldefine`/`module cell(ports); inout ports; endmodule`/`endcelldefine`）
- 端口全部声明 inout 以避免方向检查误报
- 理由（docstring）：不要把 golden 库整文件加进编译依赖（会与 simlib_base 同名 module 重复定义），只用 simlib_base + 自动 stub

**`_SKIP_KEYWORDS`** = {module, endmodule, primitive, endprimitive, function, endfunction, task, endtask, wire, reg, trireg, tri, wand, wor, input, output, inout, parameter, specify, endspecify, supply0, supply1}

**`_parse_errors(log_text, max_errors=50)`** — xrun 日志 *E 错误提取：
- `_ERR_SPLIT = re.compile(r'^\s*(?P<loc>\S+:\d+[:,]\s*)?(?P<err>\*[E]*,.*)$')`
- 兜底：`'*E,' in s and '*E,' in s.split('):')[-1]`
- dedup exact-string + cap max_errors

**`build_repair_prompt(converted_text, errors, module_name, max_errors=8)`**：
```
你之前输出的转换 module `<module_name>` 未通过 xrun 编译检查。以下是编译器报错（前 8 条）：
  <err1>
  ...
请只修复上述错误，其余内容保持不变，重新输出【完整的转换后 module】。
不要解释，正文直接输出修正后的 module 文本。
```

## case 合成决策

抽 **xrun pre-flight stub 生成 + 错误解析** 这一最自洽、可自包含子任务。
- task_id = EDA-Eval-DesignFlow-XrunStubGen-001
- domain = eda_other, level = L1（.75 无 xrun，静态解析 converted Verilog + simlib known list + xrun log，非难度降级是工具约束，同 r1727/r1728/r1729）
- 交付 `xrun_preflight.py`（CLI: `<converted.sv> <simlib_known.txt> <xrun.log> <module_name>` → stdout JSON）
- A（可见）= A_converted.sv（aoi22_d1_conv, 实例化 simlib_base + missing trimnand2_d1[2 例化点 union {A,B,Y,ZN}] + missing inv_d2）+ A_simlib_known.txt + A_xrun.log
- B（隐藏）= B_converted.sv（mux2_d1_conv, 实例化 simlib_base + simlib_inv[known 防假阳] + missing nor2_d2 + missing buf_d3[2 例化点 union {A,Y,Z}]）+ B_simlib_known.txt + B_xrun.log（10 unique *E 错误, cap 8, mix loc-prefix/no-loc/dedup/noise）
- reference = trace build_stubs + _parse_errors(简化: substring *E,) + build_repair_prompt 逻辑
- 14 条独立断言（subprocess 真跑候选 on B, check 独立重 parse B 重算全部期望字段）
