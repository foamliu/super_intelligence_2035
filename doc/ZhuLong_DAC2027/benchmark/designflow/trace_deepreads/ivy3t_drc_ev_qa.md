# Deepread — 1794707679075_ivy3t (kenwang, hfeg0pkn004/10.129.2.13)

- trace: `1794707679075_ivy3t.messages.json`, 157 msgs, 1.47MB
- domain: physical_verify (Calibre DRC), mc=59 (drc:278 / calibre:214 / .def:9 / lvs:1 / analog:10)
- user: kenwang @ hfeg0pkn004 (10.129.2.13)
- claimed: r1695 shard C (physical_verify), 2026-12-01

## 用户原始意图
"~/zl/4_5_52_Mxa.ev 文件，请帮我 QA 一下针对 rule 中的写法是否存在问题，尤其是检查 code 数值是否与 description 一致，如果有相同描述的请参照该文件 /rundata/lacaa/V0/workdir/kenwang/Calibre_DRC/Ref/ calibre_n7.drc calibre_n5.drc"

后续 4 次 "go on" 推进。

## 任务本质
Calibre DRC `.ev` rule deck QA：
- 目标文件 `4_5_52_Mxa.ev`（1875 行，SVRF 规则 deck，含 M3_20 = M3 WITH WIDTH == 0.020 这类规则块、EXT/ENC/AREA/DENSITY 检查、@authored 注释里的 description）。
- 核对每条 rule 的 **code 数值** 与其 **description 文本** 是否一致（如 description 说 "width ≥ 0.020" 但 code 写 `WIDTH == 0.022`）。
- 相同 description 的规则参照参考 deck calibre_n7.drc / calibre_n5.drc 取证。
- agent 产出：QA 报告（qa_45_52_final_report.md，6 节）+ 修复脚本 fix_45_52.py（23 组替换，每处带计数断言）+ diff + 备份。后置校验 14/14 通过，parse_blocks 174 块前后一致。

## 关键产物结构（可作 case fixture 蓝本）
- `.ev` 规则块格式：`<code> = <layer> WITH WIDTH == <val>` / `EXT <a> <b> <op> <val> ...` / `@authored ... description="..."` 注释。
- 参考deck calibre_n7.drc / calibre_n5.drc：同类规则的 code+description 对，用于交叉验证。
- parse_blocks：把 deck 切成 174 个 rule block，每块带 code / description / SVRF expr。
- 23 处修复类别：致命（缺 0.、极性反、层名错）/ 数值（阈值错）/ 结构（EN1/EN2+INTERACT 重构）/ 边界笔误。

## case 合成方向（DEBT，下一轮合成）
- task_id 候选：`EDA-Eval-DesignFlow-DrcEvDeckCodeDescAudit-001`（physical_verify, L1, judge=[L0,L1]）。
- 交付：`ev_audit.py` 纯标准库 CLI，读 `.ev` deck（<path>|--stdin），把 deck 解析成 rule block 列表（code / description / SVRF expr / 数值字面量），输出结构化报告：
  - META（deck 名、rule 块数、层数）
  - RULE_BLOCKS（每块 code + description + 提取的数值字面量）
  - MISMATCHES（code 数值与 description 文本中的数值不一致的条目，含行号/code/期望值/实际值/类别）
  - DUPLICATES（相同 description 的重复规则）
  - 报告 exit 0 解析成功 / exit 2 缺文件 / exit 3 非 .ev deck。
- A：一份精简 `.ev` deck（~80 行，含若干 code/description 不一致 + 1 处重复 description）；hidden B：另一份不同 rule 家族的 `.ev` deck（不同 code/数值/不一致组合）+ 一份 malformed。
- check 独立 oracle 重新解析 B 的 deck，核对 MISMATCHES 行号/code/期望/实际/类别、DUPLICATES、块数；反硬编（B 专属 code 出现、A 专属不出现）；3 种子随机抽 mismatch 核对；--stdin 一致；malformed exit!=0。
- k≥8 断言。

## 状态
DEBT：本轮深读完成，0 case 落库。下一轮直接合成（已有足够结构信息，无需重读）。
