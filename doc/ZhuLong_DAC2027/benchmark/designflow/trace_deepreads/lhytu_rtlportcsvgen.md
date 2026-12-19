# Deep-read: 1796285566989_lhytu (lorikx@hfeg0pkn001, mc=56, digital)

## Trace source
- **user**: lorikx
- **host**: hfeg0pkn001
- **session**: 1796285566989_lhytu.messages.json (106 msgs)
- **scan keywords**: pt_shell:211;synopsys:176;rtl:43;primetime:42;verilog:29;netlist:29

## User intent (real task)
lorikx 在 `dummy_lib_gen` 项目中做 QTM/Blackbox 生成流程，有 template/ 模板（Makefile + gen_bbox.py + gen_qtm_tcl.py + PTRUD4D_Y.csv 示例）+ 4 个 SRAM group 文件夹（SramPwrTcqGrp0/IntBistGrp1/EDABistGrp2/NoBistGrp3），每个文件夹有 rtl/<Module>.v + 从 template 复制的 Makefile（CSV/MODULE 还是占位符 dram1sc）。

U#0 原话：
> 请阅读 template文件， 然后模仿这个文件完成 SramPwrTcqGrp0/， SramIntBistGrp1/， SramEDABistGrp2/， SramNoBistGrp3/
> 1. 根据文件夹内rtl/内的.v文件 去生成新的 .csv文件， 按照代码中的接口信息填进去
> 2. 修改Makefile的第4行CSV到刚才生成的文件名和第5行MODULE到模块名
> 3. 使用make all 运行

后续 U#36「lib和db都没由生成，手动可以生成，你重新把这4个make all一下」、U#64「这4个文件夹内的rtl可能有更新，请你更新一下csv文件的接口」、U#78「请模仿SramPwrTcqGrp0/，把EfuseGrp/，AMSGrp/里所需要的文件都完善一下」。

## Assistant tool chain
1. list_allowed_files 探索 dummy_lib_gen 目录结构
2. read_files 读 template/Makefile + PTRUD4D_Y.csv + gen_bbox.py + gen_qtm_tcl.py + run_qtm.tcl + 各 group 的 Makefile
3. editor 手动创建 4 个 CSV（从 .v 文件读端口信息硬写入 CSV）
4. editor 修改 4 个 Makefile（CSV 行 + MODULE 行）
5. run_approved_command 跑 make all（gen_bbox.py -c CSV -m MODULE -o bbox.v）

## Key artifacts
- **CSV format**: `port_name,direction,width`（direction=input/output/inout，width=位宽）
- **Makefile change**: line 4 `CSV ?= dram1sc.csv` → `CSV ?= <Module>.csv`，line 5 `MODULE ?= dram1sc` → `MODULE ?= <Module>`
- **Verilog styles**: 
  - V1995: `module Name(port_list);` + 独立 `input/output/inout [MSB:LSB] name;` 声明（SramPwrTcqGrp0, SramIntBistGrp1）
  - V2001 ANSI: `module Name(input port1, output [MSB:LSB] port2, ...);` 内联声明（SramEDABistGrp2, SramNoBistGrp3）
- **Port order**: CSV 端口顺序 = module 端口列表顺序（不是声明顺序）

## Case synthesis
- **Task ID**: EDA-Eval-DesignFlow-RtlPortCsvGen-001
- **Domain**: digital, L1
- **Deliverable**: `gen_port_csv.py`（纯 Python stdlib，解析 Verilog 端口 → 生成 CSV + 更新 Makefile）
- **A (visible)**: SramPwrTcqGrp0.v（真实 trace 文件，V1995 风格，36 端口）+ template Makefile + PTRUD4D_Y.csv 示例
- **Hidden B**: 3 变体（B1=DdrCtrlGrp1 V2001 ANSI 24端口 / B2=RegFileGrp2 V1995 13端口 / B3=AnaMuxGrp3 V1995多端口声明 17端口）
- **Anti-hardcode**: B 端口集与 A 完全不同（A 有 sel_g0/SELALL/TCQMODE/VDDI0-5，B 全无）
- **Check**: 12 断言（脚本存在/编译/B1-B3 CSV精确匹配/Makefile更新/反硬编/确定性/结构多样性/宽度精确）
- **Negatives**: 5 个（empty/print-only/hardcode-A/core-deleted-skip-inout/naive-width=1）全 FAIL
- **3-way sync**: check.py md5 = JSON.test = metadata.test_md5 = 2ee48cc4d028bbfdd46efbe5ddcb5db7
