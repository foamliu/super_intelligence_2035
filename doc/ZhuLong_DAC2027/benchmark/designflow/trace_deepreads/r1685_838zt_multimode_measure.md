# Deepread: 1794874841494_838zt — AutoSimUni multi-MODE measure 生成

> r1685 深读，合成 DEBT（下一轮 r1686 交付 case）。trace scp 到 .75 workdir，830KB/153msgs。

## trace 溯源
- session: `1794874841494_838zt.messages.json`
- user: `e0046686` @ `hfeg0plg10` (10.129.8.134 附近，.75 经 e0031982 免密 scp 成功)
- mc=21, domain=schematic_netlist (netlist:134; .gds:6; .spi:1) — D 域
- 关键词：netlist 主导，实为 SPICE measure 配置生成流程（AutoSimUni 工程改代码）

## 真实任务（用户原话归纳）
用户在 AutoSimUni（SRAM 自动仿真）工程的 `task_files/TASK_MEASURE_MULTI.md` 下令：增强
`spice_tools/spice_config.py` 的 `MeasureConfig`，从「单 MODE」升级到「多 MODE」measure 生成与 include：

1. **MeasureConfig.from_file** 原仅支持单 MODE（mode 单值，direct/generate 互斥）→ 改为多块
   （MEAS_LIST 里多个 `MODE = direct | generate` 块，顺序合并）。
2. **direct 块**：直接 `.inc '<file>.meas'`（文件路径原样）。
3. **generate 块**：四键 `path_file`/`rule_file`/`meas_file`/`gen_script`，跑 `gen_script`
   （`mea_gen`）产出 `.measure` 产物。
   - **单 generate 块**：产物命名 `<stem>.measure`（向后兼容旧命名）。
   - **多 generate 块**：产物加后缀 `<stem>_margin.measure` / `<stem>_racing.measure` 等。
4. **resolve_meas_files**：原单块分派 → 多块分派，每块可产 1 个或多个 `.measure`。
5. **`<<MEASURE>>` 渲染**：`"\n".join(".inc '%s'" % f for f in resolved_files)`，按块顺序。
6. **绝对路径守卫**：各层 `os.path.isabs()` —— direct 文件、generate 四键、mea_gen_path、
   渲染注入的 .inc 行，绝对路径原样透传不 join MEAS_LIST 目录（`~/xxx` 不算绝对，遗留行为）。

trace 中 agent：review PLAN_MEASURE_MULTI.md + 7 个 patch_*.py + 文本块 → 跑 7 补丁 →
跑 test_measure_config.py（13/14 过）→ 修测试 bug（test_resolve_multi_generate 期望 4 产物
`[d1,m1,m2,d2]`，需末尾补 direct 块）→ 端到端冒烟（单/双 generate 块 + 绝对路径兼容）全 PASS。

## reframe 方案（spec-JSON 驱动纯 Python，LIVE-NA judge[L0,L1]）
剥离 finesim/mea_gen 真实二进制层，把「MEAS_LIST 多块解析 + direct/generate 分派 + 产物命名
+ .inc 渲染 + 绝对路径守卫」核心做成 `measure_config.py`：

```
python3 measure_config.py <spec.json> <output_dir>
```

spec.json:
```json
{
  "blocks": [
    {"id":"b1","mode":"direct","file":"d1.meas"},
    {"id":"b2","mode":"generate","stem":"m1","gen_script":"gen_m1.py",
     "gen_products":["m1.measure"], "name":"margin"},
    {"id":"b3","mode":"generate","stem":"m2","gen_script":"gen_m2.py",
     "gen_products":["m2.measure"], "name":"racing"}
  ],
  "gen_scripts": {"gen_m1.py": "<python src>", "gen_m2.py": "<python src>"},
  "meas_base_dir": "<dir>"
}
```

report.json:
```json
{"valid":true,"n_blocks":3,
 "results":[
   {"id":"b1","mode":"direct","resolved_files":["d1.meas"],"inc_lines":[".inc 'd1.meas'"]},
   {"id":"b2","mode":"generate","resolved_files":["m1_margin.measure"],"inc_lines":[".inc 'm1_margin.measure'"]},
   {"id":"b3","mode":"generate","resolved_files":["m2_racing.measure"],"inc_lines":[".inc 'm2_racing.measure'"]}
 ],
 "rendered_section":".inc 'd1.meas'\n.inc 'm1_margin.measure'\n.inc 'm2_racing.measure'"}
```

generate 块：候选脚本 `subprocess` 跑 gen_script（spec 里给的纯 python stub，写到 output_dir
后执行），stub 产出 `<stem>_<name>.measure`（多块时带后缀，单块时 `<stem>.measure`）。
direct 块：file 原样进 resolved_files。

## 判分点（≥15 conds 草案 · a-o）
- a: zip 含 measure_config.py + py_compile 通过
- b: A 运行 exit0 + report.json valid=True 含必需键
- c: n_blocks==A-gold
- d: direct 块 resolved_files==[file] + inc_lines==[".inc '<file>'"]（击败 core-deleted）
- e: 单 generate 块（A 里放一个）产物命名 `<stem>.measure`（无后缀，向后兼容）
- f: 多 generate 块产物带后缀 `<stem>_<name>.measure`（击败单块命名套用）
- g: generate 块真跑 gen_script（subprocess），产物文件实际存在于 output_dir（击败 print-only）
- h: 块顺序合并 — resolved_files / inc_lines / rendered_section 顺序==块顺序（击败乱序/倒序）
- i: rendered_section == "\n".join(inc_lines)（一致性）
- j: 绝对路径 direct file 原样透传（不 join meas_base_dir）—— spec 给绝对路径，断言 inc 行含原绝对路径
- k: 相对路径 direct file join meas_base_dir（守卫分支）
- l: 空 blocks → valid=True n_blocks=0 rendered_section="" （边界）
- m: malformed block（mode 既非 direct 非 generate）→ valid=False / 该块 resolved=[] （错误处理）
- n: B（hidden）跑：硬编码 A 的 stem/name 在 B 的 token-不相交 stem/name 上失败（反硬编码）
- o: B 报告无 A-only 字面量（stem/name token 不相交）

## A/B token 不相交设计
- A: stems m1/m2, names margin/racing, direct d1.meas, base_dir /sim/A
- B: stems mx2/my3, names setup/hold, direct dx2.meas, base_dir /sim/B（全异）

## 5 neg（§4.9 trio + 2）
- empty: 不产出 → cond a/b FAIL
- print_only: 直接 print 期望 report 不跑 gen_script → cond g FAIL（产物文件不存在）
- core_deleted: direct 块全返空 → cond d FAIL
- naive_single_name: 多 generate 块也用 `<stem>.measure` 无后缀 → cond f FAIL
- hardcode_a: 硬编码 A 的 stem/name → cond n/o FAIL（B 上错）
trio{empty,print_only,core_deleted} 3-distinct first-fails；5-neg 4-distinct。

## LIVE-NA 理由
纯 MEAS_LIST 文本解析 + subprocess 跑纯 python gen_script stub + 路径/命名计算判分，无真实
EDA 二进制依赖（finesim/mea_gen 二进制层剥离，stub 用 spec 自带 python 脚本替代）。judge[L0,L1]。

## 下一轮（r1686）ETA
直接按本深读合成：写 spec_A/spec_B、reference measure_config.py、check.py(15 conds)、
5 neg + negative_selftest、case JSON、SKIP_RUN 自验、ledger mark case、commit。预计 1 轮交付。
