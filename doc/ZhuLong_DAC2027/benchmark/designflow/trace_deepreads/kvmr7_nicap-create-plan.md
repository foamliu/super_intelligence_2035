# Deepread: kvmr7 — nicap-create skill (NICAP capacitor cell batch generator)

- **Trace**: `1795696097688_kvmr7.messages.json` (400 msgs / 1.3MB)
- **User/host**: yinyus / hfeg0pfn134 (mc=351, schematic:822 / drc:577 / aether:419 / cellview:275 / pyaether:159)
- **Claimed**: r1614, domain physical_verify (layout_aether-flavored pyAether schematic/symbol cell creation)
- **Source path**: `/home/yinyus/.cline/data/sessions/1795696097688_kvmr7/` (scp'd to .75 workdir)

## 用户真实意图

用户在 Aether 里建一个 pyAether skill `nicap-create`：从 CSV（`nicapType,nc,nr`）逐行批量生成 NICAP 电容单元（schematic + symbol 双视图）。skill 是上一版 `nicapblock-create`（按 CSV 阵列摆放模板副本）的变体——这次是逐行复制 1S/2S 模板、替换 nc/nr + text、重建 symbol。用户在 400 条消息里反复迭代规则（cell 名生成、text2 公式、symbol text、CSV 分隔符自动识别、验证流程），最后给出 text2 的最终修正（`0.5` → `0.5fF`，输出 pF，使等式量纲一致）。

## 真实数据提取（trace tool_results / editor inputs）

### CSV 规则（最终版，msg #174 / #346 / #351）
- 表头严格 = `nicapType,nc,nr`（列名/顺序，大小写不能错），不匹配则拦截退出
- **分隔符自动识别**：Tab(TSV) 或 逗号(CSV)；若 TSV → 自动转换为逗号形式并打印转化结果供 check（msg #346-358，真实文件 `/proj/drcpa/V0/simdir/hspice/yinyus/nicap_block/database/nicap.csv` 是 Tab 分隔）
- nicapType 仅 `1S`/`2S`（大小写不敏感，`upper()` 后判），非法 → 拒行
- nc/nr 正整数，非法 → 拒行

### 模板
- 1S 模板：`yinyus_nicap_block/nicap_standcell_1S`
- 2S 模板：`yinyus_nicap_block/nicap_standcell_2S`
- 模板读取：schematic + symbol 双视图都要读

### Cell 名生成（msg #174）
- 1S: `AG_CXcap1S{nc}x{nr}`
- 2S: `AG_CXcap2S{nc}x{nr}`

### schematic 替换规则
1. 原样复制模板 schematic 到目标 cell
2. 替换实例 C0（2S 含 C1）的 `nc`/`nr` ← CSV 列 nc/nr
3. `text1` ← cellname
4. `text2` ← 2 行计算文本（见下）
5. Check & Save

### text2 公式（最终版，msg #313 + #399）
- 第 1 行：`{nc}x{nr}={nc*nr}`
- 第 2 行：
  - 1S：`({nc*nr}*0.5fF)={nc*nr*0.5/1000}pF`
  - 2S：`({nc*nr}*0.5fF/2)={nc*nr*0.5/2000}pF`
- 值用 `%g` 格式化（带小数、去尾零、无空格），如 `28.044pF`、`10.1pF`、`10pF`（整数结果无小数点）
- **量纲一致性**（msg #399 用户最终修正）：左边标 `0.5fF` 表明乘出来是 fF，右边转 pF（÷1000），等式成立。msg #313 之前版本漏写 `fF`/`/1000` 导致等式左右不等，用户在 msg #397 指出错误，msg #399 给出最终修正。

### symbol 替换规则（msg #277 / #313）
- create symbol view → 清空 → copy 模板 symbol → `text1` ← 容量值（非 cellname）
- symbol text1（1S）= `{nc*nr*0.5/1000}pF`（无空格）
- symbol text1（2S）= `{nc*nr*0.5/2000}pF`
- 值与 text2 第 2 行 RHS 一致

### dry-run 预览格式（trace msg #349 真实输出）
```
csv delimiter: tab
parsed 9 rows from /proj/.../nicap.csv
dst-lib: yinyus_nicap_block
templates: 1S=yinyus_nicap_block/nicap_standcell_1S  2S=yinyus_nicap_block/nicap_standcell_2S
--------------------------------------------------
  line 2: nicapType=1s nc=439 nr=95
  cellname => AG_CXcap1S439x95
  text1    => AG_CXcap1S439x95
  symbol text => 20.8525pF
  text2    =>
439x95=41705
(41705*0.5)=20.8525pF
--------------------------------------------------
  ...
```
（trace 里是 `0.5` 旧版；最终规则改为 `0.5fF`）

### 验证流程（msg #359-396）
- skill 末尾加「结果验证」工作流：用 nicapblock-create 建一个 check cell，I2 逐个指向建好的 nicap cell（I0=vcc/I1=vss 不变，I2_Number=1），摆放规则同 nicapblock
- 用户实测跑通 9 个 cell 的验证 check cell（`yinyus_nicap_block/check`），`emyDesignSave returned: True`

### 实测技术要点（trace msg #338，pyAether 落盘相关）
1. 文件名勿叫 `nicap_create.py`（与 Aether 自带工具撞名）
2. `dbCopyCellView(tpl_cv, dst_lib, cell, view, overWrite=True)` 复制模板视图
3. 复制后须 `aeOpenDesign(dst_lib, cell, view, mode="edit")` + `aeGetCurDesign()` 激活才能编辑/保存
4. 保存用 `emyDesignSave(cv)`，不要用 `aeCheckAndSaveDesign()`（会触发 cxmt 项目钩子 `_CXMT_SH_PROJ_WRITE_CHECK` 报错）
5. `sys.argv = [sys.argv[0]]` 后再 `emyInitAether`，避免 cxmt_layout_DLPinCheck 解析我们的 argparse 参数
6. cxmt 项目无 GUI 的无害告警：`name '_CXMT_SH_PROJ_WRITE_CHECK' is not defined` / `cxmt_layout_DLPinCheck ... SystemExit`，不阻断保存
7. 创建/覆盖前删旧目录兜底

## L2.live 判定

deliverable = 离线 build-plan 生成器（纯 stdlib Python），判分**不依赖**真实 Aether 工具产物：
- .75 沙盒缺 `yinyus_nicap_block` 库 + `nicap_standcell_1S/2S` 模板 master（同 artn9/vmitm/uvw7l 先例）
- 用户的核心规则（cell 名 / text2 公式 / symbol text / CSV 校验 / 分隔符识别）全部可离线计算并落 manifest
- pyAether 落盘相关的 7 条技术要点属于 skill 重建参考，不是判分对象

⇒ **LIVE-NA**（L1 变体，同 r1611/r1612/r1613 先例）

## 造题方案

- **Task ID**: `EDA-Eval-DesignFlow-NicapCreatePlanGen-001`
- **Domain**: physical_verify（与 ledger claim 一致；layout_aether-flavored）
- **Layer**: L1（离线 stdlib 规划器）
- **Deliverable**: `nicap_create_plan.py`（纯 stdlib），读 `probe.json`（csv_path/dst_lib/tpl_lib/tpl_cell_1s/tpl_cell_2s/save）+ CSV，自动识别分隔符，校验表头/行，逐行算 cellname/text1/text2/symbol_text/cap_pf，写 `outputs/build_plan.json`（manifest）+ `outputs/dry_run.txt`（预览）
- **check.py**: ≥14 断言，在隐藏 B（TSV + 不同 nc/nr + 含非法行 + 不同 dst_lib/tpl_lib/tpl_cell）上跑候选脚本，验 manifest 字段（delimiter/header_ok/normalization_preview/rows 各字段/cap_pf 值与格式/template/dst_lib 参数化/invalid_rows/dry_run 文本）
- **A**: probe_a.json + nicap_a.csv（comma，2 行 1s 123x456 / 2s 456x123）
- **B**: probe_b.json + nicap_b.tsv（tab，3 valid + 2 invalid，cap_pf 含小数）
- **anti-hardcode**: B 的 nc/nr/dst_lib/tpl_lib/tpl_cell_1s/tpl_cell_2s 全部不同于 A
- **§4.9 三假**: 空壳 / print-only / gutted（硬编码 A 值）全 FAIL
- **negative**: neg1 空壳 / neg2 硬编码 A 值 / neg3 gutted 校验
