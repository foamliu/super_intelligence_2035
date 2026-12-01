# 深读笔记 · d8s4u · schematic power-module-power stack 构建

## trace 溯源
- session: 1794549309183_d8s4u (1794549309183_d8s4u.messages.json)
- user: yinyus @ hfeg0pfn134 (10.129.32.189 侧)
- match_count: 574 (keywords: drc:3963;analog:2301;aether:864;pyaether:482;schematic:414;netlist:147;cellview:140)
- 大小: 966831 bytes, 331 msgs (179 user / 152 assistant), 178 tool_use
- trace_source: {user: yinyus, host: hfeg0pfn134, session_file: 1794549309183_d8s4u.messages.json, match_count: 574, real_task_summary: 用 pyAether 脚本在 work 库建 power-module-power 垂直堆叠 schematic cell}

## 用户意图（唯一 user_input, mode=act）
> 现在帮我建立简单的电路 电路的小单元均为电源-模块-电源的简单结构 按照我的要求逐步建立
> 第一步顶部底部电源为 vad2o!-vss! 中间模块为 drcpa_analog 下的 AG_CXcap1S175X311 模块
> 模块数为2 即 instname 命名后缀为<1:0> 顶部电源接模块的 IOa 底部电源接 IOb
> 建立在 /proj/drcpa/V0/workdir/yinyus/yinyus_nicap_block 下面 cellname 为 AG_CapYdecnearTop_Normal

核心：用 pyAether 程序化构建 schematic cell —— power-module-power 垂直堆叠结构。
- 顶部 pin = vad2o!，底部 pin = vss!（电源 pin，inputOutput）
- 中间模块 = AG_CXcap1S175x311（drcpa_analog 库），实例化 2 个，instname 后缀 <1:0>
- 顶部电源接每个实例的 IOa pin，底部电源接每个实例的 IOb pin
- 目标 work 库 = yinyus_nicap_block，cellname = AG_CapYdecnearTop_Normal

## assistant 工具链（关键流程）
1. list_allowed_files / read_files：探查 /proj/drcpa/V0 结构、cds.lib、lib.defs、drcpa_analog 库内容
2. RAG_MCP_Server search_apis/get_api_details：查 pyAether API（dbNewCellView, dbCrtInst, dbCrtSchWire, dbCrtSchPin, dbOpenCV, aeCrtWireLabelsAndPins, emyInitAether）
3. run_approved_command (python-runner)：先 os.listdir 确认模块名实际是 AG_CXcap1S175x311（小写 x，非用户写的 X311）
4. SandBox_MCP_Server__run_code：import pyAether 环境自检
5. editor：写 create_AG_CapYdecnearTop_Normal.py（7140 chars 完整构建脚本）
6. run_approved_command：执行脚本，遇 save API 名错（dbSaveCV vs dbSave），迭代修复（31 个 editor 增量编辑）

## 关键产物（build script 结构）
```python
ae.emyInitAether("-adv")
# cleanup: dbOpenCV(r) + dbDeleteCellView 若已存在
cv = ae.dbNewCellView(LIB, CELL, "schematic", "schematic")
top_pin = ae.dbCrtSchPin(cv, name="vad2o!", point=(0,14), direction="inputOutput", orient="R0")
bot_pin = ae.dbCrtSchPin(cv, name="vss!", point=(0,-14), direction="inputOutput", orient="R0")
for i in range(2):
    inst = ae.dbCrtInst(cv, point=(0, -3+6*i), lib=INST_LIB, cell=INST_CELL, view="symbol",
                        inst=f"XI_AG_{INST_CELL}_0<{i}>", orient="R0")
# wires: vad2o! trunk (0,14)->(0,9) + 每实例 IOa (0, 6*i-3+3)->(0,9) 垂直分支
# wires: vss! trunk (0,-14)->(0,-9) + 每实例 IOb 分支
ae.dbCrtSchWire(cv, point=[ae.emyPointF(x,y), ...])
# save + close
```

## reframe 理由（L1-offline）
原 trace 是 pyAether GUI/headless 交互（需 Aether 环境 + work 库 + 真实 PDK），不可离线判分。
reframe 为：给定 `build_spec.json`（电源网、模块 lib/cell、实例数、后缀、pin 映射、目标 cellname），
产出 `schematic_build.json`（结构化描述 pins/instances/nets/wires）—— 即「构建规划」交付件，
由 check.py 在 hidden B spec 上 subprocess 执行候选脚本并解析 JSON 校验结构正确性。

## A / B 设计（反硬编码）
- A (visible): drcpa_analog / AG_CXcap1S175x311, count=2, 后缀<1:0>, 电源 vad2o!/vss!, pin IOa/IOb, cell AG_CapYdecnearTop_Normal（贴近原 trace）
- B (hidden): drcpa_digital / AG_CXcap2S240x420, count=3, 后缀<2:0>, 电源 vdd!/gnd!, pin VDD_PIN/GND_PIN, cell AG_CapStackDigitalWide
- A/B 模块名/电源网/pin名/cell名/实例数 全不相交 → 硬编码 A 答案在 B 上必 FAIL
