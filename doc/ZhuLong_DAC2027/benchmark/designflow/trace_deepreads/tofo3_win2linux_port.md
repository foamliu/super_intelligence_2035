# trace_deepread · tofo3 (1795671353419_tofo3) — Windows→Linux 脚本移植

- **session**: 1795671353419_tofo3.messages.json (219 msgs, 636KB)
- **trace_source**: user=chentong, host=hfeg0pkn003, match_count=113
- **domain**: eda_other (脚本工具移植; 上下文 TV1_DBC_Virtuoso 布局工程)
- **关键词**: verilog:244; virtuoso:148; .def:31; rtl:17; netlist:12; pyaether:1
- **档位**: A 档 trace-faithful（用户原话作任务说明）
- **状态**: DEBT — 本轮(r1855)深读完成，case 合成留下一轮（trace 219 msgs 偏大 + 参考解 ~520 行需仔细写）

## 用户真实意图（原话）

> 读取/proj/lacaa/TV1_DBC_Virtuoso/workdir/chentong里面的zaocuojiaoben 这个是在windows中运行的 你将他改成在linux当前环境中可以运行的

用户随后补充：「为何不在原位置」「我将zaocuojiaoben放在了home中 你直接在这里调整」。

## 目标脚本 zaocuojiaoben（原始 Windows 版，500 行 / 23KB）

**取回方法（下一轮直接用）**：trace MSG 20 的 read_files tool_result，内容在 `message.content[i].content[j]['result']` 字段（cline 行号前缀格式 `  N | <内容>`，strip 正则 `^\s*\d+\s\|\s` 即得干净 500 行）。已在 .75 session workdir 落 `zaocuojiaoben_clean`（r1855 临时会话，会随 close 清除），下一轮需重新从 trace 提取或重建。

一个 **Python Tkinter GUI 故障注入工具**（考卷工厂 · fault_inject）：对 Verilog 库 .v 做 10 类故障注入，生成「考卷」（污染库）+ 清单。

**核心逻辑（自包含，从 fault_inject.py 移植，纯 stdlib）**：
- `family_base(name)`：DBC 库名 → 家族名（数字段替换为 x）
- `locate_modules(text)`：re 找 `module X ... endmodule` → [(fullname, family, start, end)]
- `INJECTORS`：10 类故障，每类 `(环节号, injfun)`：
  - `end_kw`(① 删 endmodule) / `fam_conflict`(③ 家族冲突) / `port_kw_typo`(② input→intut 等) / `port_nodir`(③ 删 input) / `size_zero`(③ 4'b→0'b) / `undef_sig`(③ 追加未声明信号 assign) / `sim_fail_fatal`(③ 追加 $fatal) / `gate_flip`(④ and→or) / `out_const`(④ buf(out,1'b0)) / `cell_missing`(④ 整块删)
- `build_paper(text, do_types, cells_filter, rng)`：对一份考卷执行注入，返回 (new_text, manifest)；manifest = [(t, stage, full, fam, line, desc)]
- `write_manifest(path, src, out_v, manifest)`：写 _FAULT_MANIFEST.txt
- 两种模式：多考卷(papers≥1 → 考卷_XX.v + _总览.txt) / 单份(留空 → src_FAULTY.v + _FAULT_MANIFEST.txt)

**Windows 专属问题（需移植到 Linux）**：
1. 硬编码 `C:/Users/E0039465/Desktop/改动.v`（Windows 桌面路径）
2. `default_outdir()` → `~/Desktop/考卷库`（Linux 服务器无 Desktop）
3. 字体 `Microsoft YaHei UI`（Linux 无此字体，且服务器无 CJK 字体）
4. 无 shebang、无可执行权限
5. 必须 tkinter + DISPLAY（Linux 服务器无 DISPLAY）
6. 无 CLI 模式（只能 GUI 点击）

## agent 的移植方案（trace MSG 23-214，~30 次 editor + 多次 run_approved_command 验证）

1. **shebang + 权限**：首行 `#!/usr/bin/env python3`，`chmod 0o755`
2. **HAS_TK 守卫**：`try: import tkinter as tk ... except: HAS_TK=False`，GUI 类在 `if HAS_TK:` 下定义，CLI 不依赖 tkinter（系统 python3 可能无 tkinter）
3. **argparse CLI 模式**：`--cli`(强制 CLI) / `--src`(默认自动探测) / `--papers` / `--seed` / `--outdir`；有 DISPLAY→GUI，无 DISPLAY 或 --cli→CLI（GUI→CLI 自动回退）
4. **build_cjk_font(root)**：探测 `tkfont.families()`，命中候选中文字体则用，否则回退 `TkDefaultFont`（返回家族名字符串）
5. **DEFAULT_SRC 自动探测**：`_default_src()` 在脚本同目录 `Verilog/` 下找 `DBCP51H180L6W25T5_BASE_{LVT,SVT,ULVT}_tt_typical_v0p75_85c.v`，找不到回退 `Verilog/改动.v`（不再硬编码 Windows 路径）
6. **DEFAULT_WORKDIR = `/proj/lacaa/TV1_DBC_Virtuoso/workdir/chentong`**；`default_outdir()` → `DEFAULT_WORKDIR/考卷库`（makedirs exist_ok）
7. **filedialog initialdir=DEFAULT_WORKDIR**
8. **缩进修复**：`family_base` 原被误嵌套进类内 → dedent 到模块级
9. **验证**：py_compile 语法 / import smoke（INJECTORS keys, DEFAULT_SRC）/ CLI 跑出 `_FAULTY.v`+manifest / shebang 直接执行 / 系统 python3(无 tkinter) CLI 跑通 / GUI 构造测试 / 多 seed 随机分布诊断

## case 设计（下一轮直接合成）

**task_id**: `ZaocuoWin2LinuxPortProduce-001`
**任务说明**（A 档原话 + 附件指引）：原话「读取…zaocuojiaoben 这个是在 windows 中运行的 你将他改成在 linux 当前环境中可以运行的」+ 告知附件 `zaocuojiaoben`（原始 Windows 版）+ `lib_A.v`（样本 Verilog 库）。要求交付 `outputs/submit.zip` 内含移植后的 `zaocuojiaoben`，须能在无 DISPLAY/tkinter 的 Linux 上 CLI 运行。

**attachments (A, 进 SUT 沙箱)**:
- `assets/.../zaocuojiaoben`（原始 Windows 脚本，已存 tofo3_orig_zaocuojiaoben）
- `assets/.../lib_A.v`（小 Verilog 库，含多个 DBCP51H... module，覆盖 logical/非 logical/family-multi，使 10 类注入都可命中）

**hidden (B, 不进 SUT)**:
- `hidden/lib_B.v`：不同 module 名/家族/数量（A≠B 全维度），check 只跑 B

**check() ≥12 断言**（独立临时目录解 zip；B 上 subprocess 跑候选脚本）：
1. zip 内含 `zaocuojiaoben`
2. shebang `#!/usr/bin/env python3` 存在
3. py_compile 通过（语法）
4. tkinter import 有 HAS_TK 守卫（try/except，不裸 import）—— grep `HAS_TK` 或 try 包裹
5. argparse CLI 存在（`--cli`/`--src`/`--papers`/`--seed`/`--outdir`）
6. **无硬编码 Windows 路径** `C:/Users/` 或 `C:\Users\`（回归断言，原版有）
7. `build_cjk_font` 存在（字体回退，不裸用 `Microsoft YaHei`）
8. B 上 `--cli --src <lib_B.v> --papers 1 --seed 42 --outdir <tmp>` → exit 0
9. 产出 `考卷_01.v`（或 _FAULTY.v）存在 + 非空
10. 产出 manifest（_FAULT_MANIFEST.txt 或 考卷_01.txt）存在 + 非空 + 含注入条目（≥1 行注入记录）
11. **故障确已注入**：产出 .v ≠ 源 B（去空白后 diff 非空；且 module 数与源一致或 manifest 记 cell_missing）
12. **确定性**：同 seed 42 跑两次 → 产出 .v 字节相同（hash 一致）
13. **交叉 A 守卫**：另跑 `--src <lib_A.v> --seed 42` → A 的 manifest 内容 ≠ B 的 manifest（防 hardcode B）

**reference 解**：自己写一份正确移植版（~520 行），基于原始脚本 + 上述 9 项移植改动。关键：CLI 入口复用 `build_paper`/`write_manifest` 核心逻辑（原样保留），只改入口/路径/字体/守卫。

**negatives**（reference/negative/，全 FAIL）：
- `stub_empty.py`：空文件（py_compile FAIL → 断言 3）
- `stub_print_expected.py`：只 print "考卷_01.v" 不产出文件（断言 9 FAIL）
- `stub_delete_core.py`：保留 shebang/HAS_TK/argparse 外壳但 `build_paper` 返回原 text 不注入（断言 11 FAIL：产出==源）

## 复用资产
- `tofo3_orig_zaocuojiaoben`（同目录，下一轮从 trace MSG 20 提取后落地）：原始 Windows 脚本，可直接 cp 为 attachment A
- 上述 check 断言清单已固定 k=13（≥8 闸门）

## 备注
- .75 经 eda_flow 可达（open_session 秒级）；但 chentong 的 `/proj/lacaa/...` 与 `/home/chentong/` 经 e0031982 ssh 不可读（权限），原始脚本只能从 trace JSON 的 read_files tool_result['result'] 提取（已做）。
- 本轮还 park 了 x9mbc（doc/report 任务，verilog_lib_trans 分析报告，同 t1l4w/tgnrl 类）与 qko7b（doc/analysis 任务，verilog 仿真分析，同 verilog_lib_trans 项目）。
