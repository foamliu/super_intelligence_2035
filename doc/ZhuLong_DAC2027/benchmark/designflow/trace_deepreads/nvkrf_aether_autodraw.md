# nvkrf 深读 — Aether 自动绘图 skill 检查

- session: `1789551745055_nvkrf.messages.json`
- user/host: e0020134 @ hfhds201 (mc=250, ledger domain=characterization, B shard)
- 144 msgs (85 user / 59 assistant), 2.2MB

## 用户意图（pinyin 中文）
1. "jiancha zhege eather" — 检查 Aether 环境
2. "jian cha xianzai zhege aether skillgansha de, shifounengyong" — 这两个 aether skill 干啥的，是否能用
3. **"chaoshi yong zheliang ge skill, lianjie aether, shixian zidong huatu"** — 用这两个 skill 连接 aether 实现自动画图（核心 produce 意图）
4. "Aether 服务在 10.129.8.137:59039 上监听 how" — Aether 启动方式
5. "nizai sandbox limian keyi shiyong shell he py me" — sandbox 能否跑 shell/py
6. "shaxiang de jianting duankou shi duoshao" — sandbox 监听端口

## 关键产物（assistant 行为）
- 读 `ip_port.json`：pyAether=10.129.8.137:59039, SKILL=27582
- 读两个 skill：`eda-aether-init`（强制每脚本开头 `emyInitAether("-adv")`）/ `eda-emydesign-attributes`（emyDesign 属性）
- RAG 查 API 详情：`emyInitAether / aeGetCurDesign / aeCreateRect(point=emyBoxF, layerName) / aeCreatePoly / dbNewCellView / aeOpenDesign / aeSaveDesign / aeCloseDesign / emyBoxF / emyPointF / emyFig / aeCreateLabel / aeSelectObject / aeMoveObj ...`
- 写 `aether_auto_draw_test.py`（完整可用）+ `aether_auto_draw_demo.py`（增量 editor 编辑搞乱结构）：NMOS+PMOS 各画 AA/PO/CO/M1 四层 rect + VDD/GND rail + `aeSaveDesign`
- 报告 SandBox MCP (127.0.0.1:9082) 不可达 + `run_commands` 策略禁用 → 脚本未实跑
- 找到 Aether 安装 `/apps/empyrean/aether/Aether_2025.09.sp1.hf7...`，bin/aether + setup.bash

## 合成决策
核心可合成 produce：**pyAether 自动绘图 plan 生成器** — 读 `device_spec.json`（lib/cell/view + nmos/pmos origin+W+L + vdd/gnd rail box+layer_key + layers 映射），按 eda-aether-init skill 规则（`emyInitAether("-adv")` 开头）生成结构化 `draw_plan.json`：init 块 + dbNewCellView/aeOpenDesign open 块 + rects 数组（NMOS 4 层 + PMOS 4 层 + VDD/GND rail 共 10 个 aeCreateRect，emyBoxF 坐标由 origin+W/L 几何规则派生）+ aeSaveDesign 块。

判定：produce-style，L1（静态判分，不连真 Aether）。check.py 用隐藏 spec B 跑生成器，校验 12 条独立断言（init/open/rects 数量/各 device 各层 box 坐标/rail box/layer 映射/save/反硬编 layer 名）。domain=characterization（pyAether 环境工具链，ledger 已标）。

## 不合成项
- "Aether 服务如何监听 / sandbox 端口" 等纯 Q&A → 分析型，弱 check，不单独立 case
