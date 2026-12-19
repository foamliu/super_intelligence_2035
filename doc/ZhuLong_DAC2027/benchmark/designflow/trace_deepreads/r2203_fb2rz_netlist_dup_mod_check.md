# Deepread: 1796364926087_fb2rz — DC综合 block 网表重复模块内容检查

**Trace**: lorikx @ hfeg0plg52, session 1796364926087_fb2rz, mc=336, 678 msgs / 2.2MB
**Domain**: digital (DC synthesis / RTL→netlist alignment)
**Date**: 2026-12-11

## 用户真实意图

用户在做 TV1 Test Chip (CXTV1_FS001A) 的 DC 综合流程，要把 6 个 block (SramPwrTcqGrp0/Grp1/Grp2/Grp3/EfuseGrp/AMSGrp) 综合后的 mapped.v 网表合并进 TOP 一起综合。

发现不同 block 的 mapped.v 里有**同名的子模块**（如 Grp0∩Grp1=13 个：`vmux144to16_6`/`Decode4to16_0` 等）。这些是各 block 内联出来的公共单元（common/mux→vmux、common/decode→Decode）。

关键判断：同名子模块在不同 block 里**内容是否完全相同**——若同→叠加进 TOP 无害；若不同→DC 会用后读定义覆盖前者，网表连错，必须先做子模块名唯一化或扁平化。

## agent 的解决方案

agent 写了 `chk_dup_content.py` 脚本：
1. 解析每份 Verilog 网表，提取 module 定义（regex `^\s*module\s+(\w+)...endmodule`）
2. 两两对比文件，找出共享的 module 名
3. 对每个共享 module，归一化 body（去 `$xxx` UID、数字、空白）后比较
4. 输出 same/diff 分类

结果：所有同名模块内容**全部不同**（Grp0∩Grp1: 13个→相同0/不同13）→ 需唯一化。

## 造题 reframe

**deliver-script reframe**：SUT 写 `netlist_dup_check.py <out.json> <file1.v> <file2.v> ...`
- 输入：多份 Verilog 网表
- 输出：结构化 JSON 报告（files_analyzed / per_file_module_count / total_unique_modules / all_module_names / pairs[shared/identical/different]）
- 隐藏 B：4 份合成网表（block_B1..B4），用与 A 完全不同的模块名（mux4x/dff_sync/latch_env/counter8/ram_wrap vs vmux/Decode/adder/inv_chain），且刻意设计 same+diff 混合（B1∩B2: mux4x同/dff_sync不同；B2∩B3: counter8不同；B3∩B4: ram_wrap同），反 A-memorizer（A 全 diff）。

## Case 交付

- **case_id**: EDA-Eval-DesignFlow-NetlistDupModCheckProduce-001
- **domain**: digital, **level**: L1, **judge_layers**: [L1]
- **k_check**: 14 (a-n), **k_rationale**: 14
- **断言**: ①zip含.py ②py_compile ③B exit0+JSON ④4顶层键 ⑤per_file计数 ⑥unique=9 ⑦5共享名 ⑧4 top名 ⑨pair=6 ⑩B1∩B2 mux同/dff不同 ⑪B2∩B3 counter8不同 ⑫B3∩B4 ram_wrap同 ⑬反硬编码4≠3 ⑭3次md5一致
- **验证**: REF 14/14 PASS + 4neg(empty/hardcode_a/core_deleted/print_only)全 FAIL + fixture_norm_gate PASS
- **test_sha8**: afa53045
