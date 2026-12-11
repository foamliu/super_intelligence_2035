# Forge-Fix L2.live 升级施工设计 — 5 case（batch2，2026-12-12，shard C）

> **状态**：设计（未实施）。供 C-shard full-budget + .75-available session 执行。
> **来源**：forge `GET /api/fixing` 2026-12-12 返 6 条 shard==C 待修（5 条本文件 + ScmosCrossProbeCsvGen-001 见 [batch1 单 case 设计](ScmosCrossProbeCsvGen_L2upgrade_design_2026-12-12.md)）。核验员统一要求 **L1→L2.live 升级**（真 EDA 工具执行）。
> **本轮未修原因**：**infra-block（铁律2，非能力结论）**。本 session 实测两路 EDA sandbox 均不可达：① `eda_flow` list_files timeout 600s @ `10.129.32.75:8670` ② `pyAether` MCP `run_code(probe=true)` ConnectionRefused。5 case 升级均需 .75 真 EDA 跑（Virtuoso SKILL / pyAether 高级 API），无法静态完成；红线禁止 fake L2 / `try/except:pass` 包实跑断言 / L2→L1 降级。故本轮做 turnkey 设计笔记（本文件），.75 恢复后 full-budget session 直接施工。
> **concurrent 避让**：concurrent C session 正在 `StarrcReleaseNoteGen-001`（第 7 条 fixing case，非 L2 升级，判分加固），commits 695ad660e/3cfcbd2da/17aab14ff（近 3h）。本文件落在 super_intelligence_2035 仓 trace_deepreads/，不碰 EDA-Flow-Bench 任何 fixing case 文件，零 collide 风险。

## §0 r2430 pyAether 突破事实（已验证，前置必读）

- `dbCreateLib(LIB, attachTechLib="basic")` → lib 落盘 ✅（**只有 `"basic"` tech 可用**；`cxmt10G3_LP`/`TECHLIB`/`zlc_work` 全 created=False）
- `dbNewCellView(LIB, cell, "layout", "maskLayout")` → emyDesign ✅
- `dbCrtInst(cv, point=pt, lib=LIB, cell=cn, view="layout", inst="I0")` → emyInst ✅ **非 None**（传 lib/cell/view 字符串，不传 master）
- `dbOpenCV(lib, cell, view)` **同 session** → emyDesign ✅；`cv2.instances` → tuple of emyScalarInst ✅；`inst.name/cellName/libName/origin/orient` 全可读
- **readback 必须同 session**（跨 session lib 未注册 → dbOpenCV 返 None）
- **rect 创建 blocker（未解）**：`basic` tech `lpps=()` 无任何 layer；`dbCrtRect(layer=...)` 全返 None；`cv.shapes` → `()`。需 PDK tech file 或 `aeCreateRect` 绕过（待探）。
- **本 batch2 5 case 的 EDA 工具分布**：
  - 3 case = **Virtuoso SKILL**（LayoutNonUniformScale / SchWireRebuildGen / SkillM1ShapeDeleteAudit）→ 走 `eda_flow run_code(host=virtuoso)`，**该路径尚未探针**（r2430 只探了 host=aether）
  - 1 case = **pyAether rect+layer+label 创建**（PGAssemblyLVS）→ 撞 rect blocker + label API（A r1292 先例：`dbCreateLabel` MISSING）
  - 1 case = **pyAether GDS import + LEF export**（Gds2Lef）→ `aeImportStream`/LEF export API 未探

## §1 共性：非侵入包装模板（5 case 统一）

```python
# === 非侵入包装：原 check 一字不动 → _check_static_impl ===
def _check_static_impl(deliverable, workdir):
    # 原 check() 函数体原封搬入（L0/L1 静态校验，保留兜底）
    ...

def check_static(deliverable, workdir):
    """L0/L1 静态收口，返回三元组 (passed, layers, detail)。"""
    try:
        _check_static_impl(deliverable, workdir)
        return (True, ["L0", "L1"], "static PASS")
    except Exception as e:
        return (False, [], f"static FAIL: {e}")

def check_live(sess):
    """L2.live：经 eda_flow 在 .75 真 EDA 跑候选交付件，断言真实产物。
    sess = EDASession 句柄（run_code/run_commands）。断言只增不减（≥6-8 条 live）。
    🚫 禁 try/except:pass 包实跑断言；🚫 禁 skip 实跑。
    """
    ...  # 各 case 特化，见 §2-§6

def check(deliverable, workdir):
    """兼容包装：框架双参调用入口。"""
    import sys, os
    _bench_root = os.environ.get("EDA_BENCH_ROOT") or "<derive>"
    sys.path.insert(0, os.path.join(_bench_root, "scripts"))
    try:
        from eda_flow_judge import EDASession
    except Exception:
        # 框架无 EDA 通路 → 回退静态（L0/L1），不假 L2
        return check_static(deliverable, workdir)
    with EDASession(task_id="<cid>", eval_id="<cid>", timeout=600) as sess:
        sp = check_static(deliverable, workdir)
        if not sp[0]:
            return sp
        return check_live(sess)
```

**judge_layers**：`["L0", "L1", "L2.live"]`（5 case 统一）。
**红线**：原 L1 static 断言（k 条）一字不动保留为 `_check_static_impl`；live 新增断言只增；🚫 不删静态条件；🚫 不降级；🚫 不为好跑降 required→optional。

## §2 Case: EDA-Eval-DesignFlow-Gds2Lef-001 (layout_aether)

- **核验员 revise_comment**（2026-12-11 05:39）：「任务难度降级，需使用eda环境。本应是个使用 Skipper / pyAether 两个eda工具的任务，需将任务描述+判分器升级至l2。该题为 优质case」
- **trace**：michael1l @ hfeg0pkn004，session `1794299476374_y9sz2`，mc=421。真任务=标准单元 memory macro 抽 LEF abstract（GDS + techfile.tf + gds.map → Skipper `ski-genlef` / pyAether `aeImportStream` + LEF export）。trace 中 pyAether 撞 license 过期/segfault，ski-genlef 报 GDS 缺子单元。
- **现状 L1**：`judge_layers=None`，k_check=14（a-n）。纯 Python `gds2lef.py` 解析 GDSII + 生成 LEF 5.8。prompt 明言「不随题附带 Skipper/pyAether 运行时…考的是纯标准库 GDSII 解析」。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「纯 Python gds2lef.py」改为「pyAether 脚本 `gds2lef_aether.py`：经 `aeImportStream` 导入隐藏 B GDS → 用 pyAether LEF export API 产 .lef」。保留 trace-faithful 场景（michael1l/抽lef/ski-genlef 卡缺子单元），补附件位置指引（§7）。披露可用 pyAether API 面（aeImportStream / LEF export）不手把手教。judge_layers=['L0','L1','L2.live']。
  2. **check_live(sess)**（编号续 static o-，目标 6-8 条）：
     - o. 候选脚本经 `sess.run_code(lang=pyAether, host=aether)` 在 B GDS 上执行，exit 0 + 产出非空 .lef
     - p. .lef 含 `VERSION 5.8` + `UNITS` + `DATABASE MICRONS`
     - q. B 的 3 个 cell 名（Buf8x/MUX2x/FLOP4x → B 换名）均作为 `MACRO` 出现
     - r. 每个 MACRO 的 `SIZE` 与 pyAether 读回的 cellview bbox 一致（容差 0.01）—— judge 用 `aeGetCellView`/`dbOpenCV` 独立读 bbox 比对
     - s. 每个 MACRO 含期望 PIN 集合（PIN 名/DIRECTION/PORT RECT 来自 pyAether 读回的 pin/terms）
     - t. OBS 含 M1 层 RECT（来自 pyAether 读回的 shapes）
     - u. 反硬编码：B fixture（不同 cell 名/几何）跑出与 A 不同的 MACRO（非硬编 A 名）
     - v. 确定性：同 B 两次跑 sha256 一致
  3. **非侵入包装**：原 14 条 static（a-n）→ `_check_static_impl`；check_live 新增 o-v（≥8）。
  4. **reference**：新增 `gds2lef_aether.py`（真 aeImportStream + LEF export）。
  5. **negative**（L2 增量）：`no_import_stream.py`（不 import GDS，硬编 LEF）→ check_live 崩；`empty_lef.py`（import 但不 export，空 .lef）→ FAIL；`hardcode_a_macros.py`（硬编 A cell）→ B FAIL。
- **probe go/no-go 门（.75 恢复后先跑，CRITICAL）**：
  1. `aeImportStream`（GDS stream 导入）是否 callable 且功能可用？（search_apis 命中待验）
  2. LEF export API（`aeExportLef` / `dbExportLef` / Skipper `ski-genlef`）是否可用？
  3. `basic` tech lib 能否产 LEF abstract，还是需 PDK techfile？（GDS 自带 layer，import 后或可读，但 LEF export 可能需 tech）
  4. 任一 API MISSING/功能不可 ⇒ **记 infra（铁律2），该 case 降级本轮跳过**，🚫 不假 L2、🚫 不静默回 L1。上报 forge 需 infra escalation。
- **难度评估**：本 batch 最难（2 个 unprobed API 链：GDS import + LEF export）。建议最后做。

## §3 Case: EDA-Eval-DesignFlow-LayoutNonUniformScale-001 (layout_virtuoso)

- **核验员 revise_comment**（2026-12-11 06:36）：「该任务需使用virtuoso工具，任务描述中也有相关说明：生成一个 skill 脚本，应用于 virtuoso layout，将 layout X 方向放大到原来的 1.1 倍，Y 方向缩小到原来的 0.9 倍。所以交付件应该为skill代码即.il文件。判分器需真正执行交付件进行判分。该case任务描述+判分器均需升级至l2」
- **trace**：wenjiel @ hfeg0plg77，session `1795571289156_1kfpb`，mc=384。真任务=Virtuoso layout 非均匀缩放 SKILL `leNonUniformScale`（X×1.1, Y×0.9）：flatten instances（leFlattenInst 32 级）+ convert path/donut/ellipse→polygon + scale rect/polygon/pathSeg/label about (0,0)。
- **现状 L1**：`judge_layers=None`，k_check=11。纯 Python `layout_scaler.py` 操作 JSON layout state。attachments 含 layout_A.json（rect+polygon+pathSeg+donut+ellipse+label+instance）。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「纯 Python layout_scaler.py」改为「Virtuoso SKILL `leNonUniformScale.il`：在 .75 Virtuoso 沙盒里 flatten + convert + scale 真实 cellview」。保留 trace 原话（X×1.1/Y×0.9/flatten/convert/scale）。judge_layers=['L0','L1','L2.live']。
  2. **check_live(sess)**（续 static l-，目标 6-8 条）：
     - l. 候选 .il 经 `sess.run_code(lang=skill, host=virtuoso)` 在 judge 自备 fixture cellview 上执行，exit 0
     - m. 执行后 cellview 无 instance 残留（flatten 成功，`dbGetInstList` 空）
     - n. 输出 shape 数 == base shapes + Σ instance shapes（flatten 后总数）
     - o. 无 donut/ellipse 残留（convert 成功，全转 polygon）
     - p. 任一 rect 的 bBox == origin + (p-origin)×(1.1, 0.9)，独立复算逐条比对（容差 1e-4）
     - q. 任一 polygon 顶点 == (v-origin)×(1.1, 0.9)，独立复算
     - r. pathSeg 端点×(1.1,0.9) + width×min(1.1,0.9)，独立复算
     - s. label origin×(1.1,0.9) + height×0.9
     - t. 反硬编码：B fixture（不同 shape 坐标/数量）跑出与 A 不同结果
  3. **非侵入包装**：原 11 条 static → `_check_static_impl`；check_live 新增 l-t（≥9）。
  4. **reference**：新增 `leNonUniformScale.il`（复刻 trace 真实 SKILL，trace 已有 gold `leNonUniformScale.il`）。
  5. **negative**：`no_flatten.il`（不 flatten，instance 残留）→ FAIL；`no_convert.il`（donut/ellipse 残留）→ FAIL；`hardcode_a.il`（硬编 A 坐标）→ B FAIL。
- **judge 侧 fixture**：judge 用 SKILL/dbGet 在 .75 Virtuoso 建一个含 rect/polygon/pathSeg/donut/ellipse/label/instance 的 cellview（需 layer-bearing tech，非 basic）。**注意 rect/layer blocker**：Virtuoso 自带 PDK tech（非 pyAether basic），应可创 layer shape——但需探针确认。
- **probe go/no-go 门**：
  1. **`eda_flow run_code(lang=skill, host=virtuoso)` 是否可用？**（本 batch 的 GATING 探针，3 个 Virtuoso case 共用）
  2. Virtuoso 能否建含多 shape 类型的 fixture cellview？（需 techfile + layer）
  3. `leFlattenInst` / `dbConvertDonutToPolygon` / `dbConvertEllipseToPolygon` / `dbGetPathBoundary` 是否可用？
  4. 任一 MISSING ⇒ 记 infra，该 case 降级跳过。

## §4 Case: EDA-Eval-DesignFlow-PGAssemblyLVS-001 (pg_layout)

- **核验员 revise_comment**（2026-12-11 06:39）：「该任务需使用eda环境，当前任务描述+判分器均属于l1。任务描述中已经说明用户想要实现的功能。eda环境可达，需将任务描述+判分器均升级至l2」
- **trace**：jianhaiq @ hfeg0pkn004，session `1791795204650_viv7y`，mc=334。真任务=用 NTN_right_layout.gds（mos）+ GateRes_right_layout.gds（res）两个 pattern 产生 ntn_to_ntn.gds（2 mos 上下镜像 + 中间竖放 res + PG_drawing 连 + PG_pin label ATTACH5/ATTACH7）+ netlist + runlvs。
- **现状 L1**：`judge_layers=None`，k_check=21。纯 Python `plan_gen.py` 产装配 plan JSON（不真建 GDS/不跑 LVS）。attachments 含 mos/res pattern spec + assembly_rules + layer_map（PG_drawing=8167/PG_NCH=8169/PG_pin=8183/AT4_NCH=8026）。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「plan_gen.py 产 plan JSON」改为「pyAether 脚本 `build_ntn_assembly.py`：真建 2 mos（R0/MY 镜像）+ res（竖放）+ PG_drawing 连接 rect + PG_pin label（ATTACH5/ATTACH7）+ 产 GDS + 产 CDL netlist」+ 可选跑 calibre LVS。judge_layers=['L0','L1','L2.live']。
  2. **check_live(sess)**（续 static v-，目标 6-8 条）：
     - v. 候选脚本经 `sess.run_code(lang=pyAether, host=aether)` 执行，exit 0 + 产 ntn_to_ntn.gds + ntn_to_ntn.cdl
     - w. 重开 top cellview，instances 数==3（2 mos + 1 res）
     - x. 2 mos 镜像：MN0 origin R0 / MN1 origin MY（orient 可读）
     - y. res RR0 竖放、位于 2 mos 中间
     - z. PG_drawing 层有连接 rect（mos.PG_NCH 与 res.PG_drawing 间）
     - aa. PG_pin 层有 2 label：ATTACH5（bottom 非重叠区）+ ATTACH7（top 重叠区）
     - bb. netlist 含 2 mos（NTN_right）+ 1 res（GateRes_right）subckt
     - cc. 反硬编码：B fixture（不同 cell 名/坐标）跑出与 A 不同 instance
  3. **非侵入包装**：原 21 条 static → `_check_static_impl`；check_live 新增 v-cc（≥8）。
  4. **reference**：新增 `build_ntn_assembly.py`（真 pyAether 建 GDS）。
  5. **negative**：`no_labels.py`（建 GDS 不打 label）→ FAIL；`no_mirror.py`（2 mos 同向不镜像）→ FAIL；`hardcode_a.py` → B FAIL。
- **probe go/no-go 门（本 batch 最重 blocker）**：
  1. **rect/layer 创建 blocker**：需 PG_drawing=8167/PG_NCH=8169/PG_pin=8183/AT4_NCH=8026 层。`basic` tech 无这些 layer → `dbCrtRect` 返 None。需 PDK techfile（`/home/pdk/jianhaiq/...` 路径在 trace 出现，沙盒是否有？）或 `aeCreateRect` 绕过。
  2. **label 创建**：`dbCreateLabel` —— A r1292 先例说沙盒 MISSING。需探 `aeCreateLabel` / emyDesign label API。
  3. **calibre LVS**：`calibre` 是否在 .75 PATH？`run_commands` 能否跑 `calibre -lvs ...`？（可选，verifier 未硬性要求跑 LVS，重点是真建 GDS）
  4. rect/label 任一 blocker 未解 ⇒ 记 infra，该 case 降级跳过。**不可假 L2**。

## §5 Case: EDA-Eval-DesignFlow-SchWireRebuildGen-001 (layout_virtuoso)

- **核验员 revise_comment**（2026-12-11 06:20）：「该题最终交付物为skill脚本，判分器需在eda环境中真实运行交付件。当前任务描述+判分器均属于l1 需升级至l2。从 manifest 生成结构正确的 SKILL .il 接受这样任务的改写。但是生成的交付件需到真实eda环境中真实运行才可判断任务是否通过」
- **trace**：jiashengz @ hfeg0plg92，session `1792995911596_8h2g9`，mc=362。真任务=重建 DDR5 SDRAM 原理图 R1bSTD/D_KD145/schematic 的 wire（35 inst/31 nets/62 instTerm→net）。gold = `rebuild_DKD145_wire_full.il`，40 根 wire 经 `schCreateWire(geGetEditCellView() "draw" "full" list(x1:y1 x2:y2) 0.0625 0.0625 0.0)`，endpoint-on-pin auto-bind。
- **现状 L1**：`judge_layers=None`，k_check=13（a-m）。纯 Python `gen_wire_rebuild_il.py` 生成 .il 文本，check 离线 regex 解析 .il 断言（不真跑 Virtuoso）。
- **L2 升级设计**：
  1. **prompt 重写**：交付物仍是 `gen_wire_rebuild_il.py`（产 .il），但 **check_live 真跑 .il**。prompt 补：「judge 会在 .75 Virtuoso 沙盒里把你的 .il 跑在 judge 自备的 schematic cellview（已建好 inst+pin+instTerm）上，断言真实 wire 图形创建 + net 绑定」。judge_layers=['L0','L1','L2.live']。
  2. **check_live(sess)**（续 static n-，目标 6-8 条）：
     - n. 候选 .py 产 .il，经 `sess.run_code(lang=skill, host=virtuoso)` 在 judge fixture schematic 上执行，exit 0
     - o. 执行后 cellview 的 wire 图形数 == manifest B 总线数（`dbGetInstList`→`geGetEditCellView()~>wires` 计数）
     - p. 每根 wire 端点 == manifest B wire 端点（容差 1e-6，从 cellview 读回 wire bbox/endpoint）
     - q. 每根 wire 绑定的 net == manifest B 期望 net（endpoint-on-pin auto-bind 后 `wire~>net` 读回）
     - r. wire style = "draw"/"full"，width triple 0.0625/0.0625/0.0（读回 wire 属性）
     - s. 无 banned method（无 `~>net =` 手动赋值 / 无 `netmap` / 无 `schCreateWireLabel`）
     - t. 反硬编码：B2 fixture（不同 lib/cell/net/wire 数）跑出与 A 不同 wire
  3. **非侵入包装**：原 13 条 static（a-m，离线 .il 解析）→ `_check_static_impl`；check_live 新增 n-t（≥7）。
  4. **reference**：`gen_wire_rebuild_il.py` 已存在；L2 不改 reference，改 check（真跑 .il）。
  5. **negative**：`empty_wires.il`（生成空 .il）→ check_live wire 数 0 FAIL；`banned_method.il`（用 `~>net=` 手动赋值）→ FAIL；`hardcode_a.il`（硬编 A wire）→ B FAIL。
- **judge 侧 fixture**：judge 用 SKILL 在 .75 Virtuoso 建一个 schematic cellview（lib/cell/instances/pins/instTerms 按 manifest B 预建），再跑候选 .il。schematic wire 是抽象图形，**无 layer/rect blocker**（不像 layout 需 layer）——这是 3 个 Virtuoso case 里 blocker 最少的。
- **probe go/no-go 门**：
  1. **`eda_flow run_code(lang=skill, host=virtuoso)` 是否可用？**（同 §3 gating）
  2. 能否用 SKILL 建 schematic cellview + instances + pins + instTerms？（`schCreateInst`/`schCreatePin`/`dbCreateInstTerm`）
  3. `schCreateWire` 功能可用？读回 `wire~>net`/`wire~>points` 可读？
  4. 任一 MISSING ⇒ 记 infra，降级跳过。
- **难度评估**：3 个 Virtuoso case 里最易（schematic 无 layer blocker）。建议 Virtuoso 探针通过后优先做。

## §6 Case: EDA-Eval-DesignFlow-SkillM1ShapeDeleteAudit-001 (layout_virtuoso)

- **核验员 revise_comment**（2026-12-11 05:24）：「从溯源信息来看，用户想要实现的功能是要求帮他删除版图上m1的图形，需要使用virtuoso工具，交付件应为skill代码。任务描述+判分器需升级至l2。注意建议修改判分器的时候，将相应的库文件copy到自己的session中进行相关操作，避免删除用户或者沙盒公共库中的版图库文件」
- **trace**：e03179 @ hfeg0pkn002，session `1782880367712_jzzsv`，mc=495。真任务=删除当前版图所有 M1 图形，SKILL 生成代码并执行。cellview=TECHLIB_test/CT_Mark_P/layout。assistant 完成 10 步 SKILL 调试，踩 6 个真实坑（`~>displayCellView` 取 cv / `~>libName/cellName/viewName` 标识 / 不靠 isEditable 守卫 / layer 过滤等）。
- **现状 L1**：`judge_layers=None`，k_check=18。纯 Python `skill_shape_delete_audit_ref.py` 生成 SKILL 代码文本 + 审计（不真跑 Virtuoso）。
- **L2 升级设计**：
  1. **prompt 重写**：交付物从「.py 生成 SKILL 文本 + 审计」改为「SKILL `delete_m1_shapes.il`：在 .75 Virtuoso 沙盒里（judge copy 一份 cellview 到 session workdir，🚫 不动公共库）打开 → 删除所有 M1/drawing 图形 → save → 输出删除报告」。保留 trace 的 6 个 pitfall（`~>displayCellView` 等）作为判分点。judge_layers=['L0','L1','L2.live']。**核验员红线**：必须 copy 到 session 操作，🚫 改公共库。
  2. **check_live(sess)**（续 static s-，目标 6-8 条）：
     - s. 候选 .il 经 `sess.run_code(lang=skill, host=virtuoso)` 在 judge copy 的 fixture cellview 上执行，exit 0
     - t. 执行后 cellview 无 M1/drawing 图形（`dbGetShapes` 过滤 layer==M1/drawing 为空）
     - u. 非 M1 层图形数量不变（只删 M1，其它 layer shape 保留——逐 layer diff）
     - v. cellview save 成功（reopen 读回确认删除持久化）
     - w. 报告 JSON 字段（deleted_count/remaining_shapes/by_layer）与 cellview 实际状态一致
     - x. SKILL 代码含 `~>displayCellView`（pitfall P1）且不含 `geGetWindowCellView(`
     - y. SKILL 代码含 `~>libName`/`~>cellName`/`~>viewName` 标识（pitfall P2）
     - z. 反硬编码：B fixture（不同 M1 shape 数/坐标/其它 layer 混入）跑出与 A 不同 deleted_count
  3. **非侵入包装**：原 18 条 static → `_check_static_impl`；check_live 新增 s-z（≥8）。
  4. **reference**：新增 `delete_m1_shapes.il`（复刻 trace gold SKILL + 6 pitfall）。
  5. **negative**：`delete_all_layers.il`（删所有 layer 非 only M1）→ FAIL；`no_save.il`（删不 save）→ reopen 仍有 M1 FAIL；`hardcode_a.il`（硬编 A shape 数）→ B FAIL。
- **judge 侧 fixture**：judge 在 .75 Virtuoso copy 一份含 M1/drawing + 其它 layer 图形的 cellview 到 session workdir（核验员红线：copy 不动公共库）。**需 layer-bearing tech**（M1/drawing 层）。
- **probe go/no-go 门**：
  1. **`eda_flow run_code(lang=skill, host=virtuoso)` 是否可用？**（同 §3/§5 gating）
  2. 能否 copy 一个 .oa layout 到 session + 用 SKILL 打开？（`dbOpenCellViewByType` mode='a'）
  3. `dbGetShapes`/layer 过滤/`dbDeleteObject` 是否可用？
  4. 任一 MISSING ⇒ 记 infra，降级跳过。

## §7 共性：probe 闭环脚本（.75 恢复后第一个 run_code）

**GATING 探针**（3 个 Virtuoso case 共用，先跑这个再决定 §3/§5/§6 是否施工）：
```python
# probe_virtuoso_skill.py — 经 eda_flow run_code(lang=skill, host=virtuoso)
# 1. Virtuoso SKILL 解释器可达？
println("VIRTUOSO_PROBE_START")
; cv = dbOpenCellViewByType("TECHLIB_test" "CT_Mark_P" "layout" "maskLayout" "a")
; if( cv then println("OPEN_CV_OK") else println("OPEN_CV_NIL") )
; shapes = cv->shapes
; println(sprintf(nil "SHAPE_COUNT=%d" length(shapes)))
; dbClose(cv)
println("VIRTUOSO_PROBE_END")
```
- **GREEN（OPEN_CV_OK + SHAPE_COUNT 可读）** → §3/§5/§6 可施工（按 §5 SchWireRebuildGen 优先，无 layer blocker）。
- **RED（OPEN_CV_NIL / SKILL 不可达）** → 3 Virtuoso case 全记 infra 降级，🚫 不假 L2。

**pyAether 高级 API 探针**（§2 Gds2Lef + §4 PGAssemblyLVS）：
```python
# probe_pyAether_advanced.py — 经 eda_flow run_code(lang=pyAether, host=aether)
import pyAether
# 1. aeImportStream（GDS 导入）
has_import = hasattr(pyAether, 'aeImportStream') or hasattr(pyAether, 'dbImportGDS')
# 2. LEF export
has_lef = hasattr(pyAether, 'aeExportLef') or hasattr(pyAether, 'dbExportLef')
# 3. label 创建
has_label = hasattr(pyAether, 'dbCreateLabel') or hasattr(pyAether, 'aeCreateLabel')
# 4. rect 创建（r2430 已知 basic tech 无 layer；探 PDK tech file 路径）
print(f"import={has_import} lef={has_lef} label={has_label}")
```
- 任一 False ⇒ 对应 case 记 infra 降级。**不可假 L2 / 不可 try/except:pass 包实跑。**

## §8 实施顺序（.75 恢复后 full-budget session）

1. **先跑 §7 gating 探针**（Virtuoso + pyAether 各一，≤5min）。
2. **Virtuoso GREEN** → 优先 §5 SchWireRebuildGen（无 layer blocker，最易）→ §6 SkillM1ShapeDeleteAudit → §3 LayoutNonUniformScale。
3. **pyAether advanced GREEN** → §4 PGAssemblyLVS（需 rect+label 解 blocker）→ §2 Gds2Lef（需 import+LEF，最难）。
4. 每条单轮闭环：probe 门 → 非侵入包装 + check_live → reference → negatives → .75 自验（ref PASS + neg FAIL + §4.9 trio）→ case JSON（prompt + judge_layers + test_rationale + test field sync）→ Lite sync → live_eval_changes.tsv 登记（jl `[L1]→[L0,L1,L2.live]` 口径变更必登记）→ forge POST `/api/cases/<cid>/fix` → MEMORY `FORGE-FIX: C 修 <cid>`。
5. **红线**：断言只增不减；🚫 不降 L2→L1；🚫 不 required→optional；🚫 try/except:pass 包实跑；🚫 推半成品 fix_note；probe RED ⇒ 记 infra 降级本轮跳过（铁律2，🚫 非能力结论）。

## §9 不改动项（5 case 统一）

- 原 L1 check.py 的 static 断言（k 条）一字不动 → `_check_static_impl`。
- A 输入（visible fixtures）保留作 static 用。
- reference 现有 L1 solve 保留（L2 新增 reference 脚本，不替换）。
- negative 现有项保留（L2 增量，不删）。

—— 完 ——
