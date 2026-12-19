# deepread — 1794312025705_ct2d5 (PortClsFix)

- session: `1794312025705_ct2d5`
- user / host: wellesc @ hfeg0plg17
- match_count: 211, domain: digital (shard A)
- 真实流水线: `/home/wellesc/VerilogLibVerifiy/c_VeriligLibVerifier_Script_1.0/verify_cell.py` (1702 行)
- trace 文件: `ct2d5.messages.json` (761KB, 206 msgs), scp 到 .75 workdir 解析
- case: `EDA-Eval-DesignFlow-PortClsFix-001` (digital, L1, B 档 synthesized)

## trace 要点

用户纠正 3 个标准单元的端口分类（端口分类错 → 下游 TB emitter 互补对漏绑 / 数据总线被当 oneHot 驱动 → 自校验 TB 挂）:

1. **DQSM1Count_mxi3IOLVx1**: `Din0/Din1/Din2` 是数据总线（独立驱动），不是 oneHot；`Sel0B/Sel0D`、`Sel1B/Sel1D`、`Sel2B/Sel2D` 是 B/D 同 stem 互补对（`assign Sel0D = ~Sel0B;`）。
2. **D_rsoai21oai21_DQSInputC**: `In0/In1/In2/In3` 独立数据，不是 oneHot。
3. **D_mxi9_Ca32CntFifoUnitNewDataSelCVPS_cvps**: `Din0~Din8` 独立数据；`ClkOuti/ClkOutiN` 是总线级（width=9）N 后缀互补对。

助手修 `verify_cell.py` `gen_tb`:
- `nonclock_comp` 检测（@751-767）原只认 N/B 后缀 + 裸 base（En/EnN、Sel/SelB），加 B/D 同 stem 检测（去尾 B/D 后 stem 相同）。
- `oneHot` 检测（@768-795）原把凡 stem+数字 ≥2 成员的都归组，加数据总线排除（Din/In/Data/Input 前缀）。

## verify_cell.py 关键行（真实参考）

- `get_ports` @69, `is_rail` @120, `is_clock` @131
- `gen_tb` @686
- nonclock_comp 检测 @751-767
- oneHot 检测 @768-795
- clock_comp @805-829
- comp assign 发射 @931-947

## 物化决策

deliverable = 改私有 `verify_cell.py` → INFEASIBLE（私有路径不可达 + 1702 行耦合太重）→ B 档合成: `tb_gen.py` 里只保留 `classify_ports` + `is_clock` 两个函数（剥离 1702 行无关 TB 发射/SPICE 模板），把两个 bug 原样植入，让 SUT 修 `classify_ports`。

- A 集（可见）= trace 的 3 个真实单元 + 2 个补充（oneHot + N 后缀互补），5 cell。
- 隐藏 B 集 = 6 cell，**完全不同 stem/位宽/成员数**: Cfg0B/Cfg0D（B/D 同 stem 非 Sel）、Data0-2（数据总线非 Din）、In0-4（5 宽非 4）、Din0-11（12 宽非 9）、Qbus/QbusN（width=12 总线互补 非 ClkOuti）、Mux1-4（oneHot 非 Switch）、En/EnN（N 后缀非 Sel）、Mode1-3（oneHot 非 Switch/Mux）、D_mxi11_MixedPortCls（一单元混测 comp+oneHot+data-bus）。
- 独立 oracle: check.py 不导入 reference，直接比对手写 `expected` 字段（cells_*.json 里），共享解析 bug 无法自我掩盖。
- k_check=13 断言: zip 内容 / py_compile / 导入 / 每 B cell 一条 comp 或 independent 或 oneHot 精确匹配 / 跨输入 A 守卫 / 3-seed 端口乱序确定性。
- 负样本 3: naive_stub（全返空）/ print_only（print 但返空）/ delete_core（删 comp 检测，只留 buggy oneHot）。全 FAIL，NEG_RC=0。

## self-verify

- ref `tb_gen_fixed.py` 在 A+B 共 11 cell 上分类全对；check.py selftest 13/13 PASS。
- buggy `tb_gen.py` 在 9/11 cell 上错（2 个 oneHot-only cell 碰巧对）→ 证明 bug 真实。
- negative_selftest: 3/3 negatives FAIL，NEG_RC=0。
- framework SKIP_RUN=1: case 入 shard A build (580 case)，workdir leak 自检通过（无 check.py/reference/hidden 泄漏）。

## 覆盖

covered 593 → 594. scan=041358 SAME_LATEST.
