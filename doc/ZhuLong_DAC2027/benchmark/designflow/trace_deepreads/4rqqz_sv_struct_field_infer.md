# 深读笔记 — 4rqqz (szcao@hfeg0plg54, mc53, verification)

- session: 1795159830962_4rqqz.messages.json, 53 msgs, 211KB, source=desktop, model=deepseek-v4-flash, agent=用户交互 (非 lead)
- 真实用户: szcao, cwd=/home/szcao, 工程 /rundata/drcpa/V0/simdir/verilog/szcao/verilog.ddr5.drcpa.0806 (DDR5 DRCPA patterns)
- 关键词 drc:484 是假阳性 (路径含 "drcpa" 触发 drc 子串)；真实工具=verilog/systemverilog (xmvlog 编译)

## 4 个子任务

### 子1 (msg0-15): cm_check.v 编译报错诊断
- 报错: `xmvlog: *E,MISMUL (cm_check.v,24|12): Missing "begin" in [SystemVerilog] task/function`
- 根因: task `cm1_io_VDQOFFSETDISABLE()` 中注释掉了 `case(Vblh_index)` 和 `1:begin`，但漏注释其配对 `end` (line 15)，孤立 end 提前关闭 task 主块 → line 23 的 end 无配对 → endtask 报 Missing begin
- 助手方法: 读文件 + 写 check_balance.py 数 begin/end 计数 (原 begin=11/end=12 delta=-1；删 line15 的 end 后 11/11 delta=0)
- 文件 /proj 只读不可写，助手在 /home/szcao 工作区验证
- **已由 VerilogBeginEndBalanceCheckProduce-001 覆盖，本轮不取**

### 子2 (msg16-25): cm1_io_DQ_ai task 结构审查 + load/unload 时序修正
- 用户贴 cm1_io_DQ_ai task (clk_sigs[6] 数组, 双层 for i(0/1 Low/High) × for p(6) × for s(6) × for b(4) load_dft)
- 问题: 切 High 前未 unload Low + PerDqCmEn + clk_sigs，导致波形上 High 拉高前旧信号仍高
- 修正: 进 High 前 unload Low + 全部 PerDq + 全部 clk_sigs；每字节结束后 unload 本字节使能
- 可造题方向: 给定 task 代码，分析 load_dft/unload_dft 信号生命周期，找出"切字节前未 unload"的遗留高信号

### 子3 (msg26-51): TYPE_PARA_INFO struct 字段推断 ★【本轮取】
- 用户贴 task TrainingSet 用 `para_tmp[i].wica`，问 `TYPE_PARA_INFO para_tmp[$]` 是什么 + wica 是否定义
- 助手发现: struct (proj_package.sv:356) 无 wica 字段；真实 TrainingSet (timing_load.sv:4213) 用 wr_pre/up_mr3/low_mr3/up_mr7/low_mr7
- 用户再贴 para_table 初始化表 (17 行, 6 列: speed/wr_pre(3'd)/wica(6'd)/rl_direct(1'b)/rl_min(8'b)/rl_max(8'b))
- 助手结论: 表里确实定义了 wica 值 (6-bit 列)；应把 struct 扩成 6 字段 (string speed, bit[2:0] wr_pre, bit[5:0] wica, bit rl_direct, bit[7:0] rl_min, bit[7:0] rl_max)，字段顺序须与表列一致 ('{} 按位置赋值)
- **造题角度**: 给定「错误/缺字段的 typedef struct」+「带列头注释 + 位宽字面量的 para_table」+「用某些字段的 task」，要求产出「推断字段名(从列头)+位宽(从 N'dV 字面量)的修正后 struct」+「字段映射报告(含原始 mismatch)」。B 档 synthesized，隐藏 B 用不同字段名/位宽/列数。

### 子4 (msg52): clk_sigs bit 写入模式
- 用户问 6 个 clk_sigs × 4 bit 是否"依次写满 4 bit"，想改成"依次写 1 bit"
- 截断，未充分展开

## 选题决策
取 **子3 (TYPE_PARA_INFO 字段推断)**：自包含、可判分、与现有 case 不重叠。
真实任务摘要: szcao 在 DDR5 DRCPA 工程中，给定 TYPE_PARA_INFO struct(缺 wica 字段、wr_pre 位宽错) + para_table 初始化表(6 列含位宽字面量) + TrainingSet task(用 .wica/.wr_pre)，要求推断正确字段名/位宽并产出修正 struct + 字段映射报告。
