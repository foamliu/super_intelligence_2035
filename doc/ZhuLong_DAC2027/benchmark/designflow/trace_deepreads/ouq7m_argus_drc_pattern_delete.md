# ouq7m — Argus DRC 结果坐标提取 + pyAether 同层 pattern 删除 (GOLD)

- **trace**: stivens @ hfeg0plg91, session `1796017752688_ouq7m.messages.json`, mc=708, 425 msgs (2.0 MB)
- **domain**: physical_verify (C)
- **ledger**: claimed 2026-12-04 03:36 (stale 2d, resolved this round: deepread done, case synthesis deferred per §3 large-trace rule)
- **深读日期**: 2026-12-06 (r2149)

## 真实任务（用户原话逐字 U#1/U#2）
> `/proj/train/drgqa_V0/libs/drgqa_array_core_train/test/layout/layout.oa` 这是我的layout路径，我来介绍一下我的需求，当autovia或者power fill工具deck错误，会打出一些错误的layer，数量级在top层很大，手动修复困难，所以需要一个脚本去抓取错误的pattern删除，但是直接抓layout数据检索太慢，我想到通过DRC结果直接提取pattern的坐标，再通过select by line/point删除接触此坐标的layer，为了防止误删，需要限定在同一层去做，接下来我们先实现提取坐标，DRC结果路径在 `/proj/train/drgqa_V0/ver/drc_argus/drgqa_array_core_train/test`（`/rundata/train/drgqa_V0/ver/drc_argus/drgqa_array_core_train/test/test.drc.out`）

**任务本质**：autovia / power fill 工具 deck 错误 → 在 top 层打出大量错误 layer → 手动修复困难。用户设计两步流：(1) 从 Argus DRC 结果 (`test.drc.out`, Calibre 风格 ASCII) 提取错误 pattern 坐标；(2) pyAether `aeSelectByLine`/`aeSelectByPoint` 删除接触该坐标的 layer，限定同一层防误删。最终集成为 GUI 工具（输入 layout 路径 + DRC 结果路径 + rule 选择）+ SOP + 快捷键。

## 意图弧（262 user msgs 节选）
- U#0: warm-up（贴一段 pyAether select-by-line 找 CustomVia 的脚本，要求"解析此代码"）
- U#1/U#2: 真实任务陈述（上方逐字）
- U#3: 提取 HSP_S_001_00 / HSP_S_002_00 两条 rule 的坐标，"我来 check"
- U#4: "检查没有问题，那么就以这两条rule为例子去实现脚本，要求只删除坐标对应HSP"
- U#5: "你可以把这个flow生成skill"
- U#6: "脚本路径给我 并写清楚SOP"
- U#7: "脚本为啥这么多的，能集成为一个么。写好UI，要求输入layout路径和DRC 结果路径，以及选择的rule 就可以实现功能"
- U#8: UnicodeDecodeError — pyAether ascii loader `can't decode byte 0xe9` (脚本含中文注释，pyAether 用 ascii codec 读 .py)
- U#9: SystemExit: 0 (脚本里有 `sys.exit(0)` 被 ae_load_utils exec 触发)
- U#10-U#16: UI 打磨（高度太高/宽度太小 → 空白 → rule prefix 逻辑：`HSP_` 前缀=全选 HSP_*，精确填=精确选）
- U#17: "更新skill吧"
- U#18: "为啥我的UI上还是有rule preflx"（去掉 rule prefix 选项）
- U#20: "脚本加上一个快捷键，再列出一个GUI表格，写一个简洁的SOP"

## assistant 工具链 / 关键产物
1. 读 `test.drc.out` + `test.drc.sum` 确认格式 = **Calibre 风格 ASCII results**
2. 写 `parse_drc_out.py` 通用解析器：rule header 识别（裸 token 行 + 下一行日期行）→ polygon block（`p <序号> <顶点数>` + 顶点对）→ **CN instance 上下文变换**（`CN <cell> c <a> <b> <c> <d> <tx> <ty> <flag>`，`X=a·x+b·y+tx`、`Y=c·x+d·y+ty`，多 CN 自内向外交替施加；无 CN 或 `CN test`=单位阵即顶层坐标）→ 输出每 polygon: points/bbox/centroid/closed + 头信息 precision/layout_path
3. 对照 `.sum` Result Count 验收：40 条有违反规则、182 个多边形，全吻合（`CTA_ENC_012_00=5`、`M0A_S_002_00=33`、`MT3_A_009_00=20` 等）
4. 输出 `test.drc.json`（下游删除脚本消费）
5. dump HSP_S_001_00（4 矩形）/ HSP_S_002_00 坐标供用户 check
6. 第二步删除脚本（pyAether）：读 json → 按目标层 → 对每个 pattern bbox/centroid 做 `aeSelectByLine`/`aeSelectByPoint` → 同层删除
7. 集成 GUI（layout 路径 + DRC 结果路径 + rule 选择，rule prefix 匹配）+ SOP + 快捷键
8. 修 UnicodeDecodeError（pyAether ascii loader vs 中文注释 → 去/转码）+ SystemExit（去 sys.exit）

## DRC 结果格式（test.drc.out，Calibre/Argus ASCII）
```
LAYOUT_PRECISION 10000
LAYOUT_PATH test.gds
LAYOUT_SYSTEM GDSII
...
<rule_name>              # 裸 token 行，如 CTA_ENC_012_00
<month> <day> <time> ... <year>   # 日期行（rule header 标识：rule名+下一行日期）
p <seq> <vertex_count>   # polygon block 开头
<x1> <y1>                # 顶点对（整数 dbu）
<x2> <y2>
...
CN <cell> c <a> <b> <c> <d> <tx> <ty> <flag>   # 可选，instance 上下文变换矩阵
```
- 坐标 = 整数 database unit，`LAYOUT_PRECISION=10000`
- 多数 rule polys=0（drc.out 把每条 rule 头都打出，无违反）
- `.sum` 文件含每条 rule 的 Result Count，用于交叉校验

## 关键工程坑（case 断言/反硬编码素材）
1. **CN 变换矩阵**：`CN <cell> c <a> <b> <c> <d> <tx> <ty> <flag>` → `X=a·x+b·y+tx`, `Y=c·x+d·y+ty`；多个 CN 自内向外交替施加；无 CN / `CN test`=单位阵=顶层坐标。180° 旋转平移需正确（CTA_close/CTA_close_H 验证过）
2. **rule prefix → layer 映射**：`M0A_*`→M0A、`MT3_*`→MT3、`CTA_*`→CTA、`M1A_*`→M1A、`V*_*`→via 层 — 删除脚本须只指定层做 select+delete，不跨层
3. **坐标单位对齐**：DRC 跑 `test.gds`(GDSII, precision=10000)，操作 `layout.oa`，top cell 坐标系通常一致但 dbu 须校验，否则 select 偏
4. **排除整 chip 区域规则**：`AR_SOH_F_*`/`SEALRING_*`/`WL_SOH_*`/`DGX_F_023_00`/`*_DENORFILL_*` polygon 覆盖整片 chip 边界，非 autovia/powerfill 错误，不能一刀切删
5. **pyAether ascii loader**：pyAether 用 ascii codec `exec(fh.read())` 读 .py，含中文注释→`UnicodeDecodeError 'ascii' codec can't decode byte 0xe9`；脚本须 ascii-safe（去中文注释或转义）
6. **SystemExit 陷阱**：脚本含 `sys.exit(0)` 被 ae_load_utils exec 触发 → 整个 pyAether session 退出；须去 sys.exit
7. **rule prefix 匹配**：`HSP_`=全选 HSP_*，精确 `HSP_S_001_00`=精准选；prefix 与精确二合一
8. **rule header 识别**：裸 token 行 + 下一行日期行=rule header；仅裸 token 不够（会误判 polygon 数据行）

## reframe 为 produce case（建议，下一轮合成）
**EDA-Eval-DesignFlow-ArgusDrcCoordExtractPlan-001**（physical_verify, [L0,L1] + L2.live 候选）

produce 可复用 Python 解析器 `parse_drc_out.py`：读 `test.drc.out`（Calibre/Argus ASCII results）→ 识别 rule header（rule 名 + 日期行）→ 解析 polygon block（`p <seq> <vcount>` + 顶点）→ 施加 CN instance 变换（多 CN 内→外，单位阵跳过）→ 输出结构化 JSON（每 polygon: points/bbox/centroid/closed + precision/layout_path，按 rule 分组）+ 对照 `.sum` Result Count 验收。

- domain: physical_verify
- A(visible)=test.drc.out_A（合成 Calibre ASCII，含 ~12 rule / ~30 polygon，含 2 个 CN 变换 rule [1 个 180° 旋转 + 1 个单位阵 CN test]、3 个 polys=0 rule、1 个整 chip 区域 rule [SEALRING_*]）+ test.drc.sum_A + spec_A.md
- B(hidden)=test.drc.out_B（不同 rule 名集合/不同 polygon 数/不同 CN 变换 [平移+90°旋转]/不同 precision=2000/不同整 chip rule [AR_SOH_F_*]）+ test.drc.sum_B + spec_B.md — anti-hardcode rule 名/polygon 数/CN 变换/precision
- 断言 ≥8：① JSON 可加载 ② rule 数==.sum 中 Result Count>0 的 rule 数 ③ 每 rule polygon 数==.sum Result Count ④ CN 变换正确（180° 旋转点对、平移点对） ⑤ 单位阵 CN test = 顶层坐标 ⑥ bbox/centroid 计算正确 ⑦ 整 chip 区域 rule 被标记/可筛除 ⑧ precision/layout_path 头信息正确 ⑨ 跨输入 B 结论一致（非硬编码 rule 名）
- 3 negatives：naive（只解析 polys>0 rule，忽略 CN 变换→坐标错）/ stub_print（print 期望 JSON 串不解析）/ missing_cn（跳过 CN 直接用原始坐标）
- L2.live 候选：第二步 pyAether 同层删除（aeSelectByLine + aeEnableUndo + 同层限定），需 .75 有 layout.oa fixture（可能环境受限，待评估）
- trace_source: {user: stivens, host: hfeg0plg91, session_file: 1796017752688_ouq7m.messages.json, match_count: 708, real_task_summary: Argus DRC 结果坐标提取 + pyAether 同层 pattern 删除}

## 备注
- trace 425 msgs / 2.0 MB，本轮仅深读（per TASK §3 大 trace 规则），case 合成留下一轮
- 用户原话含真实生产路径（`/proj/train/drgqa_V0/...`、`/rundata/train/drgqa_V0/...`），prompt 须保留原话作场景叙述 + 补附件位置指引（per TASK §1.7 软约束）
- 真实 test.drc.out 在远端 `/rundata/...`（.75 不可达），case 须合成 Calibre ASCII 样例（格式从 trace 提取，已记录上方）
