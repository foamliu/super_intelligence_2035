# trace_deepread: 1796178934761_i9u9z — DC write_file -pg netlist audit

- **session**: 1796178934761_i9u9z (e0046913@hfeg0plg49, 108KB/33msgs, Dec2 2026)
- **domain**: digital (Design Compiler / dc_shell synthesis)
- **user intent (2 rounds)**:
  1. 评估 dc.log 第 2415 行 `write_file -pg -format verilog -hierarchy -output ${OUTPUTS_DIR}/${DESIGN_NAME}.mapped.v` 的执行结果——因为输出 netlist 不含 pg pin（希望含）。
  2. 告诉我 `/rundata/.../scripts/dc.tcl` 应如何修改才能解决，注意不需要读入任何 upf 文件。
- **trace 流**:
  - msg0 user 提问（见上）
  - msg1-14 agent 读 dc.log 2360-2500 行（脚本回显 + 执行输出），写 grep_dclog.py 抓变量：`DESIGN_STYLE="flat"`(L157)、`UPF_MODE="none"`(L203)、`CREATES_PG_NETLIST=false`(L72)、`PHYSICAL_HIERARCHY_LEVEL="bottom"`(L210)。
  - msg15 agent 三段结论：①L2415 在 `if {$DESIGN_STYLE=="hier" && $PHYSICAL_HIERARCHY_LEVEL=="top"}` 分支内，flat 设计永不执行（dead code）；②实际走 flat 分支，L2440 `write_file -format verilog -hierarchy -output ...mapped.v`（无 -pg）写出 .mapped.v；③flat 分支唯一带 -pg 的 L2438 `.mapped.pg.v` 被 `if {$UPF_MODE=="golden"}` 包住，UPF_MODE=none 不执行。故 .mapped.v 无 pg pin。ddc(L2448) 含 RTL PG data，说明设计库内已有 PG pin 信息，加 -pg 即可写出。
  - msg16 user 问如何改 dc.tcl（不需读 upf）
  - msg17-28 agent 找到实际 dc.tcl flat/bottom 分支写出在 L1240（无 -pg），尝试 editor 改 /rundata 被 policy 拒（read-only）。
  - msg32 agent 给修法：L1240 `write_file` 加 `-pg`（`write_file -format verilog -hierarchy -pg -output ...`）。解释 -pg 不依赖 UPF，只把已有 PG pin 写进 netlist 顶层端口。给 sed 一行补丁 + 验证方法（重跑后 .mapped.v 顶层 module 端口应出现 VDD/VSS input power pin）。
- **关键诊断信号（check 须独立解析 B 的对应字段）**:
  1. dc.log 变量行：`set DESIGN_STYLE "flat"`, `set UPF_MODE "none"|"golden"`, `set CREATES_PG_NETLIST false`, `set PHYSICAL_HIERARCHY_LEVEL "bottom"|"top"`, `set DESIGN_NAME "..."`, `set OUTPUTS_DIR "results"`
  2. `RM-info: Writing out flat|hier design` → branch_executed
  3. `Writing verilog file 'path'.` → 实际写出的 verilog 文件列表
  4. dc.tcl write_file 行：分支条件 + 是否带 -pg + output pattern
  5. .mapped.v 是否带 -pg（交叉匹配实际文件名 ↔ 脚本 write_file）
  6. .mapped.pg.v 是否存在
  7. ddc 是否含 RTL PG data
  8. root_cause_class + fix
- **合成蓝图**: CLI `dc_pg_netlist_audit.py <log_file> <tcl_file>` → JSON(14 键)。
  - A visible: SramPwrTcqGrp0, flat, UPF=none, .mapped.v 无 -pg → root_cause=flat_branch_mapped_v_without_pg
  - B hidden: DdrPhyTop, flat, UPF=golden, .mapped.pg.v 有 -pg + .mapped.v 无 -pg → root_cause=flat_branch_pg_v_separate（不同结构/不同结论/不同行号/不同 design）
  - 反硬编码 K 注入：向 B 副本注入 K 个额外 write_file echo 行 + K 个 "Writing verilog file" 执行行（部分带 -pg），write_verilog_lines 数须 == baseline+K
  - 14 断言数据驱动(check 独立解析 B) + 反硬编码 K 注入闸门 + 4 negative
- **task_id**: DcPgNetlistAuditProduce-001, digital L1, B 档 synthesized
