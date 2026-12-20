# Deepread: 1796027638370_rpgtg — SpyGlass Lint Waiver File Generation

- user: e0049233 @ hfeg0plg11, mc=22, 38 msgs
- domain: verification (RTL lint)
- sibling: 1796024297039_vba9r (same user/path/task, parked as CROSS_TRACE_DUP)

## 用户意图（逐字）
- U#0: `/proj/lacaa/V0/workdir/yangxiu/pwa/LINT/top_earlgrey/lint/all_out/v1.0_Latest/report/lint.rpt 根据lint rpt分析lint error的原因`
- U#14: `1710条的error可以waive多少条`
- U#16: `可直接 waiver 的 error（1695 条）按照如下格式产生waivefile，并放在这个路径：/home/e0049233/  waive的格式如下：waive_violation -add {SgTclWaive} -tag {COM_OPT010} -msg {'link_library' has not been set.} -user "caterr" -comment "tryrun"`
- U#22: `为什么使用了waiver还有八百多个error`
- U#28: `list出来不能waive的15条`

## 工具链
- read lint.rpt → 解析 tag 分布 → 分类 waiveable/non-waiveable → editor 写 waive_lint_error.scr → read_files 验证 → v2 加强版(-goal/-msg {*}/-ML base tag) → lint_b_level.py 提取 15 条 Level-B

## SpyGlass lint.rpt 格式（从 lint_b_level.py 还原）
```
Tag : <TAG>
FileName : <file>
LineNumber : <n>
MessageContent : <msg>
Module : <module>
Statement : <stmt>
```
每个 violation 一个 block，block 间用空行/分隔。parser 按 `^Tag\s*:\s*(\S+)` 分组。

## 分类（trace agent 的 EDA 域知识）
**Level-A waiveable（1695 条，14 tag）**：style/threshold/naming/idiom，非功能问题
- LogicDepth(906): 寄存器回读 mux 深度超 Delaymax 阈值
- NoExprInPort-ML(280): 端口连接内联表达式
- SelfAssignment-ML(166): unused_* sink / 自异或
- STARC05-2.10.3.2c(94): 运算位宽不匹配
- STARC05-2.7.2.3(85): case 空语句
- W193(84): 空语句
- STARC05-1.1.1.3(43): 保留字命名
- W175(20): 参数未使用
- STARC05-2.10.6.6(7): 多算术算子
- STARC05-2.1.2.4(4): 设计内 task
- STARC05-2.10.1.6(3): x/z 常量
- STARC05-1.1.1.5(1): case-variant 名
- STARC05-2.3.4.2(1): initial 构造
- OneModule-ML(1): 多 module

**Level-B non-waiveable（15 条，7 tag）**：潜在真 bug，需人工核实
- UndrivenInTerm-ML(4): 输入未驱动
- UndrivenOutPort-ML(2): 输出端口未驱动
- W495(1)
- NonConstReset-ML(1): 非常数复位
- STARC05-1.3.1.7(2)
- STARC05-2.3.6.1(3)
- STARC05-2.9.1.2b(2)

## 关键智力点（deliverable 须复现）
1. **tag-level waiver 而非 per-message**：同一 Tag 下 message 带不同文件名/行列/层级，只 waive 某具体 msg 会漏变体；tag 级 waiver 覆盖所有变体
2. **-msg {*} 通配**：metric/structural 规则（LogicDepth）带 per-path message，tag+wildcard 确保匹配
3. **-ML tag 同时覆盖 base tag**：NoExprInPort-ML → 也发 NoExprInPort（防 multiline 变体漏报）
4. **分类启发式**：Undriven*/NonConstReset* → 真 bug 不 waive；其余 style/threshold → waive
5. **-user/-comment 字段**：每条 waiver 带 user 和 comment（reason）

## waive 命令格式（用户指定）
```
waive_violation -add {SgTclWaive} -tag {<TAG>} -msg {*} -user "<user>" -comment "<reason>"
```
v2 加强：加 `-goal {lint_rtl}`，-ML tag 补 base tag 行，LogicDepth 双保险（-rule {STRUCTURAL_CHECK/LogicDepth}）

## B 档离线化
- 生产路径 /proj/lacaa/... 在 .75 上 Permission denied（e0031982 不可读）
- 附件 lint_A.rpt 按真实 SpyGlass 报告 block 结构忠实重建（Tag/FileName/LineNumber/MessageContent/Module/Statement），tag 名/计数/消息按 trace 比例缩放
- prompt 内诚实披露

## DISTINCT vs 存量 e0049233 case
- PtSessionAllCellReportProduce-001(3u2bm): PT all-cell report TCL 生成器
- GatedClkEpinTieReportProduce-001(qapjv): gated_clk E-pin-tie0 Python netlist 分析器
- 本 case: SpyGlass lint report → waiver file 生成器（lint 域，全新主题）
