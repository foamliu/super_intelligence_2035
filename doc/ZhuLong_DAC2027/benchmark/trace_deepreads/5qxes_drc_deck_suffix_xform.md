# deepread: 1795504720462_5qxes (hbpeng @ hfeg0pkn002, mc=119)

- session: `/home/hbpeng/.cline/data/sessions/1795504720462_5qxes/1795504720462_5qxes.messages.json` (708KB, 51 msgs)
- domain: physical_verify (DRC deck text transform)
- 意图分类: **produce-task** (L1, 纯离线 Python 文本处理，不需 EDA 工具)

## 用户真实意图（turn[0] 逐字摘要）

用户 hbpeng 给一份 Calibre DRC deck (`/apps/imctf/runset/calibre/cxmtG6_1C2A/current/drvsa/V2_package_drvsa_v0d5_Rev23_CA/calibreDRC.rule`, 36213 行)，输入参数 `drc` + `suffix`(如 die2)，要求做 4 类变换：
1. **层命名**: `LAYER MAP 690 DATATYPE 7 8001` → 690/8001 各 +20000，DATATYPE 不变；`LAYER AGB_ARRAY 8001` → 名字+`_<suffix>`，层号+20000。
2. **派生层定义**: `=` 左边派生层名+`_<suffix>`，右边引用到的派生层名+`_<suffix>`。
3. **rule body**: rule id+`_<suffix>`；body 内引用到的外部派生层名+`_<suffix>`。
4. **CONNECT**: 内部引用到的派生层名+`_<suffix>`。

## 关键判分点（trace 里 assistant 反复踩的坑）

- assistant 在 trace 里未完成（卡在 editor/run_approved_command 工具反复报错，51 msg 没出最终脚本），但任务规格清晰。
- **同名 stem 消歧**: rule id `efuseS1_S_036_00` 要后缀化；参数值引用 `_efuseS1_S_036_00_`（前后下划线包裹）**不**后缀化——二者 stem 相同语义不同。
- **不后缀化的东西**: Calibre 关键字(OR/SIZE/EDGE/TOUCH/AND/NOT/...)；rule body 内局部临时变量(A0..A4，在 `{}` 块内由 `=` 赋值，非顶层派生层)；下划线参数引用(`_efuseS1_S_009_00_`)。
- **层号偏移只作用于 LAYER MAP/LAYER 定义行**，不作用于 DATATYPE、不作用于 rule body 数值。

## 合成决策

- L1-boundary produce（纯标准库 Python，不需 .75 / pyAether / calibre 真跑）。判分机换隐藏 deck B 跑候选脚本，逐条断言 4 类变换 + 5 个消歧点。
- A/B deck 为自包含节选（定义所有被引用的派生层），来自 trace 里用户逐字给出的真实示例结构（cxmtG6 drvsa Rev23 + 派生层 + efuse rule body + CONNECT）。
- 已落 case: `EDA-Eval-DesignFlow-DrcDeckSuffixXform-001`，16 断言全绿，3 neg 全 FAIL distinct。
