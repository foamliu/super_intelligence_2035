# Deepread: vuktf — VCS run_tb_vcs2.py RTL bundle consume fix

**Session**: 1795682156032_vuktf · **User**: e0048255 (wenjun) · **Host**: hfeg0plg75
**mc**: 31 · **keywords**: rtl:336;verilog:23;synopsys:11;synthesis:6 · **dig=365/tot=376=97%** · **cd_score=0** (clean A-domain verification)
**Trace**: 194KB / 44 msgs · model deepseek-v4-flash · cwd /ai_sandbox/lacaa/V0/agentdir/e0048255

## 用户意图（两个子任务）

**U1 (msg0)**: 「run_tb_vcs2.py 这个执行会遇到以下的错误 我的RTL path是
/proj/lacaa/V0/workdir/wenjun/SOC_MPW/IP_Dev/io_top_par_wrap/src_rtl/io_top_par_wrap.all.v
帮我修改这个脚本吃不到RTL 的问题 其他不要修改」

**U2 (msg39)**: 「WARNING: FSDB PLI tab not found under NOVAS_HOME/VERDI_HOME;
if VCS doesn't auto-load it, $fsdbDumpvars will no-op. 出现这个log 会影响fsdb生成吗
并帮我修复」

## U1 根因（agent msg21 诊断）

`run_tb_vcs2.py` 的 `build_all()` 本想用 `io_top_par_wrap.f` **重建**
`io_top_par_wrap.all.v`，把 `.f` 每一行当文件名 `open()`。但：

- RTL 是单文件打包形式，`src_rtl/io_top_par_wrap.all.v` 已存在；
- `src_rtl/io_top_par_wrap.f` **不是纯文件列表**，混着：
  - 编译选项 `+define+VERILOG` / `+libext+.v` / `-y <库目录>`
  - 绝对路径技术库 `.v`（`/proj/lacaa/TV1_digital/...`）
  - 自引用 `./io_top_par_wrap.all.v`
- 旧代码把这些 `os.path.join` 到 `src_rtl/` 下当文件打开 → `FileNotFoundError`，
  且覆盖重写编译用的 bundle → RTL 永远送不进 VCS。
- v1 `run_tb_vcs.py` docstring 已述此 bug，v2 又把它带回来。

## U1 修复（agent msg21→msg28，msg37 验证）

`build_all()` 改为**直接使用已存在的预编译 bundle**：
- `candidates = [src_rtl/<ALL_NAME>, rtl/<ALL_NAME>]`，`os.path.isfile` 判存在即返回；
- 找不到抛 `SystemExit`；
- 不再解析 `.f`、不再 `open()` 重建。
- 其它逻辑（which/fsdb_pli_flag/run_one/print_summary/main/常量）一字不动（"其他不要修改"）。

agent 因 policy writableRoots 限制无法直接写 /proj，把修复落到
`/home/e0048255/run_tb_vcs2.py`。msg37 verify_fix2.py 验证：
`py_compile OK` + `build_all() returned: .../src_rtl/io_top_par_wrap.all.v`。

**抓到真实参考脚本**：`/home/e0048255/run_tb_vcs2.py` (9573B / 241 行，scp OK)。
/proj 原 broken 脚本与 .f 因 scp permission denied 不可读（agent 经 read_files 工具读，
非 scp），但 broken `build_all` 从 msg21 editor old_text + 修复 docstring 反推可还原。

## U2 FSDB PLI（probe 完成，修复未在 trace 内完成）

v2 `fsdb_pli_flag()` 只探测旧名 `fsdb_vcs.tab` + `novas_pli_boot`。
msg43 probe 发现 R-2020.12 Verdi 实际用 `verdi.tab`/`novas.tab` + `pli.a` @
`/apps/synopsys/SRB/verdi/R-2020.12/share/PLI/VCS/LINUX64/`。
agent 计划改 fsdb_pli_flag 多候选 + 补 LD_LIBRARY_PATH，但 trace 在 msg43 后截止
（session idle，无最终修复）。**本 case 只取 U1 build_all 修复**（U2 未完成，不造题）。

注：trace 的 fsdb_pli_flag 有 latent None-home bug（home=None 时 os.path.join 崩），
但属"其他不要修改"范围，case check 用 fake NOVAS_HOME 避开。

## 判分「牙」锚点

- mock「硬编码 A 绝对路径 / 硬编码 io_top_par_wrap.all.v 名」→ 在隐藏 B(chip2_top) 上
  build_all 返回错路径 → FAIL；
- mock「保留 .f 重建路径」→ B 的 .f 含 +define+ 行 → FileNotFoundError → FAIL；
- mock「不抛 SystemExit / 不打印 Using RTL bundle」→ FAIL；
- 正解须用 ALL_NAME 通用查 src_rtl 优先 rtl 兜底，其它函数/常量/签名不动。

## 造题结论

case = **EDA-Eval-DesignFlow-VcsRtlBundleConsume-001**（verification L1,
judge_layers=[L0,L1]）。附件 A = broken run_tb_vcs2.py + io_top_par_wrap.all.v +
io_top_par_wrap.f + task.md；隐藏 B = chip2_top.all.v + chip2_top.f（不同
module/位宽/filelist）。reference = trace 真实修复脚本。check.py 12 条独立断言
（import 候选模块覆写 globals 指向 B，subprocess-free 行为断言 + 源码结构断言 +
其它函数/常量/签名不变 + 确定性）。3 negative（stub/hardcode/rebuild）全 FAIL。
