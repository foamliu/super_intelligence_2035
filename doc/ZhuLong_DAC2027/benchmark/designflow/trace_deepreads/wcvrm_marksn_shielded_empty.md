# Deepread: 1795833308380_wcvrm — lynn1y MarkSN shielded-empty hierarchy walker

- **trace**: `1795833308380_wcvrm.messages.json` · lynn1y @ hfeg0plg16 · mc173 · 254 msgs / 796KB
- **domain**: schematic_netlist (schematic:531 + cellview:241 + aether:237 + pyaether:163 主导, D-pure)
- **workspace**: `/home/lynn1y/zl/case4` (pyAether schematic hierarchy 检查脚本集)

## 用户真实意图（按时间线）
- **M0**: 生成新 python 脚本——hierarchy 查找指定 lib/cell/view 的 Parameter 参数 `shielded`，判空，空的 libname/cellname/instancename 输出到 log，只能在此路径作业。
- **M27**: 重申需求——打开 lib/cell/schematic，遍历 instance，找 `lib=TECHLIB cell=MarkSN` 的 instance，报 instancename + 所在 lib/cell；hierarchy 外面包读文件循环。
- **M71/M82**: 回到 shielded-empty 检查；"写一个函数即可"（去掉自动执行）。
- **M119–M141**: debug `find_empty_shielded_261128.py`——汇总行打印 `[3]`（list）而非 `3`（count），因计数用 `[0]+=1` 而汇总写 `{total_empty}`。fix → `{total_empty[0]}`。
- **M142–M167**: 真正的根因——脚本报 0 空 shielded 但实际有空。`aeEmyInstGetParameter(param,inst)` 按 API 文档**默认返回 emyString 对象，不是 Python str**；原判空 `isinstance(val,str) and val.strip()==""` 对 emyString 永不命中 → 0 命中。fix → `_is_empty` 改为类型无关：`str(val)` 归一化后 strip 判空。加诊断输出后实测 7 有 shielded / 5 空，输出正常。
- **M183–M200**: 新需求——加一层子 cell 查找：只对 `cellName=="MarkSN"` 的实例读 shielded，非 MarkSN 子 cell 才下钻，MarkSN 作叶子不下钻。
- **M205–M253**: 把 `dmGetObjF` 打的 `Warning: the design 'schematic' is not found` 路由到单独 warning 文件；改用静默 `emyDMIsCellViewExist` 判存在性；warning 带父 cell 上下文。澄清：warning 针对的是**非 MarkSN、被下钻但无 schematic 视图**的子 cell，不是 MarkSN（MarkSN 不下钻）。

## 可离线化内核（本 case 取材）
hierarchy 导出 JSON（cellviews dict + instances + params）→ 纯 stdlib walker：
- 递归 walk + visited 防环；
- `cellName==target` → 读 param，**类型无关判空**（emyString 对象取 value，其余 str() 归一化，strip 判空）—— 这是 trace 的核心 bug 教训；
- 非 target 子 cell 下钻；cellview 不存在 → warning（带父上下文）；
- 双 log 输出（empty.log + warning.log）+ stdout JSON 汇总；
- 汇总数必须裸数字（对应 trace 的汇总 bug）。

## A/B fixture 不相交设计
- A: lib `yl_MarkSN_test`，cells TOP/MarkSN_hier/NoSchCellA/NoSchCellB，inst I0/I1/I_other_0/I_MarkSN_1_*，n_marks=6 n_empty=4 warnings=2
- B(hidden): lib `drvqa_test`，cells TOP/MidCell/MidCell2/NoSchLeafC，inst M_top_*/M_mid_*/J_*/K_*，n_marks=7 n_empty=4 warnings=2（结构/名字/计数特征不同；emyString 空+非空均覆盖）
- B2(anti-hardcode): lib `px_test`，全非空 → empty_count=0

## emyString 陷阱（反硬编码关键）
fixture 里 param 值混合：`{"type":"emyString","value":""}`(空)、`{"type":"emyString","value":"vssdll!"}`(非空)、`""`、`"  "`、`null`、`"vdd!"`。naive `isinstance(val,str)` 漏掉 emyString 空 → check 断言 ⑨⑩ 专测此项。

## case 产物
- `cases/D/HierShieldedEmptyFindProduce-001.json` (judge_layers [L0,L1], 14 断言)
- `assets/HierShieldedEmptyFindProduce-001/fixture_A.json`
- `reference/HierShieldedEmptyFindProduce-001/{solve.py, check.py, hidden/fixture_B.json, hidden/fixture_B2.json, negative/{empty_shell,print_expected,hardcode_a}.py, negative_selftest.py}`
- 自验: gold PASS + 3neg 全 FAIL + negative_selftest OK + SKIP_RUN=1 green(D jsonl=731, leak 自检通过)
