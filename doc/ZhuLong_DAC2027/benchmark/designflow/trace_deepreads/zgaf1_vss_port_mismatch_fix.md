# Deepread: zgaf1 — Error-120510 Port-mismatch netlist patcher

- session: 1795609627788_zgaf1 (jason17w @ hfeg0pbn16, mc=166, schematic_netlist)
- trace: 669KB / 198 msgs (105 user), agent=cline, drvqa DDR5 verilog sim env
- FRESH-ALL (not in any shard ledger), claimed D r1706

## 用户真实意图 (msg0 原文)
在 `uvs_cmp.log` 中遇到 `Error-120510: Port does not exist` 报错，用户给出**逐字处理算法**：
1. 从报错提取 netfile + netline（如 `../../netlist/.../netlist, 270305`）
2. 提取 missing port + module（如 `vss` / `invIOLVx12_pc60`）
3. 提取 libfile + libline（如 `../../libs.uvs/simlib_stdcells_ac.sv, 10359`）
4. 去 libfile 的 libline 行，从 `.<port>z(<port>)` 模式（如 `.vssz(vss)`）提取真实端口名 `<port>z`
5. 去 netfile 的 netline 行，把 `.<port>(<sig>)` 替换为 `` .`ifdef ZKX_MODIFY  <port>z `else <port> `endif(<sig>) ``
6. 对 log 中所有 Error-120510 块重复

## agent 交付 (fix_120510.py)
- parse_log: 正则解析 Error-120510 块 → (netfile, netline, port, module, libfile, libline)
- 跳过 instance 在 libs.* 文件里的 error（netfile 含 libs.）→ "skipped"
- 对 netlist error: 读 libfile libline 行找 `.<port>z(<port>)` → real_port=port+"z"；读 netfile netline 行找 `.<port>(<sig>)` → 替换为 conditional ifdef
- dry-run (-n): 报告但不写文件
- 实测: 91 blocks → 77 netlist patches + 14 libs.* skips；line count preserved (720200)
- 自带 test_fix_120510.py 自验（dry-run + real-run + line-count + connection-count）

## case 合成 (task_id=VssPortMismatchFixProduce-001, LIVE-NA judge[L0,L1])
**reframe**: spec-JSON 驱动纯 Python `fix_port_mismatch.py(spec) -> patched netlist files + report.json`。剥离 vsim/irun/LSF 文件系统层，纯文本结构判分（log 解析 + lib 端口提取 + netlist ifdef 条件改写）。

**spec schema**: `{log_text, files:{relpath:content}, macro, output_dir}`
- log_text: 原始 Error-120510 块文本（路径为 files 的 key）
- files: 自包含文件内容字典
- macro: 条件宏名（A=ZKX_MODIFY, B=SIM_FIX）
- output_dir: 输出目录

**A (visible) spec_A.json**: 3 errors (2 netlist patch + 1 libs.* skip), ports vss→vssz, macro ZKX_MODIFY, files netlist/topA.v + libs/libA.sv
**B (hidden) spec_B.json**: 4 errors (3 netlist patch + 1 libs.* skip), ports vdd→vddz + gnd→gndz, macro SIM_FIX, files netlist/decB.v + libs/cellB.sv。token-structurally 不相交。

**check.py 15 conds a-o**: a zip 含 fix_port_mismatch.py / b py_compile / c A run exit0+valid / d B run exit0+valid / e errors_parsed==gold / f patches_applied==gold / g patches_skipped==gold / h patched netlist 文件产 / i 行数保留 / j ifdef MACRO 数==patches / k 含 real_port(B) / l 含 else port 分支 / m anti-hardcode B 端口名非 A / n dry-run 不改文件 / o 3-run md5 一致

**5 neg**: empty→a / print_only→m / core_deleted→h / hardcode_a→m / wrong_skip→g。§4.9 trio {a,m,h} 3-distinct。
