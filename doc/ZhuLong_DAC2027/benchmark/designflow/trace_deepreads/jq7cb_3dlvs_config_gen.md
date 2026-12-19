# trace deepread — jq7cb (3D LVS GUI config generator)

- **session**: 1795671154303_jq7cb (joelchen@hfeg0plg89, mc=32, kw lvs:159/cmos:152/schematic:52/calibre:39/gdsii:33/netlist:4)
- **domain**: physical_verify (LVS config)
- **title**: 3d-lvs-gui-config-generator skill 触发，为 drgsa 项目生成 3D LVS GUI config
- **NMSG**: 42

## 用户意图

joelchen 自建了 `3d-lvs-gui-config-generator` skill（完整规则写在 command-instructions 里），用于为特定项目/版本生成 3D LVS GUI 可 load 的 config 文件（四段：System Options / Chip Options / Interface / Connectivity）。用户为 drgsa 项目（1 CmosDie + 2 ArrayDie）提供 die 信息后，skill 自动产出 config 并落盘到 `/home/joelchen/regression_config/config_drgsa`，38 项验收全过。

## 关键对话流

1. **msg[0]** user 触发 skill `3d-lvs-gui-config-generator`，附带完整 skill 规则（command-instructions）。
2. **msg[1-9]** assistant 读格式参考样例 `/home/joelchen/config_skill_example`，向用户集中一次性提问补齐 die 信息。
3. **msg[4]** user 提供 die 信息：1 CmosDie + 2 ArrayDie；CmosDie gds/netlist top=DDR5TOP，hcell=/proj/drgsa/V0/ver/lvs/hcells，rule=.../V2_package_drvsa_v0d5_Rev10_AC/argusLVS.rule，shrink=1，rotate=R90；ArrayDie1 top=Ary32G，rule=...AC；ArrayDie2 top=Ary32G/Ary32G_A2，rule=...CA，rotate=MXR90。
4. **msg[6]** user 提供堆叠关系：CmosDie+ArrayDie1（HLPnet/HSPnet），CmosDie+ArrayDie2（BLPnet/HSPnet，原话笔误 ArrayDie1 已确认修正为 ArrayDie2）。保存路径 /home/joelchen/regression_config。
5. **msg[7-12]** assistant 确认笔误，创建目录，editor 写 config_drgsa。
6. **msg[16-41]** assistant 写验收脚本 validate_config_drgsa.py，反复修 bug（f-string 反斜杠、解析器方括号键名、Location token 切分），最终 38 项全过，交付 config。

## 产出的 ground-truth config（drgsa, M=2, N=3）

```ini
[System Options]
System Source =
Source Top =
3D Port Layer = 1
Placement =
Ignore Top Port = 0
Bump Number = 10000
PVRS Rules =
Run Directory =
CPU Number = 32

[Chip Options]
Chip Name = CmosDie ArrayDie1 ArrayDie2
Layout Path 1 =
Layout Path 2 =
Layout Path 3 =
Layout Format = gdsii gdsii gdsii
Layout Top = DDR5TOP Ary32G Ary32G
Source Path =
Source Format = spice spice spice
Source Top = DDR5TOP Ary32G Ary32G_A2
Hcell = /proj/drgsa/V0/ver/lvs/hcells /proj/drgsa/V0/ver/lvs/hcells /proj/drgsa/V0/ver/lvs/hcells
LVS Rule Path = .../AC/argusLVS.rule .../AC/argusLVS.rule .../CA/argusLVS.rule
Lcv Layout = drgsa_cmos_top * layout,drgsa_array_core * layout,drgsa_array_core * layout
Lcv Schematic = drgsa_cmos_top * schematic,drgsa_array_core * schematic,drgsa_array_core * schematic
Other params = {} {} {}

[Interface]
Main Instance Name =
Instance Name = Bot_Inst Top_Inst1 Top_Inst2
Master Name = CmosDie ArrayDie1 ArrayDie2
Location = (0 0) (0 0) (0 0)
Magnify = 1 1 1
Rotate = R90 R90 MXR90
X-axis Mirror = / / /

[Connectivity]
Connectivity Name = LOGIC_DRAM_TOP LOGIC_DRAM_TOP
Instance Name = Bot_Inst Top_Inst1,Bot_Inst Top_Inst2
Layer = HLPnet HSPnet,BLPnet HSPnet
```

## 核心 lessons（造题用）

1. **四段固定结构**：[System Options]→[Chip Options]→[Interface]→[Connectivity]，键名逐字符照抄（`3D Port Layer`/`PVRS Rules`/`Layout Path 1`/`X-axis Mirror`/`Other params` 小写 p/`LVS Rule Path`）。
2. **留空字段**：System Source、Source Top、Placement、PVRS Rules、Run Directory、Source Path、Main Instance Name、Layout Path 1..N（共 7+N 处 `Key =`）。
3. **固定值**：3D Port Layer=1、Ignore Top Port=0、Bump Number=10000、CPU Number=32、Location 全 `(0 0)`、X-axis Mirror 全 `/`、Layout Format 全 gdsii、Source Format 全 spice、Other params 全 `{}`、Connectivity Name=P 个 LOGIC_DRAM_TOP。
4. **M=1 vs M≥2 命名分支**：M=1 时 Chip Name=`CmosDie ArrayDie`、Interface Instance Name=`Bot_Inst Top_Inst`（无编号）、Connectivity 单对无逗号；M≥2 时 `ArrayDie1..M`/`Top_Inst1..M`、多对逗号连接（逗号后无空格）。
5. **Lcv Layout/Schematic**：`<proj>_cmos_top * layout,<proj>_array_core * layout`（cmos 1 项 + array M 项，逗号分隔逗号后无空格）。
6. **已知陷阱**（从参考样例抄值）：CPU Number=64（规则 32）、Layout Path 填路径（规则留空）、Other params=var(...)（规则 `{}`）、Layer 缩写 HLP（规则全名 HLPnet）。
7. **Connectivity Layer**：每堆叠对恰好 2 个 layer（对内第 1 个 die 出的 + 第 2 个 die 出的），对间逗号分隔。

## 造题映射

- **case**: EDA-Eval-DesignFlow-ThreeDLvsConfigGen-001（cases/C/，physical_verify，L1，judge=[L0,L1]）
- **deliverable**: `gen_3dlvs_config.py` CLI（--spec/--out，仅标准库），读 die-spec JSON + 按 skill_rules.md 规则生成 4 段 config。
- **输入 A (visible)**: spec_A.json（drgsa, M=2, N=3）+ skill_rules.md（完整规则）。
- **hidden B**: spec_B.json（gxbow, M=1, N=2 退化命名，1 堆叠对，不同 tops/paths/shrink/rotate）→ 反硬编 + 测 M=1 分支。
- **check.py**: 12 条断言 a-l（结构/固定值/留空/M=1 命名/数量/顺序/反硬编/分隔符/幂等/键集严格）。
