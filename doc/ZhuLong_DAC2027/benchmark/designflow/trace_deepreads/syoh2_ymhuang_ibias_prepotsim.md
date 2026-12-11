# deepread: syoh2 — ymhuang VCO IBIAS pre/post-sim (DSPF) 振荡诊断

- trace: `ymhuang@hfeg0plg11` (172.16.8.177), session `1796782843062_syoh2.messages.json`
- mc=244, 318 msgs / 1.36MB, keywords: spectre:1685;virtuoso:1006;maestro:827;netlist:655;pex:227;cadence:91
- domain: spice_sim (VCO IBIAS pre/post-sim oscillation diagnosis)

## 用户真实意图（按 user msg 顺序）

- msg0 (act): `/proj/lacaa/TV1_DBC_Virtuoso/workdir/ymhuang/VCO_SIM_HYM/IBIAS_PLL_SIM/maestro1208` 是仿真 maestro，`/proj/lacaa/.../PEX_20261209_092712/lacaa_pll/result/CONSTANT_GM.dspf.TYPICAL_25` 是后仿 DSPF。**帮我进行前仿和后仿，重点关注 IBIAS1_10u 节点的电流，理论上应输出 10u 左右。前仿电路能正常工作，但后仿内部节点电压都在振荡，你仿一下看看是不是这样。**
- msg112 (act): 你前仿的结果 IBIAS1_10u 的电流是多少？
- (后续 user 继续追问 post-sim 结果与诊断)

## arc（assistant 工具链）

1. list_allowed_files 探 maestro 目录树 + DSPF 文件（39MB DSPF 1.3, GloryEX RC PEX）。
2. editor 写 explore_maestro.sh / explore_dspf.sh / explore_netlists.sh（run_approved_command 只允许 .sh）。
3. 读 input.scs (spectre netlist): `simulator lang=spectre` + CONSTANT_GM subckt + IBIAS_TRIM params。
4. 抓 DSPF header: `*|DSPF 1.3` `*|DESIGN CONSTANT_GM` `.SUBCKT CONSTANT_GM IBIAS_TRIM<3:0> VBNV1 VBNV2 VBPV1 VBPV2 VDD VSS`。
5. 跑 pre-sim (spectre, no DSPF): `run_pre_sim.sh` → spectre 23.1.0.305, 12us transient → PSF 结果 (finalTimeOP.info/logFile)。
6. 跑 post-sim (spectre + DSPF): `run_post_sim.sh` → SIGKILL timeout (39MB DSPF 慢)。
7. 缩短 post-sim: `run_post_proper.sh` VDD=0.75V t=0 3us → 完成。
8. **final_analysis.sh**: pre-sim IBIAS1_10u 稳态 ~10uA (max I(IV5:p)=162.5uA total)；post-sim 内部节点振荡。
9. 读 PSF: binary PSF `strings` grep → 用 spectre `+fmt=psfxl` 重跑得 ASCII；`.sig` 文件 grep IBIAS1_10u → 找到 `I_IBIAS_PLL_0.I_CONSTANT_GM_0.net24`。
10. read_psf.py: 自写 PSF parser 提 IBIAS1_10u 时域波形。

## 关键数据格式

- spectre ASCII tran dump (`+fmt=psfxl`): `# time(s) signal(A/V)` whitespace-delimited + header comments
- IBIAS1_10u 节点: pre-sim 稳态 ~10uA 无振荡；post-sim 围绕 ~9.8uA 振荡 (peak-to-peak ~4uA)
- VINT 内部节点: pre-sim 稳定 0.75V；post-sim 振荡 ±50mV

## reframe（便携子技能 · honest L1）

**核心**: ASCII 瞬态数据解析 + pre/post-sim 对比 + IBIAS 稳态电流提取 + 振荡检测 + 振荡频率计算。

- 不可便携（诚实披露）: /proj/lacaa 真实 spectre netlist = foundry IP；39MB DSPF PEX 不可便携；maestro/spectre/bsub 生产队列沙箱不可达。
- 可便携核心: tran dump 是 post-sim ASCII 文本输出，跑 spectre 不增覆盖（解析/诊断任务非仿真测量）。核心推理（稳态提取→振荡检测→频率→pre/post 对比→报告）全保留。
- 同 r2232 LstbBodeExtractProduce / WvMeas .tr0 解析先例。

## 合成计划: IbiasPrePostSimDiagnoseProduce-001

- A: pre_sim.tran (1000pts, 0-10us, IBIAS settle 10uA 稳定) + post_sim.tran (1000pts, 0-10us, IBIAS 围绕 9.8uA 振荡 ±2uA @500kHz)
- hidden B: pre_sim.tran (800pts, 0-8us, settle 9.5uA) + post_sim.tran (1200pts, 0-12us, mean 8.7uA 振荡 ±3.2uA @800kHz) anti-hardcode-A
- check ≥13 conds: zip/compile/B跑通+JSON/schema/pre稳态电流正确/pre无振荡/post振荡检测/post p2p/post频率/post均值/pre稳定+post振荡判定/anti-hardcode A≠B/3-seed确定性
- 3 negative (empty/print-only/hardcode-A) + negative_selftest
- judge_layers=[L0,L1], domain=spice_sim
