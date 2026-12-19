# Deepread — cnxqz (bowenguo @ hfeg0plg05, mc85, schematic_netlist)

- session: `1795156640138_cnxqz.messages.json` (71 msgs / 572 KB)
- user: `bowenguo`, host: `hfeg0plg05`, match_count: 85
- domain: schematic_netlist (D)
- keywords `drc:3602` 来自库名 `drcpa_analog` 的 false-signal，**非** DRC 工具调用；无 pyAether/Virtuoso 真实调用产出。

## 真实用户意图

U0 原文：
> 在 drcpa_analog 库中找出 AG_CapYdecfarTopLTop AG_CapYdecfarTopCenterTop AG_CapYdecfarTopLNormal AG_CapYdecfarTopCenterNormal AG_CapYdecfarBotLNormal AG_CapYdecfarBotCenterNormal AG_CapYdecfarTopRTop AG_CapYdecfarTopRNormal AG_CapYdecfarBotRNormal AG_CapYdecnearTopTopL AG_CapYdecnearTopNormalL AG_CapYdecnearTopTopR AG_CapYdecnearTopNormalR 这几个cell。统计nicap的类型和容值。统计方法参考这个表格 [1S Nicap 容值(pF) vad2o!-vss! ... 表格] ... 这是1s cap的，[2S Nicap ... vwlp!-vcc! viso!-vss!] 还有2s cap的。

用户要的产出 = 一份 **nicap 类型与容值统计表**：对 13 个 `AG_CapYdec*` cell，汇总每个 cell（及总体）里的 nicap（`AG_CXcap1S*`/`AG_CXcap2S*`）按端子对、按模型的数量与容值（pF）。参考表给出了 nicap 模型→容值映射与端子对清单。

## agent 实际行为（trace 流）

agent 在 71 msgs 里反复检索但**未给出干净汇总**：
- `list_allowed_files` / `find` 找 `drcpa_analog` 库位置 → 在 `/apps/imctf/cad/techlib/.../TECHLIB`、`/apps/imctf/models/10G5/...` 下翻找
- 读 `/home/bowenguo/.empyrean/cell_map/.drcpa_analog__AG_CapYdecfarTopLTop__schematic.netlist.map`（cell→netlist 映射）
- 反复跑 `/home/bowenguo/find_drcpa.py` / `find_nicap.py`（自己写的检索脚本），找 cell_map 文件、SPICE model 中 nicap 容值定义
- 读 `G5_CIP_Model_D5_v0d9_rev01.sp` / `model.sp` / `incFile_G5_CIP` SPICE 模型
- 会话在 msg 70 截止时仍在循环跑 `find_nicap.py`，**没有产出最终统计表**

## 真实数据（从用户参考表提取，grounded）

1S nicap 模型容值（pF）：AG_CXcap1S439x95=208.525, 151x119=89.845, 295x119=175.525, 223x191=212.965, 295x191=281.725, 247x191=235.885, 319x119=189.805, 511x503=1285.165, 175x119=104.125, 199x503=500.485, 271x503=681.565, 151x503=379.765, 223x119=132.685, 103x503=259.045, 175x503=440.125, 247x503=621.205, 463x215=497.725, 103x191=98.365, 295x503=741.925, 199x119=118.405, 247x119=146.965, 391x119=232.645, 223x503=560.845。
2S：199x56=27.86, 127x248=78.74, 175x56=24.5, 319x200=159.5, 175x248=108.5。
1S 端子对：vad2o!/vwln!/vblh!/vad2e!/vcc!/vintlp!/vdleq!/vncsgn!/vkb! 各 `-vss!`，vpcsg_vcc。2S：vwlp!-vcc!, viso!-vss!。

trace 未给出每个 cell 的实例清单（agent 没汇总出来），故 per-cell instance 列表为**确定性合成**（seed=20261129），但所有容值/模型/端子对均取自真实参考表，spec 自洽，check 可独立重算。

## reframe

spec-JSON 驱动纯 Python `nicap_cap_stats.py`(spec.json→report.json)，**剥离** pyAether/Virtuoso/cell_map/SPICE-model 库查询层，纯结构化 cell-property 解析判分。LIVE-NA judge [L0,L1]。

- A visible `spec_A.json`：drcpa_analog 库 13 个真实 AG_CapYdec* cell + 真实 nicap 模型容值/端子对
- hidden `spec_B.json`：token-不相交（drcpa_digital 库 / AG_CapYdecmid* cell / 不同 nicap 模型尺寸+容值 / 不同端子对信号名 vbn!/vbp!/vcm!/vs1!/vs2!/vref!）
- check 独立 gold（index-based tuple-keyed accumulator，与 reference dict-comprehension 不同）重算 18 条断言
- 5 neg 5-distinct first-fails{e,h,i,j,c} §4.9 trio{e,h,i}3-distinct
- REF PASS 18/18

## 闭环

- 台账 cnxqz → case（covered 712→713）
- nonlite_D.tsv 追加 LIVE-NA（529→530, NA 523→524）
- test sha cbf1beef... 3-way sync
- SKIP_RUN=1 framework accept（D jsonl 657→658, workdir clean no-leak, infra_fail=0, hook_blocks=0）
- .75 eda_flow MCP open/run/scp 秒级 REACH_OK hfeg0plg05 ssh 免密 trace scp 成功(572KB)
