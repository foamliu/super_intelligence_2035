# forge-fix L2 upgrade design — 2026-12-12 (shard C, 6 remaining fixing cases)

> 背景：forge /api/fixing 返 6 条 C-shard case，核验员均要求「升级至 L2」。
> 本 session (.75 eda_flow open_session 两次 600s timeout — infra 铁律2，非能力结论；
> 并发 bench-shardC 提交仍在流，机器活着、端口 8670 饱和) 无法做 .75 实跑，
> 故落设计笔记供下轮 full-budget session 实现。StarrcReleaseNoteGen-001 已由并发
> session 完成并 push forge（本 session 独立复验 ref PASS + 6neg FAIL distinct）。

## 6 条 fixing case 概览

| case_id | domain | 工具 | L2 升级核心 | infra 风险 |
|:--|:--|:--|:--|:--|
| ScmosCrossProbeCsvGen-001 | layout_aether | pyAether | 候选写 pyAether 扫 hierarchy（非预喂 fullmap.json）→ CSV | 低（pyAether r2425-29 GREEN） |
| Gds2Lef-001 | layout_aether | Skipper+pyAether | GDS→LEF 真跑 | 中（Skipper 需探） |
| PGAssemblyLVS-001 | pg_layout | calibre LVS | GDS 装配+CDL 合并+runlvs 真跑 | 低（calibre v2020.1_36 在 PATH） |
| LayoutNonUniformScale-001 | layout_virtuoso | Virtuoso SKILL | .il 脚本跑 layout 缩放 | 高（r2428 SKILL init error） |
| SchWireRebuildGen-001 | layout_virtuoso | Virtuoso SKILL | .il 脚本跑 schematic 重建 | 高（同上） |
| SkillM1ShapeDeleteAudit-001 | layout_virtuoso | Virtuoso SKILL | .il 脚本跑 M1 删除 | 高（同上） |

**优先序**：ScmosCrossProbeCsvGen（最可行）> PGAssemblyLVS > Gds2Lef > 3×Virtuoso SKILL。
Virtuoso SKILL 三案需先解 r2428 infra blocker（cxmt 定制 env init `*Error* lowerCase`），
未解则记 infra 降级跳过。

---

## Case 1: ScmosCrossProbeCsvGen-001 — L2 升级设计（最可行，首选）

### 现状（L1）
- **交付件**：`build_records.py`（纯 stdlib Python），CLI 接 `--fullmap <json> --libs-file <txt> ... --out <csv>`
- **输入**：预喂 `fullmap_A.json`（pyAether 已扫好的 hierarchy map：`"lib|parentCell" → {childCell: [instNames]}`）+ `scmos_master.txt`（`lib/cell` 清单）
- **check.py**：16 条断言 (a-p)，在 hidden B 上跑候选脚本，校验 CSV 结构 + 覆盖率 + golden 比对
- **trace**：xiwang@hfeg0pkn005 session d0ild（mc520），真实任务=在 DDGOA V0 Aether/OA 库里用 pyAether 从 LP5TOP 向下扫 hierarchy 找 SCMOS 实例

### 核验员要求
> 「实际使用eda工具完成，实现从芯片内核顶层(I_C_Top)向下列出真实实例名 hierarchy 路径的功能，交付件应为pyaether（python）代码」

### L2 升级设计

#### 1. 候选侧任务契约变更
- **不再预喂 fullmap.json**。候选收到的是：OA 库路径 + 顶层 cell 名 + scmos_master.txt
- **交付件**：`hierarchy_scan.py`（pyAether 代码），CLI：
  `python3 hierarchy_scan.py --lib <lib_path> --top-cell <LP5TOP> --libs-file <scmos_master.txt> --name-pattern scmos --chip-root LP5TOP --top-instance I_C_Top --prefix X --inst-policy numbered_only --bus-expand --out <out.csv>`
- 脚本必须：
  1. 用 pyAether 打开 OA 库 + 顶层 cellview
  2. 递归遍历 hierarchy（parent → child instances → instNames）
  3. 按 scmos_master.txt 种子筛选 SCMOS 族
  4. 按原规则拼 cross-probe CSV（numbered_only 过滤 + bus 展开 + X 前缀 + 排序）

#### 2. judge 侧 check_live 设计
- **judge 在 .75 session workdir 自建最小 OA 测试库**（经 eda_flow run_code host=aether）：
  ```
  test_lib/
    LP5TOP/ (top cellview)
      insts: I1→MidA, I2→MidB, I3<1:0>→MidC(bus), I_buf→MidD(CDF 名，应被过滤)
    MidA/
      insts: I1→ScmosLeaf1, I2→OtherLeaf
    MidB/
      insts: I1→ScmosLeaf2
    MidC/
      insts: I1→ScmosLeaf3
    MidD/
      insts: I1→ScmosLeaf4  (从 I_buf 来，整支应被 numbered_only 丢弃)
    ScmosLeaf1..4/ (leaf, no insts)
    OtherLeaf/
  ```
  建库 API：dbCreateLib + dbNewCellView + dbCrtInst（r2425-29 确认全 CALLABLE）
- **check_live(sess)**：
  1. sess.run_code 把候选 hierarchy_scan.py 写入 workdir
  2. sess.run_code 执行候选脚本 against judge 自建 test_lib
  3. 解析候选产出的 CSV，独立重算期望（judge 自己用 pyAether 扫一遍 test_lib）
  4. 断言：exit 0 / CSV 结构 / hierarchy 覆盖 / numbered_only 过滤（I_buf 支丢弃）/ bus 展开（I3<1:0>→I3<0>,I3<1>）/ golden 比对
- **env 不可用 → FAIL 并打 tag**（不静默降级）

#### 3. 非侵入包装（保留 L1 为 check_static）
- 原 `check` → `_check_static_impl`（一字不动，仍用预喂 fullmap.json 验 CSV 逻辑）
- 新增 `check_live(sess)`（.75 真跑 pyAether hierarchy scan）
- `check` 兼容包装：先 check_static，若 judge_layers 含 L2.live 再调 check_live
- `judge_layers`: `["L0","L1","L2.live"]`

#### 4. reference solve
- `hierarchy_scan_ref.py`：pyAether 遍历（aeGetCellView/aeGetCurDesign 打开 cellview → 递归 dbGetInstList/等价 readback → 建 fullmap → 复用原 CSV 逻辑）
- 关键 API 探针（下轮 .75 恢复后先跑）：
  - `aeGetCurDesign()` / `mdeGetCurrentLibCellView()` 打开顶层
  - emyDesign 对象迭代 instances（r2428 发现 emyDesign dir() 空，需探 aeGetCellView + dbGetAllCells 路径）
  - instance name readback（r2428 发现 dbCrtInst 返回 None，需探 inst name 读取方式）

#### 5. negatives（≥2 新增，L2 层）
- `no_scan_hardcode_fullmap.py`：不调 pyAether，直接硬编码一个 fullmap dict → check_live 必 FAIL（拿不到 judge test_lib 的真实 hierarchy）
- `empty_scan.py`：pyAether import 了但不遍历，输出空 CSV → check_live FAIL（覆盖率=0）
- 保留原 L1 negatives（empty_shell/print_expected/core_deleted/no_bus_expand/keep_cdf）作 check_static 层

#### 6. k_check / test_rationale
- L1 层 16 条 (a-p) 保留
- L2.live 层新增 ~6 条 (q-v)：exit0 / pyAether 真调（非空 import + 实际遍历）/ hierarchy 覆盖 / numbered_only 过滤 / bus 展开 / golden 比对
- k_check 16→22，test_rationale 同步追加 ⑥-⑥

#### 7. 风险与待探
- **emyDesign readback**（r2428 blocker）：emyDesign 对象 dir() 空，无 inst/shape 枚举 API。需探 aeGetCellView 返回对象的 instance 遍历路径。若 pyAether 无 hierarchy readback API ⇒ 本案 L2 不可行，记 infra 降级（同 r1292 dbCreateLabel 缺失先例）。
- **test_lib 建库**：dbCrtInst 返回 None（r2428）但 inst 是否实际创建需验证（可能创建成功但返回值无意义）。
- **bus instance 创建**：dbCrtInst 是否支持 `<a:b>` 总线实例名需探。

---

## Case 2: PGAssemblyLVS-001 — L2 升级设计（次选）

### 现状问题
prompt 显式声明「calibre LVS 商业工具在本评测沙盒不可达」——**这是事实错误**（calibre v2020.1_36.18 在 .75 PATH，r2425 实证）。核验员打回：「eda环境可达，需升级至l2」。

### L2 升级设计要点
- 删除 prompt 中「沙盒不可达」错误声明
- 候选交付件从 `plan_gen.py`（结构化 JSON 计划）改为真跑：GDS 装配 + CDL 合并 + calibre -lvs
- judge 侧提供 mos/res pattern GDS + calibre LVS rule deck（.75 可读 /apps/imctf/... 路径或 judge 自备最小 deck）
- check_live：跑候选产出的 ntn_to_ntn.gds + ntn_to_ntn.cdl 经 `calibre -lvs -svdb ...` → 断言 LVS CORRECT
- 风险：GDS 二进制操作（镜像 mos + 竖放 res + PG 连接 + label）需 pyAether GDS API 或 calibre odb，复杂度高

---

## Case 3-5: Virtuoso SKILL 三案 — infra blocker 待解

r2428 发现 `lang=skill host=virtuoso` 经 eda_flow run_code → cxmt 定制 env init 报
`*Error* lowerCase: argument #1 should be either a string or a symbol (type template = "S") - nil`，
session 在用户代码执行前退出。

**下轮 first action**：重探 SKILL backend（可能并发负载降后恢复）。仍 blocked 则三案全记 infra 降级。

---

## 本 session 产出
- 0 case 落库（.75 eda_flow infra timeout，6 L2 升级均需 .75 实跑）
- StarrcReleaseNoteGen-001：并发 session 已完成 forge-fix，本 session 独立复验 ref PASS + 6neg FAIL distinct（committed 3cfcbd2da on origin，已 push forge pending）
- 本设计笔记（供下轮 full-budget session 实现 ScmosCrossProbeCsvGen L2 升级）
- .75 eda_flow open_session 2× 600s timeout → infra 铁律2（非能力结论，并发提交仍流＝机器活、端口饱和）
