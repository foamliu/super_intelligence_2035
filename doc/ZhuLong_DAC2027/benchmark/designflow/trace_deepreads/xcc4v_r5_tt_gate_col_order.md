# trace_deepread: 1795402135308_xcc4v — sim-sp-gen R5 真值表门控列序修复

- **trace**: tongni@hfeg0plg65 (10.129.2.10 别名 hfeg0plg65), session 1795402135308_xcc4v, 2026-11-23, 79 msgs / 343KB
- **fresh pool**: fresh_B_spice_r1629.tsv, spice_sum=125 (netlist:187/hspice:125/analog:96/schematic:87), dom=0.248, vdom=0.008
- **skill**: sim-sp-gen (testbench netlist → HSPICE/FineSim .sp 生成 + R1-R6 静态检查 + R5 功能报告)

## 两个子任务

### Task1 (msgs 0-24) — GOLD produce 料: R5 真值表门控列序修复
- user msg[0] 上下文: 「需要修复 `r5_functional_report.py` 的真值表渲染逻辑，将 `PwrOn3` 这类门控信号移到最后一列。」
- user msg[1]: 「把 sim-sp-gen 的 skill 也更新一下，以后报告按照这个格式」
- assistant 动作:
  1. 读 SKILL.md R5 段(行 320-370) 定位真值表渲染约束
  2. editor 改 SKILL.md: 新增第 5 条「真值表变量列序规范」— `pwron*`/`PwrOn*` 类门控信号强制排在**最后一列**(其余变量按原序在前), 使 `PwrOn=0 ⇒ 输出=0` 规律一目了然
  3. editor 改元数据「最后更新 → 2026-11-23(㉖ R5 真值表 pwron* 列强制排在最后一列)」
  4. editor 改 R5 验收项: 新增 `[ ] 真值表列序：pwron*/PwrOn* 排在最后一列`
  5. msg[24] 总结: `scripts/r5_functional_report.py | 真值表渲染时，pwron*/PwrOn* 类变量强制排到最后一列` + 效果对比(之前 PwrOn3 夹在 ShftTrim 中间 → 之后 PwrOn3 末列)
- **核心行为**: 变量按表达式首次出现序收集 → 拆门控(pwron* 前缀, 大小写不敏感)/非门控 → 列序 = 非门控(首次序) ++ 门控(首次序) → 即便门控信号在表达式首位也是表末列

### Task2 (msgs 25-78) — flow-driving, 不 portable: R1-R6 报告生成 + 落盘命名
- user msg[25]: sim-sp-gen skill 调用, 给 netlist `/proj/dscqa/V0/.../dscqa_analog_AG_VisoRef_schematic.netlist` 跑 R1-R6
- assistant: run_netlist_checks.py 生成报告 → 落盘 `*_r1r2r3r4r5r6_report.txt` (490KB)
- user msg[36]: 「报告放到这个路径下 /proj/dscqa/V0/simdir/hspice/tongni/000_AI_Check/」
- user msg[63]: 「按照命名规则放到新的文件夹」→ 建 `AG_VisoRef_R1R6/` 子目录(对齐 AG_Vad2Ref_R1R6/AG_VblhPdnRefM5_R1R6 命名)
- user msg[73]: 第二个 netlist `AG_VisoLTClpRef` 同样流程
- 中间踩坑: copy_report.py 硬编码旧逻辑 → 改 copy_r1r6_report.py 为通用传参(src,dst); shell-runner profile 需 .sh → 用 python-runner
- **不可 portable**: 依赖 /proj/dscqa/V0/ 生产网表 + run_netlist_checks.py(1686行 parser) + 报告落盘路径约定; 非 self-contained

## 与同 skill 其他 case 的关系
- **R5FoldExprMintermProduce-001** (0ih7a, r1637): 同 r5_functional_report.py, 但改的是「表达式折行(_fold_expr) + 真值表 minterm 分档(≤3 全表/>3 minterm/>32 截断)」
- **本 case (xcc4v Task1)**: 只改「真值表列序(门控信号末尾)」, 不涉折行/minterm 截断
- 两 case 子任务正交, check.py 断言集合不相交(列序 vs 折行/minterm), 已在 metadata 声明 subtask_id + sibling_cases

## 分叉发现
- 无: xcc4v Task1 的列序修复是纯渲染层逻辑, 不依赖 host 现网文件演化(不像 0ih7a 的 ≤5/>5 分叉), 可直接 faithful 重构为 stdlib 工具

## 合成计划 (已兑现 r1639)
- reframe 为 produce 便携自包含工具 `tt_render.py` (仅 stdlib): 读 JSON{expressions:[{output,expr}]} → 解析布尔表达式(& | ! 括号 + 变量标识符) → 按首次出现序收集变量 → 拆门控(pwron 前缀,大小写不敏感)/非门控 → 列序=非门控++门控 → 渲染 2^N 全表(首列 MSB 二进制计数序) + 输出列求值
- A(可见)= tt_render_original.py(bug:列序=首次序,门控不后移) + spec_A.md + task_brief_A.md + expr_A.json(DisStd/EnOut/ClkGate, PwrOn1-4)
- B(hidden, embedded in check.py)= DrvEn/LatchQ/MuxY, 门控 Pwron0/PwrOn5/PWron_Clk/pwron_Ld/pwron_Sel/PwrOn2, 非门控 Ctrl/Mode_1/Mode_0/D/Enb/S1/S0/A/B — anti-hardcode 全不同
- 10 cond: 表块/门控末尾/非门控序/门控序/列数/行数2^N/行求值(独立oracle)/表头一致+计数序/3-seed列表序稳定/多门控全后移
- 3 neg: empty→c1 / core_removed(原buggy)→c2 / wrong_eval(列序对但输出=首列值)→c7
- case_id: EDA-Eval-DesignFlow-TtGateColOrderProduce-001, spice_sim [L0,L1], check_sha=cdaa7c75223747dcf0ce0ec569e1259a7090f9d08928ed23470e8e967f18939e/13728
