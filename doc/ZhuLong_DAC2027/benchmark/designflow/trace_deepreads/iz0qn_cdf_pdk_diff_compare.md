# iz0qn — zhiqiangz@hfeg0pkn001 (mc184) — CDF cPDK vs ePDK 参数差异对比

## trace 锚点
- session: 1796191046588_iz0qn.messages.json
- user: zhiqiangz / host: hfeg0pkn001 / match_count: 184
- keywords: pdk:8887;aether:463;hspice:277;netlist:215;spectre:202;lvs:129;mixed-signal:103;pyaether:91
- 129 msgs, 12 user turns
- brand-new user (不在任何 shard 台账)

## 用户意图演进
- U#1: 写脚本，抓取 /proj/ldcaa/V0/workdir/zhiqiangz/HL_ePDK1201/test/cdfVS/ 下 pdk1_libInfo.json 与 pdk2_libInfo.json 中器件相关参数值不同的
- U#2: 输出结果中不要有中文字符
- U#3-6: aether MCP / cdfDump.tcl load (探索，报错 invalid command name)
- U#7-11: 对比 cdf_output_cpdk 与 cdf_output_epdk 两个目录（cpdk=Cadence SKILL, epdk=Aether Tcl），同器件类型 CDF，排除语法不同，找出是否有不同参数（多次refine：排除语法不同 / 同器件类型）

## 真实 CDF 格式（从 trace tool_result 提取）
### ePDK (Aether Tcl)
```
set  LIBRARY hlmc22ull
set  CELL    nlvt_ckt
set cdfDataId [cdfGetCDF -libName $LIBRARY -cellName $CELL]
set cdfDataId [cdfCreateCDF -lib $LIBRARY -cell $CELL -simInfoOrder "eldoD spectre hspiceD auLvs auCdl ams UltraSim "]
cdfCreateParam -cdfDataId $cdfDataId \
	-name          {model} \
	-prompt        {Model Name} \
	-defValue      {nlvt_ckt} \
	-paramType     {string} \
	-display       {hlmc22ULLmosDisplay('model)} \
	-editable      {nil} \
	-parseAsCEL    {yes}
```
### cPDK (Cadence SKILL)
```
    cdfCreateParam( cdfId
        ?name           "recommendRule"
        ?prompt         "Apply Recommmended Rules"
        ?type           "boolean"
        ?display        "nil"
        ?callback       "hlmc22ULLmosCB('recommendRule)"
    )
    cdfCreateParam( cdfId
        ?name           "connectGates"
        ?defValue       "None"
        ?choices        '("None" "Top" "Bottom" "Both")
        ?type           "radio"
        ?display        "hlmc22ULLmosDisplay('connectGates)"
        ?storeDefault   "yes"
    )
```

## 关键格式差异（assistant 诊断）
- 命名: SKILL `?key "v"` vs Tcl `-key {v}`
- paramType: SKILL `?type` ↔ Tcl `-paramType`（同义键）
- 布尔: SKILL t/nil/yes vs Tcl {t}/{nil}/{yes}/1
- 数值 SI: 30n=30e-9, 1K=1000, 50n=50e-9
- choices: SKILL '("a" "b") vs Tcl {a b} 或 {"a" "b"}，顺序可能不同
- flag 缺省: storeDefault/parseAsNumber/parseAsCEL 缺失 vs "no" 等价
- cdfDataId: epdk 特有句柄，剔除
- nil vs 空串 等价
- simInfo: SKILL `cdfId->simInfo->X = '(...)` vs Tcl `cdfSetSimInfo`

## assistant 最终交付
`compare_cdf_dirs.py` — 按器件名(stem)配对，解析两种语法，归一化语法级差异（布尔/数值SI/空白/列表/flag缺省/nil空串/cdfDataId），输出真实参数差异（param-only-in-one-side / attr值不同 / platform callback/display / simInfo review）。SUMMARY + report.txt + diffs.csv。
真实运行结果：129 cells common, 113/129 有真实参数差异, real attr diffs 10828, param-only 290, platform 474, syntax-excluded 801 (boolean-notation=788, whitespace=13)。

## 合成方案（portable L1 script_only, characterization）
- A (visible): cdf_output_cpdk/ + cdf_output_epdk/ 各 4 cell（SKILL+Tcl 双格式），含可控真实差异 + 语法级差异
- B (hidden): 4 不同 cell，不同差异模式（防背题）
- reference: compare_cdf_dirs.py（解析双格式→归一化→输出 report+csv）
- check ≥8 断言：SUMMARY cell数 / 真实diff检测 / param-only检测 / defValue diff / 语法diff不判real / units diff / 反硬编码B≠A / 确定性
