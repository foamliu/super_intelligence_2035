# trace_deepread: 1796015994799_hw1f3 — vlog_swap_inject 模式一组间互换 (chentong@hfeg0pkn003)

- **session**: `1796015994799_hw1f3.messages.json` (chentong @ hfeg0pkn003, mc=113, verilog:206/lvs:61/netlist:54)
- **agent**: lead, 98 msgs / 53 user msgs / 314KB
- **关联脚本**: `/home/chentong/vlog_swap_inject_GUI_group` (~910 行, Python+tkinter GUI, 两功能切换: 功能一组间互换 / 功能二故障注入考卷工厂). 本段聚焦**功能一/模式一**.

## 用户意图链 (本段 user_input mode=act)

1. 「ui刚打开的界面很奇怪 / 我刚跑了一下第一种功能 生成位置还是那里 我检查好像没有进行调换 你对照手册检查一下」
2. 「你检查了生成verilog文件了吗 确认互换了吗 是从**最后一个module行下一行**开始的互换吗」
3. 「拆开 AN2D4FSP51H204L6W35T6SVT | OR2D8FSP51H204L6W35T6SVT 这俩 看一下 是否换了 讲解」
4. 「到此为止 spf和v的两个脚本分别是啥」
5. 「重新说一下对于v的造错来讲 两个功能分别是什么」
6. 「脚本调整：将功能二的生成文件放在一个文件夹里」
7. 「检查每个脚本 保证输出的文件名中不能有中文」

核心诉求 = **确认并修正模式一互换边界**: 锚定「最后一个单纯的 module 行(排除 endmodule)」的下一行, 保留各自模块头(含最后那条 module 行), 只把从下一行到 endmodule 的整体模块体与配对对象互换.

## 真实脚本关键逻辑 (从 vlog_swap_inject_GUI_group 提取)

- `_MODULE_RE = ^\s*module\s+(\w+)\s*\(([^)]*)\)`, `_MODULE_LINE_RE = ^\s*module\b` (排除 endmodule), `_ENDMODULE_RE = ^\s*endmodule\b`
- `VlogFile._parse`: OUTSIDE 状态遇第一条 module 行 → 记 cell(name/pins/pin_key/module_idx), IN_MODULE 状态遇 endmodule → 记 endmodule_idx. 一个 cell 内 ifdef/else 两条 module 声明共用一个 endmodule.
- `last_module_idx(cell_idx)`: 扫 module_idx..endmodule_idx 内所有 `_MODULE_LINE_RE` 命中, 取最后一条 = 模式一锚点.
- `body_span(cell_idx, mode=1)`: start = last_module_idx+1, end = endmodule_idx (含). mode=2 则 start = module_idx+1 (第一条 module 行下一行).
- `build_swapped(swap_map, mode)`: 逐 cell 保留 `lines[prev_end:start]` (头部含最后 module 行) + 放入 `lines[src_start:src_end+1]` (配对对象的体, 含 endmodule).
- `family_base(name)`: 以 "FS" 为几何前缀锚点, FS 前的数字串折叠为 x → 族基名. 同族不互换.
- `group_by_pins`: 按 pin_key(外层端口表) 分组. `do_swap`: 同端口 & 不同族的可配对池, rng.shuffle, 每个 cell 至多参与一次, swap_map[ia]=ib & swap_map[ib]=ia.
- `write_manifest`: 写 SWAP_MANIFEST.txt (序|Cell|互换对象|描述 + 参与互换的 module 清单).

## agent 流水线

read vlog_swap_inject_GUI_group → editor 加两功能 UI 切换 + body 容器(切换只显隐不重排) → 写 inspect_latest_v.py / inspect_latest_v2.py (headless `types.ModuleType + exec` 加载 GUI 脚本, 用 VlogFile 验证最新 vlog_swap_out_* 的互换) → 发现部分对 body 本就相同 → inspect_pair.py / inspect_pair2.py 拆 AN2D4<->OR2D8 证明: 生成文件 AN2D4 头部(到最后一条 module 行) == 原 AN2D4 头部; 生成 AN2D4 body(最后 module 行下一行~endmodule) == 原 OR2D8 body → check_identical_bodies.py 解释同体对(双方 body 本就相同故互换无可见变化) → inspect_an2d4.py 复验 → test_fault_folder.py 验功能二输出进 fault_inject_out_<ts>/ 文件夹.

## produce-task 化 (VlogMode1SwapProduce-001)

- 交付 = `vlog_swap.py` (CLI, 自包含, 无 tkinter), 把模式一组间互换抽离.
- A = `vlog_lib_A.v` (FSP51H204L6W35T6, 6 cell, 3 端口组, ifdef/else 双 module 行); B = 隐藏 `vlog_lib_B.v` (FSP64H220L7W30T5, 8 cell, 同形).
- check 在 B 上 `--pairs 3 --seed 42` 跑, 13 断言: 可编译运行 / 互换边界锚定最后 module 行下一行 / 每对头部保留体确互换 / 未配对不变 / 同种子复现 / 不同种子随机 / 文件名无中文.
- sibling: FaultInjectExamProduce-001(考卷工厂) / Dbc2FsAnchorPort-001(family_base 锚点) / ZaocuoWin2LinuxPortProduce-001(Win→Linux 移植). 本 case 聚焦**模式一体互换边界**, 不判 family_base 锚点行为本身(那是 sibling Dbc2FsAnchorPort).
- cv51s (Win→Linux 接收监控脚本, 276 msgs) 仍 fresh 留待后续.
