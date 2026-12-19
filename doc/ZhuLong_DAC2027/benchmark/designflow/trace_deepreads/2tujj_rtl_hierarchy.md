# trace_deepread — 2tujj (e0024597 / hfeg0plg54, mc21)

**session**: 1795599025548_2tujj.messages.json  (cline v3, agent=lead, 10 msgs)
**user**: e0024597 @ hfeg0plg54
**scan**: ssh_eda_search_20261130_041358, keywords `rtl:65;netlist:2;verilog:1;.spi:1`
**domain**: digital
**fetched via**: eda_flow run_commands `ssh hfeg0plg54 cat .../1795599025548_2tujj/1795599025548_2tujj.messages.json` (76KB, RC0). cline v3 session stored as directory (not bare .messages.json).

## 1. 用户意图（原话）

> /home/qingxinw/AIagent/cksys/cksys_top/ 下面的代码 gf_clkmux 和 gf_clkmux_cdc/gf_clkmux_branch 的关系是什么？mon_ckdiv、cxmt_hc_model.v 又是什么？

用户想理清一个时钟系统（CKSYS）RTL 目录里模块间的层次/例化关系，以及几个具体模块（mon_ckdiv、cxmt_hc_model）的用途。

## 2. agent 工具链

1. `list_allowed_files` /home/qingxinw/AIagent/cksys/cksys_top/ (depth 3) → 发现 src_rtl/ 下 9 个 .v 文件
2. `read_files` gf_clkmux.v / gf_clkmux_cdc.v / gf_clkmux_branch.v / mon_ckdiv.v / cxmt_hc_model.v
3. `read_files` cksys_top.v
4. `read_files` ckgen.v / ck_mon.v / ck_sel.v
5. 综合回答（中文）：解释 gf_clkmux ↔ branch ↔ cdc 三层关系、mon_ckdiv 是可编程分频器、cxmt_hc_model 是 hard-macro 行为模型

## 3. 关键产物 / RTL 结构（9 文件 / 15 模块）

```
cksys_top.v        : cksys_top              (顶层)
ckgen.v            : ckgen                  (例化 gf_clkmux ×5)
gf_clkmux.v        : gf_clkmux              (例化 gf_clkmux_branch + gf_clkmux_ack_sync, generate-for)
gf_clkmux_branch.v : gf_clkmux_branch       (例化 gf_clkmux_rst_sync + gf_clkmux_sync ×3)
gf_clkmux_cdc.v    : gf_clkmux_sync / gf_clkmux_rst_sync / gf_clkmux_ack_sync  (3 模块, leaf)
ck_mon.v           : ck_mon                 (例化 mon_ckdiv ×4)
mon_ckdiv.v        : mon_ckdiv              (例化 dtc_buf)
ck_sel.v           : ck_sel / ckmux_tree    (2 模块; ckmux_tree 递归例化自身 + dtc_ckmux)
cxmt_hc_model.v    : dtc_ckmux/dtc_ckbuf/dtc_buf/dtc_ckcg  (4 leaf hard-macro 模型)
```

**未定义 black-box**（被例化但 A 文件未定义）: cksys_reg, freqmeter, ckdiv, ckdiv_d8, ckdiv_d16, ckdiv_d32

**特点**:
- 多模块文件: gf_clkmux_cdc.v(3), ck_sel.v(2), cxmt_hc_model.v(4)
- 递归例化: ckmux_tree (自身 ×2)
- generate-for 例化: gf_clkmux 里 branch/ack_sync 在 generate 块中（语法上各出现 1 次）

## 4. 合成决策

真实任务是"理清模块层次关系"——本质是一个**结构化模块层次分析**任务。合成一个 B 档 case：让 agent 写 Python 脚本解析 Verilog 目录、产出模块层次 JSON 报告。

**A（可见）**: 9 个 cksys .v 文件（从 trace tool_result 提取，去行号前缀）。
**B（隐藏）**: 5 个 reset-controller .v 文件，结构异于 A：
  - rst_top.v(rst_top), rst_sync.v(rst_sync_bank+rst_sync_chain), rst_detector.v(rst_glitch_det+rst_timeout_det), rst_mux.v(rst_mux_tree 递归), hc_model.v(rstd_mux+rstd_buf+rstd_and)
  - 9 模块 / 5 文件 / 2 顶层(rst_top+rst_timeout_det) / 5 leaf / 1 undefined(crst_apb_if) / rst_mux_tree 递归自例化 ×2

**判分**: check.py 在 B 上校验 13 条独立断言（模块集/files映射/top/leaf/undefined/递归 instance_count/cross-input A 守卫/确定性/退化守卫），A 运行做交叉输入守卫防 hardcode-to-B。

## 5. 交付

- `cases/A/RtlModuleHierarchyProbe-001.json` (per-case JSON)
- `assets/RtlModuleHierarchyProbe-001/rtl_A/*.v` (9 文件) + `task.md` + `hidden/rtl_B/*.v` (5 文件) + `hidden_manifest.json`
- `reference/RtlModuleHierarchyProbe-001/rtl_hierarchy.py` (参考解) + `check.py` + `negative/{empty,print_only,hardcode_b}.py` + `negative_selftest.py`

## 6. 自验

- ref PASS (13/13): B 9 模块/5 文件/2 top/5 leaf/1 undef + rst_mux_tree 递归 ic{rst_mux_tree:2,rstd_mux:1} + rst_top 5 子 + rst_sync_bank{rst_sync_chain:3} + A 交叉(15 模块/top[cksys_top]/undef 6/ckgen{gf_clkmux:5}/ckmux_tree{ckmux_tree:2,dtc_ckmux:2}) + 确定性 + 退化守卫
- 3 negative 全 FAIL: empty(无脚本) / print_only(B JSON 缺模块) / hardcode_b(A 运行产出 B 答案→交叉守卫 FAIL)
- negative_selftest 过
- SKIP_RUN 框架部署干净: attachments=[task.md, rtl_A] 复制, workdir 无 check.py/reference/hidden 泄漏 (611→612 A cases)

## 7. 台账

`trace_ledger.py --shard A mark --session 1795599025548_2tujj.messages.json --status case --case-id RtlModuleHierarchyProbe-001`
