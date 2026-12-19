# Deepread 8pb89 — robin1l@hfeg0plg85 (mc=99, aether:1867/schematic:90/pyaether:70)

## Trace
- 31 msgs / 1.26MB (dict 格式, messages 数组)
- 唯一真实用户消息 2 条:
  - msg[0]: 「在Aether里怎么将shape替换成via」
  - msg[16]: 「我需要在Aether中选中一部分shapes类型的V2 drawing,然后将其替换成via类型的V2_l,怎么操作」
- 其余 user msg 为 tool_result (read_files / RAG search_apis / get_api_details 返回)

## Agent 工作流
1. 调 aether-tool-qa skill → 读 Aether 参考手册 part_V_Layout_Editor.md (Via 章节 52.18, Create→Via, Generate From=Shape)
2. RAG search_apis: "replace shape with via convert shape to via create via from shape" (lang=skill + pyAether)
   - 命中 viaGenerateViasFromShapes / aeGenerateViasFromShapes / aeViaGenerateViasAtPoint / aeGenerateViasInArea / aeConvertShapeToPolygon
3. get_api_details: aeGenerateViasFromShapes / aeViaGetViaOptions / aeGetSelSet / aeSelectAll / aeCreateRect / aeDeleteObj
4. search_apis: "select shapes by layer purpose" → leGuiSelByLayer; "get selected shapes" → aeGetObjectSelectedSet; "delete shape" → aeDeleteObj
5. 最终答 (msg[30]): GUI 手动操作 (Create→Via, F3, Mode=Manual, Generate From=Shape, Via Def=V2_l) + pyAether 脚本思路 (leGuiSelByLayer → aeGetObjectSelectedSet → aeViaGetViaOptions/aeViaSetViaDef → aeGenerateViasFromShapes → aeDeleteObj)

## 任务性质
- **doc-search / tool-Q&A**: 用户要"怎么操作", 交付物=知识(步骤+脚本思路), 非计算产物
- 关键词 aether:1867 来自 agent 读参考手册(1867 次 aether 词命中), 非 1867 个独立动作

## Reframe 评估
- **L1-offline reframe 不可行(无牙)**: 可改写成"读 Aether API 参考目录 JSON → 输出有序 API 调用计划", 但判分只能查 API 名/顺序, §4.9 fake-print-only(打印期望 API 名)会 PASS, 无 hidden-B 牙
- **L2.live reframe 可行但重**: 写 pyAether 脚本 select V2 drawing shapes → generate V2_l vias → delete originals, 需在 Aether 建 cellview+V2 shapes+V2_l via-def 测试夹具, check_live 验证 via 生成+原 shape 删除. 夹具 setup 过重, 本轮预算不足
- **结论**: park, 留 L2.live track 后续处理

## 与既有 D case 区别
- D 现有 case 多为 L1-offline 解析/提取类(netlist/waveform/CDL/.mt0/.sp 解析), 交付物=结构化 JSON
- 本案交付物=操作知识, 属 doc-search 类, 需 L2.live 才能有牙
- 无重复风险
