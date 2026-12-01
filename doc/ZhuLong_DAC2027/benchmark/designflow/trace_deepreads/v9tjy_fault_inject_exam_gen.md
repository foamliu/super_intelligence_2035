# trace deepread — v9tjy (FaultInjectExamProduce-001)

**session**: `1796015649283_v9tjy.messages.json`  
**user/host**: chentong @ hfeg0pkn003  
**mc**: 187 (verilog:155 / rtl:27 / netlist:4) · agent: lead · 201 msgs / 104 user msgs · 730KB  
**domain**: eda_other (考卷工厂脚本改造, verilog 故障注入)  
**sibling**: 8zbfs(Dbc2FsAnchorPort-001, 窄 family_base 锚点) / tofo3(ZaocuoWin2LinuxPortProduce-001, Win→Linux 移植)

## 用户意图链（原话）

1. U#0「读取/home/chentong 中的 fault_inject 这个是在 win 中用的 将它改成能在 linux 中使用的」
2. U#38「读取 .../v_zaocuo/FSP51H204L6W35T6_BASE_SVT 看看里面这种形式的 verilog 文件是否适配这个脚本 如果不适配那就调整 然后就在那个路径中生成 1 分考卷（已经造错位置说明），随机 10 个错误」
3. U#86「我给你的例子中的这种 verilog（主要是 module 位置加了 endif 等等）当前的脚本是否适配这种类型的 verilog」
4. U#98「调整脚本：1.将输出结果放在一个文件夹中 2.当前是否有 ui 界面」
5. U#118「将上次生成的文件删了 重新输出一份考卷 20 个错误」
6. U#156/157「手册文件是否可以描述详细一点 每个错误之间空一行 手册需要说人话 不要用专业术语」

## 原版 fault_inject（fault_inject~，500 行，已 scp 到 .75 workdir）

- `family_base(name)`: `name.find("DBC")` 锚点 —— DBC 前有数字去数字补 x / DBC 前无数字截到 DBC 前 / 无 DBC 返回原名
- `locate_modules(text)`: `re.finditer(r'\bmodule\s+(\w+)\b')` + 找 endmodule —— **naive, 不去重**（FSP 的 `ifdef/`else 形式下同 module 出现两次 → 双计）
- `build_paper(text, do_types, cells_filter, rng)`: `for t in do_types: try_assign(t, ...)` —— **每种错误类型只注入一处 → 上限 10**
- `write_manifest(path, src, out_v, manifest)`: 用 `①②③④` / `>>>` / `环节` / `ERROR` 术语，`# 序 | 类型 | 环节 | cell | 行号 | 期望日志` 表格，无空行
- GUI: tkinter App, 输出文件名 `考卷_XX.v` / `考卷_XX.txt`（中文）, 单份模式 `*_FAULTY.v` 直接放源文件旁（无文件夹）

10 个注入器: end_kw / fam_conflict / port_kw_typo / port_nodir / size_zero / undef_sig / sim_fail_fatal / gate_flip / out_const / cell_missing

## agent 流水线（关键 tool_use）

- MSG#4 read_files `/home/chentong/fault_inject` + `fault_inject~`
- MSG#14 editor 改 shebang `#!/apps/local/python/python-3.7.1/.../python3.7` + lib 路径 Win→Linux
- MSG#45 read FSP verilog 头 60 行 → MSG#51 `_diag_dup.py` 分析「为何 module 出现两次」(ifdef/else)
- MSG#57 editor `family_base` DBC→FSP 锚点
- MSG#61 `_gen_fsp_paper.py` import fault_inject 跑 build_paper 生成 10 错考卷 → MSG#67 `_verify_injections.py` 验证 10 处注入痕迹
- MSG#101/103 editor 加 `import time` + 改输出进 `fault_inject_out_<ts>/` 文件夹
- MSG#109/141 `_gen20.py` 生成 20 错（改 build_paper 支持任意 N）
- MSG#160 editor `write_manifest` 改说人话版（去术语 + 条间空行）
- MSG#178/192 删旧产物重跑 + 清理

## FSP verilog 形态（真实 5069 行, 权限 denied 无法 scp, 用头 60 行 + trace MSG#31 用户拆解 `AN2D4FSP51H204L6W35T6SVT | OR2D8FSP51H204L6W35T6SVT` 推断）

module 名形: `<TYPE>D<drive>FSP<geom>SVT`, 每个 cell 被 `ifdef CXMT_PGPIN_O / else` 包 → 同名两次。

## produce-task 化（与 sibling 区别）

- **Dbc2FsAnchorPort-001(8zbfs)**: 窄 —— 只判 family_base DBC→FS 锚点行为（FSBUF4→空串 + 禁 idx==0 guard）
- **ZaocuoWin2LinuxPortProduce-001(tofo3)**: Win→Linux 移植
- **本 case**: 聚焦 **考卷生成(N 处错误, >原版上限 10) + 手册说人话(无术语/条间空行) + 文件夹输出 + 无中文文件名**，**不判 family_base 锚点行为**（那是 sibling 的题）

## 判分巧思

trace 用户三连要求（20 错 > 上限 10 / 说人话不要术语 / 输出进文件夹无中文文件名）做成硬断言：
- cap10 负样本（仍上限 10）→ ⑦ FAIL（15≠10）
- jargon_manifest 负样本（术语手册）→ ⑨ FAIL（含 ①②③④/>>>/环节/ERROR）
- noop_orig 负样本（原版中文文件名 + 无文件夹）→ ③/⑪ FAIL

## 资产

- A: `fault_inject.py`（原版忠实副本, 500 行）+ `sample_lib.v`（合成 FSP 样例, 12 cell, ifdef/else 双声明）
- B(hidden): `lib_b.v`（合成, 不同几何 FSP64H220L7W30T5/FSP80H260L9W45T8, 16 cell 不同组合）
- ref: `gen_exam.py`（FSP 锚点 + ifdef 去重 + 任意 N + 说人话手册 + 文件夹 + 无中文文件名）
- check.py 13 断言, 6 负样本（noop_orig/cap10/jargon_manifest/degraded_empty/print/returnonly）

## 自验

- negative_selftest.py: REF PASS · 6 negatives 全 FAIL
- SKIP_RUN=1 eval/run_one.sh: 框架部署 OK（attachments copied: fault_inject.py/sample_lib.v/task_brief.md/prompt.txt, workdir 无 check.py/reference/hidden 泄漏, leak 自检通过）, verdict=FAIL（no submit.zip, cline 未跑, 预期）
