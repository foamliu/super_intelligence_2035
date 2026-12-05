# d9jdm - CT RNode Label Placement (junweiw @ hfeg0plg09)

## trace 溯源
- session: 1796133096839_d9jdm.messages.json (366 msgs, 1.79MB)
- user: junweiw @ hfeg0plg09, mc=317 (cellview/schematic/cmos/virtuoso/aether/drc heavy, verilog low)
- 真实任务: 在 Aether 平台写 Python+GUI 脚本 ct_rnode_label_gui.py，选 GDS -> 在 CT 孔位置打 M1:RNODE label（文字=power 网名），按 4 条聚类规则撒 label。

## 任务演化（13 轮用户纠偏）
1. msg0 (context from prev session): GUI 选 GDS，按 CT 孔位置打 "M1 RNODE" label，4 条规则：
   - Case 1: 单孔 -> label 在孔中心
   - Case 2: 2~4 孔 -> 一个 label 在两端孔中点
   - Case 3: 5+ 孔 -> 两端各一个 label
   - Case 4: 长链（span >= 2 x Label Spacing=10um）-> 两端 + 每 5um 一个（snap 到真实孔）
2. msg1/8/87/129: 如何运行 / 去 ASCII / 按 power name 命名 / 确认 M1 RNODE 属性
3. msg145: rnode.lib 不存在自动建；CT layer 不用（只在 CT 位置打）；label layer=M1/purpose=RNODE/height=0.2 默认
4. msg187: 只保留 GDS + target lib 输入
5. msg220: GDS top cell 解析 bug（DRC.gds 的 TEXT 全空）-> 写了 GDSII 二进制解析器 gds_get_top_cell
6. msg256/269: __file__ NameError / 没生成 RNODE
7. msg305 (最终需求重写): 只保留 GDS/lib/power name 三输入；抓 power pin -> 给该网络所有 CT 孔打 M1:RNODE，文字=power name
8. msg336: 抓不到 pin（用户打的是 Text 文字标签 vss!/vcc!，_collect_power_nodes 只读 pin.term.name 没读 .text）-> 修：读 Text/EvalText 的 .text + 全层扫描
9. msg365: "vss! vcc!" 两个网名一个空格 -> 修：Power Name 支持空格/逗号分隔多网名

## 最终交付
- /home/junweiw/Desktop/ZL/ct_rnode_label_gui.py (34930 bytes, ASCII, 13 selftest pass)
- 纯 Python 核心算法（无 Aether 依赖，可 --selftest）:
  - cluster_centers(centers, gap): union-find + grid hash 聚类，距离 <= gap(2um) 同组
  - compute_label_positions(centers, gap, spacing): 4-case 规则
  - assign_power_names(centers, pins, radius): 最近 pin 在 radius(50um) 内赋网名
  - group_centers_by_name: 按网名分组
  - _same_net(a,b): 去尾 ! + 大小写不敏感
- 固定参数: CT Layer=CT, Label Layer=M1, Purpose=RNODE, Text Height=0.2um, Cluster Gap=2um, Label Spacing=5um, Pin Search Radius=50um, TechLib=TECHLIB

## 抽离的离线可判分子任务
SUT 写纯 stdlib plan_rnode_labels(ct_holes, power_pins, power_names, params)->dict:
1. 解析 power_names（空格/逗号分隔）-> 网名列表
2. 每个 power pin 按 _same_net 匹配 power_name（去!+大小写不敏感），不匹配的 pin 丢弃（distractor）
3. 每个 CT 孔找最近匹配 pin 在 pin_radius 内 -> 赋该 pin 的 matched_power 网名（无则 unmatched）
4. 按网名分组孔 -> 每组聚类(cluster_gap) -> 每簇按 4-case 规则算 label 位置
5. 返回结构化 dict（per_net 簇/case/labels + 汇总 + label_spec）
- 4-case 分类: k=1->C1; 2<=k<=4->C2; k>=5 & span<2*spacing->C3; k>=5 & span>=2*spacing->C4

## case 落地
- case_id: EDA-Eval-DesignFlow-CtRnodeLabelPlanner-001
- domain: layout_aether, judge_layers [L0,L1], k=18
- A=可见 fixture_a.json (VDD!/VSS! 两网, case1/2/3 + distractor VCC! + 1 unmatched)
- B=hidden fixture_b.json (vcc!/gnd! 两网, case1/2/3/4 全覆盖 + 垂直 case4 31孔 + distractor VDD/VSS!)
- B2=hidden fixture_b2.json (avdd,avss 逗号分隔, 水平 case4 26孔 + 垂直 case2 + distractor VDD, avdd!=vdd 验证)
- A/B/B2 网名/孔数/几何/case 分布全不同 反硬编码
- 自验: reference PASS + 3 negative (empty_shell/print_expected/core_deleted) 全 FAIL distinct {EXC/b/h}
- check.py 独立 oracle (BFS 重新聚类 B vcc 孔 cross-check) + baked expected + 3x 确定性
