# trace_deepread: 1794812159537_exhq3 — dsgao SPF post-DUT leaf-subckt swap

- **user/host**: dsgao @ hfhds206
- **match_count**: 140 (keywords: drc:1583; netlist:1258; schematic:388; pex:74; mosfet:63; synopsys:42; lvs:29; analog:15)
- **session**: 128 msgs (65 user / 63 assistant), 704 KB
- **domain**: physical_verify (PEX / post-layout SPF netlist manipulation)
- **case**: EDA-Eval-DesignFlow-SpfPostDutLeafResolve-001 (L1, k12)

## 用户真实意图演变

1. **msg[0]** 初始问：能否把顶层网表 `R_XdecGap_35p5.spf_RCC` 里 `drcpa_array/R_SaCtrol_sub_UV_normal` 模块的 spf 替换成 `_iso` 版本的 spf (`R_SaCtrol_sub_UV_normal_iso.spf.TYP_98_RCC`) 来仿真。
2. agent 深查发现顶层是**全扁平** StarRC DSPF（850 万行，41360 net，单 `.SUBCKT`），子模块寄生已打平进去。
3. **msg[38]** 用户转向：检查 ALPS 后仿日志 `full_testbench_far_spicehd.log` 是否真把 `_iso.spf` 吃进去。
4. agent 关键诊断：finesim `Reading Netlist` 确实读入 spf，但 elaboration 出来是 schematic 级（MOS 854 / R 34 / C 2705），而 spf 本体有 62520 R / 87807 C / 509 net ⇒ **寄生没进电路**，spf 只被解析未实例化。
5. **msg[60]** 用户明确：要做这个 block 的**前后仿真对比**。
6. agent 给出方案：同一 bench，post 只换 DUT——把 schematic 网表换成 `X0 <73端口> R_SaCtrol_sub_UV_normal_iso` + `.include` spf 的 include 文件。
7. **msg[88]** 用户定方案：保持现有 `full_testbench_far_spicehd.sp` 不变，post 只换 DUT 那行。
8. agent 生成 `post_dut_inc.net`（X0 实例 + `.GLOBAL` 电源 + `.include` spf）+ `post_full_testbench_far_spicehd.sp`（原 bench 第 120 行 DUT include 换掉）。
9. **msg[100]** 用户报错：post 日志全是错。agent 读日志 → `ERROR! no reference ckt switch_open/switch_close`。根因：spf 用 `X` 实例引用了 `switch_open`(26) / `switch_close`(23) 两个理想开关叶子子电路，它们的 `.SUBCKT` 定义只在 schematic 网表里；post 把 schematic 换成 spf，这些定义一起没了。
10. agent 把两个 switch 定义补进 `post_dut_inc.net` 重跑。
11. **msg[116]** 用户报仍有错 → `no reference ckt brknet`。同根因，`brknet`（断网电阻 `.SUBCKT brknet PLUS MINUS r=1m`）也是只在 schematic 定义、spf 引用。agent 再补 `brknet`。提示后面可能还有 `brknetM1/brknetM3` 等。

## 可铸造子任务（已合成）

**SPF post-DUT leaf-subckt 自动解析工具**：把 agent 手工「补 switch → 补 brknet → 再补…」的反复过程抽象成一个 stdlib CLI，自动扫 SPF `X` 实例行找出「被引用但 SPF 未定义」的叶子子电路，从 schematic 网表里逐个原样提取 `.SUBCKT...ENDS`，拼出 self-contained 的 post DUT include 文件。

- 输入：schematic 网表（定义 block + 叶子子电路）+ SPF（定义 block 寄生 + 引用叶子子电路）+ block 名 + globals
- 输出：`.GLOBAL` + 解析出的叶子定义 + `X0 <ports> <block>`（端口顺序取自 SPF `.SUBCKT`）+ `.include spf`，无 `.END`（include-safe）
- 难点 / 区分度：① 只认 `X` 实例行（不能把 M/R/C 行的模型名或 `ccoacflag=0` 参数当子电路）② 叶子集合 = SPF引用 − SPF已定义 − block自身 ③ SPF 自带定义的子电路（如 `tap_cell`）不能重复 emit ④ schematic 有定义但 SPF 没引用的叶子（如 `brknetM1/tied_hi`）不能 emit
- L1（纯 stdlib 解析，不需真跑 finesim）；hidden B 用不同 block（R_XdecGap_35p5_iso，14 端口）/ 不同 globals / 不同叶子子集（{switch_open, brknet, rbridge}）反硬编

## 关键产物（trace 原始，真实路径，不脱敏）

- 顶层 SPF：`/rundata/drcpa_sim/V0/simdir/finesim/drcpaF/Spf_file/Spf_20261030_S03/lpe/R_XdecGap_35p5/R_XdecGap_35p5.spf_RCC`（8572207 行）
- block SPF：`/proj/drcpa/V0/ver/pex/dsgao/R_SaCtrol_sub_UV_normal_iso/lpe/R_SaCtrol_sub_UV_normal_iso/R_SaCtrol_sub_UV_normal_iso.spf.TYP_98_RCC`（161071 行，62520 R / 87807 C / 509 net，73 端口）
- pre-sim schematic：`.../Ras_drcpa_R_SaCtrol_sub_UV_normal_iso_schematic_ALPS/netlist.presim`（854 MOS）
- bench：`.../full_testbench_far_spicehd.sp`（DUT include 在第 120 行）
- post 日志：`.../POST_rundir/post_full_testbench_far_spicehd.log`
- 三个缺失叶子定义（来自 netlist.presim）：
  - `.subckt switch_close POS NEG` / `r0 POS NEG r=0.001` / `.ends`
  - `.subckt switch_open POS NEG` / `.ends`
  - `.SUBCKT brknet PLUS MINUS r=1m` / `rbrknet0 PLUS MINUS 'r'` / `.ENDS`
