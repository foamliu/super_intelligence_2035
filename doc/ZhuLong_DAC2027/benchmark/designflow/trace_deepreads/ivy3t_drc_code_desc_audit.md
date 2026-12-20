# Deepread: ivy3t (kenwang @ hfeg0pkn004, mc59, physical_verify)

session: `/home/kenwang/.cline/data/sessions/1794707679075_ivy3t/1794707679075_ivy3t.messages.json` (1.4MB, ~160 msgs)

## 用户真实意图（逐字 turn0）

> ~/zl/4_5_52_Mxa.ev 文件，请帮我QA一下针对 rule 中的写法是否存在问题，尤其是检查 code 数值是否与description一致，如果有相同描述的请参照该文件 /rundata/lacaa/V0/workdir/kenwang/Calibre_DRC/Ref/ calibre_n7.drc calibre_n5.drc

## 工具链 / assistant 行为

- 经 drc-rule-dev skill 触发；list_allowed_files 列 ~/zl 与 Ref/ 目录。
- read_files 分块读 4_5_52_Mxa.ev (1875 行, 174 个 `{...}` 规则块 + 16 VARIABLE + 133 顶层派生层)。
- 写 `qa_45_52.py` (307 行, 纯 stdlib)：
  - `parse_blocks`: 花括号配对切块, `@` 行进 desc, 其余进 code; 顶层 `VARIABLE name val` 与 `name = expr` 单列。
  - `desc_numbers`: 从 @desc 抽数值字面量。
  - `code_values`: code 行先 `IDENT_RE.sub(' ')` 剔标识符, 抽裸数值; 另抽 `(>=|<=|==|<|>) 数` (cmp) + `EXTENDED|PROJ|WINDOW|STEP|BY 数` + 变量名引用 (var, 经 varmap 解析其值)。
  - per-block: `pool = cmp/keyword 值 ∪ 裸数值 ∪ 变量值`; `missing` = desc 数不在 pool; `extra` = 裸数值不在 desc (白名单豁免角度/计数 {0,1,2,3,4,45,90,135,180,44.9,45.1,1000})。
  - PART1 报 MISSING/EXTRA; PART2 vs n7/n5 同名/同 desc 交叉; PART3 重复 desc (norm_desc: 小写+mxa→m3+数字→#+压缩); PART4 可疑模式 (>=156/==00/EXTENT/0.505)。
- 跑出 qa_45_52_report.txt (1099 行); 再 dump_refs*.py 查 n7/n5/35H deck 同名规则做原文裁决; 出 final_report.md (12 项确认问题)。
- 后续 fix_45_52.py (严格计数替换+后置校验 14/14) 应用 23 组修复并落盘 .bak。

## 重构为 produce-task

纯分析 Q&A → produce: 参数化「code/desc 数值审计器」`drc_code_desc_audit.py`。
- 保留核心算法 (parse_blocks/desc_numbers/code_values/norm_desc/MISSING/EXTRA/重复 desc/可疑模式/VARIABLE 解析)。
- 参数化: argparse deck + --json/--out/--ref。
- L1 produce (纯 stdlib 文本处理, 不需真 EDA 工具) → judge_layers [L0,L1]。
- 资产 A = 真实 4_5_52_Mxa.ev 节选 (15 块, M3/Mxa); hidden B = 合成 M5/Mxb (11 块, 2 VARIABLE, 植入 MISSING/EXTRA/重复 desc/可疑模式/变量解析)。
- check.py 14 断言; 3 neg + §4.9 三假全 FAIL。

## INFRA 教训

- .ev 与 calibre_n7/n5.drc 在 kenwang 家目录 /rundata 权限拒绝 (e0031982 身份), 但 qa_45_52.py / qa_45_52_report.txt / final_report.md 可读 (scp 取回)。
- .ev 全文从 session read_files tool_result (格式 `  N | content`) 重建 = 1875 行完整还原。
- read_files tool_result 结构: list[{query, result}], result 含行号前缀 `N | `。
