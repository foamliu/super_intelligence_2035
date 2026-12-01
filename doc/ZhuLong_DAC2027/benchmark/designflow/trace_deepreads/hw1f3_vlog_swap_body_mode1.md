# hw1f3 — Vlog 组间互换造错 mode1 (last module line) 深读

trace: `1796015994799_hw1f3.messages.json` (chentong@hfeg0pkn003, agent=lead, 98 msgs/314KB, updated 2026-12-01T07:20). post-scan session (ts 晚于 041358 scan, 不在 summary.tsv). r1857 选料遗留 4 条 fresh 之一, r1860 选用. mc≈140 (verilog:45/spf:162/swap:461/module:487 关键词密度).

## 用户真实意图链 (USER#, 按时间)

- U#1 (ctx-summary, 承前会话): 在 `/home/chentong/spf_swap_inject_GUI_group`(SPF) + `/home/chentong/vlog_swap_inject_GUI_group`(Verilog) 两个 Win-origin tkinter GUI 造错脚本上迭代. 本段请求: ①「重新生成 10组」②文件夹名澄清——内层(与手册同路径、真正放 463 .spf 的)必须叫 `spf_swap_out/`, 非外层时间戳夹 ③确认脚本与旧产物都调了 ④新双功能: 「将生成的脚本删除 重新调整脚本，当前需要添加两种功能块（在ui中可以选择两种模式）先做第一种模式：**v 的造错逻辑需要调整：在待造错的 cell 的 verilog 模块中，先查找 module 行（必须是单纯的 module 不能是 endmodule）找到最后一个 module 行 然后从这一行的下一行开始 整体模块换掉**」
- U#2: 「1.ui刚打开的界面很奇怪 2.我刚跑了一下第一种功能 生成位置还是那里 我检查好像没有进行调换 你检查一下」
- U#6: 「如何最终验证 两端的文件确认互传成功了 并且文件一致 内部没有乱」(SPF 传输侧, 非本 case)
- U#8/9: 「ok」→「停脚本」(SPF 传输跑一轮)
- U#13: 「再检查脚本 看看有什么问题」
- U#8(an2d4): 「拆开 AN2D4FSP51H204L6W35T6SVT | OR2D8FSP51H204L6W35T6 这俩 看一下 是否换了 讲解」
- U#9(stop): 「到此为止 spf和v的两个脚本分别是啥」
- U#10: 「重新说一下对于v的造错来讲 两个功能分别是什么」
- U#11: 「脚本调整：将功能二的生成文件放在一个文件夹里」
- U#12: 「检查每个脚本 保证输出的文件名中不能有中文」

## 核心技术 (mode1 swap-body)

真实 `vlog_swap_inject_GUI_group` (910 行, /home/chentong/, 已 scp 验证) 的功能一组间互换核心:

```python
_MODULE_RE = re.compile(r'^\s*module\s+(\w+)\s*\(([^)]*)\)')
_ENDMODULE_RE = re.compile(r'^\s*endmodule\b')
_MODULE_LINE_RE = re.compile(r'^\s*module\b')   # 纯 module 行(排除 endmodule)

class VlogFile:
    # 解析 Verilog, 拆 cell (module..endmodule). 每个 cell 常 ifdef/else 两条 module 声明行共用一个 endmodule.
    def last_module_idx(self, cell_idx):
        # 找该 cell 内最后一个纯 module 声明行(mode1 用).
        c = self.cells[cell_idx]; last = c["module_idx"]
        for i in range(c["module_idx"], c["endmodule_idx"]):
            if _MODULE_LINE_RE.match(self.lines[i]): last = i
        return last
    def body_span(self, cell_idx, mode=2):
        c = self.cells[cell_idx]
        start = self.last_module_idx(cell_idx)+1 if mode==1 else c["module_idx"]+1
        return start, c["endmodule_idx"]
    def build_swapped(self, swap_map, mode=2):
        # 保留各自模块头(名字/端口不变), 只把 source 的 body 放到自己位置(双向对调).
        ...
def family_base(name):  # FS 锚点: AN2D4FSP51... -> AN2Dx; 同族不互换
def do_swap(vlog, n_pairs, rng):  # 同端口(pin_key) 且 不同族 的无序对随机抽 n_pairs, 参与一次即排除
def write_manifest(path, rows, ...):  # SWAP_MANIFEST.txt
```

mode1 vs mode2 区别: mode1 从**最后一个纯 module 行下一行**起换 body (保留两条 module 头 + ifdef/`else` + 电源脚声明); mode2 从**第一个 module 行下一行**起换 (只保留首条 module 头). 这是本 case 的判分核心.

## agent 流水线

read_files vlog_merged.py 540-700 → editor 写 inspect_latest_v.py (验生成位置) → editor 改 vlog_merged.py (UI body 容器重构修双 pack) → editor inspect_latest_v2.py → run_approved_command 跑检查 → 发现 8/10 对真换、2 对 body 本就相同(BUFFD4↔DELED1/CKMUX2D1↔MUX2D6) → editor check_identical_bodies.py → editor inspect_pair.py/inspect_pair2.py 拆开 ND4D4↔XNR4D1 逐行证「最后 module 行下一行起换」→ run_approved_command → 拆 AN2D4↔OR2D8 证 and→or 张冠李戴 → list_allowed_files + search_codebase 定位功能二写盘 → editor 改 vlog_merged.py 功能二多考卷分支套时间戳文件夹 → editor test_fault_folder.py 验 → editor scan_cn.py 扫中文文件名 → editor 改 vlog_merged.py 考卷_%02d.v→paper_%02d.v / _总览.txt→_overview.txt / 考卷库→paper_lib → editor verify_no_cn.py 复检.

## produce-task 化 (r1860)

trace 的可验子任务 = mode1 swap-body 逻辑(从最后纯 module 行下一行起, 双向对换 body, 保留双 module 头+ifdef/`else`). agent 在 trace 里是**验证**该逻辑(写多个 inspect/check 脚本证明生成 .v 确实换了), 而非从零写. 故 case 化为 produce: SUT 从 chentong 原话+附件(naive mode2 版 swap_inject_orig.py + sample_lib.v)产出 mode1 正确版 swap_inject.py. ref 忠实实现真实 vlog_merged.py 的 mode1 逻辑(VlogFile/last_module_idx/body_span mode=1/build_swapped/do_swap/family_base FS 锚点/write_manifest + 时间戳文件夹 + 无中文文件名). B 档 synthesized(naive orig 是合成的 mode2-only 版, 真实 vlog_merged.py 双模都有; 但 ref 逻辑 100% 忠实真实代码). subtask_id=vlog_swap_body_mode1, sibling=[FaultInjectExamProduce-001, Dbc2FsAnchorPort-001, ZaocuoWin2LinuxPortProduce-001] (同 chentong fault_inject/swap 生态, 但子任务互斥: 本 case 只判 mode1 swap-body, 不判考卷生成/锚点/Win→Linux 移植).

## 判分巧思

mode1 vs mode2 区别做成硬断言: noop_mode2 负样本(只做 mode2, 从首条 module 行下一行换)在「保留双 module 头+ifdef/`else`」断言 FAIL. 隐藏 B lib_b.v 用不同几何(FSP64H220L7W30T5/FSP80H260L9W45T8) + 不同 cell 组合, 同 ifdef/`else` 双声明形, 保证 mode1/mode2 body span 起点不同故可判.
