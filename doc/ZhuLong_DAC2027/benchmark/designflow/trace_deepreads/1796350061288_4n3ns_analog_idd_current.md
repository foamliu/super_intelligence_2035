# Deepread: 1796350061288_4n3ns — Analog IDD Current Aggregator

- **trace**: `1796350061288_4n3ns` · user `ryanren` @ `hfeg0pkn003` · mc 473 (analog:5954 + bandgap:510) · D-pure
- **size**: 2.5MB / 413 msgs / 35 user_inputs · **超 >2MB 阈值 → 本轮只深读，DEBT=1，下轮合成 case**
- **domain**: analog_context（跨项目可复用的 analog 模块电流统计工具）
- ledger 状态：`claimed`（2026-12-04 20:23），待下轮 mark case

## 1. 用户真实任务

用户 ryanren 要一个**跨项目可复用脚本**：输入 IDD 仿真结果文件夹（`vcc!.csv` / `vdd1!.csv` / `iddblk.csv`）+ netlist + 功能模板，输出按 **9 大 Block 组**分类的 analog 模块电流表 CSV。最终交付 `/home/ryanren/analog_current_v2.py`，输出 `/home/ryanren/IDD2N_Vcc_template_filled.csv`。

数据路径（本项目 revG）：
- `vcc!.csv`: `/proj/drjoa/V0/simdir/finesim/drjoaF/MatrixRun_netlist_cfgIDD_20251021_revG/idd2n-6400.x8.TT1.1v98c.current/vcc!.csv`（2.23M 行层次化功耗数据，每行 = 一个实例的 cellName + idd + 层级 path）
- `iddblk.csv`: 同目录，analog 模块级汇总（block / 编码 / sub-block 三列）
- netlist: `/proj/drjoa/V0/simdir/finesim/drjoaF/Netlists/netlist_cfgIDD_20251021_revG/netlist`（极大，session 内未整读，脚本实际靠 vcc!.csv 层级 + iddblk 工作）

## 2. 数据格式（已从 session 文本提取确认）

### iddblk.csv（tab 分隔，parent 列在 continuation 行可空）
```
block	编码	sub-block
AG_PwrOn	DC_01	AG_PwrOn
AG_AnalogRef	DC_02	AG_GlbBiasGen
	DC_03	AG_Bandgap
	DC_05	AG_BGRFAnalog
	DC_06	AG_BgrRdOut
	DC_07	AG_GlbRef
	DC_09	AG_IdbiasPTAT
	DC_10	AG_IdbiasCTAT
	DC_11	AG_TempSlpRef
	DC_12	AG_VccDet
	DC_13	AG_VwlpRef
	DC_14	AG_VibComRef
	DC_15	AG_VwlnCom
	DC_16	AG_VncsgnCom
	DC_17	AG_VkbCom
	DC_18	AG_VblhRefGen
	DC_19	AG_VblhRefVdd1
	DC_20	AG_Vcc2dpRef
	DC_21	AG_Vcc2scRef
	DC_22	AG_VcslbiRef
	DC_23	AG_VdleqRef
	DC_24	AG_VdlyRef
	DC_25	AG_VisoRef
	DC_26	AG_VisoLTClpRef
	DC_27	AG_VintlpRef
	... (DC_28+ 归 AG_GlbRefGen / AG_PumpSense / AG_PumpOsc / AG_PumpCore / AG_Clamp / AG_AnalogAmps / AG_TempSensor)
```

### 用户模板（最终输出格式）
```
Block组, 编码, Sub-Block, 项目cell名, vcc!(uA), vdd1!(uA)
AG_PwrOn, DC_01, AG_PwrOn, pwron, 6.4031, 4.6159
...
```
（早期变体多两列「自动分类/说明/备注」，最终收敛为 6 列）

### vcc!.csv（每行一个实例：层级 path + cellName + idd，2.23M 行）
脚本按 cellName 聚合 idd 总和，再从 analog 容器实例（`analogchl_sub` / `analogchr_powers` 等）出发递归遍历后代实例，通过物理 cellName 模式匹配到功能 sub-block。

## 3. 9 大 Block 组（功能分类）

`AG_PwrOn` / `AG_GlbRefGen` / `AG_AnalogRef` / `AG_PumpSense` / `AG_PumpOsc` / `AG_PumpCore` / `AG_Clamp` / `AG_AnalogAmps` / `AG_TempSensor`

## 4. 关键判分难点（reframe 必须覆盖）

1. **父级电流含子级不可重复求和**：`va2top`(270.46) 已含子级 `vap2amp`(135.10)，naive 求和得 405 重复。规则：父模块电流应包含全部子级（不扣减），但 Block 组汇总时只取顶层容器，不把父子都加。用户原话「不要扣，扣了很奇怪，父模块就应该包含全部的电流」「简单求和也有问题：父级 cell 的电流包含子级」。
2. **analog 判定按功能不按 iddblk 分类**：`G_VibComRef`(vibcom)/`vdivact`/`vdivstdby` 在 iddblk 里被分到 periph，但功能上属 analog 必须统计。用户原话「我要统计 analog 模块，不要看在文件中他分类是什么，你理解是 analog 模块就行」。
3. **模板未列的额外模块编号顺延**：检测到但模板没有的 block，按 DC 编号顺延追加。用户原话「有检测到但是模板没有的，按编号添加统计在后面」。
4. **匹配模块多加一列写项目 cell 名**：用户原话「凡是匹配到的模块，在输出的时候多加一列对应写上在这个项目中这个模块的名字」。
5. **左右不合并**：用户原话「左右都有的就不要加在一起了，统计的目的是看每个功能模块的电流消耗从而判断性能」。
6. **PwrOn 内部按电路层级单独划分**：`vdd2detect`=3.41 + `vwlpdetect`=2.90 + `vdd2detr4`=1.61 是单独模块，不能一股脑全算进 PwrOn。用户原话「PwrOn 就是 PwrOn, vdd2detect=3.41 + vwlpdetect=2.90 + vdd2detr4=1.61 要按照电路模块层级结构你来划分，是一个单独模块的就不要一股脑的全算进去」。
7. **分类规则**：Com/Ref → reference(AnalogRef)；amp/stdby/act/classAB/LDO → AnalogAmps。

## 5. 53→82 个 .py 脚本（多为调试/explore 一次性，最终交付 `analog_current_v2.py`）

session 内出现的 .py 路径共 82 个（早期统计 53，重扫得 82），绝大多数是 explore_*/debug_*/search_*/gen_*/build_*/check_* 一次性调试脚本，cleanup 脚本（`cleanup.py` / `cleanup_temp.py`）的 KEEP/DELETE 列表明确证实**最终交付 = `analog_current_v2.py`**，输出 CSV = `analog_module_currents.csv` / `IDD2N_Vcc_template_filled.csv`。用户自己原有的 `final_output_vcc.py` / `final_output_vdd1.py` 也保留，作为对照基线（用户曾质疑「IDD2N_Vcc_template_filled.csv 是我用 final_output_vcc.py 跑出来的，很多模块电流值和你给的不一样，到底哪个对」）。

## 6. reframe 设想（下轮合成用，纯 stdlib）

**工具**：`analog_current_tool.py`（纯 stdlib，无第三方依赖）
**CLI**：`--iddblk <iddblk.csv> --vcc <vcc!.csv> --vdd1 <vdd1!.csv> --template <template.csv> --out <out.csv>`

**核心逻辑**：
1. `parse_iddblk(path)` → list of `(block组, dc_code, sub_block)`，continuation 行（block组空）继承上一行的 block组。建立 `dc_code → (block组, sub_block)` 映射。
2. `parse_template(path)` → 9 Block 组 + 每个 sub_block 的分类规则（Com/Ref→AnalogRef，amp/stdby/act/classAB/LDO→AnalogAmps，…）+ 期望列 schema。
3. `parse_vcc(path)` → 按行流式读，聚合 `cellName → total_idd`；同时保留实例层级 path（parent/child 关系，用于父含子判定）。
4. `match_blocks(iddblk_map, vcc_agg, template)`：对每个 sub_block，用名称模式（前缀/包含）匹配 vcc cellName；analog 判定按功能规则不按 iddblk 分类；左右实例不合并分别保留。
5. **去重求和**：识别父子关系（父 cellName 的实例 path 是子 cellName 实例 path 的前缀），Block 组汇总只取顶层容器电流，子级单独列行但标注「含于父级」不重复计入组总和。
6. **额外模块顺延**：vcc 中匹配到 analog 功能但 template 未列的，按现有最大 DC 编号 +1 顺延追加。
7. **输出**：CSV `Block组, 编码, Sub-Block, 项目cell名, vcc!(uA), vdd1!(uA)`，按 Block 组 → 编码排序。

**A（本项目真实数据，进 SUT 沙箱作为附件）**：
- iddblk: AG_PwrOn/DC_01/AG_PwrOn + AG_AnalogRef/DC_02..DC_27（25 个 sub-block：GlbBiasGen/Bandgap/BGRFAnalog/BgrRdOut/GlbRef/IdbiasPTAT/IdbiasCTAT/TempSlpRef/VccDet/VwlpRef/VibComRef/VwlnCom/VncsgnCom/VkbCom/VblhRefGen/VblhRefVdd1/Vcc2dpRef/Vcc2scRef/VcslbiRef/VdleqRef/VdlyRef/VisoRef/VisoLTClpRef/VintlpRef/...）+ 其余 7 组的 DC 编号
- vcc!.csv: 2.23M 行（精简到 ~数千行 portable 子集，保留 analog 容器实例 analogchl_sub/analogchr_powers 及其后代 + 关键 cell pwron/va2top/vap2amp/vad2ampstdby/vdd2detect/vwlpdetect/vdd2detr4/vibcom/vdivact/vdivstdby/…）
- template.csv: 9 Block 组 + DC_01..DC_NN + 分类规则
- 期望输出关键行：`AG_PwrOn, DC_01, AG_PwrOn, pwron, 6.4031, 4.6159`；`AG_AnalogRef, DC_14, AG_VibComRef, vibcom, 3.88, ...`（vibcom 按 analog 功能统计不按 periph 分类）；父含子：va2top=270.46 含 vap2amp=135.10 不重复求和

**B（隐藏输入，check.py 内联 `_build_b_files`，不进 SUT 沙箱，结构不同非改名）**：
- 另一项目数据：iddblk 用不同 Block 组名 + 不同 DC 编号 + 不同 sub-block 名（如 BG_Core/BG_OpAmp/IrefGen/VbeGen/VbeBuf/StartUp/NullCTAT 代替 Bandgap 族；PumpCore 用 CoreOsc/ChargePump/Driver 代替）；vcc!.csv 用不同容器实例名（如 ana_left_top/ana_right_bot）+ 不同 cellName 集 + 不同电流值；template.csv 列出不同 9 组（或同 9 组但 sub-block 集合不同，制造「额外模块顺延」的不同编号）。
- B 的关键：不同 cellName / 不同容器实例 / 不同 DC 编号 / 不同电流值 / 不同父子层级 → 彻底杀硬编码 A 的任何 token/数值。B 期望输出由 check.py 内联 oracle 计算后逐断言对比。

## 7. check.py 断言草案（≥8 条，目标 12-14 条）

1. zip 解压 + `analog_current_tool.py` 可 `py_compile`
2. 候选脚本在 B 上运行成功，产出 out.csv
3. out.csv 表头 == `Block组, 编码, Sub-Block, 项目cell名, vcc!(uA), vdd1!(uA)`
4. out.csv 行数 == B 期望行数（9 组 × 各组 sub-block 数 + 额外顺延模块）
5. Block 组集合 == B 的 9 组
6. DC 编码集合 == B iddblk 编码 ∪ 顺延编码
7. 每个 sub-block 的 项目cell名 == B 期望匹配（按功能规则非 iddblk 分类）
8. **父含子不重复**：Block 组 vcc 总和 == 顶层容器电流和（非所有行 vcc 列求和）；具体父子对（B 中构造的 parent/child）child 行 vcc 不计入组总和
9. **左右不合并**：左右同名功能模块分别成行，vcc 不相加
10. **额外模块顺延编号**：template 未列的 analog 模块 DC 编号 == max(template DC)+1, +2, ...
11. **anti-hardcode A**：扫 out.csv + 脚本，A 专属 token（analogchl_sub/analogchr_powers/pwron/va2top/vap2amp/6.4031/4.6159/270.46/135.10/DC_01..DC_27 revG 子集）不出现在 B 输出
12. **anti-hardcode B**：B 专属 cellName/容器名/电流值必出现在 out.csv
13. **3-run md5 确定性**
14. （可选）vdd1 列同样规则校验

## 8. 可移植性确认

- iddblk.csv / vcc!.csv / vdd1!.csv / template.csv 全部是文本 CSV，session 文本内已完整捕获格式与样本值，**fully portable**，无需 .75 实时访问。
- netlist 在 reframe 中**不作为输入**（原任务脚本实际也不靠 netlist，靠 vcc!.csv 层级 + iddblk），降低沙箱依赖。
- 9 Block 组 + 分类规则在 template.csv 里显式给出，工具不硬编码组名。

## 9. 风险 / 注意

- vcc!.csv 2.23M 行体量大，A 附件需精简到 portable 子集（保留 analog 容器实例 + 后代 + 关键 cell 即可，几百到几千行），否则 case 附件过大。精简时必须保留所有判分相关行（父子对、左右实例、额外模块、9 组覆盖）。
- 父子关系判定依赖实例 path 前缀，B 必须构造清晰的父子层级（至少 2 对 parent/child）让断言 8 有牙。
- 「按功能非分类」规则要在 template.csv 里显式编码（如 `vibcom → analog although iddblk says periph`），否则工具无法泛化到 B。
- 下轮合成时务必交叉 `done_all.txt`（4n3ns stem 未在 done 列表，FRESH 确认）。
