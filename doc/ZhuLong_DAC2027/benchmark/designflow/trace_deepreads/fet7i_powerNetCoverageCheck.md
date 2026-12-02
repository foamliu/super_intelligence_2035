# 深读笔记 — fet7i（PowerNetCoverageCheck）

## trace 溯源
- session: `1794453379533_fet7i.messages.json`
- user: jinsongl · host: hfeg0plg97 · mc=9（cellview:38;netlist:4）
- domain: analog_context（ERC 电源网络定义覆盖校验）
- 27 msgs / 155KB

## 用户原话
> powerList 是我从电路中抓到的所有 power，其中带有 `/` 的不需要管，除了这个外 是否所有的都在 vtable_real.csv 中有定义呢

## agent 工具链
1. list_allowed_files 探 `/home/jinsongl/work/deck/erc/ddgoa/`（ERC_floatingNet.tcl / erc_rules / powerList / vtable_real.csv）
2. read_files 读 powerList + vtable_real.csv
3. editor 写 `compare_power.py`，run_approved_command(python-runner) 跑
4. 迭代 3 版：①naive exact-match（漏 virtual 通配符）②加 virtual glob（fnmatch）③加 alias 列匹配 + 原文搜索复核

## 数据结构
- **powerList**（CSV）：`Num,Evaluated Name,Number of Cellviews,Number of Occurrences`，name 在 col[1]，共 1778 条；含 `/` 的 660 条忽略。
- **vtable_real.csv**（CSV）：首行标题 `power definition,,,,,,`，次行表头 `name,virtual,alias,min,typ,max,intext`；定义行 name(col0)/virtual(col1, glob)/alias(col2, 逗号分隔)。

## 匹配语义（agent 最终版，case-insensitive，precedence first-match）
1. EXACT：name 列精确（大小写不敏感）
2. VIRTUAL：virtual glob fnmatch（vdd2hz*/vssz*/vcslz*/vintioz* 等）
3. ALIAS：alias 列逗号 token 精确
4. MISSING：三者皆不中

## 结果
1778 total / 660 slash-ignore / 1118 noslash / 123 exact / 984 virtual / 11 MISSING（vdd2c! vdd2hvwlnSpBG0-3! vdd2hvwlnSpinestb! vintiozFtIOROL/R! vpgintio! vpgpwr! vpgvblhvdd1!）。

## reframe（自包含可考）
纯 Python CSV 文本处理，与 calibre/virtuoso 二进制无关 → 自包含可考。reframe 为 `power_coverage_check.py`：读 powerList + vtable → stdout JSON 覆盖报告（total/slash/noslash/exact/virtual/alias/missing+detail）。
- A 可见：powerList_A(15)/vtable_A(8 defs)，期望 exact=4/virtual=4/alias=3/missing=2(vdd2c!,vpgpwr!)。
- B hidden：powerList_B(22)/vtable_B(10 defs)，全不同名/模式/计数，期望 exact=7/virtual=5/alias=5/missing=2(vunknown1!,vunknown2!)，抗硬编码 A。
