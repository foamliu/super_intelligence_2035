# 深读笔记 · artn9 · R1b7 LATCH05C symbol geometry checker

- session: `1795588134935_artn9.messages.json`
- user: jiashengz · host: hfeg0pkn004 · mc=362 · domain: layout_aether (symbol/schematic)
- trace_source keywords: aether:593;netlist:455;schematic:241;pyaether:161;dbopencv:151;lvs:36;cellview:32;drc:21
- 标题: "验证7" · 310 msgs · 1.7MB · 2026-11-25

## 用户真实意图（演变）

1. **初始任务**（来自 context summary，本 session 是续接）：用 `/proj/train/V0_NCG_HF_Aether/workdir/jiashengz/source` 的 {hierarchy, netlist, placementguide} 在 R1b7 库搭 12 个 cell（6 NOT leaf / 3 TRI_NOTAD leaf / 3 module：LATCH05C/BUF2X6/D_KD145）。硬规则：三份源一次读完先出交叉检查清单、内部串联节点必须立刻 dbCrtSchWireName 命名、每 cell 收尾跑断言批（check&save==0errors / instTerm→(pin,netName) 逐条相等 / on_grid / 共线审计 0 SHORT / 0 匿名 net）。
2. **电源连线修正**：只有面向电源轨的最外层 S 接 vcc!/vss!，串联堆内层 S 是信号线；bulk 通过短 stub net-by-name 接电源。
3. **symbol 审计**（本 session 主线）：LATCH05C symbol 多了一根线（ghost lead-out），用户质问"新增了没检出，那删了是不是也检测不出" → 推动建一个**symbol 几何检查器**，能检出 ghost lead-out / 缺失 lead / port 静默改用。

## 助手工具链与产物

- 在 `/home/jiashengz/agentdir/train/V0_NCG_HF_Aether/` 反复编辑 `r1b7_symcheck.py`（generator）+ `r1b7_symcheck_sandbox.py`（生成的沙盒脚本）。
- 经 SandBox_MCP_Server__run_code（lang=pyAether，host=aether，本机 hfeg0pkn004 的沙盒服务）反复跑：emyInitAether("-adv") + emyInitDb() + dbOpenCVByType("R1b7"/"LATCH05C" 与 "stdcells_ac"/"latqGSx1", "symbol","symbol","r")。
- **核心产物 = `r1b7_symcheck.py`**：实现两道 gate
  - **G3-6 assert_geom_match**：target vs reference 几何签名比对（body bbox / dev_lines set / dev_ellipses set），带 CROP_PORTS（裁掉 reference 有而 target 无的 port 的 lead）+ RENAMED_PORTS（位置→(ref名,target名,必需lead段)）声明；port-map 完整性（每个 reference port 位置必须声明为 CROP 或 RENAME，否则报 PORT-MAP GAP）；rename 双向验证（target 名在位 + 必需 lead 段存在 + reference 旧名已不在）。
  - **G3-9-1 assert_port_ownership**：pin-Ellipse census 为权威 port 集；rail port（vcc/vss/vbp/vbn）声明 target=None 必须缺失；ghost lead-out / orphan lead 检出。
  - **负样本矩阵**：8 个变异场景（删 bubble lead / rename 漏 lead / ghost Lat lead-out / D lead 漏 / ref==target 退化 / undeclared ref port / drop rename 项 / rail port 残留）全部必须被 CAUGHT。
- 最终自验（idx181/183）：4/4 positive PASS，8/8 negative 全捕获，无漏报。随后同步规则进 skill 文件。

## 真实几何数据（从 r1b7_symcheck.py 声明 + trace DB readback 提取，坐标已 round 到 4 位）

- **CROP_PORTS** (stdcells_ac/latqGSx1): `Lat -> (0.0, 0.25)`
- **RENAMED_PORTS**（位置→(ref名,target名,必需lead段)）:
  - (0.0, 0.0) → (LatN, CK, [((0.125,0.0),(0.0,0.0))])  # ref stub，现 CK
  - (0.0, 0.5) → (D, D, [((0.1875,0.5),(0.0,0.5))])
  - (0.75, 0.5) → (Q, Q, [((0.75,0.5),(0.5625,0.5))])
  - (0.75, 0.0) → (Qn, Qn, [])  # 经 bubble
  - (0.25, 0.625) → (vcc, None, [])  # rail，target 必须缺失
  - (0.3313, 0.625) → (vbp, None, [])
  - (0.25, -0.125) → (vss, None, [])
  - (0.375, -0.125) → (vbn, None, [])
- **RAIL_PINS**: vcc/vss/vbp/vbn/vbulkp/vbulkn/gnd/vdd/VDD/GND
- geom_sig 结构: `{body:[x0,y0,x1,y1], dev_lines:[[ [x,y],... ],...], dev_ellipses:[[x0,y0,x1,y1],...], eval_instance, eval_device, pins:{name:[cx,cy]}}`
- pin_census: `{(cx,cy): [name,...]}`（一个位置可多名）

## 造题评估

- **强 L2.live 候选**：判分实质依赖真实 Aether symbol DB 产物（geometry signatures from dbOpenCVByType）。
- **阻塞**：所需库 R1b7 / stdcells_ac 是 hfeg0pkn004 主机专属（jiashengz workdir），.75 沙盒只有 PierceLib_test / 018um_PDK；经 ssh 直跑 pyAether 失败（pyAether 编译 for python3.9，pyaether_run.sh 用 python3.7 → ModuleNotFoundError；hfeg0pkn004 的 SandBox_MCP_Server 是独立服务，.75 不可调）。类比 A r1292 先例（pyAether 沙盒缺 API ⇒ L1-boundary 须显式声明理由）。
- **L1 变体可行但需工作量**：把 geom_sig 从读 DB 改为读 JSON fixture（真实坐标已在上面），参考解 = r1b7_symcheck.py 的 gate 逻辑重构为纯 stdlib + JSON 输入；hidden B = 另一对 cell 的几何（需从 trace 182KB tool_results 精挖 LATCH05C/latqGSx1 的完整 dev_lines/dev_ellipses/body 输出，或基于已验证坐标重构）；negatives = 8 个变异场景。需 ≥8 断言 + 三假 FAIL + selftest。单轮 40min 内难保质量。
- **决策**：park 本 session（理由：L2.live 阻塞于主机专属 DB；L1 变体需精挖 fixture，本轮预算不足）。DEBT 1：L1 变体的 fixture 精挖 + 参考解重构待下轮。

## 下轮选项
1. 精挖 trace tool_results（p5_out.txt 182KB）取 LATCH05C/latqGSx1 完整 geom_sig → 建 L1 变体（port-map completeness + geom match checker，纯 stdlib + JSON fixture）。
2. 或选更简单 L1-able 候选（fresh_C_r1592.tsv 余项：vmitm/amn6z/7ejqh/uvw7l 等）。

---

## r1610 补充：完整 geom_sig 实跑提取（DEBT 闭合）

经 eda_flow open_session + ssh .75→hfeg0pkn004 scp messages.json(1.7MB/310msgs) → python 解析
tool_results，取出真实 geom_sig（坐标 round 4 位，与上面 CROP/RENAMED 声明自洽）：

**target LATCH05C**（trace HIT 3，DB readback）：
- body: [0.0, -0.125, 0.75, 0.625]
- pins: {CK:(0,0), D:(0,0.5), Q:(0.75,0.5), Qn:(0.75,0)}
- dev_ellipses: [[0.125,-0.0312,0.1875,0.0312](CK/LatN clock bubble), [0.6562,-0.0312,0.7188,0.0312](Qn bubble)]
- dev_lines (7): CK-lead / D-lead / body-frame(5点折线) / Qn-inner-bubble-lead / body-corner / Qn-outer-bubble-lead / Q-lead

**reference latqGSx1**（trace HIT 9，ref census + ref dev_lines after crop）：
- body: [0.0, -0.125, 0.75, 0.625]（同 target）
- pins (census 8): {LatN:(0,0), Lat:(0,0.25), D:(0,0.5), vss:(0.25,-0.125), vcc:(0.25,0.625), vbp:(0.3313,0.625), vbn:(0.375,-0.125), Q:(0.75,0.5)}  —— **reference 无 Qn**
- dev_ellipses: [[0.125,-0.0312,0.1875,0.0312]]（仅 LatN bubble；reference 无 Qn → 无第二个 bubble。从 target ellipses 与 census 推断，target 的 Qn bubble 是 target-only）
- dev_lines (6): LatN-lead / Lat-lead(crop) / D-lead / body-frame / body-corner / Q-lead

**gate 语义敲定**（pure stdlib 重构，faithful to r1b7_symcheck）：
- assert_port_ownership(sig, rail_pins)：body 存在；rail pin 必须缺失；每个信号端口有 dev_line 顶点落在身上；触达 body 竖直边(x=body[0]/body[2])的 lead 端点必须落在端口上（ghost lead-out 检出）。
- assert_geom_match(target, ref, crop_ports, renamed_ports)：port-map 完整性（ref 每个端口位置须在 crop/renamed 声明中）；body 匹配；rename 校验（target_name 在位 / ref_name!=target_name 时旧名须消失 / required_leads 存在 / rail target_name=None 时该位置 target 无 pin）；核心导线集比对——两侧各删 "bubble lead"（任一顶点落在 dev_ellipses 内的 polyline）+ reference 侧再删通向 crop 端口的 lead，剩余集合须相等。

**Qn 处理**：reference 无 Qn，RENAMED 的 (0.75,0)→(Qn,Qn,[]) 是 same-name 声明（ref_name==target_name → 跳过"旧名消失"检查），target 的 Qn bubble leads 经 bubble-lead 豁免自动从核心集移除，故 target_core==ref_core 成立（验证：target_core={D-lead,body-frame,corner,Q-lead}==ref_core）。

**交付**：EDA-Eval-DesignFlow-SymbolGeomPortChecker-001（cases/C/，L1，judge_layers [L0,L1]）。ref symcheck_ref.py + _data.py(真实坐标+8 负样本) + check.py(14 断言) + negative_selftest(8/8 CAUGHT) + solve.py。自验：ref check PASS / 3 假(空壳·always-True·geom-gutted)全 FAIL / SKIP_RUN=1 部署 leak 自检过 / harness-sim 端到端 PASS。DEBT 1→0。
