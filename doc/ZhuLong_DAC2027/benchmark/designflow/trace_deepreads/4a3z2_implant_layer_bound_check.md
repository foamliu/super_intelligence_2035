# 4a3z2 — CXSA 注入层边界检查 (eda_other L1)

## trace 摘要
- session: `1795691464172_4a3z2`，user `kevinbai` @ `hfeg0plg70`，mc170，domain=eda_other
- 172 msgs (96 user / 76 assistant)，616KB，单意图 session
- 工具用量: editor×23 / run_approved_command×18 / RAG search_apis×18 / read_files×15 / get_api_details×6
- 关键词: aether:360 / pyaether:265 / dbshape:151 / cellview:134 / synopsys:49 / analog:40 / rtl:37 / verilog:36

## 用户意图 (U@0 原话)
> 「你可以帮我检查CXSA的版图吗？检查注入工艺的版图，看是否有注入的边界。」

即：在 Aether 中打开 CXSA layout，识别注入/阱层，查询其图形，检查边界完整性 + 层间间距 + 对有源区的覆盖。

## assistant 实际做法
1. pyAether 远程沙箱未运行（反复 ps/find/check_sandbox.py 探测均失败）
2. 经 RAG search_apis/get_api_details 查 pyAether API: aeGetCurDesign / aeGetTech / aeGetValidLayerList / dbShapeQueryEx / mdeGetCurrentLibCellView
3. 最终交付 `cxsa_implant_check.py`（Aether Python Console 内 `exec(open(...).read())` 运行），5 步检查流程
4. 脚本中途多次被 editor 写坏（docstring/续行/转义），最终经 write_script2.py 落盘干净版本

## 抽取的核心算法（自包含 L1 produce-task）
真实 trace 无实际 layout 数据（沙箱未起），脚本是对"活动 Aether design"的通用查询。抽取**层分类 + 边界分析内核**为纯数据计算任务：

输入: `tech.tsv`（layer\tpurpose 对）+ `shapes.json`（layer -> [[x1,y1,x2,y2],...] bbox 列表，dbu 整数）
输出: stdout JSON 分析报告

### 层分类规则（忠实于 trace 脚本，非半导体常识）
implant_keywords (case-insensitive 子串匹配):
nplus/pplus/n+/p+/nimp/pimp/nimplant/pimplant/n_imp/p_imp/np/ni/pi/implant/inject/nwell/pwell/well/twell/ldd/nldd/pldd/hvt/lvt/svt/dwell/iso/din/dip/dnn/dpi

active_keywords: od/aa/active/diff/diffusion/oxide
active 匹配规则: `kw == layer_lower OR layer_lower.startswith(kw) OR kw in layer_lower.split('_')`

⚠️ 关键反直觉点（测试候选是否遵循 keyword 规则而非领域知识）:
- `NSD`/`PSD`（N+/P+ source/drain，语义上是注入）**不匹配**任何 keyword → 归 "other"
- `HVT`（阈值调整注入）匹配 'hvt' → 归 implant
- `PO`/`M1`/`V1` 不匹配 → other

### 边界分析（per implant layer）
- shape_count = len(bboxes)
- overall_bbox = (min x1, min y1, max x2, max y2)
- total_area = Σ (x2-x1)*(y2-y1)
- overall_area = (max_x-min_x)*(max_y-min_y)
- coverage_ratio = total_area / overall_area (overall_area>0 else 0)
- fragmentation: ratio>0.8 → "OK" / >0.5 → "CHECK" / else → "WARN" (overall_area==0 → "WARN")

### 层间间距 (C(implant,2) pairs)
- h_gap: b1.x2 < b2.x0 ? b2.x0-b1.x2 ; b2.x2 < b1.x0 ? b1.x0-b2.x2 ; else 0
- v_gap: 同理 y
- min_distance = sqrt(h_gap² + v_gap²)
- overlap_area = max(0,min(x2)-max(x1)) * max(0,min(y2)-max(y1))  (仅 >0 时计)

### 注入对有源区覆盖 (active × implant)
- covers_x = imp.min_x <= act.min_x AND imp.max_x >= act.max_x
- covers_y = imp.min_y <= act.min_y AND imp.max_y >= act.max_y
- status: both → "fully_covers" / only x → "covers_x_only" / only y → "covers_y_only" / none → "no_full_cover"

## A/B 设计
- A(可见)=A_tech.tsv 10 层(OD/NIMP/PIMP/NWELL/PWELL/LDD/POLY/METAL1/VIA1/NSD) + A_shapes.json，含 NSD 反直觉层
- B(隐藏)=B_tech.tsv 12 层(AA/NPLUS/PPLUS/NWELL/PWELL/NLDD/PLDD/HVT/PO/M1/V1/PSD) + B_shapes.json，含 PSD+HVT 反直觉层，坐标/分布/层名全异防背题
  - B implant 应匹配 7 层(NPLUS/PPLUS/NWELL/PWELL/NLDD/PLDD/HVT)，PSD 不匹配，AA=active
  - B 关键对: NPLUS(0,0,800,400) vs PPLUS(900,0,1700,400) h_gap=100; NPLUS vs PWELL 同 bbox overlap=320000; NWELL(-50,-50,1750,450) fully covers AA(0,0,1700,400)

## check.py 独立断言（≥8，独立重算防硬编码）
check 用与 ref 不同的策略重算: regex+手动 min/max 扫描 vs ref 的 list-comprehension。
1. exit0+非空 2. JSON 合法 3. 顶层 6 键 4. total_layers==B 层数(12) 5. implant_layers 集合精确(7 层，PSD 不在) 6. active_layers 集合精确([AA]) 7. summaries 数==7 8. 每 layer shape_count 9. 每 layer overall_bbox 10. 每 layer total_area 11. 每 layer coverage_ratio 12. fragmentation status 13. spacing 对数==C(7,2)=21 14. NPLUS-PPLUS min_distance≈100 15. NPLUS-PWELL overlap_area==320000 16. coverage 条数==7(active AA × 7 implant) 17. NWELL status=="fully_covers" 18. NPLUS status=="covers_y_only" 19. 确定性 3 次

## negatives
- empty_shell: 打印空退出
- hardcode_A: 输出 A 数据集的期望 JSON
- naive_keyword: 只匹配 'imp' 子串，漏 NWELL/PWELL/LDD/HVT → implant 集合错
- drop_spacing: 跳过 spacing 段

## L1 by construction
纯数据(bbox 列表)解析+计算，.75 沙盒不跑 Aether flow，工具约束非难度降级（同 r1732/r1736/r1738/r1741/r1742 同款 L1）。
