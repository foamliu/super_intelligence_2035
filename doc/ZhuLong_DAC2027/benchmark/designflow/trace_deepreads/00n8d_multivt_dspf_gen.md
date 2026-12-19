# 00n8d — multi-VT dspf+sp 生成工具集成 (GOLD)

- **trace**: e0039786 @ hfeg0plg76, session `1795742238532_00n8d.messages.json`, mc=115, agent=lead, 193 msgs
- **domain**: spice_sim (B)
- **真实任务**: 把 `/proj/lacaa/V0_Virtuoso/workdir/LS1/DBCcapsim (new)/For_PEX_dsfp.sh` 的多VT功能集成到 `/home/e0039786/Desktop/DUT_lib/loop` 批量闭环框架。批量任务可勾选是否多VT仿真；若执行则在抽取网表后把 dspf 的 VT 层替换生成 6 个不同 VT（elvt/ulvt/llvt/lvt/mvt/svt）的 dspf，同时生成 6 个对应 sp 文件（以批次 sp 为底，改写 .inc 指向各自 VT dspf）。

## assistant 工具链 / 关键产物
1. 读 For_PEX_dsfp.sh + loop 框架（closed_loop.sh / run_all.sh / loop_config.sh / loop_menu.sh / make_sp.py / 样例 dspf/sp）
2. 理清源脚本核心逻辑：
   - **VT 层替换**: 把 dspf 里所有 N 型 VT 器件名（nelvt/nulvt/nllvt/nlvt/nsvt/nmvt，后缀 _dbc/_fs）与 P 型（pelvt/pulvt/pllvt/plvt/psvt/pmvt）统一替换为目标 VT 的 N/P 型名，生成 6 个 VT 的 dspf
   - **6 参数替换**: cctdmod/cctsmod/coagmod/rctdmod/rctsmod/rgtmod 按 cond 后缀（6 位 0/1）设置
   - **.sp 生成**: 以批次 .sp 为底模板，改写 .inc 指向各自 VT dspf
3. 新建 `multivt_gen.sh`（参数化非交互）：输入 in_dspf / mode(dbc,fs) / base_sp / cond(6 个 0/1) / outdir / nf_tag
4. 测试: DBC 模式 + FS 模式 + 边界参数（rctdmod=0/1 正则 [01] 匹配），验证 6 VT 替换正确、参数正确、.inc 指向正确
5. 集成: run_all.sh S5b 步 / loop_config.sh MULTIVT_ENABLE 开关 / loop_menu.sh toggle 菜单项 / pec_gui.py GUI 开关
6. bash -n 语法校验全 OK，README 更新

## 6 VT 替换名映射 (mode=dbc, 后缀 _dbc)
| VT | N 型 | P 型 |
|----|------|------|
| elvt | nelvt_dbc | pelvt_dbc |
| ulvt | nulvt_dbc | pulvt_dbc |
| llvt | nllvt_dbc | pllvt_dbc |
| lvt  | nlvt_dbc  | plvt_dbc  |
| mvt  | nmvt_dbc  | pmvt_dbc  |
| svt  | nsvt_dbc  | psvt_dbc  |

源 dspf 可能含任意 N/P VT 名 → 全部统一到目标 VT 名。

## 6 参数 (cond 6 位 0/1, 顺序)
cctdmod cctsmod coagmod rctdmod rctsmod rgtmod
cond suffix = 6 位拼接, e.g. "0 0 0 1 1 1" → "000111"

## reframe 为 produce case
**EDA-Eval-DesignFlow-MultiVtDspfGenProduce-001**: produce 可复用 Python 工具 `multivt_gen.py`，读 input dspf + base sp + mode + 6 cond + outdir + nf_tag，生成 6 VT 变体 dspf（N/P VT 器件名统一替换 + subckt 名同步 + 6 参数按 cond 设置）+ 6 对应 sp（.inc 改写指向各自 VT dspf）。

- domain: spice_sim [L0,L1]
- A(visible)=dbc_netlist_A.dspf(含 nelvt/nulvt/nsvt + pelvt/psvt, 6 params 混 0/1, ports G/D/S/B) + base_sp_A.sp(.inc original.dspf, .tran, VDD 0.75) + spec_A.md
- B(hidden)=dbc_netlist_B.dspf(含 nlvt/nmvt/nllvt + plvt/pllvt, 不同 params, ports IN/OUT/SUB, 不同 subckt 名, fs 模式) + base_sp_B.sp(不同 .inc/.tran/VDD) + spec_B.md — anti-hardcode VT 组合/params/port/subckt/mode
- cond: A="0 0 0 1 1 1" B="1 1 0 0 1 0"
- ≥10 独立条件 + 3-seed VT 顺序洗牌稳定性

## GOLD 判定
✅ 真实 trace (e0039786/hfeg0plg76/mc115) ✅ B 域 spice_sim ✅ produce 可复用工具 ✅ 可移植 (纯文本 dspf/sp, 无 GUI/大文件依赖) ✅ ≥8 独立可失败条件 ✅ hidden B anti-hardcode ✅ 退化提交必 FAIL (空壳/只 print/删核心)
