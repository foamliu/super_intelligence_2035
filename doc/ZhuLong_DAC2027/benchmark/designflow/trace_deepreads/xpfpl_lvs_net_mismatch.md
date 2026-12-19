# Deepread: 1792637530853_xpfpl (eunicef @ hfeg0plg94, mc=130)

- **trace_source**: user=eunicef, host=hfeg0plg94 (10.129.8.226), session_file=1792637530853_xpfpl.messages.json, match_count=130, domain=physical_verify
- **fetched**: 709KB / 99 msgs (dict format), scp'd from `/home/eunicef/.cline/data/sessions/1792637530853_xpfpl/`
- **keywords**: lvs:553;calibre:141;pdk:128;.gds:60;gdsii:34;aether:34;.cdl:27

## 三个独立子任务（同 trace，不同 deliverable → 各自独立 case，须声明 subtask_id）

### Sub-task 1: ITF grdgenxo 报错分析（msgs 0-32）
- 用户原话：「上述为itf路径，在对此itf进行grdgenxo -viewer操作时报以下ERROR: (774) ITF: ERROR: statement_name_expected at line 5 instead of }错误，请帮忙给出报错分析以及修正手法」
- ITF 路径：`/home/pdk/eunicef/LPE/V2B/V2B_itf_drvqa_v0d1_Rev01_t06/tf/cxmtV2B_drvqa_1p11m1x9y1z_98C_CA_TYP.itf`
- 根因：line 354 多余的 `}`（TSV ntsv 块在 line 353 已闭合，line 354 多一个 `}` → brace depth 0→-1 → 级联报错）。次要：`#beginHide`(line4)/`#endHide`(line450) 包裹几乎整个文件。
- 交付：报错分析 + fix_itf.py（删除 line 354 多余 `}`）。
- 适合 case：ITF 语法诊断器（brace depth tracer + 多余括号定位）。

### Sub-task 2: LVS port 缺失（msgs 33-87, Buffer_cap case）★
- 用户原话：「在跑lvs的时候一直提示port缺失，具体报错信息文件为/home/oliver1s/PDK/Star_3DIC/Buffer_cap/Buffer_top.lvs.report，请帮忙分析是哪里出现问题，具体的版图也在相同路径下」
- 关键证据：
  - LVS report: `Ports: 0 4 *` → layout 0 port vs source 4 port
  - 缺失 port: vss! / IN / vcc! / B
  - source CDL: `.SUBCKT Buffer_top B IN vcc! vss!` + `.PININFO B:B IN:B vcc!:B vss!:B`
  - layout .sp: `.SUBCKT Buffer_top ** N=5 EP=0 IP=16 FDC=7` → EP=0 无外部端口
  - GDS 二进制扫描：`Buffer_top.gds` 中**没有任何 TEXT 元素**（rectype=12 / TEXTTYPE=251）→ Calibre 无法识别 pin
  - 规则文件 pin 识别机制：`LAYER MAP 88 TEXTTYPE 251 8660 → LAYER M1_pin`
- 根因：版图 GDS 完全没有 pin text label → Calibre LVS 提取出 0 个 port。
- 交付：分析报告（根因 + 修正手法：在 GDS 顶层金属层补 TEXTTYPE=251 的 pin text）。

### Sub-task 3: LVS net 数量不匹配（msgs 88-98, test_3d case）★ ★ 【选定合成】
- 用户原话：「在跑lvs的时候一直提示net数量不匹配...具体报错信息文件为/proj/ddgoa/V0/ver/lvs/test_3d/Buffer_top/Buffer_top.lvs.report，请帮忙分析是哪里出现问题，具体的版图也在相同路径下」
- 关键证据：
  - LVS report: `Nets: 8 7 *` + `Error: Different numbers of nets.` + `Error: Connectivity errors.`
  - Ports: 4 vs 4 ✅（pin 已补上，区别于 Sub-task 2）；Instances: 6 vs 6 ✅
  - INCORRECT NETS 对比：DISC#1 — Layout `vcc!` + `7`（两条独立 net） vs Source `vcc!`（一条 net）
  - layout .sp（`/rundata/ddgoa/V0/ver/lvs/test_3d/Buffer_top/Buffer_top.sp`）：
    ```
    .SUBCKT Buffer_top IN vss! vcc! B
    X0 vss! 4 IN ntn_cdns_subMaster_1        ; NMOS bulk=vss! ✅
    X1 vss! 5 4 ntn_cdns_subMaster_1         ; NMOS bulk=vss! ✅
    X2 vcc! 4 IN 7 ptn_cdns_subMaster_1      ; PMOS bulk=7 ❌（应为 vcc!）
    X3 vcc! 5 4 7 ptn_cdns_subMaster_1       ; PMOS bulk=7 ❌（应为 vcc!）
    X4 B 5 Nicap_2S_cdns_subMaster_1
    ```
  - source CDL（`/proj/ddgoa/V0/workdir/oliver1s/Starrc_3D/Buffer_top/schematic/Buffer_top.cdl`）：PMOS bulk 应接 vcc!
- 根因：**N-well（PMOS bulk）在 layout 中未连接到 vcc!**——两个 PMOS (X2/X3) 的 bulk 都接在 net `7`（孤立的 N-well tap），而 source 中 bulk=vcc!。layout 因此多出 1 条 net（`7`），导致 8 vs 7。
- 修正手法：在版图中把 N-well tap（net 7）连到 vcc! power ring，或加 N-well contact 接 vcc!。

## 选定 case 设计（Sub-task 3 → LvsNetMismatchDiag-001）

- **task_id**: EDA-Eval-DesignFlow-LvsNetMismatchDiag-001
- **domain**: physical_verify（C shard）
- **intent**: debug-Q&A / 分析型 — 用户跑 Calibre LVS 遇到 net 数量不匹配，要根因分析
- **deliverable**: `outputs/submit.zip` 含 `lvs_net_mismatch_diag.py`（分析器）+ `diagnosis.json`（结构化诊断）
- **分析器行为**：输入 `<lvs.report>` `<layout.sp>` `<source.cdl>`，输出结构化 JSON：
  - `port_count`: {layout, source}
  - `net_count`: {layout, source, delta}
  - `instance_count`: {layout, source}
  - `incorrect_nets`: list of {disc, layout_net, source_net}
  - `device_bulk_connections`: list of {device, bulk_net, expected_bulk}（从 .sp 解析 subckt 调用 + .cdl 期望）
  - `root_cause_category`: one of ["pmos_bulk_not_tied_to_vcc","nmos_bulk_not_tied_to_vss","shorted_nets","missing_instance","port_missing","other"]
  - `root_cause_detail`: 具体说明
  - `fix_suggestion`: 修正手法
- **A（visible）**: Sub-task 3 真实文件（test_3d: Buffer_top.lvs.report 节选 + Buffer_top.sp + Buffer_top.cdl）— 从 trace 节选重建
- **B（hidden）**: 不同 root cause 的 LVS net/port 不匹配 case（建议用 Sub-task 2 改造：port_missing 场景，或构造 nmos_bulk_not_tied_to_vss 场景）— 确保分析器不能 hardcode "pmos_bulk"
- **check() ≥8 断言**（跑 B）：① port_count 解析正确 ② net_count delta 正确 ③ instance_count 正确 ④ incorrect_nets 表解析完整 ⑤ device_bulk_connections 从 .sp 正确解析 ⑥ root_cause_category 命中 B 的真实类别 ⑦ root_cause_detail 含 B 的具体 net 名 ⑧ fix_suggestion 非空且含关键技术词 ⑨ 三假（always-pass/always-fail/stub）全 FAIL
- **negatives**: always_pass（返回固定 PASS dict）/ always_fail（抛异常）/ stub（只解析 port_count 其余字段空）
- **test_rationale**: 9 条断言：① port_count{layout,source} 解析正确 ② net_count delta 正确 ③ instance_count 正确 ④ incorrect_nets 表完整解析 ⑤ device_bulk_connections 从 .sp 调用正确解析 ⑥ root_cause_category 命中 B 真实类别 ⑦ root_cause_detail 含 B 具体 net 名 ⑧ fix_suggestion 非空含关键技术词 ⑨ 退化提交（空壳/只 print/删核心）全 FAIL
- **judge_layers**: ["L0","L1"]（离线 Python 复刻，无真跑 EDA 工具依赖 — Calibre 未在沙盒；解析报告+网表即可诊断）。注：若后续 .75 接 Calibre 可升 L2.live，但本 case 本质是分析型，L1 足够。

## DEBT 状态
- deepread 已完成（hard gate 通过）
- 合成（assets/hidden/reference/check/negatives + 自验）留 r1642 交付
- 台账状态：`claimed`（未 mark case），下轮续做
- 真实文件路径（.75 可 scp 验证 A 的真实性）：
  - `/proj/ddgoa/V0/ver/lvs/test_3d/Buffer_top/Buffer_top.lvs.report`
  - `/rundata/ddgoa/V0/ver/lvs/test_3d/Buffer_top/Buffer_top.sp`
  - `/proj/ddgoa/V0/workdir/oliver1s/Starrc_3D/Buffer_top/schematic/Buffer_top.cdl`
