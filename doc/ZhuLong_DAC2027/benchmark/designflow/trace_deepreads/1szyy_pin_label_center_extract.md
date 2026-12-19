# Deepread: 1795761132139_1szyy (laryu@hfeg0pkn002) — pyAether pin/label center extraction

- **trace**: 1795761132139_1szyy · laryu · hfeg0pkn002 · mc186 · kw: pyaether:289;cellview:244;dbget:122;aether:84;schematic:59;dbopencv:43;cmos:28;analog:28
- **domain**: layout_aether (pyAether cellview figure classification)
- **session**: 137 msgs / 706KB / 4 real user turns
- **open view**: `A_testLary TEST layout` (lib A_testLary, cell TEST, view layout)

## User intent (trace-faithful, original words)

1. 「我现在打开的这个view，给我写一个python脚本，获取pin的中心点坐标」
2. 「ae.aeGetCurDesign().terminals ... terminals[0].pins[0].fig ... 找到这个pin的center坐标，作业目录 /proj/drvsa/V0_CAD_TEST_20260929/workdir/laryu/zl」
3. 「再把图中label的中心点坐标抓出来，也就是图中的a的中心点坐标」
4. 「如果我还想把名称获取出来呢，就是把A和a获取出来」
5. 「ae.aeGetCurDesign().shapes 返回5个值...shapes[2].text返回值是A，我以为是a，可以解释一下返回5个值具体是哪些图形吗？」
6. 「为什么5个图形不包括via呢」

## Agent exploration & key findings

- 探索 pyAether API: aeGetCurDesign(), terminals[].pins[].fig.bbox (emyBoxF l/b/r/t), cv.shapes, cv.vias, cv.viaHeaders, cv.instances
- 参考 PinsSchLay.py (de-facto pattern: cv.shapes filtered by .pin, name via pin.pin.net.name, bbox via .bbox, center via .center)
- 实测 view `A_testLary TEST layout` 的 5 个 shapes:
  - shapes[0] emyRect layer=text bbox=(0.07,0.20,0.11,0.24) isPin=True net=A term=A → **物理 pin**, center (0.09, 0.22)
  - shapes[1] emyText layer=text text="A" bbox=(0.0814,0.2043,0.0986,0.2357) isPin=False → **label "A"** (pin 文本标注), center (0.09, 0.22)
  - shapes[2] emyRect layer=M1A bbox=(-0.1664,-0.0881,0.2336,0.06) isPin=False → **几何矩形**, center (0.0336, -0.01405)
  - shapes[3] emyRect layer=M2A bbox=(-0.0912,-0.2338,0.1386,0.2662) isPin=False → **几何矩形**, center (0.0237, 0.0162)
  - shapes[4] emyText layer=text text="a" bbox=(-0.0691,0.2243,-0.0509,0.2557) isPin=False → **label "a"** (独立注释), center (-0.06, 0.24)
- via 集合 (cv.vias, 与 shapes 分桶): 1 个 emyCustomVia (有 bbox/getViaDefName); cv.viaHeaders=2; cv.instances=0
- terminals=1 (A, pin P__0, fig bbox=(0.07,0.20,0.11,0.24))
- **关键洞察**: cv.shapes 不含 via (pyAether 按类别分桶: shapes / vias / instances / terminals / nets 独立集合); shapes[2] 是 emyRect 无 text 属性, 必须 type=="emyText" 过滤 label; dbu = um × 1000 (0.09µm=900dbu, -0.06µm=-600dbu)
- 分类规则: physical_pin (hasPin/isPin=True, 带 net/term) / label (emyText 且非 pin, 进一步 is_pin_label 当 text 与某 pin net 同名) / geometry (非 pin 非 emyText)

## Reframe: analysis-QA → script-deliverable (LIVE-NA, L1)

真实任务依赖 laryu 的 GUI 打开 view (hfeg0pkn002)，.75 沙盒拿不到该 view。reframe 为离线脚本:
- 输入: pyAether cellview 对象集合的 JSON 快照 (shapes[via type/layer/bbox/text/isPin/pin{net,term}], vias[type/via_def/bbox], viaHeaders/count, terminals[pins[fig]], instances/count, dbu_per_um)
- 交付: `pin_label_center_extract.py <cellview.json> <out.json>` 解析快照, 分类图元, 计算 center (um + dbu), 输出结构化 JSON
- 关键判分牙: ①center 必须由 bbox (l+r)/2,(b+t)/2 计算 (杀 hardcode) ②isPin 区分物理 pin vs label vs geometry ③emyText 过滤 label (杀"读 shape[2].text"的 naive stub, emyRect 无 text) ④vias 从 cv.vias 集合取, 不在 shapes 里 (杀只遍历 shapes 的 stub) ⑤dbu 换算 um×1000 ⑥is_pin_label 当 label text 与某 pin net 同名
- judge_layers=[L0,L1], LIVE-NA (纯 JSON 解析无真 EDA 依赖)

## hidden-B 设计 (与 A 结构不同, 杀 hardcode-A)

- cellview "DemoLib INVERTER layout", 3 terminals (IN/OUT/VSS) 各 1 pin, 9 shapes (3 pin rect + 4 emyText label[3 pin-label + 1 独立注释 inv_core] + 1 emyRect M1 + 1 emyPath M2), 2 vias (emyCustomVia VIA1_M1_M2 / VIA2_M2_M3), viaHeaders=2, instances=0
- 不同 cell/term/pin/label/viaDef/layers/coords (含负坐标 VSS, path 类型) 防 hardcode A 答案
- 15+ 独立断言: counts 8 字段 / physical_pins 3 个 center / labels 4 个含 is_pin_label 真假 / geometries 2 个含 emyPath / vias 2 个 center+via_def / vias_in_shapes==0 / dbu centers

## 选料备注

- laryu 已有 9 个 C case (DrcDensityRuleParse/DrcResultsCornerExtract/PinFloatAether/SvrfBraceAnalyzer/SvrfRuleExplain/ViaEnclosureDistCheck/VssPunchRuleGen/PyAetherPyCharmEnvProbe/SvrfPowerNetExtract) 均非「cellview figure 分类 + pin/label center 提取」主题, topic-level 不重复
- session 1szyy 在 4-shard ledger 中 FRESH (未 claim), 本轮 claim
