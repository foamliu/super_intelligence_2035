# 深读笔记 · eht4j · yinyus · nicap-create skill（CSV 批量生成 nicap 单元）

- session: `1795761846646_eht4j.messages.json`
- user: yinyus · host: hfeg0pfn134 (10.129.35.99) · mc 438
- keywords: schematic:903; drc:675; aether:636; pyaether:216; calibre:133; analog:150
- domain: layout_aether（Aether schematic/symbol cellview 批量创建）
- 485 msgs / 1.67MB · 50 real user msgs

## 真实意图（逐字 U2/U27）
- U2: 「skill叫做nicap-create。描述为批量建立各种种类的nicap。」
- U27: 「nicapType,nc,nr / 1s,123,456 / 2s,456,123 这是标准案例csv文件，写入skill 然后运行一下建立一下我看看」
- 用户迭代 50 轮，最终要一个 **nicap-create skill**：按 CSV 逐行从 1S/2S 模板生成 nicap 电容单元，schematic+symbol 双视图替换参数，默认 dry-run 预览，--save 才落盘。

## 最终稳定规格（trace 末轮 SKILL.md msg406-424 + README msg444）

### CSV 格式
- 3 列：`nicapType,nc,nr`（表头严格，列名/顺序/大小写不能错，不匹配 exit）
- 分隔符自动识别：Tab(TSV) 或 逗号(CSV)；TSV → 自动转逗号展示并打印转化结果供 check
- `nicapType`：仅 `1S`/`2S`（大小写不敏感，upper() 后判），非法 exit
- `nc`/`nr`：正整数

### cell 名自动生成
- 1S → `AG_CXcap1S{nc}x{nr}`；2S → `AG_CXcap2S{nc}x{nr}`

### 模板与实例
- 1S 模板 = `nicap_standcell_1S`；2S 模板 = `nicap_standcell_2S`
- 1S：instance `C0` 替换 nc/nr
- 2S：instance `C0` AND `C1`（相同）同步替换 nc/nr

### 电容公式（最终，msg402/406/412）
- `c = nc*nr*5` (fF)，÷1000 → pF
- 1S 系数 = 5/1000；2S 系数 = 5/2000（2S 有 C0+C1 两个 instance，各一半）
- 示例：nc=123,nr=456 → prod=56088；1S cap=280.44pF；2S cap=140.22pF

### schematic 替换
- Step1：原样复制模板 schematic 全部内容到新 cell（不改）
- Step2：
  - C0（及 2S 的 C1）：替换 nc/nr = CSV nc/nr
  - `text1` ← 生成的 cell 名（`AG_CXcap1S{nc}x{nr}` / `AG_CXcap2S{nc}x{nr}`）
  - `text2` ← 计算文本（两行）：
    - 第1行：`{nc}x{nr}={nc*nr}`
    - 第2行（1S）：`({nc*nr}*5fF)={cap}pF`（cap = nc*nr*5/1000，%g 格式，无空格）
    - 第2行（2S）：`({nc*nr}*5fF/2)={cap}pF`（cap = nc*nr*5/2000）
    - 带小数（%g），无空格

### symbol 替换（schematic 建好 + check&save 后）
- 复制模板 symbol → 新 cell symbol view
- `text1` ← 容量值（单位 pF 无空格）：1S `{cap}pF`、2S `{cap}pF`（cap 同上）
- check&save

### 运行语义
- 默认 dry-run：只计算+预览（cellname/type/C0C1 nc·nr/text1/text2/symbol text），不落盘
- `--save`：才逐行真实建 cell（需 Aether）
- CLI: `--tpl-lib`(默认 yinyus_nicap_block) `--dst-lib`(必填) `--tpl-cell-1s`/`--tpl-cell-2s` `--csv`(必填) `--save`

## case 抽象（LIVE-NA 静态）
- **deliverable** = `nicap_create.py <csv> -o <plan.json>`（dry-run planner，纯 CSV parse + 算术 + 字符串模板，**不调 Aether**）
  - 读 CSV（3列，自动识别 Tab/逗号，TSV→CSV 转化），校验（严格表头/1S2S/正整数），逐行算 plan，写 JSON
  - [L0,L1] LIVE-NA
- **plan.json schema**：`{delimiter_detected, tsv_converted, rows:[{line, nicapType(normalized upper), nc, nr, cellname, template, instances_to_update, cap_pF, schematic_text1, schematic_text2, symbol_text1}]}`
- **A**（可见）: example_data.csv（nicapType,nc,nr / 1s,123,456 / 2s,456,123，trace 逐字 U27）+ task_context.md（完整 spec + 逐字 U2/U27）
- **B 隐藏**: hidden_nicap.csv（不同 nc/nr，多行混合 1S/2S）+ hidden_tsv.csv（Tab 分隔测自动识别）+ hidden_bad_type.csv（含 3S 测拒绝）+ hidden_bad_header.csv（错表头测拒绝）+ hidden_manifest.json
- **check.py 17 条独立断言**：a ast.parse / b A run exit0+非空JSON / c top键(delimiter_detected,tsv_converted,rows) / d A rows==2 / e row0 nicapType=="1S"(从1s规范化)+cellname=="AG_CXcap1S123x456" / f row0 inst==["C0"] row1 inst==["C0","C1"] / g row0 cap==280.44 row1 cap==140.22(float) / h row0 sch_text1==cellname / i row0 sch_text2=="123x456=56088\n(56088*5fF)=280.44pF" / j row1 sch_text2=="456x123=56088\n(56088*5fF/2)=140.22pF" / k row0 sym_text1=="280.44pF" row1=="140.22pF" / l B run exit0+B cellname≠A(反硬编码) / m B row cellname==派生(AG_CXcap2S{nc}x{nr}) / n TSV自动识别 delimiter=="\t"+tsv_converted==True+仍正确处理 / o bad_type(3S)→exit≠0 / p 幂等(3跑md5一致) / q bad_header→exit≠0
- **4 neg**(empty/print/copy-A/no-validate) first-fail distinct(b/c/l/o)；§4.9 三假 b/c/l
- **LIVE-NA 理由**：nicap_create.py dry-run 是纯 CSV parse + 算术 + 字符串模板（cellname 派生/电容 nc*nr*5/1000/text1·text2 生成），不调 Aether/calibre/lvs；check 用计算字段+校验+泛化，真实 EDA 产物（trace 逐字 CSV 格式/cellname 约定 AG_CXcap1S·2S{nc}x{nr}/电容公式 c=nc*nr*5 fF/1S·2S 模板 instance C0·C1/text1·text2 规则）作 task_context 保真

## 沙盒可达性
.75 open_session 秒级；scp eht4j.messages.json 秒级（/home/yinyus/.cline/data/sessions/1795761846646_eht4j/）。无需实跑 Aether（LIVE-NA）。

## 注：另两个深读
- j7cyb (oshen, LVS report 分析 skill) → 已是 D shard case LvsRepDiagnoseProduce-001，弃用
- 2nc86 (felixw, LVS runset 参数化) → 已是 C shard case CalibreLvsRunsetBuilder-001（concurrent session），弃用
