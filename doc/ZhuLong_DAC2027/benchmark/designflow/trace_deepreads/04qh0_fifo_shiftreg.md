# Deepread: 1788921250887_04qh0 (junxu @ hfeg0pjn200, mc=222)

## Real task (verbatim user inputs)
- `[0]` `~/.cline/skills/block-design/SKILL.md` — 参考这份 skill 在 `cli_test_lib` 中构建一个 **3 深度 8 位宽的 FIFO**，skill 中的相对路径按 SKILL.md 本身解析。
- `[33]` 电压域使用 **vdd2c**，其他按推荐值。
- `[37]` `A`（采纳推荐 power_mapping）。

## Skill chain
- `block-design/SKILL.md` → 依赖 `virtuoso-cli/SKILL.md` + `grilling/SKILL.md`。
- 流程：read skill → 探索环境 → grilling(逐个 frontier 提问) → 放置表 → 写 build → 增量 check()。

## 环境 / 库
- 目标库 `cli_test_lib`（已存在，4 cells）。标准单元库 **`stdcells_am`**。
- 关键单元（真实 pin 布局）：
  - `mx2x1` 2:1 mux, pins `A0(0,0) A1(0,0.25) S(0.3125,0.375) SN(0.4375,0.375) Y(0.75,0.125)`, size 0.99×0.59
  - `ffrqx1` DFF async-low reset, pins `D(0,0.5) Ck(0,0.25) CkN(0,0) RN(0.375,-0.25) Q(0.75,0.5)`, size 0.93×0.98
  - `and2x1 / nor2x1 / xor2x1 / invx1 / bufx1` 标准门
- grid pitch: x-step=3, y-step=4。
- 电压域 vdd2c 惯例：`power_mapping={"vcc":"vdd2c","vbp":"vbp2c"}`，vss→vss!、vbn→vbn! 默认。

## 最终设计 `fifo_3x8`（架构 A：移位寄存器直通式）
- 3 级流水线寄存器，8 位宽。vector instance `Iff<7:0>` 折叠 8 位。
- 接口：`CLK RSTN SHIFT DIN<7:0>` / `DOUT<7:0> EMPTY FULL`。
- 每位每级 = `mx2x1`（SHIFT=1 取新数据/上一级 Q，SHIFT=0 取本级反馈）+ `ffrqx1`。
- 2 位饱和递增计数器 → `EMPTY`(occ==0) / `FULL`(occ==3)。
- CLK 经 `invx1` → CLKN；RSTN→所有 FF RN（connect_by_name 多扇出）。
- 放置表 x∈{6,9,12,15,18,21}, y=10（数据通路）；控制逻辑 y=14。

## 综合化重映射（L1-offline self-contained，B-grade）
私有 `cli_test_lib` + pyAether headless 不可稳定复刻 `dbCheckAndSaveDesign` → 按r1979/r1981 先例做 L1-offline 自包含重映射：
- 保留核心架构：**shift-register pass-through FIFO**（depth 级 × width 位 mux+dff）+ **饱和占用计数器**(EMPTY/FULL) + vdd2c 电压域。
- 简化 cell pin 集（mux2: A0/A1/S/Y；dffr: D/CK/RN/Q；and2/nor2/xor2/inv）——去掉 SN/CkN 以利离线 cycle-accurate 验证；命名约定 `<func><xN>`。
- 交付 `build_fifo.py` 读 stdcells.json+spec.json，综合 2 个子电路 `fifo_dp`(datapath)+`fifo_ctrl`(counter) 的 CDL，cycle-accurate 自验证。
- **区别于 r1981** FifoSchemBuild-001：r1981 是纯组合(decoder/mux/comparator 真值表)；r1982 是**时序**（FF 移位寄存器 + 计数器，cycle sim 验证）。
- A=depth3 width8 vdd2c x1（忠实 trace 实参）；B(hidden)=depth4 width4 vdd3c x2（反硬编码，counter 位宽 2→3，FULL 译码 depth-dependent）。

## 验证策略（≥8 断言）
structural（mux/dff 计数、cell⊆lib、pin-net 完整）+ cycle sim datapath（DOUT=DIN 延 depth 拍）+ cycle sim counter（reset→EMPTY，depth 拍 SHIFT→FULL，SHIFT=0 保持）+ FIFO 清单 + A/B 反硬编码（x1 vs x2 单元名不相交、计数不等）+ 3-seed 确定性。
