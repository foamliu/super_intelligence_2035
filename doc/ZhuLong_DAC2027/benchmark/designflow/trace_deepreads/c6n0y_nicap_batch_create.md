# Trace deep-read — c6n0y (nicap-create skill)

- **session**: `1795694373758_c6n0y.messages.json`
- **user/host**: yinyus @ hfeg0pfn134
- **match_count**: 253 (schematic:581 / analog:133) — domain `schematic_netlist`
- **claimed**: r1979 (trace_ledger_D.tsv)
- **authoritative source**: `/home/yinyus/.cline/skills/nicap-create/SKILL.md` (19579B, scp'd, world-readable). 运行区脚本 `nicap_gen.py`/`run_nicap_create.sh` 在 `/ai_sandbox/drcpa/V0/agentdir/yinyus/agent_generated_scripts/` 但 permission-denied（yinyus 私有），无法读源码 → 以 SKILL.md 为准。

## 任务实质

yinyus 迭代构建一个 `nicap-create` pyAether skill：从「标准单元模板 + CSV」批量生成各种种类的 nicap 单元（1S / 2S），每行 CSV 生成一个 cell（schematic + symbol 双视图）。

## 权威规则（SKILL.md 提取）

### CSV
- 3 列：`nicapType, nc, nr`。表头**严格**（列名/顺序/大小写），不匹配 → 打印 `CSV HEADER MISMATCH` + exit 1。
- `nicapType` 仅 `1S`/`2S` 合法，**大小写不敏感**（`1s`≡`1S`）；其它任何值 → 报错 exit 1。
- `nc`/`nr` = 正整数，对应 nicap_2t 实例的 NumCol/NumRow。
- 分隔符自动识别 Tab/逗号；TSV 自动转 CSV 展示。

### cell 名（自动生成，无 CellName 列）
- 1S → `AG_CXcap1S<nc>x<nr>`（例 nc=108,nr=479 → `AG_CXcap1S108x479`）
- 2S → `AG_CXcap2S<nc>x<nr>`

### 电容公式
- `c = nc*nr*5` (fF)，÷1000 → pF。
- **1S**：结果 = `nc*nr*5/1000` pF
- **2S**：结果 = `nc*nr*5/2000` pF（2S schematic 有 C0、C1 两个相同实例，故容量减半）
- SKILL 示例：nc=123,nr=456 → 1S `280.44pF`、2S `140.22pF`（56088*5=280440，/1000=280.44；/2000=140.22）。

### schematic 处理
- Step1：原样复制模板 schematic 全部内容。
- Step2（按类型替换）：
  - **1S** 模板 `nicap_standcell_1S`：instance `C0` 替换 `nc`/`nr` ← CSV；`text1` ← 生成的 cell 名；`text2` ← 两行计算文本：
    - 第1行 `<nc>x<nr>=<nc*nr>`
    - 第2行 `(<nc*nr>*5fF)=<结果>pF`（1S；结果 = nc*nr*5/1000，单位 pF 无空格，带小数）
    - 例：`123x456=56088\n(56088*5fF)=280.44pF`
  - **2S** 模板 `nicap_standcell_2S`：instance `C0`、`C1`（两者完全相同）同步替换 `nc`/`nr`；`text1` ← cell 名；`text2` ← 两行：
    - 第1行 `<nc>x<nr>=<nc*nr>`
    - 第2行 `(<nc*nr>*5fF/2)=<结果>pF`（2S；结果 = nc*nr*5/2000）
    - 例：`456x123=56088\n(56088*5fF/2)=140.22pF`
- Check & Save 用 `dbCheckAndSaveDesign(cv)`（非 `emyDesignSave`/`aeCheckAndSaveDesign`）。

### symbol 处理（schematic 建好后）
1. Check & Save
2. create symbol view（由当前 schematic 生成）
3. 清空 symbol 全部内容
4. copy 对应模板 cell 的 symbol（完全复制，位置一样）
5. 替换 `text1` ← **容量值**（单位 pF 无空格）：1S `{nc*nr*5/1000}pF`、2S `{nc*nr*5/2000}pF`
6. Check & Save

### 关键技术要点（SKILL 实测）
- 文件名勿叫 `nicap_create.py`（与 Aether 自带工具撞名）→ 用 `nicap_gen.py`。
- 复制模板用 `dbCopyCellView(tpl_cv, dst_lib, cell, view, overWrite=True)`。
- 复制后须 `aeOpenDesign(...,mode="edit")` + `aeGetCurDesign()` 激活为 current 才能编辑/保存。
- Check & Save 必须用 `dbCheckAndSaveDesign(cv)`；`emyDesignSave` 只落盘不做 GUI 认可的 check，`aeCheckAndSaveDesign()` 无 GUI 下触发项目钩子报错。
- `sys.argv=[sys.argv[0]]` 后再 `emyInitAether`，避免 DRC hook argparse 冲突。
- 创建/覆盖前 `rm -rf "$WORKDIR/$dstlib/$cell"` 兜底。

## reframe 决策（r1979 case）

真实 Aether headless 沙盒无法对任意库稳定跑 `dbCopyCellView`/`dbCheckAndSaveDesign`（且 nicap_gen.py 源码不可读）。nicap-create 可验证的**语义核心**是「CSV → cell plan」的计算：cell 名生成、nicapType 校验、C0[/C1] nc/nr 替换、text1=cell名、text2 两行公式、symbol text1 容量值。故 reframe 为 **L1-offline 纯 stdlib CLI**：`nicap_gen.py --tpl-1s --tpl-2s --dst-lib --csv --out`，读模板 JSON + CSV，输出 plan JSON。check.py 用 hidden B + SUT-invisible A'-gold CSV + bad-CSV 校验驱动，≥8 断言 + §4.9 三假 + 4 negatives。

小数格式契约：SKILL 示例均为 2 位小数（280.44/140.22），case 契约规定 pF 值 `%.2f`（恰好 2 位小数），消除歧义。
