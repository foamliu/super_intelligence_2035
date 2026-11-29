# 深读笔记 · 1795168050680_wf513 · emy2verilog 网表后处理转换器

## trace_source
- session_file: `1795168050680_wf513.messages.json`（+ `.messages.archive.json` 旧轮归档）
- user: `wellesc`
- host: `hfeg0pkn004`（亦镜像于 hfeg0plg17/103/102/07，同一 NFS home）
- match_count: 947（messages.json 活跃轮）；archive 轮 mc1
- keywords: `verilog:1989;netlist:1691;aether:856;pyaether:367;drc:330;schematic:262;lib.defs...`
- domain: **digital**（verilog+netlist 主导，aether/pyaether 为工具通道）— 真正 A 域
- real_task_summary: 用 Aether 原生 `emy2verilog`（`-isVerilogInh -noStopping -ntlstoplist symbol`）从 drcoa_stdcells 标准单元库抽取 Verilog 网表，再写后处理器把 emy 原始输出（`\NAME!` 转义端口 + `inht_NAME` 端口 + `module globals`）转换成参考「A」形态（`.NAME(inh_NAME)` 命名连接、丢弃 inht_、prune `inout inh_xxx;`、补 `strength0/strength1` 参数），做到与 A 逐字等价以供 EDI/仿真使用。

## 为何本轮只深读未合成
- 690 msgs（>600 闸门）+ 188 editor / 139 run_approved_command，探索路径极长（190+ _tmp 脚本，多次 si/emy 引擎对比、templateFile/二进制探测、pyAether headless GUI 桥接、跨行 module 头正则修正）。
- 单轮 40min 预算不足以同时完成深读 + 造题（assets/hidden/reference/negative/check.py ≥8 断言 + 自验）。按 TASK §3「单条 trace 过大时本轮只深读，心跳记 DEBT」执行。

## 用户意图（A 档 · trace-faithful）
用户唯一原始 turn（U[0]，上下文续接摘要）：
> si 环境已修复并验证可用，`ENGINE=si` 现在能产出与 org 参考**语义一致**的网表（`inh_*` 端口 + `strength` 参数，`AF_nor3Yx1` 实测 `spec=0 wire=2 inh_=8 str=2` 与 A 一致）。剩余差异仅是**排版格式**（端口顺序、缩进、空格），不影响语义。
> 现在需要你决定两件事：1. 接受 si 形态，还是加后处理对齐排版？2. 全库抽取是否现在就启动？

agent 在后续自主轮中转向「用 emy2verilog（Aether 原生产 A 文件的路径）+ 后处理器对齐 A 排版」方案，深挖 `\NAME!`→`.NAME(inh_NAME)` 转换规则。

## 任务弧（assistant 关键发现）
1. `emy2verilog -isVerilogInh -noStopping` 产出 `wire zp1; wire zp2;` + 4 空格缩进，排版接近 A；但 `inht_` 前缀与 `strength` 参数与 A 不同。
2. `inht_` vs `inh_` 命名受 `hnlInhConnUseDefSigName`（`.simrc` verilog 模式下设 nil）控制；`strength` 由 Aether 应用层读 `.simrc`/`verilog.rc` 生效 —— 命令行无法直接改出。
3. 结论：emy 原始输出需**后处理**才能逐字等价 A。规则完全确定：
   - `module X (Y, A, ..., \vbulkn! , inht_vbulkn, ...);` → `module X (Y, A, ..., .vbulkn(inh_vbulkn), ...);`
   - 即 `\NAME!` → `.NAME(inh_NAME)`（命名连接），`inht_NAME` 端口丢弃（与 `inh_NAME` 等价已由 `.NAME(inh_NAME)` 表达）
   - body 内 `\NAME!` → `inh_NAME`；`inout \NAME!;` → `inout inh_NAME;`
   - `module globals...endmodule` 删除（其 `wire \NAME!;` 已并入主 module）
   - `inout inh_xxx;` 声明若已被 `.xxx(inh_xxx)` 表达则 prune
   - 从 `emy2netlist` 输出提取 `parameter strength0/strength1`，插入每个 module 首个 instance 前
   - `globals.` 前缀剥离；`inht_`→`inh_` 全局替换；`;;`→`;` 折叠
4. 跨行 module 头正则：用 `(.*?)` 非贪婪 + `\)\s*;` 截取跨行端口列表（HDR 正则未匹配跨行头是前期失败根因）。

## 参考解（converter 核心逻辑 · 来自 _tmp/jj3_final.py `convert()`）
```python
ESC = r"[\\]([A-Za-z0-9_]+)!"  # \NAME!  转义端口

def fix_header(m):  # module 头：\NAME! -> .NAME(inh_NAME)，丢弃 inht_/inh_ plain
    kw, body = m.group(1), m.group(2)
    esc, plain = [], []
    for seg in body.split(","):
        s = seg.strip()
        mm = re.match("^"+ESC+r"\s*$", s)
        if mm: esc.append(mm.group(1))
        elif s: plain.append(s)
    parts = list(plain) + [".%s(inh_%s)" % (n,n) for n in esc]
    drop = set("inh_"+n for n in esc)
    parts = [p for p in parts if p not in drop]
    return "%s(%s);" % (kw, ", ".join(parts))

def prune_decls(m):  # prune inout inh_xxx; 若该名已由 .pin(inh_) 表达
    body = m.group(0)
    for nm in re.findall(r"^[ \t]*inout\s+(inh_\w+)\s*;", body, re.M):
        rest = body.replace("inout "+nm+";","",1)
        if not re.search(r"\b"+re.escape(nm)+r"\b", rest):
            body = re.sub(r"^[ \t]*inout\s+"+re.escape(nm)+r"\s*;\n","",body,count=1,flags=re.M)
    return body

def convert(vtxt, ntxt):  # vtxt=emy2verilog 原始, ntxt=emy2netlist(取 strength)
    out = vtxt.replace("inht_","inh_").replace("globals.","")
    out = re.sub(r"^(module\s+\w+)\s*\(([^)]*)\)\s*;", fix_header, out, flags=re.M)
    out = re.sub(ESC+r"\s*([,)])", r"inh_\1\2", out)
    out = re.sub(r"^([ \t]*inout\s+)"+ESC+r"\s*;", lambda m:"%sinh_%s;"%(m.group(1),m.group(2)), out, flags=re.M)
    out = re.sub(r"module\s+globals\b.*?endmodule[^\n]*\n?","",out,flags=re.S)
    out = re.sub(r"^module\b.*?^endmodule[^\n]*", prune_decls, out, flags=re.M|re.S)
    out = add_strength(out, strength_map(ntxt))  # 从 emy2netlist 抽 strength0/strength1 插入首 instance 前
    out = re.sub(r";[ \t]*;+",";",out)
    return out
```
完整 jj3_final.py 已落 .75 workdir `jj3.py`（174 行）。CELLS 验证集：`AF_nor3Yx1 / bufIOLVx8_DLL / bufGSx48_Mrr / aoi21IOLVx3_Rd_pc60 / aoi22IOLVx1_DQS / trimnand2_WrDat2Csl`。

## 真实 I/O 样本（AF_nor3Yx1 · _tmp/gen/）
**原始 emy 输入**（`R_AF_nor3Yx1_noStop.v`）：
```verilog
module AF_nor3Yx1 (Y, A, B, C, inht_vwlp, inht_vss);
    output Y; input A; input B; input C;
    inout inht_vwlp; inout inht_vss;
    wire zp1; wire zp2;
    ptk MP0 (.B(inht_vwlp), .D(zp2), .G(B), .S(zp1));
    ptk MP2 (.B(inht_vwlp), .D(Y), .G(A), .S(zp2));
    ptk MP1 (.B(inht_vwlp), .D(zp1), .G(C), .S(inht_vwlp));
    ntk_hv MN1 (.B(inht_vss), .D(Y), .G(C), .S(inht_vss));
    ntk_hv MN2 (.B(inht_vss), .D(Y), .G(A), .S(inht_vss));
    ntk_hv MN0 (.B(inht_vss), .D(Y), .G(B), .S(inht_vss));
endmodule
module globals;
    wire \vwlp! ;  wire \vss! ;
endmodule
```
**A 参考期望输出**（jj3 convert() 产物，逐字等价 A）：module 头变 `(Y, A, B, C)` + `.vwlp(inh_vwlp)` 等（inht_ 丢），body `\vwlp!`→`inh_vwlp`，`module globals` 删，`inout inht_*;` prune，补 `parameter strength0/strength1`。

## 下一轮造题计划（DEBT · 下轮交付）
- **task_id**: `EDA-Eval-DesignFlow-EmyNetlistPostproc-001`（domain=digital）
- **A 档 trace-faithful prompt**：用 wellesc 原话场景（drcoa_stdcells 抽 Verilog 网表，emy2verilog 原始输出需后处理对齐 A 形态）。
- **assets/A**: 2-3 个真实 emy2verilog 原始 .v（不同 cell，含 `\NAME!`+`inht_`+`module globals`+跨行头）；**hidden/B**: 另外 2 个 cell（规模/端口数不同）。
- **reference 解**: convert() 脚本（已验证逻辑）。
- **check() ≥8 独立断言**（在 B 上跑候选脚本，解析输出 Verilog）：
  ① 无 `\NAME!` 转义端口残留 ② 无 `inht_` 端口 ③ module 头含 `.NAME(inh_NAME)` 命名连接 ④ `module globals` 已删 ⑤ `inout inh_xxx;`（已被 .pin 表达的）已 prune ⑥ `strength0`/`strength1` parameter 存在 ⑦ module 数量与 A 参考一致 ⑧ instance 数量与 A 参考一致（语义等价）⑨ 随机种子跑 3 次结论一致。
- **negative**: 空壳 / 只 print 期望 / 删 fix_header 核心 → 全 FAIL。
- **L1-boundary**：emy2verilog 原始 .v 作为附件捕获进 assets，SUT 不需跑 Aether；check 用 subprocess 跑候选 Py 脚本 + 解析输出 Verilog 结构（不依赖 .75）。可选 L2.live：.75 跑 emy2verilog 真抽 + 候选 convert + diff A 参考（A 参考在 /proj/drcoa/...，需确认 .75 可达）。

## 关键反发现（修正「A-pure 池枯竭」误判）
本 session 在台账状态 = `claimed`（2026-11-28 04:51）但**从未出 case**，正是 ledger stats「claimed 1」那条。A 线自 r1499 起连续 30+ 轮报「A-pure 池枯竭 / 0 fresh A」，但实际存在已 claim 的真 A 域候选未做。4524 条 untouched 候选中 verilog/rtl 主导的（非 drc/virtuoso 跨域 drift）应逐条复核，不应笼统判枯竭。本轮已验证至少 wf513 可造题。
