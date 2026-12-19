# Deepread: uz2b6 — netlist result_map tail-noise strip

- session: 1795508433333_uz2b6.messages.json
- user: wellesc @ hfeg0plg17, mc=359, domain=schematic_netlist (netlist:582)
- trace: 713KB / 306 msgs, scp'd to .75 workdir (r1699 scan session)
- tools: run_approved_command×65, editor×62, read_files×15, search_codebase×5
- ledger: claimed r1699 (D shard, schematic_netlist)

## Real task (用户真实意图)

用户运行 Verilog stdcell 库转换流水线（verilog_lib_trans_v3copy），把原始
SPICE-ish 网表转成 stdcells Verilog。转换产物落在
`outputs/final_merged_netlist_stdcells_ac_<timestamp>/`。

**U1（核心交付请求）**：输出格式不符合要求，要求在该目录下新建两个子目录：
1. `convert_result/`：
   - 所有转换成功的 Cell 网表合并成一个文件，文件名 = 输入转换前文件名 + `_PASS`（最重要）
   - 未转换成功的 Cell 合并成 输入转换前文件名 + `_NeedReview`
   - 下建 `onecell_result/` 存每个 Cell 转换后的网表 + 并行转换临时文件
2. `sim_logs/`：把所有转换 cell 的仿真目录放进来（dump 波形参考
   `/home/wellesc/VerilogLibVerifiy/c_VeriligLibVerifier_Script_1.0_test`）

**U2/U3（Q&A，无交付）**：`sanitized_gld.v` 是什么 / sanitized 是啥意思
→ agent 解释：sanitized = `src/simlib_sanitize.py:sanitize_netlist()` 生成的
「语法净化版」网表（修端口表里混进的例化写法 `.pin(net)`、去同名 module），
原文一字不改；gld = golden 别名（`make_golden_alias.py --suffix __gld` 给所有
module 名加 `__gld` 尾缀，供验证器比对用）。

**U4（触发修复）**：用户贴出 PASS 文件尾部混入的 `== SUMMARY (B8) ==` 统计块
（`run_id = 20261125_092947_6aeb`），说「不再需要打印」。

## 发现的 bug + 修复（核心可判分点）

老版 `run.py` 把每个 cell 的转换结果 + 尾部统计块（`== SUMMARY ==` / 低置信度
表）一起写进 `result_map`，`extract_converted_sv.py` 收集时把整段回填进
`convert_result/<netlist>_PASS` 交付网表 → PASS 文件被污染（实测 341KB 文件里
嵌了 200+ 段 SUMMARY + 低置信度表），module 内容本身完好。

**修复核心 = `strip_tail_blocks(txt)`**（extract_converted_sv.py 新增）：
- 输入：一段 result_map 文本（多个 `# ---- module: <name> (行 a-b) ----` 段 +
  每段尾部的 `== SUMMARY (B8) == ... == END ==` 统计块 + `## cell 转换` 后的
  低置信度表）
- 输出：剥掉尾部统计/低置信度噪声，**module 段内容逐字保留**
- 实现（agent 迭代 3 版）：
  - v1 正则太宽会把整个 module 段也删掉（危险，未执行）
  - v2 保守版：`_TAIL_START_RE = re.compile(r"(?m)^[ \t]*==[^\n]*==\s*$")`
    从首个 `== ... ==` 行起删到段尾；低置信度表（`## cell 转换` 后的
    `低置信度：` / `NotConverted` 行）单独剥
  - 校验：204 个 module / 1111 个实例一个不少，module 块逐字未变；PASS 文件
    341KB→288KB（被污染部分），修复后无 SUMMARY

## 合成方案（reframe 为 spec-JSON 驱动纯 Python · LIVE-NA · L0/L1）

剥离 verilog_lib_trans 流水线 / xrun 仿真层，纯文本结构判分。同族：
SpPathRewriteProduce-001（SPICE .inc 改写）、VlogIncludeRewriteProduce-001
（Verilog `include 改写）。本 case = result_map 尾部噪声剥离。

**task_id**: `NetlistTailStripProduce-001`（待定，合成时确认无重名）

**脚本**: `netlist_tail_strip.py(spec.json → cleaned.txt + report.json)`

**spec.json 结构**:
```json
{
  "input_filename": "final_merged_netlist_stdcells_ac",
  "result_map": "<多段 # ---- module: NAME (行 a-b) ---- + module 内容 + 尾部 == SUMMARY == / 低置信度表>",
  "modules_expected": ["invCS", "nand2", ...]
}
```

**核心规则 R**:
- R1: 段头识别 `# ---- module: <name> (行 a-b) ----`
- R2: 段内从首个 `== ... ==` 行（SUMMARY 块起始）起到段尾全部剥除
- R3: `## cell 转换` 后的低置信度表（`低置信度：`/`NotConverted`/`未转换` 行）剥除
- R4: module 段内容（段头到噪声前）逐字保留（byte-identical）
- R5: 非段内（顶层）的 `== SUMMARY ==` 块也剥除
- R6: report.json = {modules_kept:[...], modules_count, summary_blocks_stripped,
       lowconf_blocks_stripped, bytes_in, bytes_out, determinism_md5}

**15 conds a-o**（独立 gold = 显式 line-by-line 状态机，不同参考用 regex split +
sentinel）:
- a report.json 合法 + keys 齐全
- b modules_kept == gold 模块名集合（无缺漏/多余）
- c modules_count == gold
- d cleaned.txt 不含任何 `== SUMMARY` 行
- e cleaned.txt 不含任何 `== END ==` 行
- f cleaned.txt 不含低置信度表标记行
- g 每个 module 段头保留
- h 每个 module 段内容 == gold（逐字，独立 gold 重算段内容）
- i 段顺序保留
- j summary_blocks_stripped 计数 == gold
- k lowconf_blocks_stripped 计数 == gold
- l bytes_out == len(cleaned.txt) == gold
- m 两次运行 byte-identical（确定性）
- n determinism_md5 == md5(canonical cleaned.txt)
- o A cleaned 匹配 goldA 且与 B cleaned 不同（防 hardcode A）

**A visible spec_A.json**: invCS/nand2/nor2/and2 4 module，每段尾各 1 SUMMARY
块 + 1 低置信度表，输入文件名 final_merged_netlist_stdcells_ac
**hidden-B spec_B.json**: buf/inv/xor2/dff 4 module（token 不相交），SUMMARY 块
含不同 run_id，低置信度表行数不同，输入文件名 final_merged_netlist_stdcells_ac_v2

**5 neg**:
- empty → a 无 report
- print_only → b 直接 print 输入（无剥离，含 SUMMARY）
- core_deleted → j 返回 0 stripped（不剥离）
- wrong_strip → e 误删 module 段头（破坏 R4）
- hardcode_a → o 返回 A 的 cleaned（B 模块名 buf∉A，击穿）

§4.9 trio = {empty, print_only, core_deleted} = {a,b,j} 3-distinct

**check() 返回 {'pass':bool,'detail':str,'conds':[...]}** 严格契约

## 下一步（合成 ETA）

下一轮直接合成：写 spec_A/spec_B + netlist_tail_strip.py(REF) + check.py(15
conds + 5 neg + §4.9) + negative_selftest → .75 自验 REF PASS 15/15 + neg 全 FAIL
→ cases/D/NetlistTailStripProduce-001.json + ledger mark + nonlite_D NA +
MEMORY + commit。

预计 1 轮闭环（深读已完成，核心规则已锁定，同族 VlogIncludeRewrite 模板可复用）。

## .75 可达性
eda_flow MCP open/run/scp 秒级 REACH_OK（r1699 scan session 验证），
hfeg0plg17 ssh 免密，trace scp 成功 713KB/306msg。
