# Deepread: 1796302397079_n5i7c — gds2schematic 坐标→net 查询

> r2419 (2026-12-10) fresh-session deepread. 本轮 P0 forge-fix 清空后造题选料：
> r2418 parked n5i7c（host 10.129.8.86 SSH flaky）→ 本轮重试 host **已可达**（SSH_OK 5.3s，
> scp 216KB 6.3s），infra block 清除，完成深读。case 合成 deferred（预算+fixture 捕获复杂度）。

## Trace 血缘（real，全产物不脱敏）
- **session**: `1796302397079_n5i7c` (.messages.json, 216449 B, 78 msgs: 43 user / 35 asst)
- **user**: e0019581  · **host**: hfeg0plg49 = 10.129.8.86
- **原件 (.75 经 ssh 只读)**: `/home/e0019581/.cline/data/sessions/1796302397079_n5i7c/1794899386539_20fct.messages.json` — 笔误，实为 `1796302397079_n5i7c.messages.json`
- **scan keywords**: calibre/lvs (mc80 ledger / mc79 summary)
- **domain**: physical_verify (LVS SVDB 坐标查询) — C shard
- **trace-end-gold**: ✅ 满足。USER#1 查询 → asst 交付命中分析(hit_count/4 net/实例路径)；USER#2 列层 → 54 层分类；USER#3-4 virtuoso 命令 → 交付纯 ASCII .il + CIW 命令。用户每个请求都有对应交付，无 unresolved failure。（r2418 park 原因=SSH flaky infra，非 trace-end-gold。）

## 4 条真人 USER 输入（逐字）
1. **USER#1 idx=0** (主需求): `/home/e0019581/skills_cjy/gds2schematic 使用这个地址的skills帮我查询（-13431.47,7752.11）的信息,ddcpb,/proj/train/V0_AI_DDCPB/ver/lvs/LP5TOP_PTE_20260525/svdb,square,M1net;模式查询。`
2. **USER#2 idx=22**: `有哪些layer可以查询`
3. **USER#3 idx=28**: `帮我在virtuoso内打开对应的电路模块`
4. **USER#4 idx=48**: `这个v0_AI_DDCPB没有沙箱，只能手动load virtuoso skills。给我virtuoso执行的命令`

## asst 工具链（35 tool_use）
read_files(skills SKILL.md/scripts) → editor(写包装脚本 svdb_mirror.py + gds2sch.py 串接) → run_approved_command(跑 gds2sch.py square 查询) → 解析 RLE 网格 + net 命中 → list-layers(calibre -query rules layer types) → 探测 virtuoso SKILL 桥接(localhost fail / 172.16.8.106:53516 OPEN 但 MCP 读 localhost 路径) → 改用直接 socket → 最终生成纯 ASCII `open_grdecn8.il` + CIW 命令。

## 关键真值（USER#1 查询结果，可作 case oracle）
- 参数: 坐标 `(-13431.47, 7752.11)` GDS/um · 项目 ddcpb · SVDB `…/LP5TOP_PTE_20260525/svdb`(LP5TOP.xdb+LP5TOP.phdb) · 模式 square(3.0um×3.0um, step 0.05um, 61×61=3721 点) · 层 M1net
- **hit_count = 1830 / 3721** (~49% 命中，余落金属间隙)
- **4 个唯一 net，全部解析成功**:
  | # | 短名 | Bus 分组 | 命中点数 | Power |
  | a | GrDecN8<13> | GrDecN8<13:16> | 488 | 否 |
  | b | GrDecN8<14> | 同上 | 427 | 否 |
  | c | GrDecN8<15> | 同上 | 427 | 否 |
  | d | GrDecN8<16> | 同上 | 488 | 否 |
- 实例路径: `XI_Array24GTop / XI_Array12G_Top / XI_Array1d5GBK13 / XI_m1d5G / XIm768Meg_V / XImarray_64 / GrDecN8<13:16>` (Level3 Dummy Array 24G Top → 12G Top → 1d5G BK13 → m1d5G → m768Meg_V → marray_64 阵列内 GrDecN8 bit13~16)
- `center_net=""`, `center_resolved=false` — SKILL.md 记录的预期情况(中心点落金属线间隙)；网格 RLE 复核中心格(row30,col30)=`_`(空)
- 有效 SVDB: `/home/e0019581/.cache/gds2sch/1833a253/svdb`（原 SVDB 只读，自动建 mirror，`/proj/` 未改）

## USER#2 真值（54 层分类，可作第二问 oracle）
calibre -query rules layer types 列出 54 个 CONNECT/DEV_PIN 层：
- 金属 net 层 9: M0Unet/M0net/M1net/M2net/M3net/M4net/M5net/RDLnet/WLnet/BLnet
- 金属 terminal 层 9: M0trm/M0Utrm/M1trm/M2trm/M3trm/M4trm/M5trm/RDLtrm/WLtrm/BLtrm
- Via/Contact 10: V1net~V4net/CTnet_CP/CTUnet/PCU_M0net/WLcont/BLcont/CYL/M0voltage/M1voltage
- Poly/Gate 7: PGnet/PCGnet/PCNnet/PCNnet_MOS/…

## Case 合成方向（下轮 full-budget session 接续）
**最强候选 = Task 1 reframed**: 给定 GDS 坐标 + LVS SVDB + 层 + square 模式，产出去重 net 命中分析 JSON（hit_count / unique_net_count / 每 net{短名,bus 分组,命中点数,power} / 层次实例路径 / center_net 解析状态 / RLE 网格一致性复核）。

**判分设计要点**:
- check.py ≥8 断言：①hit_count 精确 ②unique_net_count=4 ③每 net 短名+bus 分组+点数 ④power 标记(无`!`) ⑤实例路径层次链 ⑥center_net="" + center_resolved=false + 网格中心格`_` ⑦RLE 解码后总点数=3721 ⑧net 命名模式 `GrDecN8<13:16>` bus 区间闭合
- 隐藏 B: 不同坐标的查询输出（需在 .75 跑 gds2sch.py 对真 SVDB 捕获第二个坐标的 raw 输出 → A/B 规模取值不同）
- 真跑候选: 可 L2.live — judge 侧把候选脚本喂真 calibre -query on SVDB（.75 calibre 2020.1_36 可用）。但 SVDB(10GB+ 项目数据) 在 10.129.8.86 非 .75，需先 mirror 到 .75 或用小合成 SVDB。go/no-go 待探。
- **L1 离线退路**: 给候选 calibre -query 的 raw 输出(RLE+net hit list)，让其写 parser 产结构化 JSON。check.py 解析 JSON 字段比对。真值取自本 deepread 的真值表。hidden-B 用第二坐标 raw 输出（需捕获）或精心扰动（不同 hit_count/net/路径，非换文件名）。

**开放风险**: fixture 捕获需 .75 ssh→10.129.8.86 跑 gds2sch.py（host 已可达，下轮可捕获）；或自造小 SVDB（calibre LVS on tiny layout，重）。synthesis 预算 ~30-40min。

## 状态
- ledger: 本轮 mark n5i7c `--status deepread`（从 parked 升级，infra block 清除 + 深读完成）
- DEBT: 1 case 未合成（n5i7c gds2sch coord-query），下轮 full-budget session 接续
