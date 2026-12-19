# 深读 · 1796202913055_k6rcw · netlist-cell-replace (fullchip Verilog 网表 cell 同步)

- trace: `/home/sijialv/.cline/data/sessions/1796202913055_k6rcw/1796202913055_k6rcw.messages.json` (sijialv @ hfeg0plg49, 497KB, 112 msgs, Dec 2 2026)
- 域: digital (Verilog 网表 / 整芯片 cell 同步), post-Nov30 scan fresh (Dec 2 新生, 041358 scan 之后)
- cross-ref 全 4 shard 台账: unclaimed → r1898 claim
- 选用理由: 干净 produce, 用户意图明确(block→fullchip 网表同步), sijialv 是已知高产用户(r1868 nknc2 / r1869 z0did 均同用户), A 域标准池 041358 枯竭后 Dec1-3 fresh probe 破池候选

## trace 流 (核心 produce: msg 0–75; skill 迭代 meta: msg 76–111, 本 case 不取)

**U@0** (netlist-cell-replace skill 触发): 把新抽取的 block 网表(`C_WrApShiftsubNew` 顶层, Dec2, 2036 行/14 module)同步进 fullchip 网表(`WOWTOP_1C2A` 顶层, Nov30, 724338 行/3854 module): 替换 module 定义、插入 fullchip 缺失的新增子 cell、适配实例化处端口变化、逐级向上找新增 input 信号源。终点=产出一个新 fullchip 文件(原文件不动)。
- A 探路径: `/proj/drvqa/...` → `/rundata/drvqa/...` remap, lvsijia→lhtian symlink。block=`V0_C_WrApShiftsubNew_2026Dec2.170506/netlist`, fullchip=`V0_WOWTOP_1C2A_2026Nov30.161017/netlist`。
- A 写 analyze_v2.py (python-runner, /home/sijialv 可写): Stage1+2 解析两网表 module 定义(line@name) + 逐 module diff。block 14 module vs fullchip。
- 结果: 11 identical; `C_WrAp64TCounter_edit` 100 行同长 4 行差 = **假差异**(仅 inout `inh_vbn`/`inh_vcc` 声明顺序, named connection 下等价 → leave); `C_WrApShiftsubNew` 588 行差 = **substantive**(端口集合新旧完全一致, 纯内部逻辑变 → replace body); `C_WrApWRshift_edit` block 有 fullchip 无 = **new_insert**(820 行, 旧 fullchip 用 `C_WrApWRshiftNew`)。
- A 写 detail_diff_v2.py 提取 DIFFERENT module 的端口表+全 diff: 确认 `C_WrApShiftsubNew` 端口新旧一致(无增删/无方向变) → 实例化处免适配、无新增 input 悬空。
- A 写 verify_v3.py: `C_WrApShiftsubNew` 在 fullchip 实例化点(line 421764 等, 2 处)端口连接; `C_WrApWRshift_edit` 内部引用的子 cell(ffsqLVx1/aoi21LVx1/invLVx1 等)在 fullchip 出现成百上千次但 **无 module 定义** = **标准单元库 primitive(外部解析)**, 不需插入 → 唯一需插入的就是 `C_WrApWRshift_edit` 自身。
- A 写 bounds.py 定边界: fullchip `C_WrApShiftsubNew` 旧 region=420582..421235(1 份); `C_WrApWRshift_edit` fullchip 出现 0 次; block 新 `C_WrApWRshift_edit`=104..933, 新 `C_WrApShiftsubNew`=1376..2034。
- **U@57** 「先不改，先给我输出不同」→ A 输出四类 diff 结论表 + 端口变化表 + 修改方案(替换/插入/不动 + 行号级 + 遗留决策项) + 输出位置说明(/proj 只读→写到可写目录)。
- **U@59** 「帮我在可写目录生成新的 fullchip 文件，新增 C_WrApWRshift_edit，替换 C_WrApShiftsubNew」→ A 写 transform.py: 先 `cp` 原文件备份到 /home/sijialv/netlistfullchip.bak-20261202, 再拼装 new_fullchip = keep_before + new_wrshift + new_shiftsub + keep_after。首次 off-by-one(block 起始 1376→1375)失败, 修边界后 exit0: 写 `/home/sijialv/netlistfullchip.new` 725173 行(= 724338 − 654 旧 + 830 插入 + 659 新替换)。
- A 写 verify_final.py Stage5 验收: ① module count new=3855=orig+1 PASS ② module/endmodule 配对平衡 ③ `C_WrApWRshift_edit` 在新文件 def 1 处 ④ `C_WrApShiftsubNew` 新文件 body==block body(逐行)≠old ⑤ 11 identical module 逐字节不变 ⑥ `C_WrAp64TCounter_edit` 新文件==fullchip 旧版(未替换) ⑦ 标准单元 primitive 未被新增 def。全 PASS。
- A 写 confirm_inst.py: 两实例化点 `.MR70OP1` 仍连接, 无悬空 input。
- **U@75** A 交付总结: 新 fullchip(`/home/sijialv/netlistfullchip.new`)+备份+原文件不动+替换范围表+实例化适配说明。
- (msg 76–111: skill-creator 优化 netlist-cell-replace SKILL.md, 把"先输出对比与方案、确认后再写文件"固化为阶段 4 强制门槛 + 可写目录约束 + 标准单元不插入 + 端口一致免适配。**本 case 不取此 subtask**, 1-trace-1-case。)

## 抽象 (核心意图 → 可复用 CLI)

真实 `/rundata/drvqa/...` 生产路径不可沙箱 + 724338 行全量网表无法沙箱复现 → 把核心意图(两 Verilog 网表 module 级 diff 分类 + body 替换 + 新 cell 插入 + 实例化/悬空/标准单元验证)抽成可复用 CLI `netlist_cell_replace.py <bundle_root> <out_dir>`:
- 输入: bundle_root 含 `block.v`(新抽取 block 网表) + `fullchip.v`(整芯片 fullchip 网表)
- 输出: `new_fullchip.v`(新 fullchip, 原 fullchip 不动) + `report.json`(diff 分类 + 修改方案 + 验证事实)
- 行为: ① 解析两网表所有 module 定义(name@line 区间) ② 逐 module 四类分类: identical/fake_diff(同长少行差且端口集一致)/substantive(端口集一致但 body 差)/new_insert(block 有 fullchip 无) ③ 标准单元(primitive, fullchip 引用但无 def)识别不插 ④ 生成 new_fullchip: 替换 substantive module body(用 block 版)、插入 new_insert module、identical/fake_diff 保持 fullchip 版不动 ⑤ 验证: module 计数、配对平衡、实例化点端口全连接无悬空、primitive 未新增 def ⑥ report.json 记全部分类+动作+行号+验证结论

## 自包含 bundle 设计 (B 档 synthesized)

**bundle A (可见)**: block_a.v(~45 行, 6 module: 3 identical + 1 fake_diff + 1 substantive[顶层 TOP_A] + 1 new_insert) + fullchip_a.v(~70 行: 5 module[旧 TOP_A + fake_diff + 3 identical] + 顶层 CHIP_A 实例化 TOP_A + 若干 primitive 引用[无 def] + 缺 new_insert) + prompt.txt(真实场景叙述: sijialv/Dec2/drvqa, 真实路径作背景 + 附件指引) + house_style_ref.md(skill 要点: 四类分类规则/标准单元不插/端口一致免适配/原文件不动/可写目录输出)。
- TOP_A: substantive(端口新旧一致, 内部逻辑变, 如 counter 宽度 8→16)
- INS_A: new_insert(block 有 fullchip 无, 820 行缩影成 ~12 行)
- FAKE_A: fake_diff(仅 inout 声明顺序差)
- ID1/ID2/ID3: identical
- primitive: `ffsqLVx1`/`invLVx1`/`aoi21LVx1` 引用无 def

**bundle B (隐藏)**: 结构全不同——block_b.v + fullchip_b.v: 顶层 TOP_B(substantive, 端口一致内部变, counter 16→32) + new_insert INS_B1(2 个新子 cell, 非 1 个) + fake_diff FAKE_B(端口顺序差) + 4 identical + 顶层 CHIP_B 实例化 TOP_B(2 处) + primitive `nand2LVx1`/`bufLVx1`。module 数/名称/counter 宽度/new_insert 数/primitive 全不同。

## check 设计 (≥8 独立条件, 实际 ~16, 数据驱动 + 反硬编码 K 注入)

check() unzip→找 netlist_cell_replace.py→py_compile→读隐藏 bundle_b→跑生成器→独立解析 new_fullchip_b.v + report.json:
1. zip 合法含 netlist_cell_replace.py
2. py_compile 通过
3. 隐藏 bundle_b 存在(block_b.v+fullchip_b.v)
4. 候选在 B 上 exit0 产 new_fullchip.v+report.json
5. report.json 必需顶层键齐全(top_cell_block/top_cell_fullchip/modules/new_fullchip_line_count/module_count_orig/module_count_new/instantiation_sites/dangling_inputs/standard_cell_primitives)
6. module_count_new==check 独立从 new_fullchip `module`/`endmodule` 复算(数据驱动)
7. substantive module(TOP_B) 新文件 body==block_b 版(独立区间提取逐行比较) AND !=old fullchip_b 版
8. new_insert module(INS_B1 x2) 在 new_fullchip def 各 1 处(独立 grep 计数)
9. identical module 抽样(ID1_b)新文件==fullchip_b 逐字节(独立区间比较)
10. fake_diff module(FAKE_B) 新文件==fullchip_b 版(未替换, 独立区间比较)
11. 实例化点 TOP_B 的实例端口全连接(无空 `()`, 独立 parse)
12. dangling_inputs==[] (无悬空)
13. standard_cell_primitives 未新增 def(new module def 数==仅 new_insert 数, 独立计数)
14. **反硬编码 K 注入闸门**: K=3/5/7 往 block_b 副本追加 K 个 fresh new_insert module(独立命名 INS_BK_*), 候选须全插入 → module_count_new==orig+原 new_insert 数+K, 且 K 个新 module 全在 new_fullchip def(击穿硬编码 A 形状的 negative)
15. 确定性: 两次运行 byte-identical
16. 错误处理: bundle_root 不存在/bad → 非零退出

check 自带独立 Verilog module 区间 parser(str split + 行扫描, 与 ref 的 regex 策略不同)。K 注入击穿硬编码: hardcode_a 因 B 的 new_insert 数(2)≠A(1) 败; delete_core 因丢插入 new_insert def 数 0≠2 败; noop_print 因无 new_fullchip.v 败; empty 因无脚本败。

## 4 negative
- empty: 空 zip 无脚本
- noop_print: 印固定 A 串, 不产 new_fullchip.v/report.json
- hardcode_a: 跑但硬编码 A 的 module 形状(1 new_insert/counter 8→16), B 上 new_insert 数错+TOP_B body 用错版
- delete_core: 跑但删 new_insert 插入步骤, B 上 new_insert def 数 0≠2

## 自验计划 (next round)
- ref netlist_cell_replace.py 在 A+B 上跑: report.json 全分类正确, new_fullchip 验证全 PASS, check() embedded self-check True
- 4 negative 全 FAIL, negative_selftest ALL_GOOD
- SKIP_RUN=1 eval/run_one.sh 框架接受(workdir clean, check.py 未泄, build_jsonl A+1)
- k_check==k_rationale==16>=8, judge_layers=[L0,L1]

## 状态
- r1898: DEBT 1 deepread 未合成 (本轮 fresh-probe 破池 + 深读 k6rcw 完整流+蓝图落盘, 合成让位 40min 硬预算)。ETA: r1899 单轮闭环合成(蓝图已完整, 直接造 bundle+ref+check)。
- task_id 预定: NetlistCellReplaceProduce-001, digital L1, B 档 synthesized
